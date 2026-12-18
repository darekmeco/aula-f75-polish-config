"""Testy palet efektów i motywów per-key (bez sprzętu)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aula_f75_polish_config import layout, presets  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
