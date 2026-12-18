"""Testy palet efektów i motywów per-key (bez sprzętu)."""

from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aula_f75_polish_config import cli, keyboard_art, layout, lighting, presets  # noqa: E402
from aula_f75_polish_config.hid import HidError  # noqa: E402


def palette_raw() -> bytes:
    raw = b"".join(bytes(rgb) for _ in range(lighting.PALETTE_COUNT)
                   for rgb in lighting.DEFAULT_PALETTE)
    return raw + bytes.fromhex("0300000000cd01")


def palette_page() -> bytes:
    raw = palette_raw()
    return raw + bytes(16) + bytes.fromhex("5aa500100000")


def led_block(effect: int = 1) -> bytes:
    b = bytearray(lighting.LED_LEN)
    b[lighting.LED_EFFECT_OFFSET] = effect
    b[24] = 10
    b[126:] = lighting.LED_MAGIC
    return bytes(b)


class FakeLightTransport:
    path = "/dev/fake"

    def __init__(self, tables: dict[tuple[int, int], bytes]):
        self.tables = dict(tables)
        self.requests: list[bytes] = []
        self.writes: list[bytes] = []
        self.keeps = True
        self._reply = bytes(520)
        self.closed = False

    def wait_keys_released(self, quiet: float = 0.4, limit: float = 5.0) -> None:
        pass

    def set_feature(self, report: bytes) -> None:
        report = bytes(report)
        self.requests.append(report)
        cmd, sub = report[1], report[2]
        if cmd in (lighting.LED_READ_CMD, lighting.CUSTOM_READ_CMD,
                   lighting.PALETTE_READ_CMD):
            data = self.tables.get((cmd, sub))
            if data is None:
                self._reply = bytes(520)
            else:
                head = bytes([0x06, cmd, sub, 0, 0x01, 0]) + len(data).to_bytes(2, "little")
                self._reply = (head + data).ljust(520, b"\x00")
            return
        self.writes.append(report)
        length = int.from_bytes(report[6:8], "little")
        payload = report[8:8 + length]
        if self.keeps:
            if cmd == lighting.LED_WRITE_CMD:
                self.tables[(lighting.LED_READ_CMD, 0)] = payload
            elif cmd == lighting.CUSTOM_WRITE_CMD:
                self.tables[(lighting.CUSTOM_READ_CMD, 0)] = payload
            elif cmd == lighting.PALETTE_WRITE_CMD:
                self.tables[(lighting.PALETTE_READ_CMD, 0)] = payload

    def get_feature(self) -> bytes:
        return self._reply

    def close(self) -> None:
        self.closed = True


class PresetRenderTest(unittest.TestCase):
    def test_synthwave(self) -> None:
        colors = presets.render(presets.PRESET_BY_NAME["synthwave"])
        self.assertEqual(len(colors), 80)
        self.assertEqual(colors[layout.key_index("esc")], (0xFF, 0x50, 0x00))
        self.assertEqual(colors[layout.key_index("w")], (0xFF, 0xFF, 0xFF))
        self.assertEqual(colors[layout.key_index("pgup")], (0x00, 0xD5, 0xFF))

    def test_all_presets_render_every_led_key(self) -> None:
        self.assertEqual(len(presets.PRESETS), 23)
        for preset in presets.PRESETS:
            with self.subTest(preset=preset.name):
                colors = presets.render(preset)
                self.assertEqual(len(colors), 80)
                for rgb in colors.values():
                    self.assertEqual(len(rgb), 3)

    def test_key_index_and_turkish_alias(self) -> None:
        self.assertEqual(layout.key_index("esc"), 0)
        self.assertEqual(layout.key_index("ğ"), layout.key_index("lbracket"))
        with self.assertRaises(KeyError):
            layout.key_index("no-such-key")


class PaletteMathTest(unittest.TestCase):
    def test_factory_palettes(self) -> None:
        raw = palette_raw()
        self.assertEqual(len(raw), lighting.PALETTE_LEN)
        for hw in range(lighting.PALETTE_COUNT):
            self.assertEqual([lighting.palette_color(raw, hw, c)
                              for c in range(lighting.PALETTE_COLORS)],
                             lighting.DEFAULT_PALETTE)

    def test_set_and_reset(self) -> None:
        raw = palette_raw()
        changed = lighting.set_palette_color(raw, 2, 0, (255, 96, 0))
        self.assertEqual(changed[2 * 21:2 * 21 + 3], bytes([255, 96, 0]))
        self.assertEqual(lighting.palette_color(changed, 1, 0), (255, 0, 0))
        self.assertEqual(changed[-7:], raw[-7:])
        self.assertEqual(lighting.reset_palette(changed, 2), raw)
        for hw, color in ((23, 0), (1, 7)):
            with self.assertRaises(ValueError):
                lighting.palette_color(raw, hw, color)

    def test_rgb_parse_and_hex(self) -> None:
        self.assertEqual(lighting.parse_rgb("#ff6000"), (255, 96, 0))
        self.assertEqual(lighting.parse_rgb("ff6000"), (255, 96, 0))
        self.assertEqual(lighting.rgb_hex((255, 96, 0)), "#ff6000")
        for bad in ("fff", "#ff60", "gggggg"):
            with self.assertRaises(ValueError):
                lighting.parse_rgb(bad)

    def test_custom_table_is_planar(self) -> None:
        raw = lighting.custom_from_colors({0: (1, 2, 3), 125: (4, 5, 6)})
        self.assertEqual(len(raw), lighting.CUSTOM_LEN)
        self.assertEqual((raw[0], raw[126], raw[252]), (1, 2, 3))
        self.assertEqual((raw[125], raw[251], raw[377]), (4, 5, 6))


class LightingTransportTest(unittest.TestCase):
    def setUp(self) -> None:
        self.page = palette_page()
        self.led = led_block()
        self.custom = bytes(range(126)) * 3
        self.fake = FakeLightTransport({
            (lighting.PALETTE_READ_CMD, 0): self.page,
            (lighting.LED_READ_CMD, 0): self.led,
            (lighting.CUSTOM_READ_CMD, 0): self.custom,
        })

    def test_read_palette_page(self) -> None:
        self.assertEqual(lighting.read_palette(self.fake), palette_raw())

    def test_palette_page_without_magic_is_refused(self) -> None:
        bad = bytearray(self.page)
        bad[506] = 0
        self.fake.tables[(lighting.PALETTE_READ_CMD, 0)] = bytes(bad)
        with self.assertRaises(HidError):
            lighting.read_palette(self.fake)
        self.assertEqual(self.fake.writes, [])

    def test_write_palette_then_led_commit(self) -> None:
        changed = lighting.set_palette_color(palette_raw(), 2, 0, (255, 96, 0))
        self.assertTrue(lighting.write_palette(self.fake, changed))
        self.assertEqual([r[1] for r in self.fake.writes],
                         [lighting.PALETTE_WRITE_CMD, lighting.LED_WRITE_CMD])
        page_write = self.fake.writes[0]
        self.assertEqual(page_write[:8], bytes.fromhex("060a000001000002"))
        self.assertEqual(page_write[8:8 + 490], changed)
        self.assertEqual(page_write[8 + 490:8 + 512], self.page[490:512])
        self.assertEqual(self.fake.writes[1][8:8 + lighting.LED_LEN], self.led)
        self.assertEqual(lighting.read_palette(self.fake), changed)

    def test_unchanged_palette_not_written(self) -> None:
        self.assertFalse(lighting.write_palette(self.fake, palette_raw()))
        self.assertEqual(self.fake.writes, [])

    def test_palette_readback_mismatch(self) -> None:
        self.fake.keeps = False
        changed = lighting.set_palette_color(palette_raw(), 1, 0, (1, 2, 3))
        with self.assertRaises(HidError):
            lighting.write_palette(self.fake, changed)
        self.assertEqual([r[1] for r in self.fake.writes], [lighting.PALETTE_WRITE_CMD])

    def test_set_effect_changes_only_effect_byte(self) -> None:
        self.assertTrue(lighting.set_effect(self.fake, 32))
        self.assertEqual([r[1] for r in self.fake.writes], [lighting.LED_WRITE_CMD])
        sent = self.fake.writes[0][8:8 + lighting.LED_LEN]
        expected = bytearray(self.led)
        expected[lighting.LED_EFFECT_OFFSET] = 32
        self.assertEqual(sent, bytes(expected))
        self.assertFalse(lighting.set_effect(self.fake, 32))

    def test_write_custom_and_noop(self) -> None:
        new = lighting.custom_from_colors({0: (255, 0, 0), 1: (0, 255, 0)})
        self.assertTrue(lighting.write_custom(self.fake, new))
        self.assertEqual([r[1] for r in self.fake.writes], [lighting.CUSTOM_WRITE_CMD])
        self.assertEqual(self.fake.writes[0][8:8 + lighting.CUSTOM_LEN], new)
        self.assertEqual(lighting.read_custom(self.fake), new)
        self.assertFalse(lighting.write_custom(self.fake, new))

    def test_custom_readback_mismatch(self) -> None:
        self.fake.keeps = False
        new = lighting.custom_from_colors({0: (255, 0, 0)})
        with self.assertRaises(HidError):
            lighting.write_custom(self.fake, new)


class CliLightingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.page = palette_page()
        self.led = led_block()
        self.custom = bytes(lighting.CUSTOM_LEN)
        self.fake = FakeLightTransport({
            (lighting.PALETTE_READ_CMD, 0): self.page,
            (lighting.LED_READ_CMD, 0): self.led,
            (lighting.CUSTOM_READ_CMD, 0): self.custom,
        })
        patches = [
            mock.patch.object(cli, "HidTransport", lambda: self.fake),
            mock.patch.object(lighting, "LIGHT_SETTLE", 0),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def run_cli(self, argv: list[str]) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.run(argv)
        return rc, out.getvalue()

    def test_palette_lists_all_23(self) -> None:
        rc, out = self.run_cli(["palette"])
        self.assertEqual(rc, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), lighting.PALETTE_COUNT)
        self.assertIn("static", out)
        self.assertIn("hw0", out)
        self.assertIn("red", lines[0])

    def test_palette_single_effect(self) -> None:
        rc, out = self.run_cli(["palette", "static"])
        self.assertEqual(rc, 0)
        self.assertEqual(len(out.strip().splitlines()), 1)
        self.assertIn("static", out)

    def test_palette_set_color(self) -> None:
        rc, out = self.run_cli(["palette", "static", "red", "ff6000"])
        self.assertEqual(rc, 0)
        self.assertEqual([r[1] for r in self.fake.writes],
                         [lighting.PALETTE_WRITE_CMD, lighting.LED_WRITE_CMD])
        self.assertEqual(lighting.palette_color(lighting.read_palette(self.fake), 1, 0),
                         (255, 96, 0))
        self.assertIn("#ff6000", out)

    def test_palette_reset_all(self) -> None:
        changed = bytearray(lighting.read_palette(self.fake))
        changed[21:24] = bytes((1, 2, 3))
        changed[42:45] = bytes((4, 5, 6))
        self.fake.tables[(lighting.PALETTE_READ_CMD, 0)] = bytes(changed) + self.page[490:]
        rc, out = self.run_cli(["palette", "--reset"])
        self.assertEqual(rc, 0)
        self.assertEqual(lighting.read_palette(self.fake), palette_raw())
        self.assertEqual([r[1] for r in self.fake.writes],
                         [lighting.PALETTE_WRITE_CMD, lighting.LED_WRITE_CMD])
        self.assertIn("static", out)

    def test_palette_reset_one(self) -> None:
        changed = bytearray(lighting.read_palette(self.fake))
        changed[21:24] = bytes((1, 2, 3))
        changed[42:45] = bytes((4, 5, 6))
        self.fake.tables[(lighting.PALETTE_READ_CMD, 0)] = bytes(changed) + self.page[490:]
        rc, _out = self.run_cli(["palette", "breathing", "--reset"])
        self.assertEqual(rc, 0)
        raw = lighting.read_palette(self.fake)
        self.assertEqual(lighting.palette_color(raw, 1, 0), (1, 2, 3))
        self.assertEqual(lighting.palette_color(raw, 2, 0), (255, 0, 0))

    def test_palette_invalid_effect_and_color(self) -> None:
        rc, out = self.run_cli(["palette", "nonsense"])
        self.assertEqual(rc, 1)
        self.assertIn("błąd:", out)
        rc, out = self.run_cli(["palette", "static", "magenta", "ff6000"])
        self.assertEqual(rc, 1)
        self.assertIn("błąd:", out)
        rc, out = self.run_cli(["palette", "static", "red", "xyz"])
        self.assertEqual(rc, 1)
        self.assertIn("błąd:", out)
        self.assertEqual(self.fake.writes, [])

    def test_presets_lists_without_keyboard(self) -> None:
        with mock.patch.object(cli, "HidTransport", side_effect=AssertionError("no device")):
            rc, out = self.run_cli(["presets"])
        self.assertEqual(rc, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 23)
        self.assertIn("synthwave", out)

    def test_preset_apply(self) -> None:
        rc, out = self.run_cli(["preset", "synthwave"])
        self.assertEqual(rc, 0)
        self.assertEqual([r[1] for r in self.fake.writes],
                         [lighting.LED_WRITE_CMD, lighting.CUSTOM_WRITE_CMD])
        self.assertEqual(lighting.read_led(self.fake)[lighting.LED_EFFECT_OFFSET], 32)
        expected = lighting.custom_from_colors(presets.render(presets.PRESET_BY_NAME["synthwave"]))
        self.assertEqual(lighting.read_custom(self.fake), expected)
        self.assertIn("synthwave", out)

    def test_preset_unknown(self) -> None:
        rc, out = self.run_cli(["preset", "no-such-theme"])
        self.assertEqual(rc, 1)
        self.assertIn("błąd:", out)
        self.assertEqual(self.fake.writes, [])



class HelpTest(unittest.TestCase):
    def help(self, argv: list[str]) -> str:
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            cli.run(argv)
        self.assertEqual(cm.exception.code, 0)
        return out.getvalue()

    def test_top_level_help_lists_all_modes_and_subcommands(self) -> None:
        out = self.help(["-h"])
        for text in ("--dry-run", "--verify", "--restore", "palette", "effect",
                     "effects", "preset", "presets", "palette static red ff6000",
                     "effect spectrum", "preset synthwave"):
            self.assertIn(text, out)

    def test_palette_help(self) -> None:
        out = self.help(["palette", "-h"])
        for text in ("red", "green", "white", "0-6", "ff6000", "--reset",
                     "static", "breathing", "center-wave", "effect 3"):
            self.assertIn(text, out)

    def test_effect_help(self) -> None:
        out = self.help(["effect", "-h"])
        for text in ("--brightness", "--speed", "--color", "--rgb", "spectrum",
                     "custom", "multi", "0-9", "0-4", "0-7"):
            self.assertIn(text, out)

    def test_effects_help(self) -> None:
        out = self.help(["effects", "-h"])
        for text in ("static", "spectrum", "custom", "effect spectrum"):
            self.assertIn(text, out)

    def test_preset_help_lists_themes_and_examples(self) -> None:
        out = self.help(["preset", "-h"])
        for text in ("synthwave", "cyberpunk", "gruvbox", "presets", "custom"):
            self.assertIn(text, out)

    def test_presets_help(self) -> None:
        out = self.help(["presets", "-h"])
        for text in ("synthwave", "cyberpunk", "preset NAZWA"):
            self.assertIn(text, out)


class KeyboardArtTest(unittest.TestCase):
    def test_royal_keyboard_contains_all_keys_and_colors(self) -> None:
        art = keyboard_art.render_keyboard("royal")
        self.assertEqual(art.count("\x1b[48;2;"), 80)
        for label in ("Esc", "F1", "Space", "Enter", "Ctrl", "PgUp", "Alt"):
            self.assertIn(label, art)
        colors = presets.render(presets.PRESET_BY_NAME["royal"])
        r, g, b = colors[layout.key_index("esc")]
        self.assertIn(f"\x1b[48;2;{r};{g};{b}m", art)
        self.assertNotIn("↑", art)
        self.assertEqual(len(art.strip().splitlines()), 6)

    def test_show_is_preview_only(self) -> None:
        out = io.StringIO()
        with mock.patch.object(cli, "HidTransport", side_effect=AssertionError("no device")), \
                redirect_stdout(out):
            rc = cli.run(["preset", "--show", "royal"])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        self.assertIn("royal", text)
        self.assertIn("\x1b[48;2;", text)
        self.assertIn("Esc", text)

    def test_show_requires_known_theme(self) -> None:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.run(["preset", "--show"])
        self.assertEqual(rc, 1)
        self.assertIn("błąd:", out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.run(["preset", "--show", "no-such"])
        self.assertEqual(rc, 1)
        self.assertIn("błąd:", out.getvalue())


class EffectCommandTest(unittest.TestCase):
    def setUp(self) -> None:
        self.page = palette_page()
        self.led = led_block(1)
        self.fake = FakeLightTransport({
            (lighting.PALETTE_READ_CMD, 0): self.page,
            (lighting.LED_READ_CMD, 0): self.led,
            (lighting.CUSTOM_READ_CMD, 0): bytes(lighting.CUSTOM_LEN),
        })
        patches = [
            mock.patch.object(cli, "HidTransport", lambda: self.fake),
            mock.patch.object(lighting, "LIGHT_SETTLE", 0),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def run_cli(self, argv: list[str]) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.run(argv)
        return rc, out.getvalue()

    def test_apply_effect_changes_led_only_in_allowed_bytes(self) -> None:
        b = bytearray(led_block(1))
        b[lighting.effect_slot_offset(3)] = 5       # brightness
        b[lighting.effect_slot_offset(3) + 1] = 0x23  # speed 2, color 3
        self.fake.tables[(lighting.LED_READ_CMD, 0)] = bytes(b)
        old = self.fake.tables[(lighting.LED_READ_CMD, 0)]
        lighting.apply_effect(self.fake, 3, brightness=7, speed=1, color=2)
        new = lighting.read_led(self.fake)
        self.assertEqual(new[lighting.LED_EFFECT_OFFSET], 3)
        slot = lighting.read_slot(new, 3)
        self.assertEqual((slot.brightness, slot.speed, slot.color), (7, 1, 2))
        self.assertEqual(new[:lighting.LED_EFFECT_OFFSET], old[:lighting.LED_EFFECT_OFFSET])
        self.assertEqual(new[lighting.LED_EFFECT_OFFSET + 1:lighting.effect_slot_offset(3)],
                         old[lighting.LED_EFFECT_OFFSET + 1:lighting.effect_slot_offset(3)])

    def test_apply_effect_rgb_changes_palette_and_effect(self) -> None:
        lighting.apply_effect(self.fake, 2, rgb=(1, 2, 3))
        # default color slot 0 -> palette 2 color 0
        self.assertEqual(lighting.palette_color(lighting.read_palette(self.fake), 2, 0), (1, 2, 3))
        self.assertEqual(lighting.read_led(self.fake)[lighting.LED_EFFECT_OFFSET], 2)

    def test_write_led_refuses_unknown_byte_changes(self) -> None:
        bad = bytearray(led_block(1))
        bad[57] = 0x99
        with self.assertRaises(HidError):
            lighting.write_led(self.fake, bytes(bad))
        self.assertEqual(self.fake.writes, [])

    def test_effect_command(self) -> None:
        rc, out = self.run_cli(["effect", "spectrum", "-b", "4", "-s", "2", "-c", "blue"])
        self.assertEqual(rc, 0)
        self.assertIn("spectrum", out)
        self.assertEqual(lighting.read_led(self.fake)[lighting.LED_EFFECT_OFFSET], 3)
        slot = lighting.read_slot(lighting.read_led(self.fake), 3)
        self.assertEqual((slot.brightness, slot.speed, slot.color), (4, 2, 2))

    def test_effect_command_number_and_rgb(self) -> None:
        rc, out = self.run_cli(["effect", "2", "--rgb", "ff6000"])
        self.assertEqual(rc, 0)
        self.assertIn("breathing", out)
        self.assertEqual(lighting.read_led(self.fake)[lighting.LED_EFFECT_OFFSET], 2)

    def test_effect_command_errors(self) -> None:
        for argv in (["effect", "nonsense"], ["effect", "99"], ["effect", "3", "--rgb", "ff6000"],
                     ["effect", "2", "-c", "magenta"]):
            rc, out = self.run_cli(argv)
            self.assertEqual(rc, 1, argv)
            self.assertIn("błąd:", out)

    def test_effects_lists_without_keyboard(self) -> None:
        out = io.StringIO()
        with mock.patch.object(cli, "HidTransport", side_effect=AssertionError("no device")), \
                redirect_stdout(out):
            rc = cli.run(["effects"])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        self.assertIn("spectrum", text)
        self.assertIn("32  custom", text)
        self.assertIn("7=multi", text)

    def test_palette_single_shows_hint(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            rc, out = self.run_cli(["palette", "3"])
        self.assertEqual(rc, 0)
        self.assertIn("spectrum", out)
        self.assertIn("effect 3", err.getvalue())


if __name__ == "__main__":
    unittest.main()
