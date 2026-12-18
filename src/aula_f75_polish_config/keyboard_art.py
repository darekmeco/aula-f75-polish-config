"""ASCII keyboard preview colored with a per-key theme."""

from __future__ import annotations

from . import layout, presets

BOARD_COLS = 100
_X_MIN, _X_MAX = 30, 630
_ARROWS = {"↑": "^", "↓": "v", "←": "<", "→": ">"}


def _rows() -> list[list[tuple[int, str, str, tuple[int, int, int, int]]]]:
    keys = [(idx, name, label, rect) for idx, name, label, rect in layout.KEYS
            if rect != (0, 0, 0, 0)]
    keys.sort(key=lambda k: k[3][1])
    rows: list[list[tuple[int, str, str, tuple[int, int, int, int]]]] = []
    row_y: int | None = None
    for key in keys:
        y = key[3][1]
        if row_y is None or abs(y - row_y) > 5:
            rows.append([])
            row_y = y
        rows[-1].append(key)
    for row in rows:
        row.sort(key=lambda k: k[3][0])
    return rows


def _paint(text: str, rgb: tuple[int, int, int]) -> str:
    r, g, b = rgb
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    fg = (0, 0, 0) if luminance >= 128 else (255, 255, 255)
    return (f"\x1b[48;2;{r};{g};{b}m"
            f"\x1b[38;2;{fg[0]};{fg[1]};{fg[2]}m{text}\x1b[0m")


def render_keyboard(name: str) -> str:
    """Return the AULA F75 layout as colored ASCII lines for the given theme."""
    preset = presets.PRESET_BY_NAME.get(name)
    if preset is None:
        raise KeyError(name)
    colors = presets.render(preset)
    lines: list[str] = []
    for row in _rows():
        parts: list[str] = []
        col = 0
        for idx, _name, label, (x1, _y1, x2, _y2) in row:
            label = _ARROWS.get(label, label)
            start = round((x1 - _X_MIN) * BOARD_COLS / (_X_MAX - _X_MIN))
            end = round((x2 - _X_MIN) * BOARD_COLS / (_X_MAX - _X_MIN))
            cell_w = max(1, end - start)
            if start > col:
                parts.append(" " * (start - col))
                col = start
            text = label.center(cell_w)[:cell_w]
            parts.append(_paint(text, colors.get(idx, (0, 0, 0))))
            col += cell_w
        lines.append("".join(parts).rstrip())
    return "\n".join(lines)
