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
docs/                                    # instrukcja PL/EN (Markdown + PDF) i generatory
src/aula_f75_polish_config/__init__.py
src/aula_f75_polish_config/hid.py        # wykrywanie hidraw, ioctl feature reports, KeyGuard
src/aula_f75_polish_config/keymap.py     # strona 512 B: odczyt 0x83 / zapis 0x03, WANTED, dryf
src/aula_f75_polish_config/cli.py        # tryby: apply / --dry-run / --verify / --restore
tests/test_cli.py                        # testy jednostkowe (unittest, bez sprzętu)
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

BSD 3-Clause — szczegóły w pliku [LICENSE](LICENSE).
