"""CLI: aula-f75-polish-config [--dry-run | --verify | --restore]"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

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


def run(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="aula-f75-polish-config",
        description="Ustawia moją konfigurację keymapy AULA F75 po kablu (RAlt, F2=Fn, Fn+2=F2).",
    )
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true", help="tylko pokaż różnice, nic nie pisz")
    g.add_argument("--verify", action="store_true", help="nic nie pisz; exit 1 = jest dryf")
    g.add_argument("--restore", action="store_true", help="przywróć stan sprzed zamiany Fn/RAlt")
    a = ap.parse_args(argv)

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
