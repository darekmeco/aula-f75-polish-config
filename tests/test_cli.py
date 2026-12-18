"""Testy CLI bez sprzętu: walidacja plików, rollback i idempotencja."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aula_f75_polish_config import cli, hid, keymap  # noqa: E402


def make_page(layer: int, wanted: bool = True) -> bytes:
    page = bytearray(keymap.PAGE_LEN)
    page[keymap.TRAILER_OFFSET:] = keymap.TRAILER
    if wanted:
        for (l, slot), (value, _key, _fn) in keymap.WANTED.items():
            if l == layer:
                page[slot * 4:slot * 4 + 4] = value
    return bytes(page)


class FakeTransport:
    path = "/dev/fake"

    def __init__(self, pages: dict[int, bytes], fail_writes: set[int] | None = None):
        self.pages = {layer: bytes(page) for layer, page in pages.items()}
        self.fail_writes = fail_writes or set()
        self.writes: list[tuple[int, bytes]] = []
        self.closed = False

    def read(self, layer: int) -> bytes:
        return self.pages[layer]

    def write(self, layer: int, page: bytes) -> None:
        self.writes.append((layer, bytes(page)))
        if layer in self.fail_writes:
            raise hid.HidError(f"symulowany błąd zapisu warstwy {layer}")
        self.pages[layer] = bytes(page)

    def close(self) -> None:
        self.closed = True


class CliTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.backup = Path(self.tmp.name) / "aula-backup"
        self.restore_files = {
            0: self.backup / "keymap-layer0-page-original.bin",
            1: self.backup / "keymap-layer1-page-original.bin",
        }
        self.fake: FakeTransport | None = None
        self._patches = [
            mock.patch.object(cli, "BACKUP", self.backup),
            mock.patch.object(cli, "RESTORE_FILES", self.restore_files),
            mock.patch.object(cli, "HidTransport", lambda: self.fake),
            mock.patch.object(cli, "read_page", lambda t, layer: t.read(layer)),
            mock.patch.object(cli, "write_page", lambda t, layer, page: t.write(layer, page)),
        ]
        for patch in self._patches:
            patch.start()
            self.addCleanup(patch.stop)

    def run_cli(self, argv: list[str], pages: dict[int, bytes],
                fail_writes: set[int] | None = None) -> tuple[int, FakeTransport, str]:
        self.fake = FakeTransport(pages, fail_writes)
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.run(argv)
        return rc, self.fake, out.getvalue()

    def write_restore(self, layer: int, page: bytes) -> None:
        self.backup.mkdir(exist_ok=True)
        self.restore_files[layer].write_bytes(page)

    # --- tryby odczytu -------------------------------------------------

    def test_verify_reports_drift_without_writing(self) -> None:
        pages = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli(["--verify"], pages)
        self.assertEqual(rc, 1)
        self.assertEqual(fake.writes, [])
        self.assertIn("DRYF", out)

    def test_dry_run_reports_drift_without_writing(self) -> None:
        pages = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli(["--dry-run"], pages)
        self.assertEqual(rc, 0)
        self.assertEqual(fake.writes, [])
        self.assertIn("dry-run", out)

    def test_verify_ok_when_configuration_matches(self) -> None:
        pages = {0: make_page(0), 1: make_page(1)}
        rc, fake, out = self.run_cli(["--verify"], pages)
        self.assertEqual(rc, 0)
        self.assertEqual(fake.writes, [])
        self.assertIn("OK — konfiguracja już jest na klawiaturze", out)

    # --- zapis ---------------------------------------------------------

    def test_apply_writes_only_drifted_layers_and_backs_them_up(self) -> None:
        pages = {0: make_page(0), 1: make_page(1, False)}
        rc, fake, _out = self.run_cli([], pages)
        self.assertEqual(rc, 0)
        self.assertEqual([layer for layer, _ in fake.writes], [1])
        backups = sorted(p.name for p in self.backup.glob("*.bin"))
        self.assertEqual(len(backups), 1)
        self.assertTrue(backups[0].startswith("keymap-layer1-before-autofix-"))

    def test_apply_is_idempotent(self) -> None:
        pages = {0: make_page(0), 1: make_page(1)}
        rc, fake, _out = self.run_cli([], pages)
        self.assertEqual(rc, 0)
        self.assertEqual(fake.writes, [])
        self.assertFalse(self.backup.exists())

    def test_apply_rolls_back_all_written_layers_on_failure(self) -> None:
        original = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli([], original, fail_writes={1})
        self.assertEqual(rc, 1)
        self.assertEqual(fake.pages[0], original[0])
        self.assertEqual(fake.pages[1], original[1])
        self.assertIn("przywracam poprzedni stan", out)

    def test_backup_error_aborts_before_writing(self) -> None:
        self.backup.parent.mkdir(parents=True, exist_ok=True)
        self.backup.write_text("to nie jest katalog")
        pages = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli([], pages)
        self.assertEqual(rc, 1)
        self.assertEqual(fake.writes, [])
        self.assertIn("nie można utworzyć katalogu kopii", out)

    # --- restore -------------------------------------------------------

    def test_restore_validates_both_files_before_writing(self) -> None:
        self.write_restore(0, make_page(0))
        self.write_restore(1, b"too short")
        pages = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli(["--restore"], pages)
        self.assertEqual(rc, 1)
        self.assertEqual(fake.writes, [])
        self.assertIn("nieprawidłowy plik przywracania", out)

    def test_restore_requires_both_files(self) -> None:
        self.write_restore(0, make_page(0))
        pages = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli(["--restore"], pages)
        self.assertEqual(rc, 1)
        self.assertEqual(fake.writes, [])
        self.assertIn("brak pliku przywracania", out)

    def test_restore_rolls_back_on_failure(self) -> None:
        self.write_restore(0, make_page(0))
        self.write_restore(1, make_page(1))
        original = {0: make_page(0, False), 1: make_page(1, False)}
        rc, fake, out = self.run_cli(["--restore"], original, fail_writes={1})
        self.assertEqual(rc, 1)
        self.assertEqual(fake.pages[0], original[0])
        self.assertIn("przywracam poprzedni stan", out)

    def test_restore_skips_layers_that_already_match(self) -> None:
        self.write_restore(0, make_page(0))
        self.write_restore(1, make_page(1))
        pages = {0: make_page(0), 1: make_page(1)}
        rc, fake, out = self.run_cli(["--restore"], pages)
        self.assertEqual(rc, 0)
        self.assertEqual(fake.writes, [])
        self.assertIn("już jest jak w", out)


class KeymapTest(unittest.TestCase):
    def test_desired_page_changes_only_target_slots(self) -> None:
        current = make_page(0, False)
        target = keymap.desired_page(0, current)
        changed = {i for i in range(keymap.PAGE_LEN) if current[i] != target[i]}
        expected = {slot * 4 + offset
                    for (layer, slot), (value, _key, _fn) in keymap.WANTED.items()
                    if layer == 0
                    for offset in range(4)
                    if current[slot * 4 + offset] != value[offset]}
        self.assertEqual(changed, expected)
        self.assertEqual(target[keymap.TRAILER_OFFSET:], keymap.TRAILER)

    def test_drifted_layers_lists_only_wrong_slots(self) -> None:
        pages = {0: make_page(0, False), 1: make_page(1)}
        drift = keymap.drifted_layers(pages)
        self.assertEqual(drift[0], [slot for layer, slot in keymap.WANTED if layer == 0])
        self.assertEqual(drift[1], [])


class HidTest(unittest.TestCase):
    def test_has_feature_report_finds_report_id(self) -> None:
        desc = bytes([
            0x06, 0x00, 0xFF,  # Usage Page (vendor)
            0x09, 0x01,        # Usage
            0xA1, 0x01,        # Collection
            0x85, 0x06,        # Report ID 6
            0x95, 0x40,        # Report Count 64
            0x75, 0x08,        # Report Size 8
            0xB1, 0x02,        # Feature
            0xC0,              # End Collection
        ])
        self.assertTrue(hid._has_feature_report(desc, 0x06))
        self.assertFalse(hid._has_feature_report(desc, 0x07))

    def test_keys_down_recognises_report_types(self) -> None:
        self.assertTrue(hid._keys_down(bytes([0x02, 0, 0, 0, 0, 0, 0, 0])))
        self.assertFalse(hid._keys_down(bytes(8)))
        self.assertTrue(hid._keys_down(bytes([0x04, 0, 0x01] + [0] * 13)))
        self.assertIsNone(hid._keys_down(bytes([0x01, 0x02])))

    def test_ioctl_oserror_becomes_hid_error(self) -> None:
        def boom(*_args, **_kwargs):
            raise OSError(19, "No such device")

        transport = object.__new__(hid.HidTransport)
        transport._fd = -1
        with mock.patch("fcntl.ioctl", side_effect=boom):
            with self.assertRaises(hid.HidError):
                transport.set_feature(bytes(520))
            with self.assertRaises(hid.HidError):
                transport.get_feature()


if __name__ == "__main__":
    unittest.main()
