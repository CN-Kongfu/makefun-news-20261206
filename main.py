"""离线绘制 2026 年 12 月 6 日的世界新闻头版。"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
from contextlib import contextmanager
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import zipfile


ROOT = Path(__file__).resolve().parent
OUTPUT = Path("/output")
WHEEL = "pillow-12.0.0-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl"
WHEEL_SHA = "f4f1231b7dec408e8670264ce63e9c71409d9583dd21d32c163e25213ee2a344"
SCALE = 3
PAPER = "#F4F0E7"
INK = "#172B32"
QUIET = "#53616A"
RULE = "#B8BDB7"
RED = "#A93429"


@contextmanager
def pillow_runtime():
    """系统未装 Pillow 时，在唯一允许写入的输出目录解包官方 wheel。"""
    temporary = None
    imported_path = None
    try:
        if os.environ.get("MAKEFUN_VENDOR") == "1":
            raise ImportError("测试随仓库分发的离线依赖")
        import PIL
    except ImportError:
        if sys.platform != "linux" or sys.version_info[:2] != (3, 13):
            raise RuntimeError("本地请安装 Pillow 12.0.0；随附 wheel 用于 Linux CPython 3.13")
        wheel = ROOT / "vendor" / WHEEL
        if hashlib.sha256(wheel.read_bytes()).hexdigest() != WHEEL_SHA:
            raise RuntimeError("离线 Pillow wheel 校验失败")
        temporary = TemporaryDirectory(prefix="vendor_", dir=OUTPUT)
        imported_path = temporary.name
        with zipfile.ZipFile(wheel) as archive:
            archive.extractall(imported_path)
        sys.path.insert(0, imported_path)
        importlib.invalidate_caches()
    try:
        from PIL import Image, ImageDraw, ImageFont
        yield Image, ImageDraw, ImageFont
    finally:
        if imported_path is not None:
            sys.path.remove(imported_path)
        if temporary is not None:
            temporary.cleanup()


class Press:
    """所有坐标使用成品像素，内部以三倍分辨率排字。"""

    def __init__(self, modules):
        self.Image, self.ImageDraw, self.ImageFont = modules
        self.image = self.Image.new("RGB", (1024 * SCALE, 1024 * SCALE), PAPER)
        self.draw = self.ImageDraw.Draw(self.image)
        self.fonts = {}
        self.bounds = []

    def font(self, size, face="body"):
        names = {
            "body": "IBMPlexSansCondensed-Regular.ttf",
            "bold": "IBMPlexSansCondensed-Bold.ttf",
            "serif": "IBMPlexSerif-Bold.ttf",
        }
        key = (size, face)
        if key not in self.fonts:
            self.fonts[key] = self.ImageFont.truetype(
                str(ROOT / "assets" / "fonts" / names[face]), round(size * SCALE)
            )
        return self.fonts[key]

    def text_width(self, value, size, face="body"):
        return self.draw.textlength(value, font=self.font(size, face)) / SCALE

    def text(self, xy, value, size, face="body", fill=INK):
        x, y = xy
        self.draw.text(
            (round(x * SCALE), round(y * SCALE)), value,
            font=self.font(size, face), fill=fill, anchor="lt",
        )

    def line(self, points, fill=RULE, width=1):
        self.draw.line(
            [(round(x * SCALE), round(y * SCALE)) for x, y in points],
            fill=fill, width=max(1, round(width * SCALE)),
        )

    def rectangle(self, box, fill, outline=None, width=1):
        self.draw.rectangle(
            tuple(round(v * SCALE) for v in box), fill=fill, outline=outline,
            width=max(1, round(width * SCALE)),
        )

    def wrap(self, value, size, width, face="body"):
        lines = []
        current = ""
        for word in value.split():
            candidate = f"{current} {word}" if current else word
            if self.text_width(candidate, size, face) > width and current:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    def paragraph(self, xy, value, size, width, leading, face="body", fill=INK):
        x, y = xy
        lines = self.wrap(value, size, width, face)
        for number, line in enumerate(lines):
            self.text((x, y + number * leading), line, size, face, fill)
        return len(lines) * leading

    def picture(self, box, kind, accent):
        """绘制新闻语义插图；不依赖照片、网络或随机数。"""
        x0, y0, x1, y1 = box
        canvas = self.Image.new("RGB", (600, 360), "#E4E8E4")
        pen = self.ImageDraw.Draw(canvas)
        dark = INK
        pale = "#D5DCD8"
        white = "#FFFDF6"

        def line(points, color=dark, width=8):
            pen.line(points, fill=color, width=width, joint="curve")

        def block(box, color=accent):
            pen.rectangle(box, fill=color)

        def circle(box, color=accent):
            pen.ellipse(box, fill=color)

        def waves(y, color=accent):
            for offset in (0, 24, 48):
                line([(0, y + offset), (70, y - 8 + offset), (145, y + 8 + offset),
                      (225, y - 8 + offset), (310, y + 8 + offset),
                      (390, y - 8 + offset), (470, y + 8 + offset), (600, y + offset)], color, 7)

        if kind == "gaza":
            block((0, 285, 600, 360), pale)
            for a, b, c, d in [(25, 155, 135, 295), (155, 100, 265, 295),
                                (290, 170, 400, 295), (425, 75, 560, 295)]:
                block((a, b, c, d), dark)
                for wx in range(a + 18, c - 12, 27):
                    for wy in range(b + 20, d - 12, 35):
                        block((wx, wy, wx + 10, wy + 16), pale)
            pen.polygon([(295, 288), (320, 180), (345, 245), (378, 192),
                         (402, 288)], fill=accent)
            line([(335, 78), (352, 105), (329, 139), (350, 168)], QUIET, 15)
        elif kind == "capitol":
            block((65, 228, 535, 312), dark)
            block((40, 310, 560, 329), accent)
            pen.pieslice((222, 80, 378, 250), 180, 360, fill=dark)
            block((235, 153, 365, 230), dark)
            line([(300, 38), (300, 88)], dark, 9)
            pen.polygon([(306, 39), (368, 54), (306, 66)], fill=accent)
            for cx in range(92, 530, 44):
                block((cx, 248, cx + 15, 304), white)
            block((279, 233, 321, 312), accent)
        elif kind == "plane":
            waves(275)
            pen.polygon([(75, 170), (278, 146), (324, 55), (350, 55),
                         (331, 144), (520, 172), (530, 190), (330, 188),
                         (350, 235), (322, 235), (280, 191), (79, 190)], fill=dark)
        elif kind == "mine":
            pen.polygon([(0, 290), (130, 145), (245, 253), (390, 72),
                         (600, 290)], fill=pale)
            block((100, 235, 500, 293), accent)
            line([(175, 235), (175, 110), (342, 110), (342, 235)], dark, 12)
            line([(158, 117), (357, 117), (276, 48)], dark, 12)
            block((290, 260, 445, 312), dark)
            for cx in (320, 413):
                circle((cx - 20, 290, cx + 20, 330), dark)
        elif kind == "security":
            pen.polygon([(300, 50), (470, 110), (445, 241), (300, 325),
                         (155, 241), (130, 110)], fill=accent)
            line([(225, 170), (280, 225), (385, 124)], white, 19)
        elif kind == "ballot":
            block((128, 175, 476, 310), accent)
            block((225, 191, 380, 205), dark)
            pen.polygon([(221, 60), (391, 87), (366, 193), (199, 166)], fill=white)
            line([(246, 113), (270, 142), (335, 108)], dark, 12)
        elif kind == "health":
            circle((160, 30, 440, 310), white)
            block((273, 80, 327, 260), accent)
            block((210, 142, 390, 197), accent)
            line([(40, 245), (115, 245), (140, 180), (175, 300),
                  (200, 245), (260, 245)], dark, 8)
        elif kind == "flood":
            pen.polygon([(140, 155), (275, 60), (410, 155)], fill=dark)
            block((163, 151, 386, 282), white)
            block((260, 199, 312, 282), accent)
            waves(248)
        elif kind == "court":
            pen.polygon([(85, 128), (300, 45), (515, 128)], fill=accent)
            block((70, 298, 530, 318), dark)
            for cx in (135, 230, 325, 420):
                block((cx, 150, cx + 42, 285), dark)
        elif kind == "port":
            waves(280)
            pen.polygon([(90, 220), (532, 220), (480, 279), (145, 279)], fill=dark)
            for cx in (170, 255, 340):
                block((cx, 165, cx + 76, 213), accent)
            line([(110, 210), (110, 65), (390, 65)], dark, 11)
            line([(295, 70), (295, 132)], dark, 7)
        elif kind == "heat":
            circle((65, 62, 225, 222))
            for dx, dy in [(0, -25), (0, 175), (-25, 75), (175, 75)]:
                line([(145 + dx, 67 + dy), (145 + dx, 88 + dy)], accent, 12)
            pen.rounded_rectangle((378, 65, 432, 270), radius=27, fill=white, outline=dark, width=8)
            circle((355, 232, 455, 332), accent)
            block((395, 123, 416, 271), accent)
        elif kind == "network":
            points = [(100, 100), (300, 65), (485, 130), (440, 270), (210, 287)]
            for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 4), (0, 3)]:
                line([points[a], points[b]], dark, 8)
            for cx, cy in points:
                circle((cx - 30, cy - 30, cx + 30, cy + 30), accent)
        elif kind == "fish":
            waves(260)
            pen.ellipse((145, 100, 420, 237), fill=accent)
            pen.polygon([(410, 164), (510, 105), (510, 235)], fill=accent)
            circle((194, 137, 211, 154), dark)
        elif kind == "candle":
            block((270, 158, 335, 310), dark)
            pen.polygon([(303, 32), (330, 89), (325, 135), (303, 150),
                         (280, 126), (279, 91)], fill=accent)
            line([(120, 325), (480, 325)], accent, 9)
        else:
            raise ValueError(f"未知插图：{kind}")
        target_size = (round((x1 - x0) * SCALE), round((y1 - y0) * SCALE))
        canvas = canvas.resize(target_size, self.Image.Resampling.LANCZOS)
        self.image.paste(canvas, (round(x0 * SCALE), round(y0 * SCALE)))


def read_news():
    data = json.loads((ROOT / "news.json").read_text(encoding="utf-8"))
    stories = data["stories"]
    if len(stories) != 38 or len({s["id"] for s in stories}) != 38:
        raise ValueError("应有 38 条互不重复的新闻")
    if any(s["date"] != "2026-12-06" or not s["url"] for s in stories):
        raise ValueError("每条新闻必须带当日日期与原文来源")
    return data


def masthead(press):
    press.text((26, 20), "THE WORLD", 49, "serif")
    press.text((29, 78), "ONE DAY, SIX CONTINENTS", 15, "bold", RED)
    press.text((638, 24), "06", 66, "serif", RED)
    press.text((742, 33), "DECEMBER 2026", 27, "bold")
    press.text((744, 69), "SUNDAY  /  WORLD NEWS", 16, "body")
    press.line([(26, 104), (998, 104)], INK, 3)
    press.line([(26, 110), (998, 110)], INK, 0.8)


def lead_story(press, story, x, accent):
    press.text((x, 123), story["region"], 11, "bold", accent)
    press.picture((x, 144, x + 150, 245), story["icon"], accent)
    title_height = press.paragraph(
        (x + 164, 141), story["title"], 28, 309, 31, "serif"
    )
    if title_height > 96:
        raise ValueError("头条标题过长")
    detail_height = press.paragraph(
        (x, 254), story["detail"], 13.5, 473, 16, "body", QUIET
    )
    if detail_height > 34:
        raise ValueError("头条摘要过长")
    press.text((x, 294), f"06 DEC 2026  /  {story['source']}", 10.5, "bold", QUIET)


def region_column(press, data, name, x, y, accent):
    stories = [s for s in data["stories"] if s["region"] == name and not s.get("lead")]
    if len(stories) != 6:
        raise ValueError(f"{name} 应有六条栏目新闻")
    press.line([(x, y), (x + 474, y)], INK, 1.5)
    press.text((x, y + 8), name, 18, "bold", accent)
    for index, story in enumerate(stories):
        top = y + 37 + index * 28.7
        has_picture = bool(story.get("icon"))
        width = 399 if has_picture else 474
        size = 16
        while press.text_width(story["title"], size, "bold") > width and size > 13.5:
            size -= 0.25
        if press.text_width(story["title"], size, "bold") > width:
            raise ValueError(f"栏目标题超宽：{story['id']}")
        press.text((x, top), story["title"], size, "bold")
        label = "06 DEC REPORT" if story["report"] else "06 DEC"
        meta = f"{label}  /  {story['source']}"
        press.text((x, top + 17.3), meta, 10, "body", QUIET)
        if has_picture:
            press.picture((x + 407, top - 1, x + 474, top + 25), story["icon"], accent)
        press.bounds.append({"id": story["id"], "title_size": size, "x": x, "y": round(top, 2)})


def compose(press, data):
    masthead(press)
    lead_story(press, data["stories"][0], 26, RED)
    lead_story(press, data["stories"][1], 524, "#355D78")
    press.line([(512, 124), (512, 964)], RULE, 0.8)
    columns = [
        ("ASIA", 26, 322, RED),
        ("AFRICA", 524, 322, "#98631B"),
        ("EUROPE", 26, 538, "#355D78"),
        ("NORTH AMERICA", 524, 538, "#335C4F"),
        ("SOUTH AMERICA", 26, 754, "#6D4E77"),
        ("OCEANIA", 524, 754, "#147B8A"),
    ]
    for name, x, y, accent in columns:
        region_column(press, data, name, x, y, accent)
    press.line([(26, 973), (998, 973)], INK, 1.5)
    press.text((26, 983), "38 STORIES  /  6 CONTINENTS  /  14 ORIGINAL ILLUSTRATIONS", 11, "bold")
    press.text((26, 1002), "REPORT = feature or first report published 6 Dec; background events may be earlier.", 10, "body", QUIET)
    cutoff = data["cutoff_utc"][11:16]
    right = f"AS OF 06 DEC {cutoff} UTC"
    press.text((998 - press.text_width(right, 11, "bold"), 983), right, 11, "bold", RED)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    data = read_news()
    with pillow_runtime() as modules:
        press = Press(modules)
        compose(press, data)
        result = press.image.resize((1024, 1024), press.Image.Resampling.LANCZOS)
        path = OUTPUT / "entry.png"
        result.save(path, format="PNG", optimize=True, compress_level=9)
        if path.stat().st_size > 1048576:
            raise ValueError("PNG 超过 1 MiB")
        print(json.dumps({
            "file": str(path), "width": 1024, "height": 1024,
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "stories": len(data["stories"]), "illustrations": 14,
            "smallest_headline_pt": min(item["title_size"] for item in press.bounds),
        }, sort_keys=True))


if __name__ == "__main__":
    main()
