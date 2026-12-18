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
    pre = Preformatted(text.strip("\n"), code_style)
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

    story.append(P("This document describes a small, self-contained tool — <b>aula-f75-polish-config</b> — "
                   "that restores my key layout on the AULA F75 keyboard: <b>Right Alt</b> on the "
                   "key to the right of the space bar, <b>Fn</b> on the <b>F2</b> key, and "
                   "<b>F2</b> on <b>Fn+2</b>. The script works over the USB cable (wired mode) and "
                   "needs no third-party Python libraries and no "
                   "<font face='DejaVuMono'>aula-f75-hub</font> project."))

    story.append(P("Configuration at a glance", h1))
    story.append(table(
        ["Layer", "Slot", "Key", "Bytes written", "Function"],
        [
            ["0 (base)", "53", "key right of space bar", "00 40 00 00", "Right Alt (AltGr)"],
            ["0 (base)", "18", "F2", "0d 00 00 00", "Fn"],
            ["1 (Fn)", "13", "2 (on the Fn layer)", "00 00 00 3b", "F2"],
        ],
        [26 * mm, 12 * mm, 42 * mm, 34 * mm, 56 * mm], mono_cols=(1, 3),
    ))

    story.append(P("Quick start", h1))
    story.append(code("""
cd ~/Projekty/aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
"""))
    story.append(Spacer(1, 4))
    story.append(P("If the keyboard already matches the configuration you will see "
                   "<font face='DejaVuMono'>OK — konfiguracja już jest na klawiaturze</font> "
                   "(configuration already on the keyboard) and exit code 0. If there is drift, run "
                   "<font face='DejaVuMono'>poetry run aula-f75-polish-config</font> with no flags.", small))

    story.append(P("1. Requirements", h1))
    story.extend(bullets([
        "<b>USB-C cable</b> with the switch on the back of the keyboard set to <b>wired</b> mode. "
        "The keyboard then enumerates as <font face='DejaVuMono'>258a:010c</font>.",
        "<b>Linux with a udev rule</b> granting the regular user access to the keyboard's "
        "<font face='DejaVuMono'>/dev/hidrawN</font> node (feature report "
        "<font face='DejaVuMono'>0x06</font>).",
        "<b>Python ≥ 3.10</b> and <b>Poetry</b> (or no install at all: "
        "<font face='DejaVuMono'>./apply-config.py</font>).",
        "<b>Zero runtime dependencies</b>: <font face='DejaVuMono'>pyproject.toml</font> declares an "
        "empty <font face='DejaVuMono'>dependencies</font> list; the HID transport uses the "
        "standard library <font face='DejaVuMono'>ioctl</font> interface only.",
    ]))

    story.append(P("2. Installation", h1))
    story.append(code("""
cd ~/Projekty/aula-f75-polish-config
poetry install                      # creates a venv and installs the aula-f75-polish-config command
poetry run aula-f75-polish-config --verify # check without writing
"""))
    story.append(Spacer(1, 3))
    story.append(P("Alternative without installation — run directly from the project tree:", small))
    story.append(code("""
./apply-config.py --verify
"""))

    story.append(P("3. Modes", h1))
    story.append(table(
        ["Command", "What it does", "Exit code"],
        [
            ["aula-f75-polish-config", "reads the state, prints differences, and writes only the layers that differ", "0 = OK, 1 = error"],
            ["aula-f75-polish-config --dry-run", "prints differences but writes nothing", "0"],
            ["aula-f75-polish-config --verify", "writes nothing; checks whether there is drift from the configuration", "0 = match, 1 = drift"],
            ["aula-f75-polish-config --restore", "restores the saved factory pages from ~/aula-backup/", "0 / 1"],
        ],
        [46 * mm, 98 * mm, 26 * mm], mono_cols=(0,),
    ))
    story.append(Spacer(1, 3))
    story.append(P("Every command may also be prefixed with <font face='DejaVuMono'>poetry run</font>. "
                   "The script is idempotent: when everything matches it writes nothing.", small))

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
    story.append(P("<b>Return to the factory state from before the Fn/RAlt swap:</b>", body))
    story.append(code("""
poetry run aula-f75-polish-config --restore
"""))

    story.append(P("5. Write safety", h1))
    story.extend(bullets([
        "The script reads the <b>entire 512-byte page</b> of each layer (0 and 1) and only modifies the bytes of the target slots.",
        "The write goes over the <b>cable</b> as feature report <font face='DejaVuMono'>0x06</font>, command "
        "<font face='DejaVuMono'>0x03</font>, sub = layer, payload 512 bytes.",
        "After every write it performs a <b>full-page read-back</b> and compares byte for byte. On mismatch "
        "the script automatically restores the previous page content.",
        "Before writing, a copy of the page is saved to "
        "<font face='DejaVuMono'>~/aula-backup/keymap-layer{N}-before-autofix-RRRRMMDD-HHMMSS.bin</font>.",
        "The script refuses to work while a key is held down (it waits until all keys are released) so the "
        "firmware does not lose a key-release event.",
        "In <font face='DejaVuMono'>--restore</font> mode the source files are "
        "<font face='DejaVuMono'>~/aula-backup/keymap-layer0-page-original.bin</font> and "
        "<font face='DejaVuMono'>keymap-layer1-page-original.bin</font>.",
    ]))

    story.append(P("6. How it works (protocol summary)", h1))
    story.append(P("Over the cable the keyboard accepts 520-byte Feature reports with ID "
                   "<font face='DejaVuMono'>0x06</font>:", body))
    story.append(code("""
[0]=06  [1]=command  [2]=sub (layer)  [3]=00
[4]=01  [5]=00  [6..7]=payload size (LE)  [8..]=payload

read keymap:  command 0x83, sub = 0|1, payload = 512 B
write keymap: command 0x03, sub = 0|1, payload = 512 B
"""))
    story.append(Spacer(1, 3))
    story.append(P("A keymap page holds 128 slots of 4 bytes: <font face='DejaVuMono'>[type, modifiers, 0, HID usage]</font>. "
                   "Slot 127 is reserved for the trailer <font face='DejaVuMono'>00 00 5a a5</font>. "
                   "In this configuration: Right Alt is bit <font face='DejaVuMono'>0x40</font> in the modifiers byte, "
                   "Fn is type <font face='DejaVuMono'>0x0d</font>, and F2 is usage <font face='DejaVuMono'>0x3b</font>.", body))

    story.append(P("7. Limitations and notes", h1))
    story.extend(bullets([
        "When <b>F2 acts as Fn</b>: <font face='DejaVuMono'>F2+2</font> = F2, <font face='DejaVuMono'>F2+F3</font> = Alt+Tab. "
        "<b>Caution: holding F2+Esc for ~5 s is a factory reset</b> (formerly Fn+Esc).",
        "The old <font face='DejaVuMono'>Fn+2</font> shortcut (Bluetooth slot 2 pairing) is replaced by F2. "
        "<font face='DejaVuMono'>F2+F2</font> still sends “mail” from the Fn layer (consumer 0x18A).",
        "The F1–F12 row is sometimes hard-wired in firmware: if after writing, F2 does not behave like Fn, "
        "the firmware ignores that slot — use <font face='DejaVuMono'>--restore</font>.",
        "The change lives in the keyboard's flash memory and survives unplugging the cable and rebooting the computer.",
        "After a factory reset (in the original state: Fn+Esc for 5 s) simply run "
        "<font face='DejaVuMono'>aula-f75-polish-config</font> again.",
    ]))

    story.append(P("8. Troubleshooting", h1))
    story.append(table(
        ["Symptom / message", "Cause", "What to do"],
        [
            ["brak dostępu do /dev/hidrawN — potrzebna reguła udev (no access to /dev/hidrawN — udev rule needed)", "the user lacks permission on the hidraw node",
             "install the udev rule for 258a:010c (e.g. 70-aula-f75.rules), reload udev, replug the cable"],
            ["nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06) (configuration interface not found)", "cable not connected, wrong mode, or different model",
             "connect the USB-C cable, set the rear switch to wired"],
            ["DRYF: konfiguracja nie zgadza się z docelową (exit 1) (drift)", "keys were changed or a reset happened",
             "run aula-f75-polish-config with no flags"],
            ["wygląda na to, że jakiś klawisz jest wciśnięty (a key appears to be held)", "held key or auto-repeat",
             "release all keys and retry"],
            ["warstwa N: odczyt zwrotny różni się na bajtach … (read-back mismatch)", "firmware did not accept the whole write",
             "the script restores the previous state itself; check the --verify result"],
            ["the key right of the space bar does not act as Right Alt", "different state after a reset or manual change",
             "run aula-f75-polish-config, then --verify"],
        ],
        [58 * mm, 42 * mm, 70 * mm],
    ))

    story.append(P("9. Project files and structure", h1))
    story.append(code("""
~/Projekty/aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point aula-f75-polish-config
├── apply-config.py                    # wrapper: runs the package from src/ without installing
├── README.md
├── README.en.md                       # English README
├── LICENSE                            # BSD 3-Clause
├── docs/
│   ├── build-manual.py                # PDF generator (PL)
│   ├── build-manual-en.py             # PDF generator (EN)
│   ├── aula-f75-polish-config.md             # PL manual (Markdown)
│   ├── aula-f75-polish-config.en.md          # this document (Markdown)
│   ├── aula-f75-polish-config.pdf            # Polish manual (PDF)
│   └── aula-f75-polish-config.en.pdf         # this document (PDF)
└── src/aula_f75_polish_config/
    ├── __init__.py
    ├── hid.py                         # 258a:010c discovery, ioctl feature reports, KeyGuard
    ├── keymap.py                      # 512-byte page: read 0x83, write 0x03, WANTED, drift
    └── cli.py                         # apply / --dry-run / --verify / --restore
"""))
    story.append(Spacer(1, 3))
    story.append(P("Auxiliary data outside the project: <font face='DejaVuMono'>~/aula-backup/</font> — "
                   "page files used by <font face='DejaVuMono'>--restore</font> and "
                   "<font face='DejaVuMono'>before-autofix-*.bin</font> copies.", small))

    story.append(P("Appendix: sample output", h1))
    story.append(code("""
$ poetry run aula-f75-polish-config --verify
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz po prawej spacji [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
"""))
    story.append(Spacer(1, 3))
    story.append(code("""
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
    print("saved:", OUT)


if __name__ == "__main__":
    build()
