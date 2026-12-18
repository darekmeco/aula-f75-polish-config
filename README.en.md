# AULA F75 — my keymap configuration

`aula-f75-polish-config` sets the following on the AULA F75 keyboard over the cable
(`258a:010c`, feature report `0x06`):

| Layer | Slot | Key | Entry | Meaning |
|---|---|---|---|---|
| 0 (base) | 53 | key right of the space bar | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 | `00 00 00 3b` | F2 |

**Zero runtime dependencies** — Python standard library only, using `ioctl`
`HIDIOCSFEATURE`/`HIDIOCGFEATURE` on `/dev/hidrawN`. No `aula-f75-hub` or any
other library is needed.

## Installation (Poetry)

```bash
cd ~/Projekty/aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

`pyproject.toml` declares no dependencies (`dependencies = []`). You can also
run the script without installing: `./apply-config.py`.

Hardware/system requirements: USB cable (wired mode) and a udev rule granting
user access to hidraw `258a:010c` (e.g. `70-aula-f75.rules` from
`aula-f75-hub/udev/`).

## Usage

```bash
poetry run aula-f75-polish-config            # detect drift and write what is needed
poetry run aula-f75-polish-config --dry-run  # show differences, write nothing
poetry run aula-f75-polish-config --verify   # write nothing; exit 1 = drift
poetry run aula-f75-polish-config --restore  # factory state (before Fn/RAlt swap)
```

The script is idempotent. Every write is verified by reading back the full
512-byte page; on mismatch the script restores the previous content itself.
Before writing, page backups go to `~/aula-backup/keymap-layer*-before-autofix-*.bin`.
Files for `--restore`: `~/aula-backup/keymap-layer{0,1}-page-original.bin`.

## Documentation

- [docs/aula-f75-polish-config.en.md](docs/aula-f75-polish-config.en.md) — full English manual (Markdown)
- [docs/aula-f75-polish-config.en.pdf](docs/aula-f75-polish-config.en.pdf) — same as PDF (EN)
- [docs/aula-f75-polish-config.md](docs/aula-f75-polish-config.md) — Polish manual (Markdown)
- [docs/aula-f75-polish-config.pdf](docs/aula-f75-polish-config.pdf) — Polish manual (PDF)

Rebuild PDFs: `python3 docs/build-manual.py` (PL) and
`python3 docs/build-manual-en.py` (EN) — requires system `reportlab` and DejaVu fonts.

## Structure

```
pyproject.toml                    # Poetry, entry point aula-f75-polish-config
apply-config.py                   # wrapper: runs the package from src/ without installing
docs/                             # PL/EN docs in Markdown and PDF + generators
src/aula_f75_polish_config/hid.py        # hidraw discovery, ioctl feature reports, KeyGuard
src/aula_f75_polish_config/keymap.py     # 512-byte page: read 0x83 / write 0x03, WANTED, drift
src/aula_f75_polish_config/cli.py        # modes: apply / --dry-run / --verify / --restore
```

## Notes

- After a factory reset (in the original state: Fn+Esc for 5 s) run plain
  `aula-f75-polish-config` — it will restore the configuration above.
- When F2 acts as Fn: `F2+F3` = Alt+Tab, `F2+2` = F2, and `F2+Esc` (5 s) = factory reset.
- The F1–F12 row is sometimes hard-wired in firmware: if `F2` does not work as Fn,
  the firmware ignores slot 18 and you should use `--restore`.

## License

BSD 3-Clause — see the [LICENSE](LICENSE) file for details.
