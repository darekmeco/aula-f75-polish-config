# AULA F75 — moja konfiguracja keymapy

[Polski](README.md) · [English](README.en.md)

Samodzielny skrypt, który ustawia na klawiaturze **AULA F75** (tryb przewodowy,
`258a:010c`) moją konfigurację klawiszy:

| Warstwa | Slot | Klawisz (fizycznie) | Fabrycznie | Wpisywane bajty | Po zmianie |
|---|---|---|---|---|---|
| 0 (base) | 53 | Fn — na prawo od spacji | Fn | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 | parowanie Bluetooth (slot 2) | `00 00 00 3b` | F2 |

Czyli: fizyczny klawisz **Fn** (obok spacji) przestaje być Fn i działa jako
**Right Alt (AltGr)**, funkcja **Fn** przechodzi na klawisz **F2**, a **F2**
wysyłasz kombinacją **F2+2** (nowy Fn + 2).

Slot to indeks liczony od zera; każdy slot ma 4 bajty. Skrypt zmienia wyłącznie
te trzy wpisy — reszta keymapy zostaje nietknięta.

Skrypt obsługuje też oświetlenie klawiatury: **palety efektów** (23 × 7 kolorów
RGB) i **23 motywy per-key** — patrz [Palety i motywy](#palety-i-motywy).

**Zero zależności runtime.** Używa tylko biblioteki standardowej Pythona i `ioctl`
`HIDIOCSFEATURE`/`HIDIOCGFEATURE` na `/dev/hidrawN`. Nie potrzebuje
`aula-f75-hub` ani żadnej innej biblioteki.

## Wymagania

- **Linux** — skrypt korzysta z `hidraw` i `ioctl`, więc nie działa na Windows
  ani macOS.
- **Python ≥ 3.10**.
- **Kabel USB-C** i przełącznik z tyłu klawiatury ustawiony na tryb **wired**
  (klawiatura widoczna jako `258a:010c`).
- **Reguła udev** dająca użytkownikowi dostęp do węzła hidraw klawiatury, np.
  `70-aula-f75.rules` z projektu `aula-f75-hub/udev/`. Bez niej skrypt zgłosi
  `brak dostępu do /dev/hidrawN`.
- Opcjonalnie **Poetry ≥ 2.0** — tylko jeśli chcesz zainstalować polecenie
  `aula-f75-polish-config`.

## Instalacja

```bash
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

`pyproject.toml` nie deklaruje żadnych zależności (`dependencies = []`), więc
`poetry install` tworzy tylko środowisko i entry point.

Instalacja globalna dla użytkownika (polecenie dostępne z każdego katalogu):

```bash
uv tool install .          # aktualizacja: uv tool install . --force
```

Bez instalacji i bez Poetry — bezpośrednio z drzewa projektu:

```bash
./apply-config.py --verify
```

## Użycie

```bash
aula-f75-polish-config            # wykryj różnice i zapisz tylko to, co trzeba
aula-f75-polish-config --dry-run  # pokaż różnice, nic nie zapisuj
aula-f75-polish-config --verify   # nic nie zapisuj; exit 1 = dryf lub błąd
aula-f75-polish-config --restore  # przywróć stan sprzed zamiany Fn/RAlt
```

Flagi `--dry-run`, `--verify` i `--restore` wykluczają się wzajemnie.

| Tryb | Co robi | Kod wyjścia |
|---|---|---|
| bez flag | zapisuje warstwy, które różnią się od konfiguracji | 0 = OK, 1 = błąd |
| `--dry-run` | wypisuje różnice, nic nie zapisuje | 0 = OK, 1 = błąd |
| `--verify` | sprawdza stan bez zapisu | 0 = zgodne, 1 = dryf lub błąd |
| `--restore` | wgrywa strony z plików `page-original.bin` | 0 = OK, 1 = błąd |

Skrypt jest idempotentny: gdy wszystko się zgadza, nic nie zapisuje. Przed
każdą operacją czeka, aż wszystkie klawisze będą puszczone (maks. 5 s), żeby
firmware nie zgubił zdarzenia key-release.

Pełna pomoc (wszystkie tryby, podkomendy, przykłady): `aula-f75-polish-config -h`,
a osobno dla podkomend: `palette -h`, `effect -h`, `effects -h`, `preset -h`,
`presets -h` (np. `aula-f75-polish-config effect -h`).

## Palety i motywy

Skrypt obsługuje też oświetlenie (tylko po kablu, bez zależności):

```bash
aula-f75-polish-config palette                    # wszystkie 23 palety efektów
aula-f75-polish-config palette static             # jedna paleta (nazwa lub 0-22)
aula-f75-polish-config palette static red ff6000  # ustaw kolor (nazwa/0-6, RRGGBB)
aula-f75-polish-config palette --reset            # fabryczne kolory wszystkich palet
aula-f75-polish-config palette static --reset     # fabryczne kolory jednej palety
aula-f75-polish-config effects                    # lista efektów świetlnych i kolorów
aula-f75-polish-config effect spectrum            # włącz efekt spectrum (3)
aula-f75-polish-config effect 2 -b 7 -s 2 -c blue # jasność 0-9, prędkość 0-4, kolor 0-7
aula-f75-polish-config effect static --rgb ff6000 # dowolny kolor w palecie efektu
aula-f75-polish-config presets                    # lista 23 motywów per-key
aula-f75-polish-config preset synthwave           # zastosuj motyw
aula-f75-polish-config preset --show royal        # klawiatura w ASCII w kolorach motywu (bez zapisu)
```

- **Palety efektów**: 23 palety (numer = numer efektu, 0–22) po 7 kolorów RGB.
  Zmieniony kolor jest pokazywany jako `nazwa=#rrggbb`. Zapis: `0x0A` (tylko
  490 B palet, ogon strony bez zmian) i ponowny zapis bloku LED `0x04`, oba
  weryfikowane odczytem zwrotnym.
  Efekty z nazwą i ich indeks palety: `1` `static`, `2` `breathing`, `3` `spectrum`,
  `4` `ripple-row`, `5` `raindrops`, `6` `wave`, `7` `ripple`, `8` `twinkle`,
  `10` `snake`, `11` `stream`, `12` `reactive`, `13` `center-wave`,
  `15` `rainbow-wheel`, `16` `waterfall`, `17` `center-flash`; pozostałe indeksy
  `0`, `9`, `14`, `18`–`22` to efekty firmware bez nazwy (`hw0`, `hw9`, `hw14`,
  `hw18`–`hw22`). Efekt `32` (`custom`) nie ma palety — używa tabeli per-key
  z motywów.
- **Efekty**: `effect NAZWA|NUMER [-b 0-9] [-s 0-4] [-c kolor|0-7] [--rgb RRGGBB]`
  włącza efekt 1–34 i ustawia jasność/prędkość/kolor jego slotu (blok LED:
  odczyt `0x84`, zapis `0x04` tylko bajtu efektu i slotu nowego efektu, z
  odczytem zwrotnym). `--rgb` dodatkowo podmienia wybrany kolor w palecie efektu.
  **Paleta to kolory efektu — zmiana koloru w palecie jest widoczna dopiero,
  gdy ten efekt jest aktywny**. Przykład — efekt `spectrum` z niebieskim
  kolorem 2 zamienionym na `#123456`:

  ```bash
  aula-f75-polish-config effect spectrum        # aktywuje efekt 3 na klawiaturze
  aula-f75-polish-config palette 3 blue 123456  # zmienia kolor w palecie efektu 3
  ```

  `palette 3` bez koloru tylko odczytuje paletę i wypisuje na stderr podpowiedź
  z tymi poleceniami; `effects` wypisuje listę efektów i kolorów bez łączenia
  z klawiaturą.
- **Motywy per-key**: 23 gradientowe motywy z geometrii klawiszy AULA F75:
  `synthwave`, `cyberpunk`, `dracula`, `matrix`, `sunset`, `volcano`, `aurora`,
  `miami-vice`, `toxic`, `rainbow`, `ocean`, `fire`, `forest`, `sakura`, `frost`,
  `vaporwave`, `galaxy`, `supernova`, `nord`, `tokyo-night`, `catppuccin`,
  `gruvbox`, `royal` (pełne opisy w `presets` / `presets -h`). Zapis ustawia
  efekt `custom` (32) w bloku LED (`0x04`) i wysyła tabelę kolorów klawiszy
  `0x06` (378 B), z odczytem zwrotnym.
- **Podgląd ASCII**: `preset --show NAZWA` rysuje w terminalu układ klawiatury
  80 podświetlanych klawiszy w kolorach motywu (24-bitowy kolor tła i
  kontrastowego tekstu), bez łączenia z klawiaturą i bez zapisu.

<details>
<summary>Przykładowy podgląd <code>preset --show royal</code> (bez kolorów)</summary>

```text
Motyw: royal — deep purple with gold WASD, arrows, Esc, Enter and Space
Esc           F1    F2     F3    F4      F5    F6    F7      F8      F9    F10   F11    F12
 `      1     2      3     4     5      6     7      8     9     0      -     =     Backspace   Del
   Tab     Q     W      E     R      T     Y     U     I      O     P      [     ]       \      PgUp
   Caps      A     S     D      F     G      H     J     K      L     ;     '        Enter      PgDn
   Shift       Z      X     C      V     B      N     M     ,      .     /       Shift     ^    End
  Ctrl   Win    Alt                     Space                     Fn     Ctrl       <      v     >
```

</details>
- Zmiany świateł nie tworzą kopii w `~/aula-backup/`; palety można przywrócić
  do fabrycznych przez `palette --reset`.
- Kolory palet: `red, green, blue, yellow, purple, cyan, white` lub `0–6`;
  kolor można podać jako `RRGGBB` lub `#RRGGBB`.
- Źródło kodu palet, motywów i geometrii: `aula-f75-hub` (MIT) — szczegóły w
  [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md).
- Pełną listę efektów, palet i motywów wypisują `palette -h`, `palette` (odczyt
  z klawiatury) oraz `presets` (bez klawiatury).

## Bezpieczeństwo zapisu

- Odczyt i zapis dotyczą **całej 512-bajtowej strony** danej warstwy; zmieniane
  są tylko bajty trzech slotów z tabeli powyżej.
- Po każdym zapisie skrypt wykonuje **odczyt zwrotny całej strony** i porównuje
  ją bajt w bajt. Jeśli firmware przyjął zapis częściowo, skrypt sam przywraca
  poprzednią treść (wszystkie warstwy zmienione w danej operacji) i kończy się
  kodem 1. Gdy samo przywracanie się nie powiedzie, wypisuje
  `NIE UDAŁO SIĘ PRZYWRÓCIĆ`.
- Przed zmianą każdej warstwy kopia jej strony trafia do
  `~/aula-backup/keymap-layer{N}-before-autofix-RRRRMMDD-GODZINA.bin`.
  Kopie powstają **tylko dla warstw, które są faktycznie zapisywane** — przy
  `--dry-run`, `--verify` i `--restore` nic nie jest kopiowane.
- `--restore` **nie** tworzy plików źródłowych. Jeśli ich brakuje, kończy się
  komunikatem `brak pliku przywracania`, a w razie uszkodzenia pliku —
  `nieprawidłowy plik przywracania` (zawsze kodem 1).

## Kopia zapasowa i powrót do stanu fabrycznego

`--restore` czyta dwa pliki:

```text
~/aula-backup/keymap-layer0-page-original.bin
~/aula-backup/keymap-layer1-page-original.bin
```

Każdy musi mieć dokładnie 512 B i poprawną stopkę `00 00 5a a5`. Oba pliki są
sprawdzane, zanim cokolwiek zostanie zapisane. Najlepiej zapisać je **przed
pierwszym uruchomieniem** skryptu:

<details>
<summary>Zapis oryginalnych stron klawiatury (uruchom raz, przed pierwszym zapisem)</summary>

```bash
python3 - <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, "src")
from aula_f75_polish_config.hid import HidTransport
from aula_f75_polish_config.keymap import read_page

backup = Path.home() / "aula-backup"
backup.mkdir(exist_ok=True)
t = HidTransport()
try:
    for layer in (0, 1):
        path = backup / f"keymap-layer{layer}-page-original.bin"
        if path.exists():
            print(f"istnieje, pomijam: {path}")
            continue
        path.write_bytes(read_page(t, layer))
        print(f"zapisano: {path}")
finally:
    t.close()
PY
```

</details>

Jeśli uruchomiłeś już skrypt bez tej kopii, możesz odtworzyć pliki
`page-original.bin` z **najstarszych** kopii `before-autofix-*.bin`:

```bash
cd ~/aula-backup
for n in 0 1; do
  cp "$(ls -tr keymap-layer$n-before-autofix-*.bin | head -1)" \
     "keymap-layer$n-page-original.bin"
done
```

Kopia `before-autofix` zawiera stan **sprzed** zmiany, więc najstarsza kopia
odpowiada stanowi sprzed pierwszego zapisu. Wyjątek: jeśli pierwsze uruchomienie
nie zapisywało danej warstwy (nie było dryfu), kopia dla niej nie powstała —
wtedy najpewniejszym źródłem oryginału jest zrzut wykonany przed pierwszym
zapisem (sekcja wyżej).

## Dokumentacja

- [docs/aula-f75-polish-config.md](docs/aula-f75-polish-config.md) — pełna instrukcja po polsku
- [docs/aula-f75-polish-config.pdf](docs/aula-f75-polish-config.pdf) — instrukcja PL jako PDF
- [docs/aula-f75-polish-config.en.md](docs/aula-f75-polish-config.en.md) — English manual
- [docs/aula-f75-polish-config.en.pdf](docs/aula-f75-polish-config.en.pdf) — English manual as PDF

Regeneracja PDF: `python3 docs/build-manual.py` (PL) i
`python3 docs/build-manual-en.py` (EN). Wymaga systemowego `reportlab` i fontów
DejaVu.

## Struktura projektu

```text
pyproject.toml                           # Poetry 2.x, entry point aula-f75-polish-config
poetry.lock
apply-config.py                          # wrapper: uruchamia pakiet z src/ bez instalacji
README.md                                # ten plik (PL)
README.en.md                             # wersja angielska
THIRD-PARTY-LICENSES.md                  # licencja MIT kodu z aula-f75-hub
docs/                                    # instrukcja PL/EN (Markdown + PDF) i generatory
src/aula_f75_polish_config/__init__.py
src/aula_f75_polish_config/hid.py        # wykrywanie hidraw, ioctl feature reports, KeyGuard
src/aula_f75_polish_config/keymap.py     # strona 512 B: odczyt 0x83 / zapis 0x03, WANTED, dryf
src/aula_f75_polish_config/layout.py     # geometria 126 klawiszy (z aula-f75-hub)
src/aula_f75_polish_config/presets.py    # 23 motywy per-key (z aula-f75-hub)
src/aula_f75_polish_config/lighting.py   # palety 0x8A/0x0A, LED 0x84/0x04, per-key 0x86/0x06
src/aula_f75_polish_config/keyboard_art.py # podgląd klawiatury w ASCII (preset --show)
src/aula_f75_polish_config/cli.py        # keymapa + podkomendy effect(s)/palette/preset(s)
tests/test_cli.py                        # testy keymapy i CLI (unittest, bez sprzętu)
tests/test_lighting.py                   # testy palet i motywów (unittest, bez sprzętu)
```

## Testy

Testy nie wymagają klawiatury ani dostępu do `hidraw`:

```bash
python3 -m unittest discover -s tests
```

## Rozwiązywanie problemów

| Komunikat | Przyczyna | Co zrobić |
|---|---|---|
| `nie znaleziono konfiguracyjnego interfejsu AULA F75` | kabel odłączony, zły tryb pracy lub inny model | podłącz kabel USB-C i ustaw przełącznik na **wired** |
| `brak dostępu do /dev/hidrawN` | brak reguły udev dla `258a:010c` | zainstaluj regułę udev, przeładuj ją i podłącz kabel ponownie |
| `wygląda na to, że jakiś klawisz jest wciśnięty` | trzymany klawisz lub auto-repeat | puść wszystkie klawisze i uruchom ponownie |
| `brak pliku przywracania` | brak `~/aula-backup/keymap-layer*-page-original.bin` | utwórz je według sekcji powyżej |
| `nieprawidłowy plik przywracania` | plik nie ma 512 B lub złej stopki `00 00 5a a5` | odtwórz plik z poprawnej kopii |
| `BŁĄD: nie można utworzyć katalogu kopii` / `nie można zapisać kopii` | brak miejsca lub praw do `~/aula-backup` | napraw uprawnienia/miejsce i ponów; nic nie zostało zapisane |
| `DRYF: konfiguracja nie zgadza się z docelową` | ktoś zmienił klawisze lub zrobił reset | uruchom skrypt bez flag |
| `odczyt 0x8a po kablu nie powiódł się` / `odczyt 0x84 …` | firmware zajęty, brak stopki `5a a5` w odpowiedzi | odczekaj chwilę i ponów; upewnij się, że kabel jest podłączony w trybie wired |
| `klawiatura nie zapisała 0x0a` / `0x06` / `0x04` | odczyt zwrotny różni się od wysłanego | spróbuj ponownie; oświetlenie nie zostało zmienione |
| `błąd: nieznany efekt` / `kolor` / `motyw` | literówka w nazwie lub numerze | sprawdź listę: `effects`, `palette -h`, `preset -h`, `presets` |
| `efekt ... nie ma ustawienia koloru RGB` | `--rgb` dla efektu bez własnego koloru (np. spectrum, rainbow-wheel) | użyj `-c` (kolor 0-7) albo wybierz inny efekt |
| `numer efektu musi być 1-34` | zły numer w `effect` | efekty 1–34; nazwy wypisuje `effects` |

## Uwagi

- Po fabrycznym resecie (w oryginalnym stanie: **Fn+Esc przez 5 s**) uruchom
  zwykłe `aula-f75-polish-config` — przywróci konfigurację z tabeli.
- Gdy F2 działa jako Fn: `F2+2` = F2, `F2+F3` = Alt+Tab, a **`F2+Esc` przez
  5 s** to fabryczny reset.
- Rząd F1–F12 bywa w firmware przypięty na stałe: jeśli `F2` nie działa jako Fn,
  firmware ignoruje slot 18 — wróć do `--restore`.
- Ustawienia siedzą w pamięci klawiatury i przetrwają odłączenie kabla oraz
  restart komputera.

## Licencja

BSD 3-Clause — szczegóły w pliku [LICENSE](LICENSE). Kod przeportowany z
`aula-f75-hub` jest na licencji MIT — patrz
[THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md).
