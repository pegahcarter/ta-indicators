"""Render benchmark results as SVG bar charts for the README and docs/benchmarks.md.

Each row compares one ta_indicators call with the same calculation elsewhere: a bar
for each, scaled to the slowest of the row, the time at the end of each bar, and a
badge with the speed ratio to the fastest of the others. Text widths are estimated, not measured, since
an SVG shown through <img> cannot measure text; labels and badges use a
monospace font so the estimates hold.
"""
from xml.sax.saxutils import escape

THEMES = {
    "light": {
        "background": "#ffffff",
        "border": "#d1d9e0",
        "primary": "#1f2328",
        "secondary": "#59636e",
        "tertiary": "#818b98",
        "other_bar": "rgba(31,35,40,0.16)",
        "faster_bg": "rgba(246,146,32,0.14)",
        "faster_fg": "#b35c00",
        "slower_bg": "rgba(31,35,40,0.07)",
        "slower_fg": "#59636e",
    },
    "dark": {
        "background": "#0d1117",
        "border": "#3d444d",
        "primary": "#f0f6fc",
        "secondary": "#9198a1",
        "tertiary": "#7d8590",
        "other_bar": "rgba(240,246,252,0.18)",
        "faster_bg": "rgba(246,146,32,0.16)",
        "faster_fg": "#f9ad00",
        "slower_bg": "rgba(240,246,252,0.08)",
        "slower_fg": "#9198a1",
    },
}

SANS = ("-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', "
        "Helvetica, Arial, sans-serif")
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
MONO_EM = 0.62  # widest common monospace advance, in em

WIDTH = 760
PAD = 32
ROW_GAP = 22
BAR_H = 12
BAR_GAP = 4
VALUE_ROOM = 72  # space kept after the longer bar for its label


def badge_text(ta_t, other_t):
    ratio = other_t / ta_t
    if 0.95 <= ratio <= 1.05:
        return "about even", False
    faster = ratio > 1
    value = ratio if faster else 1 / ratio
    shown = f"{value:.0f}" if value >= 10 else f"{value:.1f}"
    return f"{shown}× {'faster' if faster else 'slower'}", faster


def render(title, rows, footer, fmt, theme, names=("ta_indicators", "pandas"),
           measure="median time per call"):
    """Return one chart as SVG text.

    rows: (name, description, seconds for each of names).
    names: what each bar times, ta_indicators first. Two are told apart by a legend.
        With more, each bar has its name beside it.
    """
    c = THEMES[theme]
    legend = len(names) == 2
    bar_x = PAD if legend else PAD + max(map(len, names)) * 12 * MONO_EM + 10
    track = WIDTH - PAD - bar_x - VALUE_ROOM
    out = []
    y = PAD

    # Header: dataset pill on the left, legend on the right.
    out.append(
        f'<circle cx="{PAD + 4}" cy="{y + 9}" r="8" fill="#2fb67c" '
        'fill-opacity="0.2"/>'
        f'<circle cx="{PAD + 4}" cy="{y + 9}" r="4" fill="#2fb67c"/>'
        f'<text x="{PAD + 18}" y="{y + 13.5}" font-family="{MONO}" '
        f'font-size="13" fill="{c["secondary"]}">{escape(title)}</text>'
    )
    legend_x = WIDTH - PAD
    keys = zip(reversed(names), (c["other_bar"], "url(#ta)")) if legend else ()
    for label, fill in keys:
        legend_x -= len(label) * 13 * MONO_EM
        out.append(
            f'<text x="{legend_x:.1f}" y="{y + 13.5}" font-family="{MONO}" '
            f'font-size="13" fill="{c["secondary"]}">{label}</text>'
        )
        legend_x -= 18
        out.append(
            f'<rect x="{legend_x:.1f}" y="{y + 4}" width="10" height="10" '
            f'rx="3" fill="{fill}"/>'
        )
        legend_x -= 14
    y += 18 + 26

    for name, description, *times in rows:
        # Row head: label and description, ratio badge on the right.
        label_w = len(name) * 15 * MONO_EM
        out.append(
            f'<text x="{PAD}" y="{y + 15}" font-family="{MONO}" font-size="15" '
            f'font-weight="600" fill="{c["primary"]}">{escape(name)}</text>'
            f'<text x="{PAD + label_w + 10:.1f}" y="{y + 15}" font-family="{SANS}" '
            f'font-size="13" fill="{c["tertiary"]}">{escape(description)}</text>'
        )
        text, faster = badge_text(times[0], min(times[1:]))
        badge_w = len(text) * 13 * MONO_EM + 16
        bx = WIDTH - PAD - badge_w
        bg, fg = (
            (c["faster_bg"], c["faster_fg"]) if faster
            else (c["slower_bg"], c["slower_fg"])
        )
        out.append(
            f'<rect x="{bx:.1f}" y="{y}" width="{badge_w:.1f}" height="20" '
            f'rx="10" fill="{bg}"/>'
            f'<text x="{bx + badge_w / 2:.1f}" y="{y + 14.5}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="13" font-weight="700" '
            f'fill="{fg}">{text}</text>'
        )
        y += 20 + 8

        for i, seconds in enumerate(times):
            fill = "url(#ta)" if i == 0 else c["other_bar"]
            value_fill = c["primary"] if i == 0 else c["tertiary"]
            w = max(track * seconds / max(times), 3)
            if not legend:
                out.append(
                    f'<text x="{PAD}" y="{y + 10}" font-family="{MONO}" font-size="12" '
                    f'fill="{c["primary"] if i == 0 else c["secondary"]}">{names[i]}</text>'
                )
            out.append(
                f'<rect x="{bar_x:g}" y="{y}" width="{w:.1f}" height="{BAR_H}" '
                f'rx="{min(BAR_H, w) / 2:.3g}" fill="{fill}"/>'
                f'<text x="{bar_x + w + 10:.1f}" y="{y + 10}" font-family="{SANS}" '
                f'font-size="12" font-weight="600" fill="{value_fill}">'
                f"{escape(fmt(seconds))}</text>"
            )
            y += BAR_H + BAR_GAP
        y += ROW_GAP - BAR_GAP

    y += 4
    out.append(
        f'<text x="{PAD}" y="{y + 12}" font-family="{SANS}" font-size="12" '
        f'fill="{c["tertiary"]}">{escape(footer)}</text>'
    )
    height = y + 12 + PAD

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{height:.0f}" viewBox="0 0 {WIDTH} {height:.0f}" role="img" '
        f'aria-label="{escape(title)}: {escape(" vs ".join(names))}, {measure}">'
        '<defs><linearGradient id="ta" x1="0" x2="1" y1="0" y2="0">'
        '<stop offset="0" stop-color="#f69220"/>'
        '<stop offset="1" stop-color="#f9ad00"/></linearGradient></defs>'
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1:.0f}" '
        f'rx="20" fill="{c["background"]}" stroke="{c["border"]}"/>'
        + "".join(out)
        + "</svg>\n"
    )
