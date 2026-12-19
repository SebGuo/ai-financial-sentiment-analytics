"""Generate self-contained figures for the two evidence sources in the case brief."""

import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
INK, RED, BLUE = "#17212d", "#c8102e", "#273a50"


def text(x, y, value, size=16, fill=INK, face="Arial, sans-serif", anchor="start"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{face}" '
        f'font-size="{size}" fill="{fill}">{escape(str(value))}</text>'
    )


def canvas(title, caption, n, right):
    logo = base64.b64encode((ROOT / "assets/upf-bsm.png").read_bytes()).decode()
    h = 235 + n * 48
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" width="1040" height="{h}" viewBox="0 0 1040 {h}">',
        f"<title>{escape(title)}</title><desc>{escape(caption)}</desc>",
        '<rect width="100%" height="100%" fill="#fbfaf6"/>',
        f'<image x="35" y="24" width="155" height="42" xlink:href="data:image/png;base64,{logo}"/>',
        text(
            1004,
            49,
            "UPF / 04     ·     Sebastian Guo     /     2026",
            14,
            INK,
            "monospace",
            "end",
        ),
        '<path d="M35 83 H1005" stroke="#cbcfcf"/>',
        text(35, 126, title, 30, INK, "Georgia, serif"),
        text(35, 156, caption, 15, "#525d69"),
        text(1005, 156, right, 14, RED, "monospace", "end"),
        '<path d="M35 176 H1005" stroke="#17212d"/>',
    ]


def row(parts, i, name, share, value, status, accent, prior=None):
    y = 210 + 48 * i
    shade = RED if accent else BLUE
    parts.extend(
        [
            text(35, y, name),
            f'<rect x="330" y="{y - 13}" width="380" height="14" fill="#e1e4e3"/>',
            f'<rect x="330" y="{y - 13}" width="{380 * float(share):.2f}" height="14" fill="{shade}"/>',
            text(791, y, value, 16, shade, "monospace", "end"),
            text(1005, y, status, 16, shade, "Arial, sans-serif", "end"),
        ]
    )
    if prior is not None:
        x = 330 + 3.8 * prior
        parts.append(
            f'<path d="M{x:.2f} {y - 20} v28" stroke="white" stroke-width="5"/>'
        )
        parts.append(
            f'<path d="M{x:.2f} {y - 20} v28" stroke="{INK}" stroke-width="2"/>'
        )


def save(path, parts):
    path.write_text("\n".join(parts) + "\n</svg>\n", encoding="utf-8")


def feedback(path, title, rows, invalid):
    caption = "Latest negative share by topic. The tick marks the prior baseline, using up to seven days."
    parts = canvas(title, caption, len(rows), f"Invalid replies excluded  {invalid}")
    for i, (brand, topic, share, prior, action) in enumerate(rows):
        label = f"{brand[:16]} · {topic}"
        row(
            parts,
            i,
            label,
            share / 100,
            f"{share:g}%",
            action,
            action == "Review",
            prior,
        )
    save(path, parts)


def models(scores):
    ranked = sorted(scores, key=lambda x: float(x["macro_f1"]), reverse=True)
    parts = canvas(
        "Financial news sentiment",
        "Macro F1 on a 0–1 scale. Scores come from the group presentation.",
        len(ranked),
        "HISTORICAL   /   JUNE 2026",
    )
    for i, item in enumerate(ranked):
        row(
            parts,
            i,
            item["model"],
            item["macro_f1"],
            item["macro_f1"],
            "Accuracy   " + item["accuracy"],
            i == 0,
        )
    save(ROOT / "scores.svg", parts)
