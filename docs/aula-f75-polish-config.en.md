# AULA F75 — keymap configuration. User manual

`aula-f75-polish-config 0.1.0` · USB HID (`258a:010c`) · 18 December 2026

This document describes a small, self-contained tool — **aula-f75-polish-config** — that
restores my key layout on the AULA F75 keyboard: **Right Alt** on the key to the
right of the space bar, **Fn** on the **F2** key, and **F2** on **Fn+2**. The
script works over the USB cable (wired mode) and needs no third-party Python
libraries and no `aula-f75-hub` project.

## Configuration at a glance

| Layer | Slot | Key | Bytes written | Function |
|---|---|---|---|---|
| 0 (base) | 53 | key right of space bar | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 (on the Fn layer) | `00 00 00 3b` | F2 |

## Quick start

```bash
cd ~/Projekty/aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

If the keyboard already matches the configuration you will see
`OK — konfiguracja już jest na klawiaturze` (configuration already on the
keyboard) and exit code 0. If there is drift, run
`poetry run aula-f75-polish-config` with no flags.

## 1. Requirements

- **USB-C cable** with the switch on the back of the keyboard set to **wired**
  mode. The keyboard enumerates as `258a:010c`.
- **Linux with a udev rule** granting the regular user access to the keyboard's
  `/dev/hidrawN` node (feature report `0x06`).
- **Python ≥ 3.10** and **Poetry** (or no install at all: `./apply-config.py`).
- **Zero runtime dependencies**: `pyproject.toml` declares an empty
  `dependencies` list; the HID transport uses the standard library `ioctl`
  interface only.

## 2. Installation

```bash
cd ~/Projekty/aula-f75-polish-config
poetry install                      # creates a venv and installs the aula-f75-polish-config command
poetry run aula-f75-polish-config --verify # check without writing
```

Alternative without installation — run directly from the project tree:

```bash
./apply-config.py --verify
```

## 3. Modes

| Command | What it does | Exit code |
|---|---|---|
| `aula-f75-polish-config` | reads the state, prints differences, and writes only the layers that differ | 0 = OK, 1 = error |
| `aula-f75-polish-config --dry-run` | prints differences but writes nothing | 0 |
| `aula-f75-polish-config --verify` | writes nothing; checks whether there is drift from the configuration | 0 = match, 1 = drift |
| `aula-f75-polish-config --restore` | restores the saved factory pages from `~/aula-backup/` | 0 / 1 |

Every command may also be prefixed with `poetry run`. The script is idempotent:
when everything matches it writes nothing.

## 4. Common scenarios

**After an accidental key change or a factory reset** — just run:

```bash
poetry run aula-f75-polish-config
```

**Check whether the configuration is still on the keyboard** (e.g. in a script or cron):

```bash
poetry run aula-f75-polish-config --verify || poetry run aula-f75-polish-config
```

**Return to the factory state from before the Fn/RAlt swap:**

```bash
poetry run aula-f75-polish-config --restore
```

## 5. Write safety

- The script reads the **entire 512-byte page** of each layer (0 and 1) and only
  modifies the bytes of the target slots.
- The write goes over the **cable** as feature report `0x06`, command `0x03`,
  sub = layer, payload 512 bytes.
- After every write it performs a **full-page read-back** and compares byte for
  byte. On mismatch the script automatically restores the previous page content.
- Before writing, a copy of the page is saved to
  `~/aula-backup/keymap-layer{N}-before-autofix-RRRRMMDD-HHMMSS.bin`.
- The script refuses to work while a key is held down (it waits until all keys
  are released) so the firmware does not lose a key-release event.
- In `--restore` mode the source files are
  `~/aula-backup/keymap-layer0-page-original.bin` and
  `keymap-layer1-page-original.bin`.

## 6. How it works (protocol summary)

Over the cable the keyboard accepts 520-byte Feature reports with ID `0x06`:

```text
[0]=06  [1]=command  [2]=sub (layer)  [3]=00
[4]=01  [5]=00  [6..7]=payload size (LE)  [8..]=payload

read keymap:  command 0x83, sub = 0|1, payload = 512 B
write keymap: command 0x03, sub = 0|1, payload = 512 B
```

A keymap page holds 128 slots of 4 bytes: `[type, modifiers, 0, HID usage]`.
Slot 127 is reserved for the trailer `00 00 5a a5`. In this configuration:
Right Alt is bit `0x40` in the modifiers byte, Fn is type `0x0d`, and F2 is
usage `0x3b`.

## 7. Limitations and notes

- When **F2 acts as Fn**: `F2+2` = F2, `F2+F3` = Alt+Tab.
  **Caution: holding F2+Esc for ~5 s is a factory reset** (formerly Fn+Esc).
- The old `Fn+2` shortcut (Bluetooth slot 2 pairing) is replaced by F2.
  `F2+F2` still sends “mail” from the Fn layer (consumer `0x18A`).
- The F1–F12 row is sometimes hard-wired in firmware: if after writing, F2 does
  not behave like Fn, the firmware ignores that slot — use `--restore`.
- The change lives in the keyboard's flash memory and survives unplugging the
  cable and rebooting the computer.
- After a factory reset (in the original state: Fn+Esc for 5 s) simply run
  `aula-f75-polish-config` again.

## 8. Troubleshooting

| Symptom / message | Cause | What to do |
|---|---|---|
| `brak dostępu do /dev/hidrawN — potrzebna reguła udev` (no access to /dev/hidrawN — udev rule needed) | the user lacks permission on the hidraw node | install the udev rule for `258a:010c` (e.g. `70-aula-f75.rules`), reload udev, replug the cable |
| `nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06)` (configuration interface not found) | cable not connected, wrong mode, or different model | connect the USB-C cable, set the rear switch to wired |
| `DRYF: konfiguracja nie zgadza się z docelową (exit 1)` (drift) | keys were changed or a reset happened | run `aula-f75-polish-config` with no flags |
| `wygląda na to, że jakiś klawisz jest wciśnięty` (a key appears to be held) | held key or auto-repeat | release all keys and retry |
| `warstwa N: odczyt zwrotny różni się na bajtach …` (read-back mismatch) | firmware did not accept the whole write | the script restores the previous state itself; check the `--verify` result |
| the key right of the space bar does not act as Right Alt | different state after a reset or manual change | run `aula-f75-polish-config`, then `--verify` |

## 9. Project files and structure

```text
~/Projekty/aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point aula-f75-polish-config
├── apply-config.py                    # wrapper: runs the package from src/ without installing
├── README.md
├── README.en.md                       # English README
├── LICENSE                            # BSD 3-Clause
├── docs/
│   ├── build-manual.py                # PDF generator (PL)
│   ├── build-manual-en.py             # PDF generator (EN)
│   ├── aula-f75-polish-config.md             # this document (PL, Markdown)
│   ├── aula-f75-polish-config.en.md          # English version (Markdown)
│   ├── aula-f75-polish-config.pdf            # Polish manual (PDF)
│   └── aula-f75-polish-config.en.pdf         # English manual (PDF)
└── src/aula_f75_polish_config/
    ├── __init__.py
    ├── hid.py                         # 258a:010c discovery, ioctl feature reports, KeyGuard
    ├── keymap.py                      # 512-byte page: read 0x83, write 0x03, WANTED, drift
    └── cli.py                         # apply / --dry-run / --verify / --restore
```

Auxiliary data outside the project: `~/aula-backup/` — page files used by
`--restore` and `before-autofix-*.bin` copies.

## Appendix: sample output

```text
$ poetry run aula-f75-polish-config --verify
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz po prawej spacji [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```

```text
$ poetry run aula-f75-polish-config
klawiatura: /dev/hidraw4 (wired)
warstwa 0: klawisz po prawej spacji [53] = 0d 00 00 00, F2 [18] = 00 00 00 3b
warstwa 1: 2 (na warstwie Fn) [13] = 07 00 00 06
  -> do zmiany (warstwa 0): klawisz po prawej spacji [53] -> 00 40 00 00 (Right Alt), F2 [18] -> 0d 00 00 00 (Fn)
  -> do zmiany (warstwa 1): 2 (na warstwie Fn) [13] -> 00 00 00 3b (F2)
warstwa 0: zapisana i potwierdzona odczytem
warstwa 1: zapisana i potwierdzona odczytem
końcowy stan: OK
warstwa 0: klawisz po prawej spacji [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```
