"""Transport HID dla AULA F75 po kablu (hidraw + ioctl), bez zewnętrznych bibliotek.

Protokół (feature report 0x06, 520 B):
    [0] 0x06  [1] command  [2] sub (warstwa)  [3] 0
    [4] total=1  [5] index=0  [6..7] rozmiar payloadu LE  [8..] payload

Odczyt keymapy: command 0x83, sub = warstwa, payload = 512 B.
Zapis  keymapy: command 0x03, sub = warstwa, payload = 512 B.
"""

from __future__ import annotations

import fcntl
import glob
import os
import select
import time

REPORT_ID = 0x06
REPORT_LEN = 520
HEADER_LEN = 8
PAGE_LEN = 512
VENDOR_WIRED = 0x258A
PRODUCT_WIRED = 0x010C
READ_CMD = 0x83
WRITE_CMD = 0x03
SETTLE = 0.6  # sekundy po zapisie, zanim firmware przepnie światła/keymapę


class HidError(RuntimeError):
    """Błąd transportu lub urządzenia."""


def _hidioc(nr: int, length: int) -> int:
    """HIDIOCSFEATURE (nr=6) / HIDIOCGFEATURE (nr=7) z linux/hidraw.h."""
    return (3 << 30) | (length << 16) | (ord("H") << 8) | nr


def _uevent(path: str) -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        with open(path) as f:
            for line in f:
                key, _, val = line.strip().partition("=")
                out[key] = val
    except OSError:
        pass
    return out


def _has_feature_report(desc: bytes, report_id: int) -> bool:
    """Czy deskryptor raportów deklaruje raport Feature o podanym id?"""
    i, current = 0, 0
    while i < len(desc):
        prefix = desc[i]
        if prefix == 0xFE:  # long item
            i += 3 + (desc[i + 1] if i + 1 < len(desc) else 0)
            continue
        size = (0, 1, 2, 4)[prefix & 0x03]
        value = int.from_bytes(desc[i + 1:i + 1 + size], "little")
        if prefix & 0xFC == 0x84:  # Global: Report ID
            current = value
        elif prefix & 0xFC == 0xB0 and current == report_id:  # Main: Feature
            return True
        i += 1 + size
    return False


def find_config_node() -> str:
    """Zwraca /dev/hidrawN interfejsu konfiguracyjnego (feature report 0x06)."""
    nodes = []
    for sys_dir in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        ev = _uevent(f"{sys_dir}/device/uevent")
        try:
            _bus, vid, pid = (int(x, 16) for x in ev.get("HID_ID", "").split(":"))
        except ValueError:
            continue
        if (vid, pid) != (VENDOR_WIRED, PRODUCT_WIRED):
            continue
        try:
            with open(f"{sys_dir}/device/report_descriptor", "rb") as f:
                desc = f.read()
        except OSError:
            continue
        if _has_feature_report(desc, REPORT_ID):
            nodes.append("/dev/" + os.path.basename(sys_dir))
    if not nodes:
        raise HidError(
            "nie znaleziono konfiguracyjnego interfejsu AULA F75 "
            "(258a:010c, feature report 0x06) — podłącz klawiaturę kablem"
        )
    return nodes[0]


def _keys_down(report: bytes) -> bool | None:
    """True/False, jeśli to raport stanu klawiszy; None dla innych raportów."""
    if not report:
        return None
    if len(report) == 8:  # boot keyboard: [mods, 0, key x5, vendor]
        return bool(report[0] or any(report[2:7]))
    if report[0] == 0x04:  # NKRO bitmap
        return any(report[1:])
    return None


class KeyGuard:
    """Czeka, aż żaden klawisz nie jest wciśnięty (firmware lubi zgubić key-release,
    gdy w tym momencie rozmawiamy z konfiguracją)."""

    def __init__(self, config_path: str):
        self._fds: list[int] = []
        self._config_fd: int | None = None
        self._held: dict[int, bool] = {}
        self._last_event = time.monotonic()
        want = _uevent(f"/sys/class/hidraw/{os.path.basename(config_path)}/device/uevent").get("HID_ID")
        for sys_dir in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
            if _uevent(f"{sys_dir}/device/uevent").get("HID_ID") != want:
                continue
            node = "/dev/" + os.path.basename(sys_dir)
            try:
                fd = os.open(node, os.O_RDONLY | os.O_NONBLOCK)
            except OSError:
                continue
            self._fds.append(fd)
            if node == config_path:
                self._config_fd = fd

    def wait(self, quiet: float = 0.4, limit: float = 5.0) -> None:
        start = time.monotonic()
        while True:
            ready = select.select(self._fds, [], [], 0.05)[0] if self._fds else []
            for fd in ready:
                try:
                    report = os.read(fd, 64)
                except OSError:
                    continue
                if not report:
                    continue
                if fd == self._config_fd and report[:1] == bytes([REPORT_ID]):
                    # np. 06 0a 07 … po zapisie — to nie raport klawiszy
                    continue
                state = _keys_down(report)
                if state is not None:
                    self._held[fd] = state
                    self._last_event = time.monotonic()
            now = time.monotonic()
            if not any(self._held.values()) and now - self._last_event >= quiet:
                return
            if now - start > limit:
                raise HidError("wygląda na to, że jakiś klawisz jest wciśnięty — puść go i spróbuj ponownie")

    def close(self) -> None:
        for fd in self._fds:
            os.close(fd)


class HidTransport:
    """Surowe feature reporty 520 B na węźle hidraw konfiguracji."""

    def __init__(self, path: str | None = None):
        self.path = path or find_config_node()
        try:
            self._fd = os.open(self.path, os.O_RDWR)
        except PermissionError:
            raise HidError(
                f"brak dostępu do {self.path} — potrzebna reguła udev z dostępem do 258a:010c"
            ) from None
        except OSError as e:
            raise HidError(f"nie można otworzyć {self.path}: {e.strerror or e}") from None
        try:
            self._guard = KeyGuard(self.path)
        except Exception:
            os.close(self._fd)
            raise

    def set_feature(self, report: bytes) -> None:
        try:
            fcntl.ioctl(self._fd, _hidioc(6, len(report)), bytearray(report))
        except OSError as e:
            raise HidError(f"zapis feature reportu nie powiódł się: {e.strerror or e}") from None

    def get_feature(self) -> bytes:
        buf = bytearray(REPORT_LEN)
        buf[0] = REPORT_ID
        try:
            n = fcntl.ioctl(self._fd, _hidioc(7, REPORT_LEN), buf, True)
        except OSError as e:
            raise HidError(f"odczyt feature reportu nie powiódł się: {e.strerror or e}") from None
        if n and 0 < n < REPORT_LEN:
            return bytes(buf[:n])
        return bytes(buf)

    def wait_keys_released(self, quiet: float = 0.4, limit: float = 5.0) -> None:
        self._guard.wait(quiet, limit)

    def close(self) -> None:
        self._guard.close()
        os.close(self._fd)
