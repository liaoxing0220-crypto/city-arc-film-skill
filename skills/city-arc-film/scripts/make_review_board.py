#!/usr/bin/env python3
"""
为任意城市的 18 镜关键帧生成：
1. output/review_board.jpg           — 3x6 一审视觉总览板（含纤细宋体地名与片尾排版）
2. output/review_board_arc_check.jpg — 叠加红色标准圆弧的 18 镜弧度重合度质检板
3. output/ending_font_options.jpg    — 片尾大标题 4 套字体方案 2x2 高清对比板（A/B/C/D）

用法：
    python3 make_review_board.py --project-dir ./my-city-film --ending-style B
"""
import argparse
import glob
import json
import os
from PIL import Image, ImageDraw, ImageFilter

from font_utils import load_cjk_font

W, H = 1920, 1080


def find_keyframe(keyframes_dir: str, shot_id: str) -> str | None:
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(keyframes_dir, f"shot_{shot_id}.{ext}")
        if os.path.exists(p):
            return p
    matches = sorted(glob.glob(os.path.join(keyframes_dir, f"shot_{shot_id}.*")))
    return matches[0] if matches else None


def draw_ending_overlay(
    ending: dict,
    style: str = "B",
    override_main_font: str | None = None,
) -> Image.Image:
    """
    渲染 1920x1080 透明片尾标题层（支持 A/B/C/D 四套方案）：
    - A: 现代极简纤黑（苹方极细，Apple/Claude 调性）
    - B: 东方书法行楷（飘逸国风大气，默认推荐）
    - C: 人文碑刻魏碑（苍劲端正书卷骨力）
    - D: 极细雅宋精排（清雅克制衬线）
    """
    style = style.upper()
    presets = {
        "A": ("pingfang_thin", 86, "pingfang_light", 26, 24, 16, 102, 214, 4, 0.96),
        "B": ("xingkai", 110, "pingfang_light", 26, 18, 16, 92, 214, 5, 0.98),
        "C": ("weibei", 92, "songti_light", 28, 22, 16, 100, 214, 5, 0.98),
        "D": ("songti_light", 90, "pingfang_thin", 26, 26, 18, 100, 214, 4, 0.94),
    }
    m_role, m_sz, s_role, s_sz, tm, ts, ym, ys, dot_r, seal_sc = presets.get(style, presets["B"])

    main_font = load_cjk_font(m_role, m_sz, override_main_font)
    sub_font = load_cjk_font(s_role, s_sz)
    seal_font = load_cjk_font("songti_bold", 24)

    title_raw = ending.get("title_cn", "中国·城市")
    sub_text = ending.get("subtitle_cn", "")
    seal_text = ending.get("seal_cn", "")

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tmp = ImageDraw.Draw(layer)
    center_x = 940 if seal_text else 960

    # 若主标题含分隔点「·」，将左右分开排版并绘制精准居中几何小圆点，彻底消除字距割裂感
    parts = title_raw.split("·", 1) if "·" in title_raw else [title_raw]
    if len(parts) == 2:
        left_chars, right_chars = parts[0].strip(), parts[1].strip()
        l_ws = [tmp.textbbox((0, 0), c, font=main_font)[2] for c in left_chars]
        r_ws = [tmp.textbbox((0, 0), c, font=main_font)[2] for c in right_chars]
        left_total = sum(l_ws) + tm * max(0, len(left_chars) - 1)
        right_total = sum(r_ws) + tm * max(0, len(right_chars) - 1)
        dot_gap = max(28, int(tm * 1.45))
        total_w = left_total + dot_gap * 2 + dot_r * 2 + right_total
    else:
        left_chars, right_chars = parts[0], ""
        l_ws = [tmp.textbbox((0, 0), c, font=main_font)[2] for c in left_chars]
        r_ws = []
        left_total = sum(l_ws) + tm * max(0, len(left_chars) - 1)
        dot_gap = 0
        total_w = left_total

    start_x = center_x - total_w / 2
    sample_ch = left_chars[0] if left_chars else "国"
    sbox = tmp.textbbox((0, 0), sample_ch, font=main_font)
    glyph_mid_y = (ym + sbox[1] + ym + sbox[3]) / 2

    def paint_main(draw_obj: ImageDraw.ImageDraw, fill_rgba: tuple[int, int, int, int]) -> float:
        x = start_x
        for ch, w in zip(left_chars, l_ws):
            draw_obj.text((x, ym), ch, font=main_font, fill=fill_rgba)
            x += w + tm
        if right_chars:
            dx = start_x + left_total + dot_gap
            draw_obj.ellipse(
                [dx, glyph_mid_y - dot_r, dx + dot_r * 2, glyph_mid_y + dot_r],
                fill=fill_rgba,
            )
            x = dx + dot_r * 2 + dot_gap
            for ch, w in zip(right_chars, r_ws):
                draw_obj.text((x, ym), ch, font=main_font, fill=fill_rgba)
                x += w + tm
        return x - tm

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    paint_main(gd, (0, 0, 0, 215))

    s_ws = [tmp.textbbox((0, 0), c, font=sub_font)[2] for c in sub_text]
    sub_total = sum(s_ws) + ts * max(0, len(sub_text) - 1)
    sx0 = center_x - sub_total / 2
    sx = sx0
    for ch, w in zip(sub_text, s_ws):
        gd.text((sx, ys + 2), ch, font=sub_font, fill=(0, 0, 0, 205))
        sx += w + ts
    glow = glow.filter(ImageFilter.GaussianBlur(radius=11))
    layer.alpha_composite(glow)

    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    end_x = paint_main(fd, (253, 250, 245, 255))
    sx = sx0
    for ch, w in zip(sub_text, s_ws):
        fd.text((sx, ys), ch, font=sub_font, fill=(240, 236, 228, 242))
        sx += w + ts

    # 朱红竖排小印章（支持 2 字印章，如「甬城」「姑苏」「钱塘」）
    if seal_text:
        sw, sh = int(40 * seal_sc), int(74 * seal_sc)
        rx = int(end_x + 26)
        ry = int(glyph_mid_y - sh / 2 + 2)
        fd.rounded_rectangle([rx, ry, rx + sw, ry + sh], radius=5, fill=(182, 34, 34, 242))
        fd.rounded_rectangle([rx + 3, ry + 3, rx + sw - 3, ry + sh - 3], radius=3, outline=(248, 228, 220, 190), width=1)
        for idx, ch in enumerate(seal_text[:2]):
            bb = fd.textbbox((0, 0), ch, font=seal_font)
            cw = bb[2] - bb[0]
            cx = rx + (sw - cw) / 2 - bb[0]
            cy = ry + int(9 * seal_sc) + idx * int(30 * seal_sc) - bb[1]
            fd.text((cx, cy), ch, font=seal_font, fill=(253, 248, 242, 252))

    layer.alpha_composite(fg)
    return layer


def draw_regular_shot_overlay(shot: dict, bg_img: Image.Image | None = None) -> Image.Image:
    """渲染常规镜头透明字幕层（Songti SC Light + PT Serif，自动适配亮/暗背景）。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tmp = ImageDraw.Draw(layer)

    mode = shot.get("text_color", "auto")
    if mode == "dark":
        is_dark_text = True
    elif mode == "light":
        is_dark_text = False
    elif bg_img is not None:
        crop = bg_img.resize((W, H)).crop((680, 190, 1240, 320)).convert("L")
        avg = sum(crop.get_flattened_data()) / max(1, crop.width * crop.height)
        is_dark_text = avg > 162
    else:
        is_dark_text = False

    if is_dark_text:
        fill = (28, 34, 40, 245)
        glow_col = (255, 255, 255, 165)
    else:
        fill = (252, 250, 246, 252)
        glow_col = (0, 0, 0, 210)

    f_cn = load_cjk_font("songti_light", 46)
    f_en = load_cjk_font("en_serif", 16)
    y_cn, y_en = 216, 278

    for text, font, tracking, y, g_rad, cur_fill in [
        (shot.get("title_cn", ""), f_cn, 16, y_cn, 10.0, fill),
        (shot.get("title_en", ""), f_en, 6, y_en, 7.0, (fill[0], fill[1], fill[2], int(fill[3] * 0.85))),
    ]:
        if not text:
            continue
        ws = [tmp.textbbox((0, 0), c, font=font)[2] for c in text]
        tw = sum(ws) + tracking * max(0, len(text) - 1)
        x0 = W / 2 - tw / 2

        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        x = x0
        for c, w in zip(text, ws):
            gd.text((x, y + 1), c, font=font, fill=glow_col)
            gd.text((x, y), c, font=font, fill=glow_col)
            x += w + tracking
        g = g.filter(ImageFilter.GaussianBlur(radius=g_rad))
        layer.alpha_composite(g)

        fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg)
        x = x0
        for c, w in zip(text, ws):
            fd.text((x, y), c, font=font, fill=cur_fill)
            x += w + tracking
        layer.alpha_composite(fg)

    return layer


def build_font_compare_board(shot_last_img: Image.Image, ending: dict, out_path: str) -> None:
    raw = shot_last_img.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    opts = [
        ("A", "A. 现代极简纤黑（原片同款・苹果/Claude 调性）"),
        ("B", "B. 东方书法行楷（飘逸大气・东方国风）"),
        ("C", "C. 人文碑刻魏碑（苍劲端正・书卷骨力）"),
        ("D", "D. 极细雅宋精排（纤细衬线・清雅克制）"),
    ]
    cw, ch, pad, hdr_h, lbl_h = 960, 540, 20, 74, 40
    board = Image.new("RGB", (pad + 2 * (cw + pad), hdr_h + pad + 2 * (ch + lbl_h + pad)), (16, 18, 22))
    d = ImageDraw.Draw(board)
    f_hdr = load_cjk_font("pingfang_light", 34)
    f_lbl = load_cjk_font("pingfang_light", 24)
    d.text((pad, 18), f"片尾「{ending.get('title_cn', '')}」4 套字体方案对比（直接回复 A / B / C / D 选定）", font=f_hdr, fill=(244, 240, 232))

    for idx, (code, label) in enumerate(opts):
        r, c = divmod(idx, 2)
        x = pad + c * (cw + pad)
        y = hdr_h + pad + r * (ch + lbl_h + pad)
        ov = draw_ending_overlay(ending, style=code)
        comp = Image.alpha_composite(raw, ov).convert("RGB")
        board.paste(comp.resize((cw, ch), Image.Resampling.LANCZOS), (x, y))
        d.text((x + 6, y + ch + 7), label, font=f_lbl, fill=(224, 226, 232))

    board.save(out_path, quality=94)


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 18 镜视觉预览板、弧度质检板与片尾 4 字体对比板")
    parser.add_argument("--project-dir", required=True, help="项目根目录（含 storyboard.json 与 keyframes/）")
    parser.add_argument("--ending-style", default="B", choices=["A", "B", "C", "D"], help="片尾字体方案")
    args = parser.parse_args()

    proj = os.path.abspath(args.project_dir)
    sb_path = os.path.join(proj, "storyboard.json")
    kf_dir = os.path.join(proj, "keyframes")
    ov_path = os.path.join(proj, "guide", "arc_overlay_red.png")
    out_dir = os.path.join(proj, "output")
    os.makedirs(out_dir, exist_ok=True)

    with open(sb_path, "r", encoding="utf-8") as f:
        sb = json.load(f)

    shots = sb["shots"]
    ending = sb["ending"]
    proj_name = sb.get("project", "城市弧度宣传片")
    red_overlay = Image.open(ov_path).convert("RGBA") if os.path.exists(ov_path) else None

    cols = 3
    rows = (len(shots) + cols - 1) // cols
    cw, ch, pad, hdr_h, lbl_h = 640, 360, 18, 84, 34
    bw = pad + cols * (cw + pad)
    bh = hdr_h + pad + rows * (ch + lbl_h + pad)

    clean_board = Image.new("RGB", (bw, bh), (18, 20, 24))
    check_board = Image.new("RGB", (bw, bh), (18, 20, 24))
    f_hdr = load_cjk_font("songti_bold", 32)
    f_lbl = load_cjk_font("songti_light", 20)

    ImageDraw.Draw(clean_board).text((pad, 24), f"{proj_name} · 一审视觉总览板", font=f_hdr, fill=(242, 238, 230))
    ImageDraw.Draw(check_board).text((pad, 24), f"{proj_name} · 标准弧线吻合度质检板", font=f_hdr, fill=(242, 238, 230))

    last_id = shots[-1]["id"]
    found = 0
    for idx, shot in enumerate(shots):
        r, c = divmod(idx, cols)
        x = pad + c * (cw + pad)
        y = hdr_h + pad + r * (ch + lbl_h + pad)
        kf = find_keyframe(kf_dir, shot["id"])
        if kf:
            found += 1
            raw = Image.open(kf).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
            if shot["id"] == last_id:
                ov = draw_ending_overlay(ending, style=args.ending_style)
                build_font_compare_board(raw, ending, os.path.join(out_dir, "ending_font_options.jpg"))
            else:
                ov = draw_regular_shot_overlay(shot, raw)
            titled = Image.alpha_composite(raw, ov)
            clean_board.paste(titled.convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS), (x, y))
            checked = Image.alpha_composite(titled, red_overlay).convert("RGB") if red_overlay else titled.convert("RGB")
            check_board.paste(checked.resize((cw, ch), Image.Resampling.LANCZOS), (x, y))

        label = f"#{shot['id']}  {shot.get('title_cn', '')}  ·  {shot.get('chapter', '')} ({shot.get('duration_sec', 1.0)}s)"
        for b in (clean_board, check_board):
            ImageDraw.Draw(b).text((x + 4, y + ch + 6), label, font=f_lbl, fill=(205, 208, 214))

    p_clean = os.path.join(out_dir, "review_board.jpg")
    p_check = os.path.join(out_dir, "review_board_arc_check.jpg")
    clean_board.save(p_clean, quality=92)
    check_board.save(p_check, quality=90)
    print(f"Built review boards ({found}/{len(shots)} keyframes):")
    print("  Clean:", p_clean)
    print("  Check:", p_check)
    print("  Fonts:", os.path.join(out_dir, "ending_font_options.jpg"))


if __name__ == "__main__":
    main()
