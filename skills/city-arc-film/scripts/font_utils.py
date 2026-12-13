#!/usr/bin/env python3
"""
跨平台中英文字体自动发现工具，优先匹配 macOS 高质感系统字体（苹方、华文宋体、华文行楷、华文魏碑、PT Serif），
在 Linux / Windows 上自动回退至思源 / Noto / 系统 CJK 字体，并支持自定义字体覆盖。
"""
import glob
import os
from PIL import ImageFont

_MAC_ASSET_ROOTS = [
    "/System/Library/AssetsV2/com_apple_MobileAsset_Font*",
    "/System/Library/Fonts",
    "/System/Library/Fonts/Supplemental",
    "/Library/Fonts",
    os.path.expanduser("~/Library/Fonts"),
]

_FALLBACK_CJK = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Light.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/msyh.ttc",
]


def _find_first(patterns: list[str]) -> str | None:
    for pat in patterns:
        matches = sorted(glob.glob(pat, recursive=True))
        if matches:
            return matches[0]
    return None


def _find_font_by_name(filename: str) -> str | None:
    patterns = [os.path.join(root, "**", filename) for root in _MAC_ASSET_ROOTS]
    patterns += [os.path.join(root, filename) for root in _MAC_ASSET_ROOTS]
    return _find_first(patterns)


def _find_ttc_index(path: str, family_sub: str, style_sub: str) -> int:
    for idx in range(28):
        try:
            f = ImageFont.truetype(path, 24, index=idx)
            fam, sty = f.getname()
            if family_sub.lower() in fam.lower() and style_sub.lower() in sty.lower():
                return idx
        except Exception:
            break
    return 0


def load_cjk_font(role: str, size: int, override_path: str | None = None) -> ImageFont.FreeTypeFont:
    """
    支持的 role：
    - songti_light   : 常规镜头的纤细宋体（如 Songti SC Light）
    - songti_bold    : 朱红印章字（如 Songti SC Bold）
    - pingfang_thin  : 现代极简纤黑（方案 A 主标）
    - pingfang_light : 现代纤细无衬线（副标题）
    - xingkai        : 东方书法行楷（方案 B 主标）
    - weibei         : 人文碑刻魏碑（方案 C 主标）
    - en_serif       : 英文小字衬线（PT Serif / Georgia）
    """
    if override_path and os.path.exists(override_path):
        return ImageFont.truetype(override_path, size)

    spec = {
        "songti_light": ("Songti.ttc", "Songti SC", "Light"),
        "songti_bold": ("Songti.ttc", "Songti SC", "Bold"),
        "pingfang_thin": ("PingFang.ttc", "PingFang SC", "Thin"),
        "pingfang_light": ("PingFang.ttc", "PingFang SC", "Light"),
        "xingkai": ("Xingkai.ttc", "Xingkai SC", "Light"),
        "weibei": ("WeibeiSC-Bold.otf", "Weibei", "Bold"),
        "en_serif": ("PTSerif.ttc", "PT Serif", "Regular"),
    }

    if role in spec:
        fname, fam, sty = spec[role]
        p = _find_font_by_name(fname)
        if p:
            idx = _find_ttc_index(p, fam, sty) if p.endswith(".ttc") else 0
            try:
                return ImageFont.truetype(p, size, index=idx)
            except Exception:
                pass

    # 通用兜底
    for fallback in [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        *_FALLBACK_CJK,
    ]:
        if os.path.exists(fallback):
            try:
                return ImageFont.truetype(fallback, size, index=0)
            except Exception:
                continue
    return ImageFont.load_default()
