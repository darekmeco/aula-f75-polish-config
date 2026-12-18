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

    story.append(P(
        "Ten dokument opisuje mały, samodzielny zestaw <b>aula-f75-polish-config</b>, który "
        "ustawia na klawiaturze AULA F75 moją konfigurację klawiszy: fabryczny <b>Fn</b> (po prawej "
        "stronie spacji) działa jako <b>Right Alt (AltGr)</b>, klawisz <b>F2</b> działa jako "
        "<b>Fn</b>, a <b>Fn+2</b> (po zmianie <b>F2+2</b>) wysyła <b>F2</b>. "
        "Skrypt działa po kablu (tryb wired) i nie wymaga żadnych zewnętrznych "
        f"bibliotek Pythona ani projektu {M('aula-f75-hub')}."))

    story.append(P("Konfiguracja w skrócie", h1))
    story.append(table(
        ["Warstwa", "Slot", "Klawisz (fizycznie)", "Fabrycznie", "Wpisywane bajty", "Po zmianie"],
        [
            ["0 (base)", "53", "Fn — na prawo od spacji", "Fn", "00 40 00 00", "Right Alt (AltGr)"],
            ["0 (base)", "18", "F2", "F2", "0d 00 00 00", "Fn"],
            ["1 (Fn)", "13", "2", "parowanie Bluetooth (slot 2)", "00 00 00 3b", "F2"],
        ],
        [20 * mm, 14 * mm, 32 * mm, 30 * mm, 30 * mm, 44 * mm], mono_cols=(1, 4),
    ))
    story.append(Spacer(1, 4))
    story.append(P("Czyli: fizyczny klawisz <b>Fn</b> (obok spacji) przestaje być Fn i działa jako "
                   "<b>Right Alt (AltGr)</b>, funkcja <b>Fn</b> przechodzi na klawisz <b>F2</b>, "
                   "a <b>F2</b> wysyłasz kombinacją <b>F2+2</b> (nowy Fn + 2).", small))
    story.append(P("Slot to indeks liczony od zera (0–127); każdy slot ma 4 bajty. Skrypt zmienia "
                   "wyłącznie te trzy wpisy — reszta keymapy zostaje nietknięta.", small))

    story.append(P("Szybki start", h1))
    story.append(code("""
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
"""))
    story.append(Spacer(1, 4))
    story.append(P(
        "Jeśli stan już odpowiada konfiguracji, zobaczysz "
        f"{M('OK — konfiguracja już jest na klawiaturze')} i kod wyjścia 0. Gdy jest dryf, "
        f"uruchom {M('poetry run aula-f75-polish-config')} bez flag.", small))

    story.append(P("1. Wymagania", h1))
    story.extend(bullets([
        "<b>Linux</b> — skrypt korzysta z <font face='DejaVuMono'>hidraw</font> i "
        "<font face='DejaVuMono'>ioctl</font>, więc nie działa na Windows ani macOS.",
        "<b>Python ≥ 3.10</b>.",
        "<b>Kabel USB-C</b> i przełącznik z tyłu klawiatury ustawiony na tryb <b>wired</b>. "
        f"Klawiatura wylicza się wtedy jako {M('258a:010c')}.",
        "<b>Reguła udev</b> dająca zwykłemu użytkownikowi dostęp do węzła "
        f"{M('/dev/hidrawN')} klawiatury (feature report {M('0x06')}), np. "
        f"{M('70-aula-f75.rules')} z projektu {M('aula-f75-hub/udev/')}. Bez niej skrypt "
        f"zgłosi {M('brak dostępu do /dev/hidrawN')}.",
        "<b>Opcjonalnie Poetry ≥ 2.0</b> — tylko do instalacji polecenia "
        f"{M('aula-f75-polish-config')}.",
        "<b>Zero zależności runtime</b>: "
        f"{M('pyproject.toml')} ma pustą listę {M('dependencies')}; transport HID to "
        f"standardowe {M('ioctl')} z biblioteki standardowej.",
    ]))

    story.append(P("2. Instalacja", h1))
    story.append(code("""
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install                             # tworzy venv i entry point
poetry run aula-f75-polish-config --verify # sprawdzenie bez zapisu
"""))
    story.append(Spacer(1, 3))
    story.append(P("Instalacja globalna dla użytkownika (polecenie z każdego katalogu):", small))
    story.append(code("""
uv tool install .                      # aktualizacja: uv tool install . --force
aula-f75-polish-config --verify
"""))
    story.append(Spacer(1, 2))
    story.append(P("Alternatywa bez instalacji i bez Poetry — uruchomienie bezpośrednio z drzewa projektu:", small))
    story.append(code("""
./apply-config.py --verify
"""))

    story.append(P("3. Tryby działania", h1))
    story.append(table(
        ["Polecenie", "Co robi", "Kod wyjścia"],
        [
            ["aula-f75-polish-config", "czyta stan, wypisuje różnice i zapisuje wyłącznie warstwy, które się różnią", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config --dry-run", "wypisuje różnice, ale niczego nie zapisuje", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config --verify", "nic nie zapisuje; sprawdza dryf względem konfiguracji", "0 = zgodne, 1 = dryf lub błąd"],
            ["aula-f75-polish-config --restore", "wgrywa strony z plików page-original.bin (sekcja 5)", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config -h / --help", "pełna pomoc: tryby, podkomendy, przykłady", "0"],
            ["aula-f75-polish-config palette …", "podgląd, ustawianie, --reset palet efektów (sekcja 11)", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config effect …", "włącz efekt 1–34, ustaw jasność/prędkość/kolor lub --rgb (sekcja 11)", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config effects", "lista efektów świetlnych i kolorów (bez klawiatury)", "0"],
            ["aula-f75-polish-config preset …", "lista lub motyw per-key; --show = podgląd ASCII bez zapisu (sekcja 11)", "0 = OK, 1 = błąd"],
            ["aula-f75-polish-config presets", "lista 23 motywów per-key (bez klawiatury)", "0"],
        ],
        [46 * mm, 92 * mm, 32 * mm], mono_cols=(0,),
    ))
    story.append(Spacer(1, 3))
    story.append(P(
        "Flagi <font face='DejaVuMono'>--dry-run</font>, <font face='DejaVuMono'>--verify</font> i "
        "<font face='DejaVuMono'>--restore</font> wykluczają się wzajemnie. Podkomendy mają własną "
        "pomoc: <font face='DejaVuMono'>palette -h</font>, <font face='DejaVuMono'>effect -h</font>, "
        "<font face='DejaVuMono'>effects -h</font>, <font face='DejaVuMono'>preset -h</font>, "
        "<font face='DejaVuMono'>presets -h</font>. Przed każdą komendą można "
        "podać <font face='DejaVuMono'>poetry run</font>. Skrypt jest idempotentny: gdy wszystko się "
        "zgadza, nic nie zapisuje. Przed operacją czeka, aż klawisze będą puszczone (maks. 5 s).", small))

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
    story.append(P("<b>Powrót do ustawień sprzed zamiany Fn/RAlt</b> — najpierw upewnij się, że masz pliki "
                   "<font face='DejaVuMono'>page-original.bin</font> (sekcja 5), potem:", body))
    story.append(code("""
poetry run aula-f75-polish-config --restore
"""))

    story.append(P("5. Kopia zapasowa i powrót do stanu fabrycznego", h1))
    story.append(P(
        f"Tryb {M('--restore')} czyta dwa pliki: "
        f"{M('~/aula-backup/keymap-layer0-page-original.bin')} i "
        f"{M('~/aula-backup/keymap-layer1-page-original.bin')}. Każdy musi mieć dokładnie 512 B "
        f"i poprawną stopkę {M('00 00 5a a5')}. <b>Skrypt nie tworzy tych plików</b> — jeśli ich "
        f"brakuje, kończy się komunikatem {M('brak pliku przywracania')} i kodem 1; jeśli plik jest "
        f"uszkodzony, komunikatem {M('nieprawidłowy plik przywracania')}. Oba pliki są sprawdzane "
        "przed rozpoczęciem zapisu.", body))
    story.append(P("Najlepiej zapisać je <b>przed pierwszym uruchomieniem</b> skryptu:", body))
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
            print(f"istnieje, pomijam: {path}")
            continue
        path.write_bytes(read_page(t, layer))
        print(f"zapisano: {path}")
finally:
    t.close()
PY
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        "Jeśli uruchomiłeś już skrypt bez tej kopii, możesz odtworzyć pliki "
        f"{M('page-original.bin')} z <b>najstarszych</b> kopii {M('before-autofix-*.bin')}:", body))
    story.append(code("""
cd ~/aula-backup
for n in 0 1; do
  cp "$(ls -tr keymap-layer$n-before-autofix-*.bin | head -1)" \\
     "keymap-layer$n-page-original.bin"
done
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        f"Kopia {M('before-autofix')} zawiera stan <b>sprzed</b> zmiany, więc najstarsza kopia "
        "odpowiada stanowi sprzed pierwszego zapisu. Wyjątek: jeśli pierwsze uruchomienie nie "
        "zapisywało danej warstwy (nie było dryfu), kopia dla niej nie powstała — wtedy jedynym "
        "pewnym źródłem oryginału jest zrzut wykonany przed pierwszym zapisem.", small))

    story.append(P("6. Bezpieczeństwo zapisu", h1))
    story.extend(bullets([
        "Skrypt odczytuje <b>całą stronę 512 B</b> każdej z warstw (0 i 1) i zmienia wyłącznie "
        "bajty docelowych slotów.",
        f"Zapis idzie po <b>kablu</b> jako feature report {M('0x06')}, command {M('0x03')}, "
        "sub = warstwa, payload 512 B.",
        "Po każdym zapisie robi <b>odczyt zwrotny całej strony</b> i porównuje bajt w bajt. Przy "
        "niezgodności skrypt automatycznie przywraca poprzednią treść (w obu trybach zapisu wszystkie "
        "warstwy zmienione w danej operacji) i kończy się kodem 1. Gdy samo przywracanie się nie "
        f"powiedzie, wypisuje {M('NIE UDAŁO SIĘ PRZYWRÓCIĆ')} i również kończy się kodem 1.",
        "Przed zapisem kopia strony trafia do "
        f"{M('~/aula-backup/keymap-layer{N}-before-autofix-RRRRMMDD-GODZINA.bin')}. Kopie powstają "
        "<b>tylko dla warstw faktycznie zapisywanych</b> i tylko w trybie zapisu — przy "
        f"{M('--dry-run')}, {M('--verify')} i {M('--restore')} nic nie jest kopiowane.",
        "Skrypt czeka, aż klawisze będą puszczone (maks. 5 s), żeby firmware nie zgubił zdarzenia "
        "key-release; po przekroczeniu limitu zgłasza błąd.",
        f"W trybie {M('--restore')} źródłem są pliki {M('~/aula-backup/keymap-layer0-page-original.bin')} "
        f"i {M('keymap-layer1-page-original.bin')}; skrypt nie sprawdza, czy klawiatura jest zgodna "
        "z konfiguracją docelową.",
    ]))

    story.append(P("7. Jak to działa (skrót protokołu)", h1))
    story.append(P("Klawiatura po kablu przyjmuje 520-bajtowe raporty Feature o identyfikatorze "
                   "<font face='DejaVuMono'>0x06</font>:", body))
    story.append(code("""
[0]=06  [1]=command  [2]=sub (warstwa)  [3]=00
[4]=01  [5]=00  [6..7]=rozmiar payloadu (LE)  [8..]=payload

odczyt keymapy:  command 0x83, sub = 0|1, payload = 512 B
zapis  keymapy:  command 0x03, sub = 0|1, payload = 512 B
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        "Strona keymapy to 128 slotów po 4 bajty: "
        f"{M('[typ, modyfikatory, 0, usage HID]')}. Slot 127 (bajty 508–511) jest zarezerwowany "
        f"na stopkę {M('00 00 5a a5')}. W tej konfiguracji: Right Alt to bit {M('0x40')} w bajcie "
        f"modyfikatorów, Fn to typ {M('0x0d')}, a F2 to usage {M('0x3b')}.", body))

    story.append(P("8. Ograniczenia i uwagi", h1))
    story.extend(bullets([
        "Gdy <b>F2 działa jako Fn</b>: <font face='DejaVuMono'>F2+2</font> = F2, "
        "<font face='DejaVuMono'>F2+F3</font> = Alt+Tab. <b>Uwaga: F2+Esc przytrzymane ~5 s to "
        "fabryczny reset</b> (dawniej Fn+Esc).",
        "Dawny skrót <font face='DejaVuMono'>Fn+2</font> (parowanie Bluetooth slot 2) jest zastąpiony "
        "przez F2. <font face='DejaVuMono'>F2+F2</font> nadal wysyła „mail” z warstwy Fn "
        "(consumer 0x18A).",
        "Rząd F1–F12 bywa w firmware przypięty: jeśli po zapisie F2 nie zachowuje się jak Fn, firmware "
        f"ignoruje ten slot — użyj {M('--restore')}.",
        "Zmiana siedzi w pamięci klawiatury (flash) i przetrwa odłączenie kabla oraz restart komputera.",
        "Po fabrycznym resecie (w oryginalnym stanie: Fn+Esc 5 s) wystarczy ponownie uruchomić "
        f"{M('aula-f75-polish-config')}.",
    ]))

    story.append(P("9. Rozwiązywanie problemów", h1))
    story.append(table(
        ["Objaw / komunikat", "Przyczyna", "Co zrobić"],
        [
            ["brak dostępu do /dev/hidrawN — potrzebna reguła udev", "użytkownik nie ma praw do węzła hidraw",
             "zainstaluj regułę udev dla 258a:010c (np. 70-aula-f75.rules), przeładuj udev i podłącz kabel ponownie"],
            ["nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06)",
             "kabel niepodłączony, zły tryb lub inny model",
             "podłącz kabel USB-C, ustaw przełącznik z tyłu na wired"],
            ["DRYF: konfiguracja nie zgadza się z docelową", "ktoś zmienił klawisze lub zrobił reset",
             "uruchom aula-f75-polish-config bez flag"],
            ["wygląda na to, że jakiś klawisz jest wciśnięty", "trzymany klawisz lub auto-repeat",
             "puść wszystkie klawisze i ponów"],
            ["warstwa N: odczyt zwrotny różni się na bajtach …", "firmware nie przyjął zapisu w całości",
             "skrypt sam przywraca poprzedni stan; sprawdź wynik --verify"],
            ["brak pliku przywracania", "brak ~/aula-backup/keymap-layer*-page-original.bin",
             "utwórz pliki według sekcji 5"],
            ["nieprawidłowy plik przywracania", "plik nie ma 512 B lub złej stopki 00 00 5a a5",
             "odtwórz plik z poprawnej kopii (sekcja 5)"],
            ["BŁĄD: nie można utworzyć katalogu kopii … / nie można zapisać kopii …",
             "brak miejsca lub praw do ~/aula-backup",
             "napraw uprawnienia/miejsce i ponów; nic nie zostało zapisane"],
            ["odczyt 0x8a po kablu nie powiódł się / odczyt 0x84 …", "firmware zajęty lub brak stopki 5a a5 w odpowiedzi",
             "odczekaj chwilę i ponów; sprawdź kabel i tryb wired"],
            ["klawiatura nie zapisała 0x0a / 0x06 / 0x04", "odczyt zwrotny różni się od wysłanego",
             "ponów; oświetlenie nie zostało zmienione"],
            ["błąd: nieznany efekt / kolor / motyw", "literówka w nazwie lub numerze",
             "sprawdź effects, palette -h, preset -h, presets"],
            ["efekt ... nie ma ustawienia koloru RGB", "--rgb dla efektu bez własnego koloru (np. spectrum)",
             "użyj -c (kolor 0-7) albo wybierz inny efekt"],
            ["numer efektu musi być 1-34", "zły numer w effect", "efekty 1–34; nazwy wypisuje effects"],
            ["klawisz Fn po prawej spacji nie działa jako Right Alt (AltGr)", "inny stan po resecie lub ręcznej zmianie",
             "uruchom aula-f75-polish-config, potem --verify"],
        ],
        [58 * mm, 42 * mm, 70 * mm],
    ))

    story.append(P("10. Pliki i struktura projektu", h1))
    story.append(code("""
aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point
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
"""))
    story.append(Spacer(1, 3))
    story.append(P(
        f"Testy nie wymagają klawiatury ani dostępu do {M('hidraw')}: "
        f"{M('python3 -m unittest discover -s tests')}.", small))
    story.append(P(
        f"Dane pomocnicze poza projektem: {M('~/aula-backup/')} — pliki stron używane przez "
        f"{M('--restore')} oraz kopie {M('before-autofix-*.bin')}. Skrypt nie tworzy plików "
        f"{M('page-original.bin')} (patrz sekcja 5).", small))

    story.append(P("11. Palety efektów i motywy per-key", h1))
    story.append(P("Skrypt obsługuje też oświetlenie (tylko po kablu, zero zależności):", body))
    story.append(code("""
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
"""))
    story.append(Spacer(1, 3))
    story.extend(bullets([
        f"<b>Palety efektów</b> ({M('0x8A')} odczyt / {M('0x0A')} zapis): 23 palety (indeks = numer "
        "efektu, 0–22) po 7 kolorów RGB. Fabryczne: red, green, blue, yellow, purple, cyan, white; "
        f"zmienione pokazywane jako {M('nazwa=#rrggbb')}. Zapis wysyła 512-bajtową stronę z nowymi "
        "490 bajtami palet i zachowanym ogonem (w tym 5a a5 na 506), weryfikuje odczytem zwrotnym, "
        f"potem ponownie wysyła niezmieniony blok LED ({M('0x04')}), też weryfikowany. "
        f"{M('--reset')} przywraca fabryczne kolory wszystkich palet albo jednej wskazanej. "
        "Nazwane efekty (indeks palety): 1 static, 2 breathing, 3 spectrum, 4 ripple-row, 5 raindrops, "
        "6 wave, 7 ripple, 8 twinkle, 10 snake, 11 stream, 12 reactive, 13 center-wave, "
        "15 rainbow-wheel, 16 waterfall, 17 center-flash; indeksy 0, 9, 14, 18–22 to efekty firmware "
        "bez nazwy (hw0, hw9, hw14, hw18–hw22). Efekt 32 (custom) nie ma palety — używa tabeli per-key.",
        f"<b>Efekty</b> ({M('0x84')} odczyt / {M('0x04')} zapis bloku LED): "
        f"{M('effect NAZWA|NUMER [-b 0-9] [-s 0-4] [-c kolor|0-7] [--rgb RRGGBB]')} włącza efekt "
        "1–34 (bajt 10 bloku LED) i ustawia jego slot jasność/prędkość/kolor (2 bajty przy "
        "58 + 2·(hw−1)). Zapis zmienia wyłącznie bajt efektu i slot nowego efektu, z odczytem "
        "zwrotnym. --rgb dodatkowo podmienia wybrany kolor w palecie efektu. <b>Paleta należy do "
        "efektu — zmiana koloru w palecie jest widoczna dopiero, gdy ten efekt jest aktywny</b> "
        "(np. effect spectrum, potem palette 3 blue 123456). effects tylko listuje efekty i kolory.",
        f"<b>Motywy per-key</b> ({M('0x86')} odczyt / {M('0x06')} zapis): 23 gradientowe motywy z "
        f"{M('aula-f75-hub')} (np. synthwave, cyberpunk, dracula, matrix, ocean, fire, galaxy, nord, "
        "catppuccin, gruvbox, royal) liczone z geometrii 126 klawiszy (80 z podświetleniem). "
        "Zastosowanie motywu ustawia efekt custom (32) w bloku LED (0x84/0x04, zmieniany tylko bajt "
        "10) i zapisuje 378-bajtową tabelę R×126, G×126, B×126, z odczytem zwrotnym. "
        f"{M('presets')} (lub {M('preset')} bez nazwy) tylko listuje motywy i nie wymaga klawiatury. "
        "Wszystkie 23 motywy: synthwave, cyberpunk, dracula, matrix, sunset, volcano, aurora, "
        "miami-vice, toxic, rainbow, ocean, fire, forest, sakura, frost, vaporwave, galaxy, supernova, "
        "nord, tokyo-night, catppuccin, gruvbox, royal (pełne opisy wypisuje presets).",
        f"{M('preset --show NAZWA')} rysuje w terminalu układ klawiatury (80 podświetlanych "
        "klawiszy) w kolorach motywu — bez łączenia z klawiaturą i bez zapisu.",
        "Zmiany świateł nie tworzą kopii w ~/aula-backup/; przy błędzie odczytu zwrotnego skrypt "
        "kończy się kodem 1.",
        f"Źródło kodu palet, motywów i geometrii: {M('aula-f75-hub')} (MIT, © 2026 Baki Akyol) — "
        f"patrz {M('THIRD-PARTY-LICENSES.md')}.",
    ]))

    story.append(P("Dodatek: przykładowe wyjście", h1))
    story.append(code("""
$ poetry run aula-f75-polish-config --verify
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
"""))
    story.append(Spacer(1, 3))
    story.append(P("Paleta efektu <font face='DejaVuMono'>static</font> po zmianie koloru <font face='DejaVuMono'>red</font> na <font face='DejaVuMono'>#ff6000</font>:", small))
    story.append(code("""
$ aula-f75-polish-config palette static
static         red=#ff6000  green  blue  yellow  purple  cyan  white
"""))
    story.append(Spacer(1, 3))
    story.append(P("Przykład zapisu przy dryfie:", small))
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
    story.append(P("Podgląd motywu <font face='DejaVuMono'>royal</font> (<font face='DejaVuMono'>preset --show royal</font>; w terminalu klawisze są pokolorowane 24-bitowym tłem, tutaj bez kolorów):", small))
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
                          title="AULA F75 — konfiguracja keymapy. Instrukcja obsługi",
                          author="dmecinski", subject="aula-f75-polish-config — dokumentacja użytkownika")
    frame = Frame(MARGIN_X, MARGIN_BOTTOM, CONTENT_W, PAGE_H - MARGIN_TOP - MARGIN_BOTTOM,
                  id="main", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=on_page)])
    doc.build(story)
    print("zapisano:", OUT)


if __name__ == "__main__":
    build()
