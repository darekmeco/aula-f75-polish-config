"""Keymapa AULA F75 po kablu: odczyt i zapis strony 512 B, walidacja, docelowe wpisy."""

from __future__ import annotations

import time

from .hid import (
    HEADER_LEN,
    PAGE_LEN,
    READ_CMD,
    REPORT_ID,
    REPORT_LEN,
    SETTLE,
    WRITE_CMD,
    HidError,
    HidTransport,
)

SLOT_LEN = 4
TRAILER_OFFSET = PAGE_LEN - 4
TRAILER = b"\x00\x00\x5a\xa5"
ESC_ENTRY = b"\x00\x00\x00\x29"

# (warstwa, slot) -> (docelowe 4 bajty, opis klawisza, opis funkcji)
WANTED: dict[tuple[int, int], tuple[bytes, str, str]] = {
    (0, 53): (bytes.fromhex("00400000"), "klawisz po prawej spacji", "Right Alt"),
    (0, 18): (bytes.fromhex("0d000000"), "F2", "Fn"),
    (1, 13): (bytes.fromhex("0000003b"), "2 (na warstwie Fn)", "F2"),
}


def slot_of(page: bytes, slot: int) -> bytes:
    off = slot * SLOT_LEN
    return page[off:off + SLOT_LEN]


def read_page(t: HidTransport, layer: int) -> bytes:
    """Odczyt całej 512-bajtowej strony keymapy danej warstwy (0 = base, 1 = Fn)."""
    t.wait_keys_released()
    req = (bytes([REPORT_ID, READ_CMD, layer, 0, 0x01, 0]) + PAGE_LEN.to_bytes(2, "little"))
    req = req.ljust(REPORT_LEN, b"\x00")
    t.set_feature(req)
    time.sleep(0.02)
    rep = t.get_feature()
    if (len(rep) < REPORT_LEN or rep[0] != REPORT_ID or rep[1] != READ_CMD or rep[2] != layer):
        raise HidError(f"nieoczekiwana odpowiedź odczytu warstwy {layer}: {rep[:8].hex(' ')}")
    return bytes(rep[HEADER_LEN:HEADER_LEN + PAGE_LEN])


def write_page(t: HidTransport, layer: int, page: bytes) -> None:
    """Zapis strony keymapy i weryfikacja odczytem zwrotnym (cała strona)."""
    if len(page) != PAGE_LEN:
        raise ValueError(f"strona keymapy musi mieć {PAGE_LEN} B, jest {len(page)}")
    t.wait_keys_released()
    report = (bytes([REPORT_ID, WRITE_CMD, layer, 0, 0x01, 0]) + len(page).to_bytes(2, "little")) + page
    t.set_feature(report)
    time.sleep(SETTLE)
    back = read_page(t, layer)
    if back != page:
        bad = [i for i in range(PAGE_LEN) if back[i] != page[i]]
        raise HidError(f"warstwa {layer}: odczyt zwrotny różni się na bajtach {bad[:20]}")


def desired_page(layer: int, current: bytes) -> bytes:
    page = bytearray(current)
    for (l, slot), (value, _key, _fn) in WANTED.items():
        if l == layer:
            off = slot * SLOT_LEN
            page[off:off + SLOT_LEN] = value
    return bytes(page)


def drifted_layers(pages: dict[int, bytes]) -> dict[int, list[int]]:
    """Warstwa -> sloty, które nie mają docelowego wpisu."""
    out: dict[int, list[int]] = {l: [] for l in pages}
    for (layer, slot), (value, _key, _fn) in WANTED.items():
        if slot_of(pages[layer], slot) != value:
            out[layer].append(slot)
    return out


def describe(layer: int, page: bytes) -> str:
    """'klawisz [slot] = hex' — bieżące bajty."""
    parts = []
    for (l, slot), (_value, key, _fn) in WANTED.items():
        if l == layer:
            parts.append(f"{key} [{slot}] = {slot_of(page, slot).hex(' ')}")
    return ", ".join(parts)


def describe_target(layer: int, page: bytes) -> str:
    """'klawisz [slot] -> hex (funkcja)' — docelowe wpisy."""
    parts = []
    for (l, slot), (value, key, fn) in WANTED.items():
        if l == layer:
            parts.append(f"{key} [{slot}] -> {value.hex(' ')} ({fn})")
    return ", ".join(parts)
