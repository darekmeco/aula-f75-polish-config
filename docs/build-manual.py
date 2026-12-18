#!/usr/bin/env python3
"""Generuje PDF: docs/aula-f75-polish-config.pdf — instrukcja użytkowania aula-f75-polish-config."""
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
OUT = HERE / "aula-f75-polish-config.pdf"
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
        canv.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 13 * mm, "AULA F75 — konfiguracja keymapy")
    canv.setStrokeColor(GRID)
    canv.setLineWidth(0.5)
    canv.line(MARGIN_X, 16 * mm, PAGE_W - MARGIN_X, 16 * mm)
    canv.setFont("DejaVu", 7.5)
    canv.setFillColor(MUTED)
    canv.drawString(MARGIN_X, 11 * mm, "aula-f75-polish-config · dokumentacja użytkownika")
    canv.drawRightString(PAGE_W - MARGIN_X, 11 * mm, f"strona {doc.page}")
    canv.restoreState()


def build():
    story = []

    # ---- okładka / nagłówek ----
    banner = Table([
        [P("AULA F75", cover_title)],
        [P("Konfiguracja keymapy — instrukcja obsługi", cover_sub)],
        [P("aula-f75-polish-config 0.1.0 &nbsp;·&nbsp; USB HID (258a:010c) &nbsp;·&nbsp; 18 grudnia 2026", cover_meta)],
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

    story.append(P("Ten dokument opisuje mały, samodzielny zestaw <b>aula-f75-polish-config</b>, który "
                   "przywraca na klawiaturze AULA F75 moją konfigurację klawiszy: <b>Right Alt</b> "
                   "na klawiszu po prawej stronie spacji, <b>Fn</b> pod klawiszem <b>F2</b> oraz "
                   "<b>F2</b> pod <b>Fn+2</b>. Skrypt działa po kablu (tryb wired) i nie wymaga "
                   "żadnych zewnętrznych bibliotek Pythona ani projektu <font face='DejaVuMono'>aula-f75-hub</font>."))

    story.append(P("Konfiguracja w skrócie", h1))
    story.append(table(
        ["Warstwa", "Slot", "Klawisz", "Wpisywane bajty", "Funkcja"],
        [
            ["0 (base)", "53", "klawisz po prawej spacji", "00 40 00 00", "Right Alt (AltGr)"],
            ["0 (base)", "18", "F2", "0d 00 00 00", "Fn"],
            ["1 (Fn)", "13", "2 (na warstwie Fn)", "00 00 00 3b", "F2"],
        ],
        [26 * mm, 12 * mm, 42 * mm, 34 * mm, 56 * mm], mono_cols=(1, 3),
    ))

    story.append(P("Szybki start", h1))
    story.append(code("""
cd ~/Projekty/aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
"""))
    story.append(Spacer(1, 4))
    story.append(P("Jeśli stan już odpowiada konfiguracji, zobaczysz <font face='DejaVuMono'>OK — konfiguracja "
                   "już jest na klawiaturze</font> i kod wyjścia 0. Gdy jest dryf, uruchom "
                   "<font face='DejaVuMono'>poetry run aula-f75-polish-config</font> bez flag.", small))

    story.append(P("1. Wymagania", h1))
    story.extend(bullets([
        "<b>Kabel USB-C</b> i przełącznik z tyłu klawiatury ustawiony na tryb <b>wired</b>. "
        "Klawiatura wylicza się wtedy jako <font face='DejaVuMono'>258a:010c</font>.",
        "<b>Linux z regułą udev</b>, która daje zwykłemu użytkownikowi dostęp do węzła "
        "<font face='DejaVuMono'>/dev/hidrawN</font> klawiatury (feature report <font face='DejaVuMono'>0x06</font>).",
        "<b>Python ≥ 3.10</b> oraz <b>Poetry</b> (albo bez instalacji: <font face='DejaVuMono'>./apply-config.py</font>).",
        "<b>Zero zależności runtime</b>: <font face='DejaVuMono'>pyproject.toml</font> ma pustą listę "
        "<font face='DejaVuMono'>dependencies</font>; transport HID to standardowe <font face='DejaVuMono'>ioctl</font> z biblioteki standardowej.",
    ]))

    story.append(P("2. Instalacja", h1))
    story.append(code("""
cd ~/Projekty/aula-f75-polish-config
poetry install                      # tworzy venv i instaluje polecenie aula-f75-polish-config
poetry run aula-f75-polish-config --verify # sprawdzenie bez zapisu
"""))
    story.append(Spacer(1, 3))
    story.append(P("Alternatywa bez instalacji — uruchomienie bezpośrednio z drzewa projektu:", small))
    story.append(code("""
./apply-config.py --verify
"""))

    story.append(P("3. Tryby działania", h1))
    story.append(table(
        ["Polecenie", "Co robi", "Kod wyjścia"],
        [
            ["aula-f75-polish-config", "czyta stan, wypisuje różnice i zapisuje wyłącznie warstwy, które się różnią", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config --dry-run", "wypisuje różnice, ale niczego nie zapisuje", "0"],
            ["aula-f75-polish-config --verify", "nic nie zapisuje; sprawdza, czy jest dryf względem konfiguracji", "0 = zgodne, 1 = dryf"],
            ["aula-f75-polish-config --restore", "przywraca zapisane strony fabryczne z ~/aula-backup/", "0 / 1"],
        ],
        [46 * mm, 98 * mm, 26 * mm], mono_cols=(0,),
    ))
    story.append(Spacer(1, 3))
    story.append(P("Przed każdą komendą można też podać <font face='DejaVuMono'>poetry run</font>. "
                   "Skrypt jest idempotentny: gdy wszystko się zgadza, nic nie zapisuje.", small))

    story.append(P("4. Typowe scenariusze", h1))
    story.append(P("<b>Po przypadkowej zmianie klawisza lub fabrycznym resecie</b> — po prostu uruchom:", body))
    story.append(code("""
poetry run aula-f75-polish-config
"""))
    story.append(Spacer(1, 2))
    story.append(P("<b>Sprawdzenie, czy konfiguracja nadal jest na klawiaturze</b> (np. w skrypcie, cronie):", body))
    story.append(code("""
poetry run aula-f75-polish-config --verify || poetry run aula-f75-polish-config
"""))
    story.append(Spacer(1, 2))
    story.append(P("<b>Powrót do ustawień fabrycznych sprzed zamiany Fn/RAlt</b>:", body))
    story.append(code("""
poetry run aula-f75-polish-config --restore
"""))

    story.append(P("5. Bezpieczeństwo zapisu", h1))
    story.extend(bullets([
        "Skrypt odczytuje <b>całą stronę 512 B</b> każdej z warstw (0 i 1) i zmienia wyłącznie bajty docelowych slotów.",
        "Zapis idzie po <b>kablu</b> jako feature report <font face='DejaVuMono'>0x06</font>, command <font face='DejaVuMono'>0x03</font>, sub = warstwa, payload 512 B.",
        "Po każdym zapisie robi <b>odczyt zwrotny całej strony</b> i porównuje bajt w bajt. Przy niezgodności "
        "skrypt automatycznie przywraca poprzednią treść strony.",
        "Przed zapisem kopia strony trafia do "
        "<font face='DejaVuMono'>~/aula-backup/keymap-layer{N}-before-autofix-RRRRMMDD-GODZINA.bin</font>.",
        "Skrypt odmawia pracy, gdy klawisz jest wciśnięty (czeka, aż klawisze będą puszczone), "
        "żeby firmware nie zgubił zdarzenia key-release.",
        "W trybie <font face='DejaVuMono'>--restore</font> źródłem są pliki "
        "<font face='DejaVuMono'>~/aula-backup/keymap-layer0-page-original.bin</font> i "
        "<font face='DejaVuMono'>keymap-layer1-page-original.bin</font>.",
    ]))

    story.append(P("6. Jak to działa (skrót protokołu)", h1))
    story.append(P("Klawiatura po kablu przyjmuje 520-bajtowe raporty Feature o identyfikatorze "
                   "<font face='DejaVuMono'>0x06</font>:", body))
    story.append(code("""
[0]=06  [1]=command  [2]=sub (warstwa)  [3]=00
[4]=01  [5]=00  [6..7]=rozmiar payloadu (LE)  [8..]=payload

odczyt keymapy:  command 0x83, sub = 0|1, payload = 512 B
zapis  keymapy:  command 0x03, sub = 0|1, payload = 512 B
"""))
    story.append(Spacer(1, 3))
    story.append(P("Strona keymapy to 128 slotów po 4 bajty: <font face='DejaVuMono'>[typ, modyfikatory, 0, usage HID]</font>. "
                   "Slot 127 jest zarezerwowany na stopkę <font face='DejaVuMono'>00 00 5a a5</font>. "
                   "W tej konfiguracji: Right Alt to bit <font face='DejaVuMono'>0x40</font> w bajcie modyfikatorów, "
                   "Fn to typ <font face='DejaVuMono'>0x0d</font>, a F2 to usage <font face='DejaVuMono'>0x3b</font>.", body))

    story.append(P("7. Ograniczenia i uwagi", h1))
    story.extend(bullets([
        "Gdy <b>F2 działa jako Fn</b>: <font face='DejaVuMono'>F2+2</font> = F2, <font face='DejaVuMono'>F2+F3</font> = Alt+Tab. "
        "<b>Uwaga: F2+Esc przytrzymane ~5 s to fabryczny reset</b> (dawniej Fn+Esc).",
        "Dawny skrót <font face='DejaVuMono'>Fn+2</font> (parowanie Bluetooth slot 2) zastąpiony przez F2. "
        "<font face='DejaVuMono'>F2+F2</font> nadal wysyła „mail” z warstwy Fn (consumer 0x18A).",
        "Rząd F1–F12 bywa w firmware przypięty: jeśli po zapisie F2 nie zachowuje się jak Fn, firmware ignoruje ten slot — "
        "użyj <font face='DejaVuMono'>--restore</font>.",
        "Zmiana siedzi w pamięci klawiatury (flash) i przetrwa odłączenie kabla oraz restart komputera.",
        "Po fabrycznym resecie (w oryginalnym stanie: Fn+Esc 5 s) wystarczy ponownie uruchomić "
        "<font face='DejaVuMono'>aula-f75-polish-config</font>.",
    ]))

    story.append(P("8. Rozwiązywanie problemów", h1))
    story.append(table(
        ["Objaw / komunikat", "Przyczyna", "Co zrobić"],
        [
            ["brak dostępu do /dev/hidrawN — potrzebna reguła udev", "użytkownik nie ma praw do węzła hidraw",
             "zainstaluj regułę udev dla 258a:010c (np. 70-aula-f75.rules), przeładuj udev i podłącz kabel ponownie"],
            ["nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06)", "kabel niepodłączony, zły tryb lub inny model",
             "podłącz kabel USB-C, ustaw przełącznik z tyłu na wired"],
            ["DRYF: konfiguracja nie zgadza się z docelową (exit 1)", "ktoś zmienił klawisze lub zrobił reset",
             "uruchom aula-f75-polish-config bez flag"],
            ["wygląda na to, że jakiś klawisz jest wciśnięty", "trzymany klawisz lub auto-repeat",
             "puść wszystkie klawisze i ponów"],
            ["warstwa N: odczyt zwrotny różni się na bajtach …", "firmware nie przyjął zapisu w całości",
             "skrypt sam przywraca poprzedni stan; sprawdź wynik --verify"],
            ["klawisz po prawej spacji nie działa jako Right Alt", "inny stan po resecie lub ręcznej zmianie",
             "uruchom aula-f75-polish-config, potem --verify"],
        ],
        [58 * mm, 42 * mm, 70 * mm],
    ))

    story.append(P("9. Pliki i struktura projektu", h1))
    story.append(code("""
~/Projekty/aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point aula-f75-polish-config
├── apply-config.py                    # wrapper: uruchamia pakiet z src/ bez instalacji
├── README.md
├── README.en.md                       # English README
├── LICENSE                            # BSD 3-Clause
├── docs/
│   ├── build-manual.py                # generator PDF (PL)
│   ├── build-manual-en.py             # generator PDF (EN)
│   ├── aula-f75-polish-config.md             # ten dokument (PL, Markdown)
│   ├── aula-f75-polish-config.en.md          # wersja angielska (Markdown)
│   ├── aula-f75-polish-config.pdf            # dokumentacja PL (PDF)
│   └── aula-f75-polish-config.en.pdf         # dokumentacja EN (PDF)
└── src/aula_f75_polish_config/
    ├── __init__.py
    ├── hid.py                         # wykrywanie 258a:010c, ioctl feature reports, KeyGuard
    ├── keymap.py                      # strona 512 B: odczyt 0x83, zapis 0x03, WANTED, dryf
    └── cli.py                         # apply / --dry-run / --verify / --restore
"""))
    story.append(Spacer(1, 3))
    story.append(P("Dane pomocnicze poza projektem: <font face='DejaVuMono'>~/aula-backup/</font> — pliki stron "
                   "używane przez <font face='DejaVuMono'>--restore</font> oraz kopie "
                   "<font face='DejaVuMono'>before-autofix-*.bin</font>.", small))

    story.append(P("Dodatek: przykładowe wyjście", h1))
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
                          title="AULA F75 — konfiguracja keymapy. Instrukcja obsługi",
                          author="dmecinski", subject="aula-f75-polish-config — dokumentacja użytkownika")
    frame = Frame(MARGIN_X, MARGIN_BOTTOM, CONTENT_W, PAGE_H - MARGIN_TOP - MARGIN_BOTTOM,
                  id="main", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=on_page)])
    doc.build(story)
    print("zapisano:", OUT)


if __name__ == "__main__":
    build()
