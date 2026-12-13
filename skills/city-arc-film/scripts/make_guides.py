#!/usr/bin/env python3
"""
生成城市弧线宣传片的 16:9 标准圆弧构图底图与红色透明质检标尺（纯 Python 标准库，零外部依赖）。

默认圆弧几何（1920x1080）：
- 圆心：(960, 1800)，半径 R = 1280
- 弧顶：(960, 520) -> 占画面高度 48.1%
- 左右边缘：(0, 953) 与 (1920, 953) -> 占画面高度 88.3%

用法：
    python3 make_guides.py --out-dir ./my-city-film/guide
"""
import argparse
import math
import os
import struct
import zlib


def write_png(path: str, width: int, height: int, rgba_rows: list[bytes]) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = b"".join(b"\x00" + row for row in rgba_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, level=6))
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def make_templates(out_dir: str, width: int = 1920, height: int = 1080) -> tuple[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    scale_x = width / 1920.0
    scale_y = height / 1080.0
    cx = 960.0 * scale_x
    cy = 1800.0 * scale_y
    radius = 1280.0 * ((scale_x + scale_y) / 2.0)

    # 字幕安全区（弧顶上方中央区域）
    tx1, tx2 = int(640 * scale_x), int(1280 * scale_x)
    ty1, ty2 = int(200 * scale_y), int(310 * scale_y)
    mid_x = int(width // 2)

    comp_rows: list[bytes] = []
    overlay_rows: list[bytes] = []

    for y in range(height):
        c_row = bytearray(width * 4)
        o_row = bytearray(width * 4)
        for x in range(width):
            dist = math.hypot(x - cx, y - cy) - radius
            idx = x * 4

            # 1. 无文字纯几何明暗构图模板（直接作为 AI 生图的结构参考图）
            if dist > 2.5:
                g = int(238 - (y / height) * 22)
                c_row[idx : idx + 4] = bytes((g, g + 2, g + 5, 255))
            elif dist < -2.5:
                d = int(52 + max(0.0, min(1.0, (y - height * 0.48) / (height * 0.52))) * 22)
                c_row[idx : idx + 4] = bytes((d, d + 2, d + 6, 255))
            else:
                c_row[idx : idx + 4] = bytes((24, 26, 30, 255))

            # 2. 红色透明质检/剪辑对位标尺
            ad = abs(dist)
            if ad <= 2.5:
                alpha = int(255 * max(0.0, min(1.0, 2.5 - ad + 0.5)))
                o_row[idx : idx + 4] = bytes((255, 48, 48, alpha))
            elif (
                (y in (ty1, ty2) and tx1 <= x <= tx2 and (x // 10) % 2 == 0)
                or (x in (tx1, tx2) and ty1 <= y <= ty2 and (y // 10) % 2 == 0)
            ):
                o_row[idx : idx + 4] = bytes((255, 210, 48, 170))
            elif x == mid_x and int(200 * scale_y) <= y <= int(560 * scale_y) and (y // 8) % 2 == 0:
                o_row[idx : idx + 4] = bytes((255, 80, 80, 120))

        comp_rows.append(bytes(c_row))
        overlay_rows.append(bytes(o_row))

    p_comp = os.path.join(out_dir, "arc_composition_template.png")
    p_overlay = os.path.join(out_dir, "arc_overlay_red.png")
    write_png(p_comp, width, height, comp_rows)
    write_png(p_overlay, width, height, overlay_rows)
    return p_comp, p_overlay


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 16:9 标准底部圆弧构图底图与红色透明标尺")
    parser.add_argument("--out-dir", required=True, help="输出目录（例如 ./project/guide）")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()

    p1, p2 = make_templates(args.out_dir, args.width, args.height)
    print("Generated composition guide:", p1)
    print("Generated red QA overlay:   ", p2)


if __name__ == "__main__":
    main()
