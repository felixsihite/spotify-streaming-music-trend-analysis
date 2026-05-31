"""Generate premium PNG dashboard screenshots with Pillow."""

from __future__ import annotations

from pathlib import Path
import math
import textwrap

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SCREENSHOT_DIR = PROJECT_ROOT / "tableau" / "dashboard_screenshots"

COLORS = {
    "bg1": (7, 17, 31),
    "bg2": (27, 18, 52),
    "panel": (13, 27, 46),
    "panel2": (17, 35, 58),
    "line": (54, 73, 104),
    "text": (244, 247, 251),
    "muted": (159, 176, 199),
    "cyan": (34, 211, 238),
    "blue": (59, 130, 246),
    "purple": (168, 85, 247),
    "emerald": (52, 211, 153),
    "red": (251, 77, 103),
    "amber": (245, 158, 11),
    "pink": (236, 72, 153),
}
PALETTE = [
    COLORS["cyan"],
    COLORS["purple"],
    COLORS["emerald"],
    COLORS["blue"],
    COLORS["red"],
    COLORS["amber"],
    COLORS["pink"],
    (20, 184, 166),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


F = {
    "eyebrow": font(18, True),
    "title": font(52, True),
    "subtitle": font(24),
    "h2": font(25, True),
    "kpi": font(38, True),
    "body": font(18),
    "small": font(15),
    "tiny": font(13),
}


def fmt_num(value: float) -> str:
    value = float(value)
    if abs(value) >= 1_000_000_000_000:
        return f"{value / 1_000_000_000_000:.2f}T"
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:.0f}"


def gradient_background(width: int, height: int) -> Image.Image:
    left = np.array(COLORS["bg1"], dtype=np.float32)
    right = np.array(COLORS["bg2"], dtype=np.float32)
    x = np.linspace(0, 1, width, dtype=np.float32)
    gradient = (left * (1 - x[:, None]) + right * x[:, None]).astype(np.uint8)
    image = np.repeat(gradient[None, :, :], height, axis=0)
    return Image.fromarray(image, "RGB")


def rounded_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill=None, outline=None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=8, fill=fill or COLORS["panel"], outline=outline or COLORS["line"], width=width)


def draw_wrapped(draw: ImageDraw.ImageDraw, text: str, xy: tuple[int, int], max_width_chars: int, fill, font_obj, line_gap: int = 6) -> int:
    x, y = xy
    for line in textwrap.wrap(text, width=max_width_chars):
        draw.text((x, y), line, fill=fill, font=font_obj)
        y += font_obj.size + line_gap
    return y


def header(draw: ImageDraw.ImageDraw, title: str, subtitle: str) -> None:
    draw.text((60, 44), "EXECUTIVE TABLEAU DASHBOARD BLUEPRINT", fill=COLORS["cyan"], font=F["eyebrow"])
    draw.text((60, 76), title, fill=COLORS["text"], font=F["title"])
    draw_wrapped(draw, subtitle, (62, 144), 86, COLORS["muted"], F["subtitle"], 5)
    filter_x = 1188
    filters = [("Region", "All Markets"), ("Genre", "All Segments"), ("Period", "2023-2024"), ("Platform", "Spotify + YouTube")]
    for i, (label, value) in enumerate(filters):
        x = filter_x + (i % 2) * 176
        y = 58 + (i // 2) * 76
        rounded_panel(draw, (x, y, x + 160, y + 58), fill=(14, 29, 49), outline=(43, 60, 86))
        draw.text((x + 14, y + 10), label.upper(), fill=COLORS["muted"], font=F["tiny"])
        draw.text((x + 14, y + 30), value, fill=COLORS["text"], font=F["small"])
    draw.line((60, 210, 1540, 210), fill=(42, 57, 84), width=2)


def kpi_cards(draw: ImageDraw.ImageDraw, cards: list[tuple[str, str, str, tuple[int, int, int]]]) -> None:
    start_x, y, gap = 60, 238, 18
    card_w, card_h = 356, 126
    for i, (label, value, note, color) in enumerate(cards):
        x = start_x + i * (card_w + gap)
        rounded_panel(draw, (x, y, x + card_w, y + card_h), fill=COLORS["panel2"], outline=(48, 65, 94), width=1)
        draw.rectangle((x, y, x + card_w, y + 4), fill=color)
        draw.text((x + 20, y + 19), label.upper(), fill=COLORS["muted"], font=F["tiny"])
        value_font = font(30, True) if len(value) > 15 else F["kpi"]
        draw.text((x + 20, y + 48), value, fill=COLORS["text"], font=value_font)
        draw.text((x + 20, y + 96), note, fill=COLORS["muted"], font=F["small"])


def line_chart(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], values: list[float], color=COLORS["cyan"], label: str = "Monthly streams") -> None:
    x1, y1, x2, y2 = box
    rounded_panel(draw, box, fill=(10, 24, 42), outline=(43, 60, 86))
    draw.text((x1 + 24, y1 + 20), label, fill=COLORS["text"], font=F["h2"])
    plot = (x1 + 44, y1 + 80, x2 - 30, y2 - 48)
    px1, py1, px2, py2 = plot
    min_v, max_v = min(values), max(values)
    if max_v == min_v:
        max_v += 1
    for i in range(5):
        y = py1 + i * (py2 - py1) / 4
        draw.line((px1, y, px2, y), fill=(31, 48, 72), width=1)
        draw.text((px1 - 4, y - 8), fmt_num(max_v - i * (max_v - min_v) / 4), fill=COLORS["muted"], font=F["tiny"], anchor="ra")
    points = []
    for i, value in enumerate(values):
        x = px1 + i * (px2 - px1) / max(len(values) - 1, 1)
        y = py2 - ((value - min_v) / (max_v - min_v)) * (py2 - py1)
        points.append((x, y))
    draw.line(points, fill=color, width=5, joint="curve")
    for i, point in enumerate(points):
        if i in {0, len(points) - 1} or i % 4 == 0:
            draw.ellipse((point[0] - 5, point[1] - 5, point[0] + 5, point[1] + 5), fill=COLORS["emerald"])


def bar_chart(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], labels: list[str], values: list[float], title: str, max_items: int = 8) -> None:
    x1, y1, x2, y2 = box
    rounded_panel(draw, box, fill=(10, 24, 42), outline=(43, 60, 86))
    draw.text((x1 + 24, y1 + 20), title, fill=COLORS["text"], font=F["h2"])
    labels = labels[:max_items]
    values = values[:max_items]
    max_v = max(values) if values else 1
    top = y1 + 76
    row_h = max(36, int((y2 - top - 24) / max(len(labels), 1)))
    for i, (label, value) in enumerate(zip(labels, values)):
        y = top + i * row_h
        color = PALETTE[i % len(PALETTE)]
        draw.text((x1 + 22, y + 4), str(label)[:28], fill=COLORS["text"], font=F["small"])
        bx = x1 + 240
        bw = int((x2 - bx - 92) * value / max_v)
        draw.rounded_rectangle((bx, y + 4, x2 - 90, y + 25), radius=6, fill=(23, 38, 61))
        draw.rounded_rectangle((bx, y + 4, bx + max(5, bw), y + 25), radius=6, fill=color)
        draw.text((x2 - 26, y + 5), fmt_num(value), fill=COLORS["muted"], font=F["tiny"], anchor="ra")


def donut_chart(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], labels: list[str], values: list[float], title: str) -> None:
    x1, y1, x2, y2 = box
    rounded_panel(draw, box, fill=(10, 24, 42), outline=(43, 60, 86))
    draw.text((x1 + 24, y1 + 20), title, fill=COLORS["text"], font=F["h2"])
    total = sum(values) or 1
    cx, cy, r = x1 + 165, y1 + 210, 112
    start = -90
    for i, value in enumerate(values):
        extent = value / total * 360
        color = PALETTE[i % len(PALETTE)]
        draw.pieslice((cx - r, cy - r, cx + r, cy + r), start, start + extent, fill=color)
        start += extent
    draw.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(10, 24, 42))
    draw.text((cx, cy - 15), fmt_num(total), fill=COLORS["text"], font=font(30, True), anchor="mm")
    draw.text((cx, cy + 22), "streams", fill=COLORS["muted"], font=F["small"], anchor="mm")
    for i, (label, value) in enumerate(zip(labels, values)):
        y = y1 + 82 + i * 31
        draw.rounded_rectangle((x1 + 330, y, x1 + 346, y + 16), radius=4, fill=PALETTE[i % len(PALETTE)])
        draw.text((x1 + 360, y - 1), str(label)[:9], fill=COLORS["text"], font=F["small"])
        draw.text((x2 - 32, y - 1), f"{value / total * 100:.1f}%", fill=COLORS["muted"], font=F["tiny"], anchor="ra")


def heatmap(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], matrix: pd.DataFrame, title: str) -> None:
    x1, y1, x2, y2 = box
    rounded_panel(draw, box, fill=(10, 24, 42), outline=(43, 60, 86))
    draw.text((x1 + 24, y1 + 20), title, fill=COLORS["text"], font=F["h2"])
    label_col = matrix.columns[0]
    data = matrix.set_index(label_col)
    cols = list(data.columns)
    rows = list(data.index)
    values = data.to_numpy(dtype=float)
    max_v = values.max() or 1
    left, top = x1 + 190, y1 + 82
    cell_w = int((x2 - left - 24) / len(cols))
    cell_h = int((y2 - top - 24) / len(rows))
    for c, col in enumerate(cols):
        draw.text((left + c * cell_w + cell_w / 2, top - 22), col[:13], fill=COLORS["muted"], font=F["tiny"], anchor="mm")
    for r, row in enumerate(rows):
        yy = top + r * cell_h
        draw.text((left - 10, yy + cell_h / 2), str(row)[:20], fill=COLORS["text"], font=F["tiny"], anchor="rm")
        for c, col in enumerate(cols):
            value = data.loc[row, col]
            intensity = math.sqrt(value / max_v)
            color = (
                int(20 + 40 * intensity),
                int(92 + 120 * intensity),
                int(130 + 105 * intensity),
            )
            xx = left + c * cell_w
            draw.rounded_rectangle((xx, yy, xx + cell_w - 5, yy + cell_h - 5), radius=5, fill=color)
            draw.text((xx + cell_w / 2 - 2, yy + cell_h / 2), fmt_num(value), fill=COLORS["text"], font=F["tiny"], anchor="mm")


def insight_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str, bullets: list[str]) -> None:
    x1, y1, x2, y2 = box
    rounded_panel(draw, box, fill=(10, 24, 42), outline=(43, 60, 86))
    draw.text((x1 + 24, y1 + 22), title, fill=COLORS["text"], font=F["h2"])
    colors = [COLORS["emerald"], COLORS["purple"], COLORS["red"], COLORS["cyan"]]
    if (x2 - x1) > 900:
        gap = 18
        card_w = int((x2 - x1 - 48 - gap * (len(bullets) - 1)) / len(bullets))
        for i, bullet in enumerate(bullets):
            color = colors[i % len(colors)]
            bx = x1 + 24 + i * (card_w + gap)
            by = y1 + 72
            draw.rounded_rectangle((bx, by, bx + card_w, y2 - 22), radius=8, fill=(14, 29, 49), outline=(43, 60, 86))
            draw.rounded_rectangle((bx, by, bx + 6, y2 - 22), radius=3, fill=color)
            draw_wrapped(draw, bullet, (bx + 20, by + 18), 34, COLORS["muted"], F["small"], 5)
        return

    y = y1 + 72
    for i, bullet in enumerate(bullets):
        color = colors[i % len(colors)]
        draw.rounded_rectangle((x1 + 24, y, x1 + 30, y + 64), radius=3, fill=color)
        y = draw_wrapped(draw, bullet, (x1 + 45, y + 3), 42, COLORS["muted"], F["small"], 5) + 12


def base_image(title: str, subtitle: str, cards: list[tuple[str, str, str, tuple[int, int, int]]]) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = gradient_background(1600, 1000)
    draw = ImageDraw.Draw(img)
    header(draw, title, subtitle)
    kpi_cards(draw, cards)
    return img, draw


def executive_dashboard(df, monthly, genre, artist, regional, listener) -> Image.Image:
    img, draw = base_image(
        "Executive Overview Dashboard",
        "Streaming KPI command center for growth, artist concentration, genre share, and listener engagement.",
        [
            ("Total Streams", fmt_num(df["streams"].sum()), "Full processed catalog", COLORS["cyan"]),
            ("Total Artists", f"{df['artist'].nunique():,}", "Unique artist entities", COLORS["purple"]),
            ("Avg Popularity", f"{df['popularity_score'].mean():.2f}", "Weighted 0-100 score", COLORS["emerald"]),
            ("Top Genre", str(genre.iloc[0]["inferred_genre"])[:18], "Leading stream segment", COLORS["red"]),
        ],
    )
    line_chart(draw, (60, 396, 1010, 710), monthly["monthly_streams"].tolist(), label="Streaming Growth Trends")
    donut_chart(draw, (1032, 396, 1540, 710), genre["inferred_genre"].head(6).tolist(), genre["total_streams"].head(6).tolist(), "Genre Market Share")
    insight_panel(
        draw,
        (60, 734, 1540, 944),
        "Executive Interpretation",
        [
            f"{artist.iloc[0]['artist']} leads stream concentration and should be treated as a catalog traffic anchor.",
            f"{regional.iloc[0]['simulated_region']} is the strongest simulated regional market for campaign localization.",
            f"{listener.iloc[0]['listener_segment']} is the largest listener behavior segment by stream share.",
        ],
    )
    return img


def music_trends_dashboard(df, monthly) -> Image.Image:
    viral = pd.read_csv(PROCESSED_DIR / "viral_tracks_watchlist.csv")
    img, draw = base_image(
        "Music Trend Analysis Dashboard",
        "Trend intelligence for monthly listening patterns, viral songs, and emerging promotion opportunities.",
        [
            ("Viral Tracks", f"{int(df['is_viral_track'].sum()):,}", "Top decile viral index", COLORS["cyan"]),
            ("Peak Month", pd.to_datetime(monthly.sort_values("monthly_streams", ascending=False).iloc[0]["month"]).strftime("%b %Y"), "Highest simulated streams", COLORS["purple"]),
            ("Top Viral", f"{df['viral_index'].max():.1f}", "Highest track signal", COLORS["emerald"]),
            ("Discovery Pool", f"{int(df['is_emerging_opportunity'].sum()):,}", "Emerging opportunities", COLORS["red"]),
        ],
    )
    line_chart(draw, (60, 396, 970, 710), monthly["monthly_streams"].tolist(), label="Monthly Listening Pattern")
    labels = (viral["artist"].str.slice(0, 14) + " - " + viral["track"].str.slice(0, 20)).tolist()
    bar_chart(draw, (994, 396, 1540, 710), labels, viral["viral_index"].tolist(), "Viral Music Watchlist", max_items=6)
    rows = viral.head(5)
    rounded_panel(draw, (60, 734, 1540, 944), fill=(10, 24, 42), outline=(43, 60, 86))
    draw.text((84, 756), "Trending Songs", fill=COLORS["text"], font=F["h2"])
    y = 806
    for row in rows.itertuples():
        draw.text((84, y), str(row.artist)[:24], fill=COLORS["text"], font=F["small"])
        draw.text((390, y), str(row.track)[:38], fill=COLORS["muted"], font=F["small"])
        draw.text((880, y), str(row.inferred_genre)[:22], fill=COLORS["text"], font=F["small"])
        draw.text((1220, y), fmt_num(row.streams), fill=COLORS["cyan"], font=F["small"])
        draw.text((1455, y), f"{row.viral_index:.1f}", fill=COLORS["emerald"], font=F["small"], anchor="ra")
        y += 28
    return img


def artist_genre_dashboard(df, genre, artist, genre_region) -> Image.Image:
    img, draw = base_image(
        "Artist & Genre Intelligence Dashboard",
        "Artist ranking, genre market share, and regional preference intelligence for strategic programming.",
        [
            ("Leading Artist", str(artist.iloc[0]["artist"])[:18], "Highest total streams", COLORS["cyan"]),
            ("Leading Genre", str(genre.iloc[0]["inferred_genre"])[:18], "Highest stream share", COLORS["purple"]),
            ("Genres", f"{df['inferred_genre'].nunique():,}", "Audio-derived segments", COLORS["emerald"]),
            ("Catalog Hits", f"{int(df['is_catalog_hit'].sum()):,}", "Durable tracks", COLORS["red"]),
        ],
    )
    bar_chart(draw, (60, 396, 760, 710), artist["artist"].head(7).tolist(), artist["total_streams"].head(7).tolist(), "Top Artists Ranking", max_items=7)
    donut_chart(draw, (784, 396, 1540, 710), genre["inferred_genre"].head(6).tolist(), genre["total_streams"].head(6).tolist(), "Genre Market Share")
    heatmap(draw, (60, 734, 1540, 944), genre_region, "Regional Genre Preference Matrix")
    return img


def listener_market_dashboard(df, regional, listener, viral) -> Image.Image:
    img, draw = base_image(
        "Listener & Market Intelligence",
        "Regional behavior, audience segments, and viral track opportunities for market strategy.",
        [
            ("Top Region", str(regional.iloc[0]["simulated_region"])[:18], "Simulated leader", COLORS["cyan"]),
            ("Top Segment", "Power Listeners", "Highest stream share", COLORS["purple"]),
            ("Viral Watchlist", f"{len(viral):,}", "Promotion candidates", COLORS["emerald"]),
            ("Avg Engagement", f"{df['engagement_rate'].mean() * 100:.2f}%", "Likes plus comments / views", COLORS["red"]),
        ],
    )
    viral_labels = (viral["artist"].str.slice(0, 16) + " - " + viral["track"].str.slice(0, 26)).tolist()
    bar_chart(draw, (60, 396, 760, 676), regional["simulated_region"].tolist(), regional["total_streams"].tolist(), "Regional Behavior", max_items=6)
    bar_chart(draw, (784, 396, 1540, 676), listener["listener_segment"].tolist(), listener["total_streams"].tolist(), "Listener Segment", max_items=6)
    bar_chart(draw, (60, 700, 1540, 944), viral_labels, viral["viral_index"].tolist(), "Viral Tracks", max_items=7)
    return img


def generate_dashboard_screenshots() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_DIR / "spotify_streaming_master.csv", parse_dates=["simulated_month"])
    monthly = pd.read_csv(PROCESSED_DIR / "monthly_kpi_summary.csv", parse_dates=["month"])
    genre = pd.read_csv(PROCESSED_DIR / "genre_performance_summary.csv")
    artist = pd.read_csv(PROCESSED_DIR / "artist_performance_summary.csv")
    regional = pd.read_csv(PROCESSED_DIR / "regional_streaming_summary.csv")
    listener = pd.read_csv(PROCESSED_DIR / "listener_segment_summary.csv")
    viral = pd.read_csv(PROCESSED_DIR / "viral_tracks_watchlist.csv")

    outputs = {
        "executive_overview.png": executive_dashboard(df, monthly, genre, artist, regional, listener),
        "listener_market_intelligence.png": listener_market_dashboard(df, regional, listener, viral),
    }
    for old_screenshot in SCREENSHOT_DIR.glob("*.png"):
        old_screenshot.unlink()
    for filename, image in outputs.items():
        image.save(SCREENSHOT_DIR / filename, quality=95)


def main() -> None:
    generate_dashboard_screenshots()
    print(f"Dashboard PNG screenshots created in {SCREENSHOT_DIR}")


if __name__ == "__main__":
    main()