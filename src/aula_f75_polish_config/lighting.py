"""Lighting palettes, LED block and per-key colors over USB (wired).

Protocol and palette logic ported from aula-f75-hub (MIT License,
Copyright (c) 2026 Baki Akyol); see THIRD-PARTY-LICENSES.md.

Wired framing: 520-byte feature report 0x06,
    [0]=06 [1]=command [2]=sub [3]=00 [4]=01 [5]=00 [6..7]=length LE16 [8..]=data
Read = set_feature(request) -> get_feature(); write = set_feature(report),
wait 0.4 s, then read back and compare byte for byte.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from .hid import HEADER_LEN, PAGE_LEN, REPORT_ID, REPORT_LEN, HidError, HidTransport

LIGHT_SETTLE = 0.4  # s: firmware repaints after a lighting write

LED_READ_CMD = 0x84
LED_WRITE_CMD = 0x04
PALETTE_READ_CMD = 0x8A
PALETTE_WRITE_CMD = 0x0A
CUSTOM_READ_CMD = 0x86
CUSTOM_WRITE_CMD = 0x06

LED_LEN = 128
LED_MAGIC = b"\x5a\xa5"
LED_EFFECT_OFFSET = 10
LED_MAGIC_OFFSET = LED_LEN - 2
LED_SLOTS = 34
LED_SLOTS_OFFSET = 58
PAGE_MAGIC_OFFSET = 506  # 5a a5 sits here in the 512-byte palette page

PALETTE_LEN = 490
PALETTE_COUNT = 23
PALETTE_COLORS = 7
MATRIX_LEN = 126
CUSTOM_LEN = MATRIX_LEN * 3

COLORS = ["red", "green", "blue", "yellow", "purple", "cyan", "white", "multi"]
DEFAULT_PALETTE = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0),
                   (255, 0, 255), (0, 255, 255), (255, 255, 255)]


@dataclass(frozen=True)
class Effect:
    hw: int
    name: str
    speed: bool
    color: bool


# Firmware effect numbers observed on a real F75 (from aula-f75-hub).
EFFECTS = [
    Effect(1, "static", False, True),
    Effect(2, "breathing", True, True),
    Effect(3, "spectrum", True, False),
    Effect(4, "ripple-row", True, True),
    Effect(5, "raindrops", True, True),
    Effect(6, "wave", True, True),
    Effect(7, "ripple", True, True),
    Effect(8, "twinkle", True, True),
    Effect(10, "snake", True, True),
    Effect(11, "stream", True, True),
    Effect(12, "reactive", True, True),
    Effect(13, "center-wave", True, True),
    Effect(15, "rainbow-wheel", True, False),
    Effect(16, "waterfall", True, False),
    Effect(17, "center-flash", True, True),
    Effect(32, "custom", False, False),
]
EFFECT_BY_NAME = {e.name: e for e in EFFECTS}
EFFECT_BY_HW = {e.hw: e for e in EFFECTS}
CUSTOM_EFFECT = EFFECT_BY_NAME["custom"].hw


# ---------------------------------------------------------------- palette math
def _palette_offset(hw: int, color: int) -> int:
    if not 0 <= hw < PALETTE_COUNT:
        raise ValueError(f"efekt {hw} nie ma palety (0-{PALETTE_COUNT - 1})")
    if not 0 <= color < PALETTE_COLORS:
        raise ValueError(f"kolor musi być 0-{PALETTE_COLORS - 1} "
                         f"({', '.join(COLORS[:PALETTE_COLORS])})")
    return hw * PALETTE_COLORS * 3 + color * 3


def palette_color(raw: bytes, hw: int, color: int) -> tuple[int, int, int]:
    o = _palette_offset(hw, color)
    return raw[o], raw[o + 1], raw[o + 2]


def set_palette_color(raw: bytes, hw: int, color: int, rgb: tuple[int, int, int]) -> bytes:
    o = _palette_offset(hw, color)
    b = bytearray(raw)
    b[o:o + 3] = bytes(rgb)
    return bytes(b)


def reset_palette(raw: bytes, hw: int) -> bytes:
    for color, rgb in enumerate(DEFAULT_PALETTE):
        raw = set_palette_color(raw, hw, color, rgb)
    return raw


def rgb_hex(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % rgb


def parse_rgb(s: str) -> tuple[int, int, int]:
    s = s.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"kolor musi mieć 6 cyfr hex (np. ff6000): {s!r}")
    try:
        v = int(s, 16)
    except ValueError:
        raise ValueError(f"kolor musi mieć 6 cyfr hex (np. ff6000): {s!r}") from None
    return (v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF


def custom_from_colors(colors: dict[int, tuple[int, int, int]]) -> bytes:
    """{matrix index: (r, g, b)} -> 378 bytes (all R, then all G, then all B)."""
    b = bytearray(CUSTOM_LEN)
    for i, (r, g, bl) in colors.items():
        if not 0 <= i < MATRIX_LEN:
            raise ValueError(f"indeks klawisza {i} poza zakresem 0-{MATRIX_LEN - 1}")
        b[i], b[MATRIX_LEN + i], b[2 * MATRIX_LEN + i] = r, g, bl
    return bytes(b)


# -------------------------------------------------------------- wired transport
def _read_request(cmd: int, sub: int, length: int) -> bytes:
    head = bytes([REPORT_ID, cmd, sub, 0, 0x01, 0]) + length.to_bytes(2, "little")
    return head.ljust(REPORT_LEN, b"\x00")


def wired_get(t: HidTransport, cmd: int, sub: int, ask: int, length: int,
              magic_at: int | None = None, retries: int = 3) -> bytes:
    """Read `length` bytes over the cable; optionally require 5a a5 at magic_at."""
    req = _read_request(cmd, sub, ask)
    last = "brak odpowiedzi"
    for attempt in range(retries):
        t.wait_keys_released()
        t.set_feature(req)
        time.sleep(0.02)
        rep = t.get_feature()
        if (len(rep) >= HEADER_LEN + length and rep[0] == REPORT_ID
                and rep[1] == cmd and rep[2] == sub):
            data = bytes(rep[HEADER_LEN:HEADER_LEN + length])
            if magic_at is None or data[magic_at:magic_at + 2] == LED_MAGIC:
                return data
            last = "brak stopki 5a a5"
        else:
            last = f"nieoczekiwana odpowiedź ({rep[:3].hex(' ')})"
        if attempt + 1 < retries:
            time.sleep(0.1)
    raise HidError(f"odczyt 0x{cmd:02x} po kablu nie powiódł się: {last}")


def wired_put(t: HidTransport, cmd: int, data: bytes, read_back) -> None:
    """Send one wired write, wait, then verify it by reading back."""
    if len(data) > PAGE_LEN:
        raise ValueError("za dużo danych na jeden raport (maks. 512 B)")
    head = bytes([REPORT_ID, cmd, 0, 0, 0x01, 0]) + len(data).to_bytes(2, "little")
    report = (head + data).ljust(REPORT_LEN, b"\x00")
    t.wait_keys_released()
    t.set_feature(report)
    time.sleep(LIGHT_SETTLE)
    try:
        back = read_back()
    except HidError as e:
        raise HidError(f"zapis 0x{cmd:02x} wysłany, ale nie udało się go sprawdzić ({e})") from None
    if back != data:
        raise HidError(f"klawiatura nie zapisała 0x{cmd:02x} (odczyt zwrotny się różni)")


# ---------------------------------------------------------------- lighting ops
def read_led(t: HidTransport) -> bytes:
    return wired_get(t, LED_READ_CMD, 0, LED_LEN, LED_LEN, magic_at=LED_MAGIC_OFFSET)


@dataclass
class EffectSlot:
    brightness: int  # 0-9
    speed: int       # 0-4
    color: int       # 0-7 palette color index (7 = multi)


def effect_slot_offset(hw: int) -> int:
    if not 1 <= hw <= LED_SLOTS:
        raise ValueError(f"efekt musi być 1-{LED_SLOTS}: {hw}")
    return LED_SLOTS_OFFSET + 2 * (hw - 1)


def read_slot(led: bytes, hw: int) -> EffectSlot:
    o = effect_slot_offset(hw)
    return EffectSlot(led[o], led[o + 1] >> 4, led[o + 1] & 0x0F)


def write_slot(led: bytearray, hw: int, slot: EffectSlot) -> None:
    if not (0 <= slot.brightness <= 9 and 0 <= slot.speed <= 4 and 0 <= slot.color <= 7):
        raise ValueError("jasność 0-9, prędkość 0-4, kolor 0-7")
    o = effect_slot_offset(hw)
    led[o] = slot.brightness
    led[o + 1] = (slot.speed << 4) | slot.color


def write_led(t: HidTransport, led: bytes) -> bool:
    """Write the 128-byte LED block, changing only known-safe bytes.

    Only the active-effect byte and the two setting bytes of that effect's
    slot may differ from the block read from the keyboard.
    """
    if len(led) != LED_LEN or led[-2:] != LED_MAGIC:
        raise ValueError("blok LED musi mieć 128 B i stopkę 5a a5")
    current = read_led(t)
    new_hw = led[LED_EFFECT_OFFSET]
    allowed = {LED_EFFECT_OFFSET}
    if 1 <= new_hw <= LED_SLOTS:
        o = effect_slot_offset(new_hw)
        allowed |= {o, o + 1}
    changed = [i for i in range(LED_LEN) if led[i] != current[i]]
    unknown = [i for i in changed if i not in allowed]
    if unknown:
        raise HidError(f"odmowa: zapis zmieniłby nieznane bajty bloku LED {unknown[:20]}")
    if not changed:
        return False
    wired_put(t, LED_WRITE_CMD, led, lambda: read_led(t))
    return True


def set_effect(t: HidTransport, hw: int) -> bool:
    """Switch the active effect; only byte 10 of the LED block is changed."""
    if not 0 <= hw <= 0xFF:
        raise ValueError(f"numer efektu musi być 0-255: {hw}")
    new = bytearray(read_led(t))
    new[LED_EFFECT_OFFSET] = hw
    return write_led(t, bytes(new))


def apply_effect(t: HidTransport, hw: int, brightness: int | None = None,
                 speed: int | None = None, color: int | None = None,
                 rgb: tuple[int, int, int] | None = None) -> EffectSlot:
    """Activate effect `hw` and optionally set its brightness/speed/color.

    With `rgb`, the effect's selected color is replaced in its palette.
    """
    effect_slot_offset(hw)
    if rgb is not None:
        effect = EFFECT_BY_HW.get(hw)
        if effect is None or not effect.color or hw >= PALETTE_COUNT:
            raise ValueError(f"efekt {hw} nie ma ustawienia koloru RGB")
    led = bytearray(read_led(t))
    led[LED_EFFECT_OFFSET] = hw
    slot = read_slot(led, hw)
    if brightness is not None:
        slot.brightness = brightness
    if speed is not None:
        slot.speed = speed
    if color is not None:
        slot.color = color
    if rgb is not None and slot.color >= PALETTE_COLORS:
        slot.color = 0
    write_slot(led, hw, slot)
    if rgb is not None:
        raw = read_palette(t)
        write_palette(t, set_palette_color(raw, hw, slot.color, rgb))
    write_led(t, bytes(led))
    return slot


def read_custom(t: HidTransport) -> bytes:
    return wired_get(t, CUSTOM_READ_CMD, 0, CUSTOM_LEN, CUSTOM_LEN)


def write_custom(t: HidTransport, raw: bytes) -> bool:
    if len(raw) != CUSTOM_LEN:
        raise ValueError(f"tabela per-key musi mieć {CUSTOM_LEN} B, jest {len(raw)}")
    if raw == read_custom(t):
        return False
    wired_put(t, CUSTOM_WRITE_CMD, raw, lambda: read_custom(t))
    return True


def read_palette_page(t: HidTransport) -> bytes:
    return wired_get(t, PALETTE_READ_CMD, 0, PAGE_LEN, PAGE_LEN, magic_at=PAGE_MAGIC_OFFSET)


def read_palette(t: HidTransport) -> bytes:
    return read_palette_page(t)[:PALETTE_LEN]


def write_palette(t: HidTransport, raw: bytes) -> bool:
    """Write the 490 palette bytes, keeping the rest of the page, then commit LED."""
    if len(raw) != PALETTE_LEN:
        raise ValueError(f"palety muszą mieć {PALETTE_LEN} B, jest {len(raw)}")
    page = read_palette_page(t)
    new = raw + page[PALETTE_LEN:]
    if new == page:
        return False
    led = read_led(t)
    wired_put(t, PALETTE_WRITE_CMD, new, lambda: read_palette_page(t))
    wired_put(t, LED_WRITE_CMD, led, lambda: read_led(t))
    return True
