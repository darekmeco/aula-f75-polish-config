"""CLI: aula-f75-polish-config [--dry-run | --verify | --restore]"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from . import keyboard_art, lighting, presets
from .hid import HidError, HidTransport
from .keymap import TRAILER, TRAILER_OFFSET, describe, describe_target, desired_page, drifted_layers, read_page, write_page

BACKUP = Path.home() / "aula-backup"
RESTORE_FILES = {
    0: BACKUP / "keymap-layer0-page-original.bin",
    1: BACKUP / "keymap-layer1-page-original.bin",
}
LAYERS = (0, 1)


def _print_state(pages: dict[int, bytes]) -> None:
    for layer in LAYERS:
        print(f"warstwa {layer}: {describe(layer, pages[layer])}")


def _rollback(t: HidTransport, pages: dict[int, bytes], layers: list[int]) -> None:
    """Przywraca poprzednie strony warstw, które zdążyły zostać zmienione."""
    for layer in reversed(layers):
        try:
            write_page(t, layer, pages[layer])
            print(f"  warstwa {layer}: przywrócono poprzedni stan (odczyt zwrotny OK)")
        except HidError as e:
            print(f"  NIE UDAŁO SIĘ PRZYWRÓCIĆ warstwy {layer}: {e}")


def _restore(t: HidTransport, pages: dict[int, bytes]) -> int:
    sources: dict[int, bytes] = {}
    for layer, path in RESTORE_FILES.items():
        try:
            src = path.read_bytes()
        except OSError:
            print(f"brak pliku przywracania: {path}")
            return 1
        if len(src) != 512 or src[TRAILER_OFFSET:] != TRAILER:
            print(f"nieprawidłowy plik przywracania: {path}")
            return 1
        sources[layer] = src

    written: list[int] = []
    for layer, src in sources.items():
        if src == pages[layer]:
            print(f"warstwa {layer}: już jest jak w {RESTORE_FILES[layer].name}")
            continue
        try:
            write_page(t, layer, src)
        except HidError as e:
            print(f"BŁĄD: {e}; przywracam poprzedni stan")
            _rollback(t, pages, written + [layer])
            return 1
        written.append(layer)
        print(f"warstwa {layer}: przywrócone z {RESTORE_FILES[layer]} (odczyt zwrotny OK)")
    return 0


LIGHTING_COMMANDS = ("palette", "preset", "presets")


def _effect_name(hw: int) -> str:
    effect = lighting.EFFECT_BY_HW.get(hw)
    return effect.name if effect else f"hw{hw}"


def _resolve_palette_effect(spec: str) -> int:
    if spec.isdigit():
        hw = int(spec)
        if 0 <= hw < lighting.PALETTE_COUNT:
            return hw
        raise ValueError(f"efekt {hw} nie ma palety (0-{lighting.PALETTE_COUNT - 1})")
    effect = lighting.EFFECT_BY_NAME.get(spec.lower())
    if effect is None:
        raise ValueError(f"nieznany efekt: {spec!r} (nazwa lub numer 0-{lighting.PALETTE_COUNT - 1})")
    if effect.hw >= lighting.PALETTE_COUNT:
        raise ValueError(f"efekt {effect.name} nie ma palety")
    return effect.hw


def _resolve_palette_color(spec: str) -> int:
    names = lighting.COLORS[:lighting.PALETTE_COLORS]
    if spec.isdigit() and 0 <= int(spec) < lighting.PALETTE_COLORS:
        return int(spec)
    if spec.lower() in names:
        return names.index(spec.lower())
    raise ValueError(
        f"nieznany kolor: {spec!r} ({', '.join(names)} lub 0-{lighting.PALETTE_COLORS - 1})")


def _format_palette(raw: bytes, hw: int) -> str:
    cols = []
    for i in range(lighting.PALETTE_COLORS):
        rgb = lighting.palette_color(raw, hw, i)
        name = lighting.COLORS[i]
        cols.append(name if rgb == lighting.DEFAULT_PALETTE[i]
                    else f"{name}={lighting.rgb_hex(rgb)}")
    return f"{_effect_name(hw):14} {'  '.join(cols)}"


def _palette_epilog() -> str:
    named = [f"{effect.name}={hw}" for hw, effect in sorted(lighting.EFFECT_BY_HW.items())
             if hw < lighting.PALETTE_COUNT]
    colors = ", ".join(lighting.COLORS[:lighting.PALETTE_COLORS])
    return f"""\
Przykłady:
  aula-f75-polish-config palette                    # wszystkie 23 palety
  aula-f75-polish-config palette static             # jedna paleta
  aula-f75-polish-config palette 13                 # paleta nr 13 (center-wave)
  aula-f75-polish-config palette static red ff6000  # ustaw kolor (RRGGBB lub #RRGGBB)
  aula-f75-polish-config palette 2 3 00ffaa         # efekt 2 (breathing), kolor 3 (yellow)
  aula-f75-polish-config palette --reset            # fabryczne kolory wszystkich palet
  aula-f75-polish-config palette breathing --reset  # fabryczne kolory jednej palety

Efekty z nazwą (numer = indeks palety 0-22):
  {", ".join(named)}
  (pozostałe numery 0-22: hw0, hw9, hw14, hw18-hw22)

Kolory palet: {colors} (lub 0-6).
Wartość koloru: RRGGBB lub #RRGGBB. Zapis: 0x0A (490 B palet + zachowany ogon
strony), potem LED 0x04; oba weryfikowane odczytem zwrotnym. Tylko po kablu.
"""


def _preset_epilog() -> str:
    names = ", ".join(p.name for p in presets.PRESETS)
    return f"""\
Przykłady:
  aula-f75-polish-config presets                    # lista 23 motywów
  aula-f75-polish-config preset synthwave           # zastosuj motyw
  aula-f75-polish-config preset --show royal        # podgląd klawiatury w ASCII (bez zapisu)
  aula-f75-polish-config preset NAZWA               # dowolny motyw z listy
  aula-f75-polish-config preset -h                  # ta pomoc

Motyw ustawia efekt custom (32) w bloku LED (0x84/0x04) i zapisuje tabelę
per-key RGB (0x06, 378 B), weryfikując oba odczytem zwrotnym. Tylko po kablu.

Motywy ({len(presets.PRESETS)}): {names}
"""


def _cmd_palette(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        prog="aula-f75-polish-config palette",
        description="Kolory efektów (palety 0-22): podgląd, ustawianie, reset.",
        epilog=_palette_epilog(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("effect", nargs="?", help=f"efekt: nazwa lub numer 0-{lighting.PALETTE_COUNT - 1}")
    ap.add_argument("color", nargs="?", help="kolor: red..white lub 0-6")
    ap.add_argument("value", nargs="?", metavar="RRGGBB", help="nowy kolor, np. ff6000")
    ap.add_argument("--reset", action="store_true", help="przywróć fabryczne kolory")
    a = ap.parse_args(argv)

    if a.reset and (a.color is not None or a.value is not None):
        print("błąd: --reset nie łączy się z ustawianiem koloru")
        return 1
    if (a.color is None) != (a.value is None):
        print("błąd: podaj kolor i wartość RRGGBB (np. palette static red ff6000)")
        return 1
    setting = a.color is not None
    if setting and a.effect is None:
        print("błąd: podaj efekt, kolor i wartość RRGGBB (np. palette static red ff6000)")
        return 1
    try:
        hw = _resolve_palette_effect(a.effect) if a.effect is not None else None
        color = _resolve_palette_color(a.color) if setting else None
        rgb = lighting.parse_rgb(a.value) if setting else None
    except ValueError as e:
        print(f"błąd: {e}")
        return 1

    t = None
    try:
        t = HidTransport()
        if a.reset:
            raw = lighting.read_palette(t)
            targets = [hw] if hw is not None else list(range(lighting.PALETTE_COUNT))
            for target in targets:
                raw = lighting.reset_palette(raw, target)
            changed = lighting.write_palette(t, raw)
            names = ", ".join(_effect_name(x) for x in targets)
            print(f"Przywrócono fabryczne kolory: {names}" if changed
                  else f"Kolory już są fabryczne: {names}")
            return 0
        if setting:
            assert hw is not None and color is not None and rgb is not None
            raw = lighting.read_palette(t)
            new = lighting.set_palette_color(raw, hw, color, rgb)
            changed = lighting.write_palette(t, new)
            suffix = "" if changed else " (bez zmian)"
            print(f"{_effect_name(hw)}: {lighting.COLORS[color]} -> {lighting.rgb_hex(rgb)}{suffix}")
            return 0
        raw = lighting.read_palette(t)
        targets = [hw] if hw is not None else list(range(lighting.PALETTE_COUNT))
        for target in targets:
            print(_format_palette(raw, target))
        return 0
    except (HidError, ValueError) as e:
        print(f"błąd: {e}")
        return 1
    finally:
        if t is not None:
            t.close()


def _cmd_presets(argv: list[str]) -> int:
    if argv[0] == "presets":
        ap = argparse.ArgumentParser(
            prog="aula-f75-polish-config presets",
            description="Lista 23 motywów per-key (nie wymaga klawiatury).",
            epilog=_preset_epilog(),
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        ap.parse_args(argv[1:])
        name, show = None, False
    else:
        ap = argparse.ArgumentParser(
            prog="aula-f75-polish-config preset",
            description="Motyw per-key (efekt custom 32): lista lub zastosowanie.",
            epilog=_preset_epilog(),
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        ap.add_argument("name", nargs="?", help="nazwa motywu (bez nazwy: lista)")
        ap.add_argument("--show", action="store_true",
                        help="pokaż klawiaturę w ASCII pokolorowaną motywem (bez zapisu)")
        a = ap.parse_args(argv[1:])
        name, show = a.name, a.show

    if show:
        if name is None:
            print("błąd: --show wymaga nazwy motywu (np. preset --show royal)")
            return 1
        if name not in presets.PRESET_BY_NAME:
            print(f"błąd: nieznany motyw: {name!r} (lista: aula-f75-polish-config presets)")
            return 1
        preset = presets.PRESET_BY_NAME[name]
        print(f"Motyw: {name} — {preset.description}")
        print(keyboard_art.render_keyboard(name))
        return 0

    if name is None:
        for p in presets.PRESETS:
            print(f"{p.name:12} {p.description}")
        return 0
    preset = presets.PRESET_BY_NAME.get(name)
    if preset is None:
        print(f"błąd: nieznany motyw: {name!r} (lista: aula-f75-polish-config presets)")
        return 1

    t = None
    try:
        t = HidTransport()
        lighting.set_effect(t, lighting.CUSTOM_EFFECT)
        lighting.write_custom(t, lighting.custom_from_colors(presets.render(preset)))
        print(f"Motyw: {name}")
        return 0
    except (HidError, ValueError) as e:
        print(f"błąd: {e}")
        return 1
    finally:
        if t is not None:
            t.close()


def run(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in LIGHTING_COMMANDS:
        if args[0] == "palette":
            return _cmd_palette(args[1:])
        return _cmd_presets(args)

    ap = argparse.ArgumentParser(
        prog="aula-f75-polish-config",
        description="Konfiguracja AULA F75 po kablu: keymapa (Fn/RAlt/F2) oraz oświetlenie (palety, motywy).",
        epilog="""\
Przykłady:
  aula-f75-polish-config                     # keymapa: Fn -> Right Alt, F2 -> Fn, Fn+2 -> F2
  aula-f75-polish-config --dry-run           # pokaż różnice, nic nie zapisuj
  aula-f75-polish-config --verify            # sprawdź keymapę (exit 1 = dryf lub błąd)
  aula-f75-polish-config --restore           # przywróć keymapę z page-original.bin
  aula-f75-polish-config palette             # wszystkie 23 palety efektów (odczyt 0x8A)
  aula-f75-polish-config palette static      # jedna paleta (nazwa lub 0-22)
  aula-f75-polish-config palette static red ff6000  # ustaw kolor (zapis 0x0A + LED 0x04)
  aula-f75-polish-config palette --reset     # fabryczne kolory wszystkich palet
  aula-f75-polish-config presets             # lista 23 motywów per-key (bez klawiatury)
  aula-f75-polish-config preset synthwave    # zastosuj motyw (LED 0x04 + per-key 0x06)
  aula-f75-polish-config preset --show royal # podgląd klawiatury w ASCII (bez zapisu)

Podkomendy (szczegóły: aula-f75-polish-config <podkomenda> -h):
  palette   kolory 23 efektów (7 RGB każdy): podgląd, ustawianie, --reset
  preset    zastosuj motyw per-key (efekt custom 32)
  presets   lista 23 motywów per-key

Wymaga klawiatury AULA F75 po kablu (258a:010c) i dostępu do /dev/hidrawN.
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true", help="tylko pokaż różnice, nic nie pisz")
    g.add_argument("--verify", action="store_true", help="nic nie pisz; exit 1 = jest dryf")
    g.add_argument("--restore", action="store_true", help="przywróć stan sprzed zamiany Fn/RAlt")
    a = ap.parse_args(args)

    try:
        t = HidTransport()
    except HidError as e:
        print(f"błąd: {e}")
        return 1
    print(f"klawiatura: {t.path} (wired)")
    try:
        pages = {layer: read_page(t, layer) for layer in LAYERS}
        for layer, page in pages.items():
            if page[TRAILER_OFFSET:] != TRAILER:
                print(f"UWAGA: warstwa {layer} nie ma stopki 00 00 5a a5 ({page[TRAILER_OFFSET:].hex(' ')})")

        if a.restore:
            return _restore(t, pages)

        drift = drifted_layers(pages)
        if not any(drift.values()):
            print("OK — konfiguracja już jest na klawiaturze:")
            _print_state(pages)
            return 0

        _print_state(pages)
        for layer in LAYERS:
            if drift[layer]:
                print(f"  -> do zmiany (warstwa {layer}): {describe_target(layer, pages[layer])}")

        if a.dry_run:
            print("(dry-run: nic nie zapisano)")
            return 0
        if a.verify:
            print("DRYF: konfiguracja nie zgadza się z docelową")
            return 1

        stamp = time.strftime("%Y%m%d-%H%M%S")
        try:
            BACKUP.mkdir(exist_ok=True)
        except OSError as e:
            print(f"BŁĄD: nie można utworzyć katalogu kopii {BACKUP}: {e.strerror or e}")
            return 1
        written: list[int] = []
        for layer in LAYERS:
            if not drift[layer]:
                continue
            target = desired_page(layer, pages[layer])
            backup_path = BACKUP / f"keymap-layer{layer}-before-autofix-{stamp}.bin"
            try:
                backup_path.write_bytes(pages[layer])
            except OSError as e:
                print(f"BŁĄD: nie można zapisać kopii {backup_path}: {e.strerror or e}")
                _rollback(t, pages, written)
                return 1
            try:
                write_page(t, layer, target)
            except HidError as e:
                print(f"BŁĄD: {e}; przywracam poprzedni stan")
                _rollback(t, pages, written + [layer])
                return 1
            written.append(layer)
            print(f"warstwa {layer}: zapisana i potwierdzona odczytem")

        final = {layer: read_page(t, layer) for layer in LAYERS}
        ok = all(final[layer] == desired_page(layer, pages[layer]) for layer in LAYERS)
        print("końcowy stan:", "OK" if ok else "NIEZGODNY")
        _print_state(final)
        return 0 if ok else 1
    except HidError as e:
        print(f"błąd: {e}")
        return 1
    finally:
        t.close()


def main() -> int:
    try:
        return run()
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
