# AULA F75 — moja konfiguracja keymapy

`aula-f75-polish-config` ustawia na klawiaturze AULA F75 po kablu (`258a:010c`, feature
report `0x06`):

| Warstwa | Slot | Klawisz | Wpis | Znaczenie |
|---|---|---|---|---|
| 0 (base) | 53 | klawisz po prawej spacji | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 | `00 00 00 3b` | F2 |

**Zero zależności runtime** — tylko biblioteka standardowa Pythona i `ioctl`
`HIDIOCSFEATURE`/`HIDIOCGFEATURE` na `/dev/hidrawN`. Nie potrzebuje
`aula-f75-hub` ani żadnej innej biblioteki.

## Instalacja (Poetry)

```bash
cd ~/Projekty/aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

`pyproject.toml` nie deklaruje żadnych zależności (`dependencies = []`).
Skrypt można też uruchamiać bez instalacji: `./apply-config.py`.

Wymagania sprzętowo-systemowe: kabel (tryb wired) i reguła udev dająca
użytkownikowi dostęp do hidraw `258a:010c` (np. `70-aula-f75.rules` z
`aula-f75-hub/udev/`).

## Użycie

```bash
poetry run aula-f75-polish-config            # wykryj różnice i zapisz to, co trzeba
poetry run aula-f75-polish-config --dry-run  # tylko pokaż, nic nie pisz
poetry run aula-f75-polish-config --verify   # nic nie pisz; exit 1 = dryf
poetry run aula-f75-polish-config --restore  # stan fabryczny (przed zamianą Fn/RAlt)
```

Skrypt jest idempotentny. Każdy zapis jest weryfikowany odczytem zwrotnym całej
512-bajtowej strony; przy niezgodności skrypt sam przywraca poprzednią treść.
Przed zapisem kopie stron trafiają do `~/aula-backup/keymap-layer*-before-autofix-*.bin`.
Pliki do `--restore`: `~/aula-backup/keymap-layer{0,1}-page-original.bin`.

## Dokumentacja

- [docs/aula-f75-polish-config.md](docs/aula-f75-polish-config.md) — pełna instrukcja po polsku (Markdown)
- [docs/aula-f75-polish-config.pdf](docs/aula-f75-polish-config.pdf) — to samo jako PDF (PL)
- [docs/aula-f75-polish-config.en.md](docs/aula-f75-polish-config.en.md) — English manual (Markdown)
- [docs/aula-f75-polish-config.en.pdf](docs/aula-f75-polish-config.en.pdf) — English manual (PDF)

Regeneracja PDF: `python3 docs/build-manual.py` (PL) i
`python3 docs/build-manual-en.py` (EN) — wymaga systemowego `reportlab` i fontów DejaVu.

## Struktura

```
pyproject.toml                    # Poetry, entry point aula-f75-polish-config
apply-config.py                   # wrapper: uruchamia pakiet z src/ bez instalacji
docs/                             # dokumentacja PL/EN w Markdown i PDF + generatory
src/aula_f75_polish_config/hid.py        # szukanie węzła hidraw, ioctl feature reports, KeyGuard
src/aula_f75_polish_config/keymap.py     # strona 512 B: odczyt 0x83 / zapis 0x03, WANTED, dryf
src/aula_f75_polish_config/cli.py        # tryby: apply / --dry-run / --verify / --restore
```

## Uwagi

- Po fabrycznym resecie (w oryginalnym stanie: Fn+Esc 5 s) uruchom zwykłe
  `aula-f75-polish-config` — przywróci powyższą konfigurację.
- Gdy F2 jest Fn: `F2+F3` = Alt+Tab, `F2+2` = F2, a `F2+Esc` (5 s) = fabryczny reset.
- Rząd F1–F12 bywa w firmware przypięty: jeśli `F2` nie działa jako Fn, firmware
  ignoruje slot 18 i trzeba wrócić do `--restore`.

## Licencja

BSD 3-Clause — szczegóły w pliku [LICENSE](LICENSE).
