#!/usr/bin/env python3
"""Generates PDF: docs/aula-f75-polish-config.en.pdf — English user manual for aula-f75-polish-config."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "aula-f75-polish-config.en.pdf"
FONTS = Path("/usr/share/fonts/TTF")

pdfmetrics.registerFont(TTFont("DejaVu", str(FONTS / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(FONTS / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", str(FONTS / "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuMono", str(FONTS / "DejaVuSansMono.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuMono-Bold", str(FONTS / "DejaVuSansMono-Bold.ttf")))
registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu-Oblique",
                   boldItalic="DejaVu-Bold")
registerFontFamily("DejaVuMono", normal="DejaVuMono", bold="DejaVuMono-Bold",
                   italic="DejaVuMono", boldItalic="DejaVuMono-Bold")

INK = colors.HexColor("#1D2939")
MUTED = colors.HexColor("#667085")
ACCENT = colors.HexColor("#5B21B6")
ACCENT_LIGHT = colors.HexColor("#F4F0FF")
ACCENT_BORDER = colors.HexColor("#D6CCF5")
CODE_BG = colors.HexColor("#F8FAFC")
CODE_BORDER = colors.HexColor("#D0D5DD")
GRID = colors.HexColor("#D0D5DD")
ROW_ALT = colors.HexColor("#FAFAFC")

PAGE_W, PAGE_H = A4
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 20 * mm, 20 * mm, 22 * mm
CONTENT_W = PAGE_W - 2 * MARGIN_X

body = ParagraphStyle("body", fontName="DejaVu", fontSize=9.5, leading=14, textColor=INK,
                      alignment=TA_LEFT, spaceAfter=5)
small = ParagraphStyle("small", parent=body, fontSize=8, leading=11, textColor=MUTED)
h1 = ParagraphStyle("h1", parent=body, fontName="DejaVu-Bold", fontSize=15, leading=19,
                    textColor=ACCENT, spaceBefore=14, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=body, fontName="DejaVu-Bold", fontSize=10.5, leading=14,
                    textColor=INK, spaceBefore=8, spaceAfter=3)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=12, bulletIndent=2, spaceAfter=3)
code_style = ParagraphStyle("code", fontName="DejaVuMono", fontSize=7.6, leading=10.6, textColor=INK)
cover_title = ParagraphStyle("cover_title", parent=body, fontName="DejaVu-Bold", fontSize=30,
                             leading=34, textColor=colors.white, spaceAfter=4)
cover_sub = ParagraphStyle("cover_sub", parent=body, fontSize=12.5, leading=17,
                           textColor=colors.HexColor("#EDE9FE"), spaceAfter=2)
cover_meta = ParagraphStyle("cover_meta", parent=body, fontSize=8.5, leading=12,
                            textColor=colors.HexColor("#C4B5FD"))
th = ParagraphStyle("th", parent=body, fontName="DejaVu-Bold", fontSize=8.5, leading=11.5,
                    textColor=INK, spaceAfter=0)
td = ParagraphStyle("td", parent=body, fontSize=8.5, leading=11.5, spaceAfter=0)
td_mono = ParagraphStyle("td_mono", parent=td, fontName="DejaVuMono", fontSize=7.8, leading=11)


def P(text, style=body):
    return Paragraph(text, style)


def code(text: str):
    # NBSP keeps runs of spaces aligned in ReportLab's Preformatted
    pre = Preformatted(text.strip("\n").replace(" ", "\u00a0"), code_style)
    t = Table([[pre]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, CODE_BORDER),
        ("LINEBEFORE", (0, 0), (0, -1), 2.2, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def table(header, rows, widths, mono_cols=()):
    data = [[P(c, th) for c in header]]
    for r in rows:
        data.append([P(c, td_mono if i in mono_cols else td) for i, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT_LIGHT),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT_BORDER),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(style))
    return t


def bullets(items):
    return [P(f"•&nbsp;&nbsp;{it}", bullet) for it in items]


def M(text):
    return f"<font face='DejaVuMono'>{text}</font>"


def on_page(canv, doc):
    canv.saveState()
    if doc.page == 1:
        canv.setFillColor(ACCENT)
        canv.rect(0, PAGE_H - 7 * mm, PAGE_W, 7 * mm, stroke=0, fill=1)
        canv.setFillColor(colors.HexColor("#C4B5FD"))
        canv.rect(0, PAGE_H - 8.2 * mm, PAGE_W, 1.2 * mm, stroke=0, fill=1)
    else:
        canv.setFillColor(ACCENT)
        canv.rect(0, PAGE_H - 5 * mm, PAGE_W, 5 * mm, stroke=0, fill=1)
        canv.setFont("DejaVu", 7.5)
        canv.setFillColor(MUTED)
        canv.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 13 * mm, "AULA F75 — keymap configuration")
    canv.setStrokeColor(GRID)
    canv.setLineWidth(0.5)
    canv.line(MARGIN_X, 16 * mm, PAGE_W - MARGIN_X, 16 * mm)
    canv.setFont("DejaVu", 7.5)
    canv.setFillColor(MUTED)
    canv.drawString(MARGIN_X, 11 * mm, "aula-f75-polish-config · user manual")
    canv.drawRightString(PAGE_W - MARGIN_X, 11 * mm, f"page {doc.page}")
    canv.restoreState()


def build():
    story = []

    # ---- cover / header ----
    banner = Table([
        [P("AULA F75", cover_title)],
        [P("Keymap configuration — user manual", cover_sub)],
        [P("aula-f75-polish-config 0.1.0 &nbsp;·&nbsp; USB HID (258a:010c) &nbsp;·&nbsp; 18 December 2026", cover_meta)],
    ], colWidths=[CONTENT_W])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (0, 0), 20),
        ("BOTTOMPADDING", (0, 2), (0, 2), 16),
        ("TOPPADDING", (0, 1), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (0, 1), 2),
    ]))
    story.append(banner)
    story.append(Spacer(1, 10))

    story.append(P(
        "This document describes a small, self-contained tool — <b>aula-f75-polish-config</b> — "
        "that sets my key layout on the AULA F75 keyboard: the factory <b>Fn</b> key (right of the "
        "space bar) acts as <b>Right Alt (AltGr)</b>, the <b>F2</b> key acts as <b>Fn</b>, and "
        "<b>Fn+2</b> (after the change: <b>F2+2</b>) sends <b>F2</b>. The script "
        "works over the USB cable (wired mode) and needs no third-party Python libraries and no "
        f"{M('aula-f75-hub')} project."))

    story.append(P("Configuration at a glance", h1))
    story.append(table(
        ["Layer", "Slot", "Key (physical)", "Factory default", "Bytes written", "After change"],
        [
            ["0 (base)", "53", "Fn — right of the space bar", "Fn", "00 40 00 00", "Right Alt (AltGr)"],
            ["0 (base)", "18", "F2", "F2", "0d 00 00 00", "Fn"],
            ["1 (Fn)", "13", "2", "Bluetooth pairing (slot 2)", "00 00 00 3b", "F2"],
        ],
        [20 * mm, 14 * mm, 32 * mm, 30 * mm, 30 * mm, 44 * mm], mono_cols=(1, 4),
    ))
    story.append(Spacer(1, 4))
    story.append(P("In other words: the physical <b>Fn</b> key (next to the space bar) stops acting as "
                   "Fn and becomes <b>Right Alt (AltGr)</b>, <b>Fn</b> moves to the <b>F2</b> key, and "
                   "<b>F2</b> is sent with <b>F2+2</b> (new Fn + 2).", small))
    story.append(P("Slots are zero-based (0–127); each slot is 4 bytes. The script changes only "
                   "these three entries — the rest of the keymap is left untouched.", small))

    story.append(P("Quick start", h1))
    story.append(code("""
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
"""))
    story.append(Spacer(1, 4))
    story.append(P(
        "If the keyboard already matches the configuration you will see "
        f"{M('OK — konfiguracja już jest na klawiaturze')} and exit code 0. If there is drift, "
        f"run {M('poetry run aula-f75-polish-config')} with no flags.", small))

    story.append(P("1. Requirements", h1))
    story.extend(bullets([
        "<b>Linux</b> — the script uses <font face='DejaVuMono'>hidraw</font> and "
        "<font face='DejaVuMono'>ioctl</font>, so it does not run on Windows or macOS.",
        "<b>Python ≥ 3.10</b>.",
        "<b>USB-C cable</b> with the switch on the back of the keyboard set to <b>wired</b> mode. "
        f"The keyboard enumerates as {M('258a:010c')}.",
        "<b>A udev rule</b> granting the regular user access to the keyboard's "
        f"{M('/dev/hidrawN')} node (feature report {M('0x06')}), e.g. "
        f"{M('70-aula-f75.rules')} from {M('aula-f75-hub/udev/')}. Without it the script reports "
        f"{M('brak dostępu do /dev/hidrawN')} (no access).",
        "<b>Optionally Poetry ≥ 2.0</b> — only to install the "
        f"{M('aula-f75-polish-config')} command.",
        "<b>Zero runtime dependencies</b>: "
        f"{M('pyproject.toml')} declares an empty {M('dependencies')} list; the HID transport uses "
        f"the standard library {M('ioctl')} interface only.",
    ]))

    story.append(P("2. Installation", h1))
    story.append(code("""
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install                             # creates the venv and entry point
poetry run aula-f75-polish-config --verify # check without writing
"""))
    story.append(Spacer(1, 3))
    story.append(P("User-wide installation (command available from any directory):", small))
    story.append(code("""
uv tool install .                      # update: uv tool install . --force
aula-f75-polish-config --verify
"""))
    story.append(Spacer(1, 2))
    story.append(P("Alternative without installation and without Poetry — run directly from the project tree:", small))
    story.append(code("""
./apply-config.py --verify
"""))

    story.append(P("3. Modes", h1))
    story.append(table(
        ["Command", "What it does", "Exit code"],
        [
            ["aula-f75-polish-config", "reads the state, prints differences, and writes only the layers that differ", "0 = OK, 1 = error"],
            ["aula-f75-polish-config --dry-run", "prints differences but writes nothing", "0 = OK, 1 = error"],
            ["aula-f75-polish-config --verify", "writes nothing; checks drift against the configuration", "0 = match, 1 = drift or error"],
            ["aula-f75-polish-config --restore", "writes the pages from page-original.bin files (section 5)", "0 = OK, 1 = error"],
            ["aula-f75-polish-config -h / --help", "full help: modes, subcommands, examples", "0"],
            ["aula-f75-polish-config palette …", "view, set, --reset effect palettes (section 11)", "0 = OK, 1 = error"],
            ["aula-f75-polish-config effect …", "activate effect 1–34, set brightness/speed/color or --rgb (section 11)", "0 = OK, 1 = error"],
            ["aula-f75-polish-config effects", "list lighting effects and colors (no keyboard needed)", "0"],
            ["aula-f75-polish-config preset …", "list or apply a theme; --show = ASCII preview, no write (section 11)", "0 = OK, 1 = error"],
            ["aula-f75-polish-config presets", "list the 23 per-key themes (no keyboard needed)", "0"],
        ],
        [46 * mm, 92 * mm, 32 * mm], mono_cols=(0,),
    ))
    story.append(Spacer(1, 3))
    story.append(P(
        "The <font face='DejaVuMono'>--dry-run</font>, <font face='DejaVuMono'>--verify</font> and "
        "<font face='DejaVuMono'>--restore</font> flags are mutually exclusive. Subcommands have "
        "their own help: <font face='DejaVuMono'>palette -h</font>, "
        "<font face='DejaVuMono'>effect -h</font>, <font face='DejaVuMono'>effects -h</font>, "
        "<font face='DejaVuMono'>preset -h</font>, <font face='DejaVuMono'>presets -h</font>. "
        "Every command may be "
        "prefixed with <font face='DejaVuMono'>poetry run</font>. The script is idempotent: when "
        "everything matches it writes nothing. Before an operation it waits until all keys are "
        "released (up to 5 s).", small))

    story.append(P("4. Common scenarios", h1))
    story.append(P("<b>After an accidental key change or a factory reset</b> — just run:", body))
    story.append(code("""
poetry run aula-f75-polish-config
"""))
    story.append(Spacer(1, 2))
    story.append(P("<b>Check whether the configuration is still on the keyboard</b> (e.g. in a script or cron):", body))
    story.append(code("""
poetry run aula-f75-polish-config --verify || poetry run aula-f75-polish-config
"""))
    story.append(Spacer(1, 2))
    story.append(P("<b>Return to the state from before the Fn/RAlt swap</b> — first make sure you have the "
                   "<font face='DejaVuMono'>page-original.bin</font> files (section 5), then:", body))
    story.append(code("""
poetry run aula-f75-polish-config --restore
"""))

    story.append(P("5. Backup and factory-state restore", h1))
    story.append(P(
        f"<font face='DejaVuMono'>--restore</font> reads two files: "
        f"{M('~/aula-backup/keymap-layer0-page-original.bin')} and "
        f"{M('~/aula-backup/keymap-layer1-page-original.bin')}. Each must be exactly 512 bytes with "
        f"a valid {M('00 00 5a a5')} trailer. <b>The script does not create these files</b> — if they "
        f"are missing it stops with {M('brak pliku przywracania')} (missing restore file) and exit "
        f"code 1; if a file is corrupt it reports {M('nieprawidłowy plik przywracania')} (invalid "
        "restore file). Both files are validated before any write starts.", body))
    story.append(P("It is best to save them <b>before running the script for the first time</b>:", body))
    story.append(code("""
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
            print(f"saved already, skipping: {path}")
            continue
        path.write_bytes(read_page(t, layer))
        print(f"saved: {path}")
finally:
    t.close()
PY
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        "If you already ran the script without that copy, you can recreate the "
        f"{M('page-original.bin')} files from the <b>oldest</b> {M('before-autofix-*.bin')} backups:", body))
    story.append(code("""
cd ~/aula-backup
for n in 0 1; do
  cp "$(ls -tr keymap-layer$n-before-autofix-*.bin | head -1)" \\
     "keymap-layer$n-page-original.bin"
done
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        f"A {M('before-autofix')} copy holds the state <b>before</b> the change, so the oldest copy "
        "matches the state before the first write. Exception: if the first run did not write a given "
        "layer (there was no drift), no copy was made for it — in that case the only reliable source "
        "of the original is the dump taken before the first write.", small))

    story.append(P("6. Write safety", h1))
    story.extend(bullets([
        "The script reads the <b>entire 512-byte page</b> of each layer (0 and 1) and only modifies "
        "the bytes of the target slots.",
        f"The write goes over the <b>cable</b> as feature report {M('0x06')}, command {M('0x03')}, "
        "sub = layer, payload 512 bytes.",
        "After every write it performs a <b>full-page read-back</b> and compares byte for byte. On "
        "mismatch the script automatically restores the previous content (in both write modes every "
        "layer changed by that operation) and exits with code 1. If the rollback itself fails, it "
        f"prints {M('NIE UDAŁO SIĘ PRZYWRÓCIĆ')} (rollback failed) and also exits with code 1.",
        "Before writing, a copy of the page is saved to "
        f"{M('~/aula-backup/keymap-layer{N}-before-autofix-YYYYMMDD-HHMMSS.bin')}. Copies are created "
        "<b>only for layers that are actually written</b> and only in write mode — with "
        f"{M('--dry-run')}, {M('--verify')} and {M('--restore')} nothing is copied.",
        "The script waits until all keys are released (up to 5 s) so the firmware does not lose a "
        "key-release event; after the limit it reports an error.",
        f"In {M('--restore')} mode the source files are "
        f"{M('~/aula-backup/keymap-layer0-page-original.bin')} and "
        f"{M('keymap-layer1-page-original.bin')}; the script does not check whether the keyboard "
        "matches the target configuration.",
    ]))

    story.append(P("7. How it works (protocol summary)", h1))
    story.append(P("Over the cable the keyboard accepts 520-byte Feature reports with ID "
                   "<font face='DejaVuMono'>0x06</font>:", body))
    story.append(code("""
[0]=06  [1]=command  [2]=sub (layer)  [3]=00
[4]=01  [5]=00  [6..7]=payload size (LE)  [8..]=payload

read keymap:  command 0x83, sub = 0|1, payload = 512 B
write keymap: command 0x03, sub = 0|1, payload = 512 B
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        "A keymap page holds 128 slots of 4 bytes: "
        f"{M('[type, modifiers, 0, HID usage]')}. Slot 127 (bytes 508–511) is reserved for the "
        f"trailer {M('00 00 5a a5')}. In this configuration: Right Alt is bit {M('0x40')} in the "
        f"modifiers byte, Fn is type {M('0x0d')}, and F2 is usage {M('0x3b')}.", body))

    story.append(P("8. Limitations and notes", h1))
    story.extend(bullets([
        "When <b>F2 acts as Fn</b>: <font face='DejaVuMono'>F2+2</font> = F2, "
        "<font face='DejaVuMono'>F2+F3</font> = Alt+Tab. <b>Caution: holding F2+Esc for ~5 s is a "
        "factory reset</b> (formerly Fn+Esc).",
        "The old <font face='DejaVuMono'>Fn+2</font> shortcut (Bluetooth slot 2 pairing) is replaced "
        "by F2. <font face='DejaVuMono'>F2+F2</font> still sends “mail” from the Fn layer "
        "(consumer 0x18A).",
        "The F1–F12 row is sometimes hard-wired in firmware: if after writing, F2 does not behave "
        f"like Fn, the firmware ignores that slot — use {M('--restore')}.",
        "The change lives in the keyboard's flash memory and survives unplugging the cable and "
        "rebooting the computer.",
        "After a factory reset (in the original state: Fn+Esc for 5 s) simply run "
        f"{M('aula-f75-polish-config')} again.",
    ]))

    story.append(P("9. Troubleshooting", h1))
    story.append(table(
        ["Symptom / message", "Cause", "What to do"],
        [
            ["brak dostępu do /dev/hidrawN — potrzebna reguła udev (no access — udev rule needed)",
             "the user lacks permission on the hidraw node",
             "install the udev rule for 258a:010c (e.g. 70-aula-f75.rules), reload udev, replug the cable"],
            ["nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06)",
             "cable not connected, wrong mode, or different model",
             "connect the USB-C cable, set the rear switch to wired"],
            ["DRYF: konfiguracja nie zgadza się z docelową (drift)", "keys were changed or a reset happened",
             "run aula-f75-polish-config with no flags"],
            ["wygląda na to, że jakiś klawisz jest wciśnięty (a key appears to be held)",
             "held key or auto-repeat", "release all keys and retry"],
            ["warstwa N: odczyt zwrotny różni się na bajtach … (read-back mismatch)",
             "firmware did not accept the whole write",
             "the script restores the previous state itself; check the --verify result"],
            ["brak pliku przywracania (missing restore file)",
             "~/aula-backup/keymap-layer*-page-original.bin is missing",
             "create the files as described in section 5"],
            ["nieprawidłowy plik przywracania (invalid restore file)",
             "file is not 512 bytes or has a bad 00 00 5a a5 trailer",
             "recreate it from a valid backup (section 5)"],
            ["BŁĄD: nie można utworzyć katalogu kopii … / nie można zapisać kopii …",
             "no space or permissions for ~/aula-backup",
             "fix permissions/space and retry; nothing was written"],
            ["odczyt 0x8a po kablu nie powiódł się / odczyt 0x84 …", "firmware busy or 5a a5 magic missing in reply",
             "wait a moment and retry; check the cable and wired mode"],
            ["klawiatura nie zapisała 0x0a / 0x06 / 0x04", "read-back differs from what was sent",
             "retry; the lighting was not changed"],
            ["błąd: nieznany efekt / kolor / motyw", "typo in a name or number",
             "check effects, palette -h, preset -h, presets"],
            ["efekt ... nie ma ustawienia koloru RGB", "--rgb for an effect without its own color (e.g. spectrum)",
             "use -c (color 0-7) or pick another effect"],
            ["numer efektu musi być 1-34", "bad number in effect", "effects are 1–34; effects lists names"],
            ["the Fn key right of the space bar does not act as Right Alt (AltGr)",
             "different state after a reset or manual change",
             "run aula-f75-polish-config, then --verify"],
        ],
        [58 * mm, 42 * mm, 70 * mm],
    ))

    story.append(P("10. Project files and structure", h1))
    story.append(code("""
aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point
├── poetry.lock
├── apply-config.py                    # wrapper: runs the package from src/ without installing
├── README.md                          # Polish README
├── README.en.md                       # English README
├── THIRD-PARTY-LICENSES.md            # MIT license of code from aula-f75-hub
├── LICENSE                            # BSD 3-Clause
├── docs/
│   ├── build-manual.py                # PDF generator (PL)
│   ├── build-manual-en.py             # PDF generator (EN)
│   ├── aula-f75-polish-config.md             # Polish manual (Markdown)
│   ├── aula-f75-polish-config.en.md          # this document (EN, Markdown)
│   ├── aula-f75-polish-config.pdf            # Polish manual (PDF)
│   └── aula-f75-polish-config.en.pdf         # English manual (PDF)
├── tests/
│   ├── test_cli.py                    # keymap and CLI unit tests (unittest, no hardware)
│   └── test_lighting.py               # palette and theme unit tests (unittest, no hardware)
└── src/aula_f75_polish_config/
    ├── __init__.py
    ├── hid.py                         # 258a:010c discovery, ioctl feature reports, KeyGuard
    ├── keymap.py                      # 512-byte page: read 0x83, write 0x03, WANTED, drift
    ├── layout.py                      # 126-key layout geometry (from aula-f75-hub)
    ├── presets.py                     # 23 per-key themes (from aula-f75-hub)
    ├── lighting.py                    # palettes 0x8A/0x0A, LED 0x84/0x04, per-key 0x86/0x06
    ├── keyboard_art.py                # ASCII keyboard preview (preset --show)
    └── cli.py                         # keymap + effect(s)/palette/preset(s)
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        f"The tests need neither the keyboard nor access to {M('hidraw')}: "
        f"{M('python3 -m unittest discover -s tests')}.", small))
    story.append(P(
        f"Auxiliary data outside the project: {M('~/aula-backup/')} — page files used by "
        f"{M('--restore')} and {M('before-autofix-*.bin')} copies. The script does not create the "
        f"{M('page-original.bin')} files (see section 5).", small))
    story.append(Spacer(1, 2))
    story.append(P("The CLI prints its messages in Polish in both language versions.", small))

    story.append(P("11. Effect palettes and per-key themes", h1))
    story.append(P("The script also handles lighting (wired only, no dependencies):", body))
    story.append(code("""
aula-f75-polish-config palette                    # all 23 effect palettes
aula-f75-polish-config palette static             # one palette (name or 0-22)
aula-f75-polish-config palette static red ff6000  # set a color (name/0-6, RRGGBB)
aula-f75-polish-config palette --reset            # factory colors for all palettes
aula-f75-polish-config palette static --reset     # factory colors for one palette
aula-f75-polish-config effects                    # list lighting effects and colors
aula-f75-polish-config effect spectrum            # activate effect spectrum (3)
aula-f75-polish-config effect 2 -b 7 -s 2 -c blue # brightness 0-9, speed 0-4, color 0-7
aula-f75-polish-config effect static --rgb ff6000 # any color in the effect palette
aula-f75-polish-config presets                    # list the 23 per-key themes
aula-f75-polish-config preset synthwave           # apply a theme
aula-f75-polish-config preset --show royal        # keyboard in ASCII in theme colors (no write)
"""))
    story.append(Spacer(1, 3))
    story.extend(bullets([
        f"<b>Effect palettes</b> ({M('0x8A')} read / {M('0x0A')} write): 23 palettes (index = "
        "effect number, 0–22) of 7 RGB colors each. Factory colors: red, green, blue, yellow, "
        f"purple, cyan, white; changed ones are shown as {M('name=#rrggbb')}. A write sends the "
        "512-byte page with the new 490 palette bytes and the preserved tail (including 5a a5 at "
        "506), verifies it by read-back, then re-sends the unchanged LED block (0x04), also "
        f"verified. {M('--reset')} restores factory colors for all palettes or one selected palette. "
        "Named effects (palette index): 1 static, 2 breathing, 3 spectrum, 4 ripple-row, 5 raindrops, "
        "6 wave, 7 ripple, 8 twinkle, 10 snake, 11 stream, 12 reactive, 13 center-wave, "
        "15 rainbow-wheel, 16 waterfall, 17 center-flash; indices 0, 9, 14, 18–22 are unnamed "
        "firmware effects (hw0, hw9, hw14, hw18–hw22). Effect 32 (custom) has no palette — it uses "
        "the per-key table.",
        f"<b>Effects</b> ({M('0x84')} read / {M('0x04')} write of the LED block): "
        f"{M('effect NAME|NUMBER [-b 0-9] [-s 0-4] [-c color|0-7] [--rgb RRGGBB]')} activates an "
        "effect (1–34, byte 10 of the LED block) and sets its slot's brightness/speed/color (2 bytes "
        "at 58 + 2·(hw−1)). The write changes only the effect byte and the new effect's slot bytes, "
        "verified by read-back. --rgb also replaces the chosen color in that effect's palette. "
        "<b>A palette belongs to an effect — a palette color change is visible only when that effect "
        "is active</b> (e.g. effect spectrum, then palette 3 blue 123456). effects only lists "
        "effects and colors.",
        f"<b>Per-key themes</b> ({M('0x86')} read / {M('0x06')} write): 23 gradient themes from "
        f"{M('aula-f75-hub')} (e.g. synthwave, cyberpunk, dracula, matrix, ocean, fire, galaxy, "
        "nord, catppuccin, gruvbox, royal) computed from the geometry of 126 keys (80 with LEDs). "
        "Applying a theme sets the custom effect (32) in the LED block (0x84/0x04, only byte 10 "
        "changes) and writes the 378-byte table R×126, G×126, B×126, verified by read-back. "
        f"{M('presets')} (or {M('preset')} without a name) only lists themes and needs no keyboard. "
        "All 23 themes: synthwave, cyberpunk, dracula, matrix, sunset, volcano, aurora, miami-vice, "
        "toxic, rainbow, ocean, fire, forest, sakura, frost, vaporwave, galaxy, supernova, nord, "
        "tokyo-night, catppuccin, gruvbox, royal (full descriptions are printed by presets).",
        f"{M('preset --show NAME')} draws the keyboard (80 backlit keys) in the terminal in the "
        "theme colors — no keyboard connection and no write.",
        "Lighting changes do not create ~/aula-backup/ copies; on read-back mismatch the script "
        "exits with code 1.",
        f"Source of the palette, theme and geometry code: {M('aula-f75-hub')} (MIT, © 2026 Baki "
        f"Akyol) — see {M('THIRD-PARTY-LICENSES.md')}.",
    ]))

    story.append(P("Appendix: sample output", h1))
    story.append(code("""
$ poetry run aula-f75-polish-config --verify
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
"""))
    story.append(Spacer(1, 3))
    story.append(P("Effect palette <font face='DejaVuMono'>static</font> after changing <font face='DejaVuMono'>red</font> to <font face='DejaVuMono'>#ff6000</font>:", small))
    story.append(code("""
$ aula-f75-polish-config palette static
static         red=#ff6000  green  blue  yellow  purple  cyan  white
"""))
    story.append(Spacer(1, 3))
    story.append(P("Example write on drift:", small))
    story.append(code("""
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
"""))
    story.append(Spacer(1, 3))
    story.append(P("Theme <font face='DejaVuMono'>royal</font> preview (<font face='DejaVuMono'>preset --show royal</font>; the terminal shows colored 24-bit backgrounds, plain text here):", small))
    story.append(code("""
Motyw: royal — deep purple with gold WASD, arrows, Esc, Enter and Space
Esc           F1    F2     F3    F4      F5    F6    F7      F8      F9    F10   F11    F12
 `      1     2      3     4     5      6     7      8     9     0      -     =     Backspace   Del
   Tab     Q     W      E     R      T     Y     U     I      O     P      [     ]       \\      PgUp
   Caps      A     S     D      F     G      H     J     K      L     ;     '        Enter      PgDn
   Shift       Z      X     C      V     B      N     M     ,      .     /       Shift     ^    End
  Ctrl   Win    Alt                     Space                     Fn     Ctrl       <      v     >
"""))

    doc = BaseDocTemplate(str(OUT), pagesize=A4,
                          leftMargin=MARGIN_X, rightMargin=MARGIN_X,
                          topMargin=MARGIN_TOP, bottomMargin=MARGIN_BOTTOM,
                          title="AULA F75 — keymap configuration. User manual",
                          author="dmecinski", subject="aula-f75-polish-config — user manual (EN)")
    frame = Frame(MARGIN_X, MARGIN_BOTTOM, CONTENT_W, PAGE_H - MARGIN_TOP - MARGIN_BOTTOM,
                  id="main", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=on_page)])
    doc.build(story)
    print("zapisano:", OUT)


if __name__ == "__main__":
    build()
