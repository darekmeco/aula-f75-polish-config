# Palety efektów i motywy per-key — design

Data: 2026-12-18 · Status: zatwierdzony (podejście A)

## Cel

Przenieść z `aula-f75-hub` (MIT) do `aula-f75-polish-config` całą obsługę:

1. **Palet efektów** — 23 palety (indeks = numer efektu `0–22`) po 7 kolorów RGB
   (`0x09`/`0x49` bezprzewodowo; po kablu odczyt `0x8A`, zapis `0x0A`).
2. **Motywy per-key** — 23 gotowe gradientowe motywy z `presets.py` + geometria
   126 klawiszy (80 z LED) z `keymap.py`. Wymaga zapisu tabeli per-key RGB
   (odczyt `0x86`, zapis `0x06`) i ustawienia efektu na custom (`32`) w bloku LED
   (odczyt `0x84`, zapis `0x04`).

## Poza zakresem (non-goals)

- Animacje na żywo (`0x88`), makra, remap, GUI, profile, radio (2.4G/BT).
- Edycja pojedynczych kolorów klawiszy poza gotowymi motywami.
- Zmiana innych pól bloku LED niż numer efektu (przy włączaniu custom).

## Ograniczenia

- Tylko kabel (`258a:010c`, feature report `0x06`, 520 B), Linux, zero zależności
  runtime (biblioteka standardowa + `ioctl`).
- Dotychczasowe CLI keymapy (`bez flag`, `--dry-run`, `--verify`, `--restore`)
  pozostaje bez zmian.
- Każdy zapis jest weryfikowany odczytem zwrotnym; przy niezgodności błąd
  (kod 1), bez automatycznego rollbacku (zgodnie z `aula-f75-hub`).
- Z palety zapisywane jest tylko 490 bajtów; ogon strony (490–511, w tym
  `5a a5` na 506) wraca tak, jak został odczytany.
- W bloku LED zapisywany jest cały odczytany blok z zmienionym tylko bajtem 10
  (numer efektu).
- Kod przeportowany z `aula-f75-hub` (MIT, © 2026 Baki Akyol): geometria
  klawiszy, motywy, logika palet. Zachowana notatka licencyjna w repo.

## Podejście

Wybrane **A**: podkomendy `palette` i `preset`/`presets` w istniejącym CLI,
nowe moduły bez zależności. Odrzucone: B (wszystko flagami — nieczytelne),
C (osobny skrypt — duplikacja transportu HID i udev).

## Protokół (kabel)

Ramy 520 B: `[0]=06 [1]=cmd [2]=sub [3]=00 [4]=01 [5]=00 [6..7]=len LE16
[8..]=payload`. Odczyt: `set_feature(żądanie)` → `get_feature()`; odpowiedź
musi mieć `rep[0]==06`, `rep[1]==cmd`, `rep[2]==sub` i co najmniej
`8+len` bajtów. Zapis: `set_feature(raport)` → `sleep(0.4)` → odczyt zwrotny.

| Tabela | Odczyt | Zapis | Długość | Magia |
|---|---|---|---|---|
| Blok LED | `0x84` | `0x04` | 128 B | `5a a5` @ 126 |
| Palety (strona) | `0x8A` | `0x0A` | 512 B (490 B palet) | `5a a5` @ 506 |
| Per-key RGB | `0x86` | `0x06` | 378 B (R×126, G×126, B×126) | – |

- Odczyt z magią ponawia się do 3 razy (firmware bywa zajęty).
- Zapis palety: odczyt strony → `nowa = 490 B + ogon` → jeśli bez zmian, nic nie
  rób → odczyt bloku LED → zapis `0x0A` → odczyt zwrotny → ponowny zapis
  niezmienionego bloku LED (`0x04`) → odczyt zwrotny.
- Motyw: ustaw efekt na `32` (odczyt `0x84`, zmiana bajtu 10, zapis `0x04`,
  odczyt zwrotny), potem zapis tabeli `0x06` (jeśli różna) i odczyt zwrotny.

## Moduły

- `layout.py` — `MATRIX_LEN=126`, `KEYS` (pozycje), `BY_NAME`, `TR_ALIASES`,
  `key_index`.
- `presets.py` — `Preset`, `PRESETS` (23 motywy), `PRESET_BY_NAME`, `render`,
  `positions`, `color_at`, `gradient`.
- `lighting.py` — stałe palet/LED/custom, funkcje czyste (`palette_color`,
  `set_palette_color`, `reset_palette`, `parse_rgb`, `rgb_hex`,
  `custom_from_colors`), transport (`wired_get`, `wired_put`), operacje
  (`read_led`, `set_effect`, `read_custom`, `write_custom`, `read_palette_page`,
  `write_palette`), lista efektów (`EFFECTS`, `EFFECT_BY_NAME`, `EFFECT_BY_HW`,
  `COLORS`).
- `cli.py` — dispatch pierwszego argumentu `palette` / `preset` / `presets`;
  reszta bez zmian. Błędy `HidError`/`ValueError` → komunikat `błąd: ...`,
  kod 1.

## CLI

```bash
aula-f75-polish-config palette                    # wszystkie 23 palety
aula-f75-polish-config palette static             # jedna paleta (nazwa lub 0-22)
aula-f75-polish-config palette static red ff6000  # ustaw kolor (nazwa/0-6, RRGGBB)
aula-f75-polish-config palette --reset            # fabryczne kolory wszystkich
aula-f75-polish-config palette static --reset     # fabryczne kolory jednej
aula-f75-polish-config presets                    # lista 23 motywów
aula-f75-polish-config preset synthwave           # zastosuj motyw
```

- Nazwy kolorów palet: `red, green, blue, yellow, purple, cyan, white` (bez
  `multi`); można też podać `0–6`.
- `RRGGBB` z opcjonalnym `#`.
- Efekt można podać nazwą (np. `static`, `breathing`, `center-wave`) lub
  numerem `0–22`.
- Wyświetlanie: zmienione kolory jako `nazwa=#rrggbb`, fabryczne jako nazwa.
- `--reset` bez efektu resetuje wszystkie 23 palety.

## Testy

`tests/test_lighting.py` (unittest, bez sprzętu): matematyka palet, walidacja,
parse/format RGB, render motywów (wszystkie 23, synthwave, liczba klawiszy),
fake transport do ramek odczytu/zapisu (kolejność zapisu palety, magic,
read-back mismatch, no-op, motyw → LED 32 + tabela 0x06), CLI `palette` /
`preset` z podmienionym transportem. Istniejące 16 testów zostaje.

## Dokumentacja

README PL/EN, instrukcje PL/EN (MD + generatory PDF i przebudowane PDF-y):
sekcja o paletach i motywach, przykłady, struktura projektu, licencja/atrybucja.
