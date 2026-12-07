"""
visual.py - turns one recorded Merge Sort step into HTML for the Gradio app.

Colour meanings (also shown in the on-screen legend):
    grey    - stop outside the part of the list being worked on
    blue    - left half of the current split / merge
    purple  - right half of the current split / merge
    green   - stop already placed in its sorted position for this merge
    orange  - the two stops being compared right now (the winner gets a thick border)
    dashed  - empty slot waiting to be filled during a merge
    gold    - final #1 stop (gets the extra shuttle)
"""

import html

GREY = "#cbd5e1"
BLUE = "#60a5fa"
PURPLE = "#c084fc"
GREEN = "#4ade80"
ORANGE = "#fb923c"
GOLD = "#facc15"

BAR_AREA_HEIGHT = 180      # pixels for the tallest bar

# Gradio's dark theme recolours <b> text to near-white, which disappears on our
# white card. This keeps all text inside the visualizer dark and readable.
STYLE = ("<style>.shuttle-viz, .shuttle-viz b, .shuttle-viz strong, .shuttle-viz span, "
         ".shuttle-viz div {color: #0f172a;} .shuttle-viz b, .shuttle-viz strong "
         "{color: #0f172a !important;}</style>")


def _esc(text):
    return html.escape(str(text))


def _bar(name, count, max_count, color, label_top="", dashed=False, rank=None):
    """One vertical bar with its count on top and the stop name below."""
    if dashed:
        return (
            '<div style="display:flex;flex-direction:column;align-items:center;width:64px;">'
            f'<div style="height:{BAR_AREA_HEIGHT + 18}px;display:flex;align-items:flex-end;">'
            '<div style="width:44px;height:40px;border:2px dashed #94a3b8;border-radius:6px;'
            'background:#f8fafc;"></div></div>'
            '<div style="font-size:11px;color:#64748b;margin-top:4px;text-align:center;'
            'height:30px;">(empty slot)</div></div>'
        )
    scale = count / max_count if max_count > 0 else 0
    height = max(4, int(scale * BAR_AREA_HEIGHT))
    rank_html = f'<div style="font-size:10px;color:#475569;">#{rank}</div>' if rank else ""
    return (
        '<div style="display:flex;flex-direction:column;align-items:center;width:64px;">'
        f'<div style="height:{BAR_AREA_HEIGHT + 18}px;display:flex;flex-direction:column;'
        'justify-content:flex-end;align-items:center;">'
        f'<div style="font-size:12px;font-weight:700;color:#0f172a;">{label_top}{count}</div>'
        f'<div style="width:44px;height:{height}px;background:{color};border-radius:6px 6px 0 0;'
        'border:1px solid rgba(0,0,0,0.15);transition:height 0.3s;"></div></div>'
        f'<div style="font-size:11px;color:#0f172a;margin-top:4px;text-align:center;'
        f'height:30px;line-height:1.2;overflow:hidden;">{_esc(name)}</div>{rank_html}</div>'
    )


def _chip(stop, color, highlight=False, winner=False):
    """A small pill used to draw the left / right waiting lines during a merge."""
    border = "3px solid #c2410c" if winner else ("2px solid #ea580c" if highlight else "1px solid #94a3b8")
    bg = ORANGE if highlight else color
    star = " (goes next)" if winner else ""
    return (
        f'<span style="display:inline-block;margin:3px;padding:4px 10px;border-radius:999px;'
        f'background:{bg};border:{border};font-size:13px;color:#0f172a;">'
        f'{_esc(stop[0])} <b>{stop[1]}</b>{star}</span>'
    )


def _legend():
    items = [(GREY, "not in focus"), (BLUE, "left half"), (PURPLE, "right half"),
             (ORANGE, "being compared"), (GREEN, "placed in order"), (GOLD, "busiest (gets shuttle)")]
    parts = []
    for color, label in items:
        parts.append(
            f'<span style="margin-right:12px;font-size:12px;color:#0f172a;">'
            f'<span style="display:inline-block;width:12px;height:12px;background:{color};'
            f'border-radius:3px;vertical-align:middle;margin-right:4px;"></span>{label}</span>'
        )
    return '<div style="margin-bottom:8px;">' + "".join(parts) + "</div>"


def render_step(step, step_index, total_steps, busiest_first=True):
    """Build the HTML for one animation frame."""
    arr = step["array"]
    kind = step["kind"]
    lo, hi, mid, k = step["lo"], step["hi"], step["mid"], step["k"]

    # Largest count -> scale every bar relative to it (handles all-zero lists too).
    max_count = 0
    for _name, count in arr:
        if count > max_count:
            max_count = count

    bars = []
    pos = 0
    for name, count in arr:
        color = GREY
        dashed = False
        rank = None
        in_range = lo is not None and hi is not None and lo <= pos <= hi

        if kind == "start":
            color = BLUE
        elif kind == "split" and in_range:
            color = BLUE if pos <= mid else PURPLE
        elif (kind == "compare" or kind == "drain") and in_range:
            # Slots before k already hold merged stops; slots from k onward are open.
            if pos < k:
                color = GREEN
            else:
                dashed = True
        elif kind == "merged" and in_range:
            color = GREEN
        elif kind == "done":
            color = GREEN
            rank = pos + 1
            if pos == 0 and busiest_first and count > 0:
                color = GOLD
        bars.append(_bar(name, count, max_count, color, dashed=dashed, rank=rank,
                         label_top=""))
        pos += 1

    # Waiting lines (only shown while merging)
    queues_html = ""
    if kind == "compare" or kind == "drain":
        left_chips = []
        idx = 0
        for stop in step["left"]:
            front = idx == 0 and kind == "compare"
            left_chips.append(_chip(stop, BLUE, highlight=front, winner=front and step["compare"] == "left"))
            idx += 1
        right_chips = []
        idx = 0
        for stop in step["right"]:
            front = idx == 0 and kind == "compare"
            right_chips.append(_chip(stop, PURPLE, highlight=front, winner=front and step["compare"] == "right"))
            idx += 1
        empty = '<span style="color:#64748b;font-size:13px;">(empty)</span>'
        queues_html = (
            '<div style="margin-top:10px;padding:8px 10px;background:#f1f5f9;border-radius:8px;">'
            '<div style="font-size:13px;color:#0f172a;"><b>Left group (sorted):</b> '
            + ("".join(left_chips) or empty) + "</div>"
            '<div style="font-size:13px;color:#0f172a;margin-top:4px;"><b>Right group (sorted):</b> '
            + ("".join(right_chips) or empty) + "</div>"
            '<div style="font-size:11px;color:#475569;margin-top:4px;">Only the FRONT of each group '
            "is ever compared (orange). The winner (marked 'goes next') moves into the next empty slot above.</div></div>"
        )

    header = (
        f'<div style="font-size:14px;font-weight:700;color:#0f172a;margin-bottom:6px;">'
        f'Step {step_index + 1} of {total_steps} · {_esc(kind.upper())} · '
        f'comparisons so far: {step["comparisons"]}</div>'
    )
    return (
        STYLE + '<div class="shuttle-viz" style="background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;padding:14px;'
        'font-family:system-ui,sans-serif;">'
        + header + _legend()
        + '<div style="display:flex;gap:6px;align-items:flex-start;overflow-x:auto;padding-bottom:6px;">'
        + "".join(bars) + "</div>"
        + queues_html
        + f'<div style="margin-top:10px;font-size:14px;color:#0f172a;">{step["message"]}</div>'
        + "</div>"
    )


def placeholder_html():
    return (
        STYLE + '<div class="shuttle-viz" style="background:#ffffff;border:1px dashed #94a3b8;border-radius:12px;padding:30px;'
        'text-align:center;color:#475569;font-family:system-ui,sans-serif;">'
        "Enter your stops (or click <b>Random stops</b>) and press <b>Sort &amp; visualize</b> "
        "to start the simulation.</div>"
    )
