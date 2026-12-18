# AULA F75 — konfiguracja keymapy. Instrukcja obsługi

`aula-f75-polish-config 0.1.0` · USB HID (`258a:010c`) · 18 grudnia 2026

[Polski](aula-f75-polish-config.md) · [English](aula-f75-polish-config.en.md)

Ten dokument opisuje mały, samodzielny zestaw **aula-f75-polish-config**, który ustawia
na klawiaturze AULA F75 moją konfigurację klawiszy: fabryczny **Fn** (po prawej
stronie spacji) działa jako **Right Alt (AltGr)**, klawisz **F2** działa jako
**Fn**, a **Fn+2** (po zmianie **F2+2**) wysyła **F2**.
Skrypt obsługuje też oświetlenie (palety efektów i motywy per-key, sekcja 11).
Działa po kablu (tryb wired) i nie wymaga żadnych zewnętrznych bibliotek
Pythona ani projektu `aula-f75-hub`.

## Konfiguracja w skrócie

| Warstwa | Slot | Klawisz (fizycznie) | Fabrycznie | Wpisywane bajty | Po zmianie |
|---|---|---|---|---|---|
| 0 (base) | 53 | Fn — na prawo od spacji | Fn | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 | parowanie Bluetooth (slot 2) | `00 00 00 3b` | F2 |

Czyli: fizyczny klawisz **Fn** (obok spacji) przestaje być Fn i działa jako
**Right Alt (AltGr)**, funkcja **Fn** przechodzi na klawisz **F2**, a **F2**
wysyłasz kombinacją **F2+2** (nowy Fn + 2).

Slot to indeks liczony od zera (0–127); każdy slot ma 4 bajty. Skrypt zmienia
wyłącznie te trzy wpisy — reszta keymapy zostaje nietknięta.

## Szybki start

```bash
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

Jeśli stan już odpowiada konfiguracji, zobaczysz:

```text
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```

Paleta efektu `static` po zmianie koloru `red` na `#ff6000`:

```text
$ aula-f75-polish-config palette static
static         red=#ff6000  green  blue  yellow  purple  cyan  white
```

Podgląd motywu `royal` w ASCII (`preset --show royal`; w terminalu klawisze są
pokolorowane 24-bitowym tłem, tutaj bez kolorów):

```text
Motyw: royal — deep purple with gold WASD, arrows, Esc, Enter and Space
Esc           F1    F2     F3    F4      F5    F6    F7      F8      F9    F10   F11    F12
 `      1     2      3     4     5      6     7      8     9     0      -     =     Backspace   Del
   Tab     Q     W      E     R      T     Y     U     I      O     P      [     ]       \      PgUp
   Caps      A     S     D      F     G      H     J     K      L     ;     '        Enter      PgDn
   Shift       Z      X     C      V     B      N     M     ,      .     /       Shift     ^    End
  Ctrl   Win    Alt                     Space                     Fn     Ctrl       <      v     >
```

Kod wyjścia to 0. Gdy jest dryf, uruchom `poetry run aula-f75-polish-config` bez flag.

## 1. Wymagania

- **Linux** — skrypt korzysta z `hidraw` i `ioctl`, więc nie działa na Windows ani
  macOS.
- **Python ≥ 3.10**.
- **Kabel USB-C** i przełącznik z tyłu klawiatury ustawiony na tryb **wired**.
  Klawiatura wylicza się wtedy jako `258a:010c`.
- **Reguła udev** dająca zwykłemu użytkownikowi dostęp do węzła
  `/dev/hidrawN` klawiatury (feature report `0x06`), np. `70-aula-f75.rules`
  z projektu `aula-f75-hub/udev/`. Bez niej skrypt zgłosi
  `brak dostępu do /dev/hidrawN`.
- Opcjonalnie **Poetry ≥ 2.0** — tylko do instalacji polecenia
  `aula-f75-polish-config`.
- **Zero zależności runtime**: `pyproject.toml` ma pustą listę `dependencies`;
  transport HID to standardowe `ioctl` z biblioteki standardowej.

## 2. Instalacja

```bash
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install                            # tworzy venv i entry point
poetry run aula-f75-polish-config --verify # sprawdzenie bez zapisu
```

Instalacja globalna dla użytkownika (polecenie z każdego katalogu):

```bash
uv tool install .                      # aktualizacja: uv tool install . --force
aula-f75-polish-config --verify
```

Alternatywa bez instalacji i bez Poetry — uruchomienie bezpośrednio z drzewa
projektu:

```bash
./apply-config.py --verify
```

## 3. Tryby działania

| Polecenie | Co robi | Kod wyjścia |
|---|---|---|
| `aula-f75-polish-config` | czyta stan, wypisuje różnice i zapisuje wyłącznie warstwy, które się różnią | 0 = OK, 1 = błąd |
| `aula-f75-polish-config --dry-run` | wypisuje różnice, ale niczego nie zapisuje | 0 = OK, 1 = błąd |
| `aula-f75-polish-config --verify` | nic nie zapisuje; sprawdza, czy jest dryf względem konfiguracji | 0 = zgodne, 1 = dryf lub błąd |
| `aula-f75-polish-config --restore` | wgrywa strony z plików `page-original.bin` (patrz sekcja 5) | 0 = OK, 1 = błąd |
| `aula-f75-polish-config -h` / `--help` | pełna pomoc: tryby, podkomendy, przykłady | 0 |
| `aula-f75-polish-config palette …` | podgląd, ustawianie, `--reset` palet efektów (sekcja 11) | 0 = OK, 1 = błąd |
| `aula-f75-polish-config effect …` | włącz efekt 1–34, ustaw jasność/prędkość/kolor lub `--rgb` (sekcja 11) | 0 = OK, 1 = błąd |
| `aula-f75-polish-config effects` | lista efektów świetlnych i kolorów (bez klawiatury) | 0 |
| `aula-f75-polish-config preset …` | lista lub zastosowanie motywu per-key; `--show` = podgląd ASCII bez zapisu (sekcja 11) | 0 = OK, 1 = błąd |
| `aula-f75-polish-config presets` | lista 23 motywów per-key (bez klawiatury) | 0 |

Flagi `--dry-run`, `--verify` i `--restore` wykluczają się wzajemnie. Podkomendy
mają własną pomoc: `palette -h`, `effect -h`, `effects -h`, `preset -h`,
`presets -h`. Przed każdą
komendą można też podać `poetry run`. Skrypt jest idempotentny: gdy wszystko się
zgadza, nic nie zapisuje. Przed operacją czeka, aż wszystkie klawisze będą
puszczone (maks. 5 s), żeby firmware nie zgubił zdarzenia key-release.

## 4. Typowe scenariusze

**Po przypadkowej zmianie klawisza lub fabrycznym resecie** — po prostu uruchom:

```bash
poetry run aula-f75-polish-config
```

**Sprawdzenie, czy konfiguracja nadal jest na klawiaturze** (np. w skrypcie, cronie):

```bash
poetry run aula-f75-polish-config --verify || poetry run aula-f75-polish-config
```

**Powrót do ustawień sprzed zamiany Fn/RAlt** — najpierw upewnij się, że masz
pliki `page-original.bin` (sekcja 5), potem:

```bash
poetry run aula-f75-polish-config --restore
```

## 5. Kopia zapasowa i powrót do stanu fabrycznego

`--restore` czyta dwa pliki:

```text
~/aula-backup/keymap-layer0-page-original.bin
~/aula-backup/keymap-layer1-page-original.bin
```

Każdy musi mieć dokładnie 512 B i poprawną stopkę `00 00 5a a5`. **Skrypt nie
tworzy tych plików** — jeśli ich brakuje, kończy się komunikatem
`brak pliku przywracania` i kodem 1; jeśli plik jest uszkodzony, komunikatem
`nieprawidłowy plik przywracania`. Oba pliki są sprawdzane przed rozpoczęciem
zapisu.

Najlepiej zapisać je **przed pierwszym uruchomieniem** skryptu:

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
wtedy jedynym pewnym źródłem oryginału jest zrzut wykonany przed pierwszym
zapisem.

## 6. Bezpieczeństwo zapisu

- Skrypt odczytuje **całą stronę 512 B** każdej z warstw (0 i 1) i zmienia
  wyłącznie bajty docelowych slotów.
- Zapis idzie po **kablu** jako feature report `0x06`, command `0x03`,
  sub = warstwa, payload 512 B.
- Po każdym zapisie robi **odczyt zwrotny całej strony** i porównuje bajt w bajt.
  Przy niezgodności skrypt automatycznie przywraca poprzednią treść (w obu
  trybach zapisu przywraca wszystkie warstwy zmienione w danej operacji) i kończy
  się kodem 1. Jeśli samo przywrócenie się nie powiedzie, wypisuje
  `NIE UDAŁO SIĘ PRZYWRÓCIĆ` i również kończy się kodem 1.
- Przed zapisem kopia strony trafia do
  `~/aula-backup/keymap-layer{N}-before-autofix-RRRRMMDD-GODZINA.bin`. Kopie
  powstają **tylko dla warstw faktycznie zapisywanych** i tylko w trybie zapisu —
  przy `--dry-run`, `--verify` i `--restore` nic nie jest kopiowane.
- Skrypt czeka, aż klawisze będą puszczone (maks. 5 s), żeby firmware nie zgubił
  zdarzenia key-release; po przekroczeniu limitu zgłasza błąd.
- W trybie `--restore` źródłem są pliki
  `~/aula-backup/keymap-layer0-page-original.bin` i
  `keymap-layer1-page-original.bin`; skrypt nie sprawdza, czy klawiatura jest
  zgodna z konfiguracją docelową.

## 7. Jak to działa (skrót protokołu)

Klawiatura po kablu przyjmuje 520-bajtowe raporty Feature o identyfikatorze `0x06`:

```text
[0]=06  [1]=command  [2]=sub (warstwa)  [3]=00
[4]=01  [5]=00  [6..7]=rozmiar payloadu (LE)  [8..]=payload

odczyt keymapy:  command 0x83, sub = 0|1, payload = 512 B
zapis  keymapy:  command 0x03, sub = 0|1, payload = 512 B
```

Strona keymapy to 128 slotów po 4 bajty: `[typ, modyfikatory, 0, usage HID]`.
Slot 127 (bajty 508–511) jest zarezerwowany na stopkę `00 00 5a a5`. W tej
konfiguracji: Right Alt to bit `0x40` w bajcie modyfikatorów, Fn to typ `0x0d`,
a F2 to usage `0x3b`.

## 8. Ograniczenia i uwagi

- Gdy **F2 działa jako Fn**: `F2+2` = F2, `F2+F3` = Alt+Tab.
  **Uwaga: F2+Esc przytrzymane ~5 s to fabryczny reset** (dawniej Fn+Esc).
- Dawny skrót `Fn+2` (parowanie Bluetooth slot 2) jest zastąpiony przez F2.
  `F2+F2` nadal wysyła „mail” z warstwy Fn (consumer `0x18A`).
- Rząd F1–F12 bywa w firmware przypięty: jeśli po zapisie F2 nie zachowuje się
  jak Fn, firmware ignoruje ten slot — użyj `--restore`.
- Zmiana siedzi w pamięci klawiatury (flash) i przetrwa odłączenie kabla oraz
  restart komputera.
- Po fabrycznym resecie (w oryginalnym stanie: Fn+Esc 5 s) wystarczy ponownie
  uruchomić `aula-f75-polish-config`.

## 9. Rozwiązywanie problemów

| Objaw / komunikat | Przyczyna | Co zrobić |
|---|---|---|
| `brak dostępu do /dev/hidrawN — potrzebna reguła udev` | użytkownik nie ma praw do węzła hidraw | zainstaluj regułę udev dla `258a:010c` (np. `70-aula-f75.rules`), przeładuj udev i podłącz kabel ponownie |
| `nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06)` | kabel niepodłączony, zły tryb lub inny model | podłącz kabel USB-C, ustaw przełącznik z tyłu na wired |
| `DRYF: konfiguracja nie zgadza się z docelową` | ktoś zmienił klawisze lub zrobił reset | uruchom `aula-f75-polish-config` bez flag |
| `wygląda na to, że jakiś klawisz jest wciśnięty` | trzymany klawisz lub auto-repeat | puść wszystkie klawisze i ponów |
| `warstwa N: odczyt zwrotny różni się na bajtach …` | firmware nie przyjął zapisu w całości | skrypt sam przywraca poprzedni stan; sprawdź wynik `--verify` |
| `brak pliku przywracania` | brak `~/aula-backup/keymap-layer*-page-original.bin` | utwórz pliki według sekcji 5 |
| `nieprawidłowy plik przywracania` | plik nie ma 512 B lub złej stopki `00 00 5a a5` | odtwórz plik z poprawnej kopii (sekcja 5) |
| `BŁĄD: nie można utworzyć katalogu kopii …` / `nie można zapisać kopii …` | brak miejsca lub praw do `~/aula-backup` | napraw uprawnienia/miejsce i ponów; nic nie zostało zapisane |
| `odczyt 0x8a po kablu nie powiódł się` / `odczyt 0x84 …` | firmware zajęty lub brak stopki `5a a5` w odpowiedzi | odczekaj chwilę i ponów; sprawdź kabel i tryb wired |
| `klawiatura nie zapisała 0x0a` / `0x06` / `0x04` | odczyt zwrotny różni się od wysłanego | ponów; oświetlenie nie zostało zmienione |
| `błąd: nieznany efekt` / `kolor` / `motyw` | literówka w nazwie lub numerze | sprawdź `effects`, `palette -h`, `preset -h`, `presets` |
| `efekt ... nie ma ustawienia koloru RGB` | `--rgb` dla efektu bez własnego koloru (np. spectrum, rainbow-wheel) | użyj `-c` (kolor 0–7) albo wybierz inny efekt |
| `numer efektu musi być 1-34` | zły numer w `effect` | efekty 1–34; nazwy wypisuje `effects` |
| klawisz Fn po prawej spacji nie działa jako Right Alt (AltGr) | inny stan po resecie lub ręcznej zmianie | uruchom `aula-f75-polish-config`, potem `--verify` |

## 10. Pliki i struktura projektu

```text
aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point aula-f75-polish-config
├── poetry.lock
├── apply-config.py                    # wrapper: uruchamia pakiet z src/ bez instalacji
├── README.md                          # README (PL)
├── README.en.md                       # English README
├── THIRD-PARTY-LICENSES.md            # licencja MIT kodu z aula-f75-hub
├── LICENSE                            # BSD 3-Clause
├── docs/
│   ├── build-manual.py                # generator PDF (PL)
│   ├── build-manual-en.py             # generator PDF (EN)
│   ├── aula-f75-polish-config.md             # ten dokument (PL, Markdown)
│   ├── aula-f75-polish-config.en.md          # wersja angielska (Markdown)
│   ├── aula-f75-polish-config.pdf            # dokumentacja PL (PDF)
│   └── aula-f75-polish-config.en.pdf         # dokumentacja EN (PDF)
├── tests/
│   ├── test_cli.py                    # testy keymapy i CLI (unittest, bez sprzętu)
│   └── test_lighting.py               # testy palet i motywów (unittest, bez sprzętu)
└── src/aula_f75_polish_config/
    ├── __init__.py
    ├── hid.py                         # wykrywanie 258a:010c, ioctl feature reports, KeyGuard
    ├── keymap.py                      # strona 512 B: odczyt 0x83, zapis 0x03, WANTED, dryf
    ├── layout.py                      # geometria 126 klawiszy (z aula-f75-hub)
    ├── presets.py                     # 23 motywy per-key (z aula-f75-hub)
    ├── lighting.py                    # palety 0x8A/0x0A, LED 0x84/0x04, per-key 0x86/0x06
    ├── keyboard_art.py                # podgląd klawiatury w ASCII (preset --show)
    └── cli.py                         # keymapa + effect(s)/palette/preset(s)
```

Testy nie wymagają klawiatury ani dostępu do `hidraw`:

```bash
python3 -m unittest discover -s tests
```

Dane pomocnicze poza projektem: `~/aula-backup/` — pliki stron używane przez
`--restore` oraz kopie `before-autofix-*.bin`. Skrypt nie tworzy plików
`page-original.bin` (patrz sekcja 5).

## 11. Palety efektów i motywy per-key

Skrypt obsługuje też oświetlenie (tylko po kablu, zero zależności):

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

- **Palety efektów** (`0x8A` odczyt / `0x0A` zapis): 23 palety (indeks = numer
  efektu, 0–22) po 7 kolorów RGB. Fabryczne kolory to `red, green, blue, yellow,
  purple, cyan, white`; zmienione są pokazywane jako `nazwa=#rrggbb`. Zapis
  wysyła 512-bajtową stronę z nowymi 490 bajtami palet i zachowanym ogonem
  (w tym `5a a5` na 506), weryfikuje odczytem zwrotnym, a potem ponownie wysyła
  niezmieniony blok LED (`0x04`), też weryfikowany. `--reset` przywraca
  fabryczne kolory wszystkich palet albo jednej wskazanej. Nazwane efekty
  (indeks palety): `1` static, `2` breathing, `3` spectrum, `4` ripple-row,
  `5` raindrops, `6` wave, `7` ripple, `8` twinkle, `10` snake, `11` stream,
  `12` reactive, `13` center-wave, `15` rainbow-wheel, `16` waterfall,
  `17` center-flash; indeksy `0`, `9`, `14`, `18`–`22` to efekty firmware bez
  nazwy (`hw0`, `hw9`, `hw14`, `hw18`–`hw22`). Efekt `32` (`custom`) nie ma
  palety — używa tabeli per-key z motywów.
- **Efekty** (`0x84` odczyt / `0x04` zapis bloku LED): `effect NAZWA|NUMER
  [-b 0-9] [-s 0-4] [-c kolor|0-7] [--rgb RRGGBB]` włącza efekt 1–34 (bajt 10
  bloku LED) i ustawia jego slot jasność/prędkość/kolor (2 bajty przy
  `58 + 2·(hw−1)`). Zapis zmienia wyłącznie bajt efektu i slot nowego efektu,
  z odczytem zwrotnym. `--rgb` dodatkowo podmienia wybrany kolor w palecie
  efektu. **Paleta należy do efektu — zmiana koloru w palecie jest widoczna
  dopiero, gdy ten efekt jest aktywny** (np. `effect spectrum`, potem
  `palette 3 blue 123456`). `effects` tylko listuje efekty i kolory (bez klawiatury).
  Przykład — `effect spectrum` (efekt 3), kolor 2 (`blue`) zamieniony na `#123456`:

  ```bash
  aula-f75-polish-config effect spectrum
  aula-f75-polish-config palette 3 blue 123456
  ```

  `palette 3` bez koloru wypisuje na stderr podpowiedź z tymi poleceniami.
- **Motywy per-key** (`0x86` odczyt / `0x06` zapis): 23 gradientowe motywy z
  `aula-f75-hub` (np. `synthwave`, `cyberpunk`, `dracula`, `matrix`, `ocean`,
  `fire`, `galaxy`, `nord`, `catppuccin`, `gruvbox`, `royal`) liczone z geometrii
  126 klawiszy (80 z podświetleniem). Zastosowanie motywu ustawia efekt `custom`
  (32) w bloku LED (`0x84`/`0x04`, zmieniany tylko bajt 10) i zapisuje 378-bajtową
  tabelę R×126, G×126, B×126, z odczytem zwrotnym. `presets` (lub `preset` bez
  nazwy) tylko listuje motywy i nie wymaga klawiatury. Wszystkie 23 motywy:
  synthwave, cyberpunk, dracula, matrix, sunset, volcano, aurora, miami-vice,
  toxic, rainbow, ocean, fire, forest, sakura, frost, vaporwave, galaxy,
  supernova, nord, tokyo-night, catppuccin, gruvbox, royal (pełne opisy
  wypisuje `presets`).
- `preset --show NAZWA` rysuje w terminalu układ klawiatury (80 podświetlanych
  klawiszy) w kolorach motywu — bez łączenia z klawiaturą i bez zapisu.
- Zmiany świateł nie tworzą kopii w `~/aula-backup/`; przy błędzie odczytu
  zwrotnego skrypt kończy się kodem 1.
- Źródło kodu palet, motywów i geometrii: `aula-f75-hub` (MIT, © 2026 Baki
  Akyol) — patrz `THIRD-PARTY-LICENSES.md`.

## Dodatek: przykładowe wyjście

Stan zgodny z konfiguracją:

```text
$ poetry run aula-f75-polish-config --verify
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```

Przykład zapisu przy dryfie:

```text
$ poetry run aula-f75-polish-config
klawiatura: /dev/hidraw4 (wired)
warstwa 0: klawisz Fn [53] = 0d 00 00 00, F2 [18] = 00 00 00 3b
warstwa 1: 2 (na warstwie Fn) [13] = 07 00 00 06
  -> do zmiany (warstwa 0): klawisz Fn [53] -> 00 40 00 00 (Right Alt), F2 [18] -> 0d 00 00 00 (Fn)
  -> do zmiany (warstwa 1): 2 (na warstwie Fn) [13] -> 00 00 00 3b (F2)
warstwa 0: zapisana i potwierdzona odczytem
warstwa 1: zapisana i potwierdzona odczytem
końcowy stan: OK
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```
