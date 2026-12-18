# Palety i motywy per-key — plan implementacji

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Przenieść z `aula-f75-hub` palety efektów (23×7 RGB) i 23 motywy per-key do `aula-f75-polish-config`, tylko po kablu, zero zależności.

**Architecture:** nowe moduły `layout.py` (geometria klawiszy), `presets.py` (motywy), `lighting.py` (protokół kabla + matematyka palet/LED/custom) oraz podkomendy `palette`/`preset`/`presets` w `cli.py`; dotychczasowe CLI keymapy bez zmian.

**Tech Stack:** Python ≥ 3.10, stdlib (`fcntl`, `argparse`, `dataclasses`, `math`, `time`), `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-18-lighting-palettes-design.md`

## Global Constraints

- Linux only, kabel `258a:010c`, feature report `0x06`, 520 B; zero zależności runtime.
- Każdy zapis weryfikowany odczytem zwrotnym; błąd = `HidError`, CLI kod 1.
- Paleta: 490 B + zachowany ogon strony 490–511; kolejność zapisu `0x0A` → `0x04` (LED commit).
- Motyw: najpierw LED `0x04` (efekt 32), potem custom `0x06` (378 B, R×126 G×126 B×126).
- Komunikaty CLI po polsku; istniejące tryby keymapy (`--dry-run`, `--verify`, `--restore`, bez flag) bez zmian.
- Kod z `aula-f75-hub` (MIT © 2026 Baki Akyol) z zachowaną atrybucją.

## Review Focus

- Nieznany efekt/kolor/hex → czytelny błąd `błąd: ...` i kod 1, nie traceback.
- Uszkodzona odpowiedź (brak `5a a5`, złe echo) → retry, potem `HidError`, bez zapisu.
- Niezmieniona paleta/tabela → brak zapisu (idempotencja).
- Odczyt zwrotny różny od zapisu → `HidError`, kod 1.
- `--reset` bez efektu resetuje wszystkie 23 palety; z efektem tylko wskazaną.

---

### Task 1: Layout i motywy (czyste dane)

**Files:**
- Create: `src/aula_f75_polish_config/layout.py`
- Create: `src/aula_f75_polish_config/presets.py`
- Test: `tests/test_lighting.py`

**Interfaces:**
- Produces: `layout.MATRIX_LEN`, `layout.KEYS`, `layout.key_index(name) -> int`; `presets.PRESETS`, `presets.PRESET_BY_NAME`, `presets.render(preset) -> dict[int, tuple[int,int,int]]`, `presets.positions(direction) -> dict[int, float]`.

- [ ] **Step 1:** skopiuj z `~/Projekty/aula-f75-hub/aula/keymap.py` listę `KEYS`, `BY_NAME`, `TR_ALIASES`, `key_index` do `layout.py` (nagłówek atrybucji MIT); skopiuj `presets.py` podmieniając `from . import keymap as K` na `from . import layout as K`.
- [ ] **Step 2:** testy: `render(PRESET_BY_NAME["synthwave"])` ma 80 klawiszy, `esc=(255,80,0)`, `w=(255,255,255)`, `pgup=(0,213,255)`; każdy z 23 motywów renderuje 80 klawiszy.
- [ ] **Step 3:** `python3 -m unittest discover -s tests` — nowe testy przechodzą.
- [ ] **Step 4:** commit.

### Task 2: Protokół świateł i palety (`lighting.py`)

**Files:**
- Create: `src/aula_f75_polish_config/lighting.py`
- Test: `tests/test_lighting.py` (fake transport)

**Interfaces:**
- `EFFECTS`, `EFFECT_BY_NAME`, `EFFECT_BY_HW`, `COLORS` (8 nazw), `PALETTE_LEN=490`, `PALETTE_COUNT=23`, `PALETTE_COLORS=7`, `DEFAULT_PALETTE`, `LED_LEN=128`, `CUSTOM_LEN=378`, `MATRIX_LEN=126`.
- `palette_color(raw, hw, color) -> RGB`, `set_palette_color(raw, hw, color, rgb) -> bytes`, `reset_palette(raw, hw) -> bytes`, `parse_rgb(str) -> RGB`, `rgb_hex(RGB) -> str`, `custom_from_colors(colors) -> bytes`.
- `wired_get(t, cmd, sub, ask, length, magic_at=None) -> bytes`, `wired_put(t, cmd, data, read_back) -> None`.
- `read_led(t)`, `set_effect(t, hw) -> bool`, `read_custom(t)`, `write_custom(t, raw) -> bool`, `read_palette_page(t)`, `read_palette(t)`, `write_palette(t, raw) -> bool`.

- [ ] **Step 1:** testy czyste (paleta fabryczna/zmiana/reset, walidacja 23/7, `parse_rgb`/`rgb_hex`, `custom_from_colors` planarny).
- [ ] **Step 2:** fake transport (odczyt `0x84/0x86/0x8A` przez `set_feature`→`get_feature`; zapis `0x04/0x06/0x0A`) + testy: zapis palety wysyła `[0x0A, 0x04]` z zachowanym ogonem strony; brak zapisu przy niezmienionej palecie; brak `5a a5` → `HidError` i zero zapisów; read-back mismatch → `HidError`; `set_effect(32)` zmienia tylko bajt 10; `write_custom` wysyła `0x06` 378 B.
- [ ] **Step 3:** implementacja zgodna z designem (ramy 520 B, `SETTLE=0.4`, 3 próby odczytu z magią); testy przechodzą.
- [ ] **Step 4:** commit.

### Task 3: CLI `palette`, `preset`, `presets`

**Files:**
- Modify: `src/aula_f75_polish_config/cli.py`
- Test: `tests/test_lighting.py`

**Interfaces:**
- `run(argv)` dispatchuje `argv[0] in ("palette", "preset", "presets")`; reszta bez zmian.

- [ ] **Step 1:** testy CLI z podmienionym `cli.HidTransport`: `palette` listuje 23 palety; `palette static red ff6000` zapisuje paletę (0x0A + 0x04); `palette --reset` przywraca fabryczne; `presets` listuje 23 motywy; `preset synthwave` ustawia efekt 32 i zapisuje custom 378 B; nieznany motyw/efekt → kod 1, komunikat `błąd:`.
- [ ] **Step 2:** implementacja parserów i obsługi błędów (`HidError`, `ValueError`, `KeyError` → `błąd: ...`, exit 1); testy przechodzą.
- [ ] **Step 3:** commit.

### Task 4: Dokumentacja, licencja, PDF-y

**Files:**
- Create: `THIRD-PARTY-LICENSES.md` (MIT huba)
- Modify: `README.md`, `README.en.md`, `docs/aula-f75-polish-config.md`, `docs/aula-f75-polish-config.en.md`, `docs/build-manual.py`, `docs/build-manual-en.py`, PDF-y.

- [ ] **Step 1:** opisz `palette`/`preset`/`presets`, 23 palety, 23 motywy, limity (kabel, tylko odczyt/zapis świateł), atrybucję; przebuduj PDF-y.
- [ ] **Step 2:** pełny przebieg: `python3 -m unittest discover -s tests`, `py_compile`, `./apply-config.py --verify` (tylko odczyt), kontrola PDF.
- [ ] **Step 3:** commit i push.
