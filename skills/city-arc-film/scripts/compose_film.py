#!/usr/bin/env python3
"""
城市弧线宣传片全自动电影级合成器（适配任意城市工程目录）。
自动读取 videos/shot_XX.mp4（缺省时优雅回退至 keyframes/shot_XX.* 静态预览），
统一 1080p 升频 + 轻度胶片调色 + 宋体/书法行楷/魏碑/极简纤黑排版与朱红印章淡入，
一次性导出：
1. output/master_1080p.mp4         — 16:9 横屏 1080p 完整电影母版（含混音配乐）
2. output/douyin_9x16.mp4          — 9:16 抖音竖屏高级电影画框版（保留完整 16:9 宽弧线无损构图）
3. output/master_1080p_nosound.mp4 — 16:9 纯净无声母版（供抖音一键套用挑战赛同款音频）

用法：
    python3 compose_film.py --project-dir ./my-city-film --ending-style B --audio ./my-city-film/audio/bgm.wav
"""
import argparse
import json
import os
import shutil
import subprocess
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg

from font_utils import load_cjk_font
from make_review_board import draw_ending_overlay, draw_regular_shot_overlay, find_keyframe

W, H, FPS = 1920, 1080, 30


def read_video_frames(mp4_path: str, needed_frames: int, ff_exe: str) -> list[np.ndarray]:
    cmd = [
        ff_exe, "-i", mp4_path,
        "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos",
        "-frames:v", str(needed_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-v", "error", "-",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = W * H * 3
    count = len(raw) // frame_bytes
    frames = [
        np.frombuffer(raw[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8).reshape((H, W, 3))
        for i in range(count)
    ]
    while len(frames) < needed_frames and frames:
        frames.append(frames[-1])
    return frames


def subtle_film_grade(frame: np.ndarray) -> np.ndarray:
    """极克制统一微反差胶片 S 曲线（10% 混合），消除不同镜头间色温反差。"""
    f = frame.astype(np.float32) / 255.0
    s = f * f * (3.0 - 2.0 * f)
    return np.clip((f * 0.90 + s * 0.10) * 255.0, 0, 255).astype(np.uint8)


def composite_rgba(bg_rgb: np.ndarray, overlay_rgba: np.ndarray, alpha_mul: float = 1.0) -> np.ndarray:
    if alpha_mul <= 0.001:
        return bg_rgb
    a = (overlay_rgba[:, :, 3:4].astype(np.float32) / 255.0) * alpha_mul
    out = bg_rgb.astype(np.float32) * (1.0 - a) + overlay_rgba[:, :, :3].astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def build_douyin_9x16(
    master_mp4: str,
    out_9x16: str,
    out_dir: str,
    ff_exe: str,
    top_title: str,
    top_sub: str,
    bot_sub: str,
) -> None:
    vw, vh = 1080, 1920
    vy1, vy2 = 656, 1264
    ov_path = os.path.join(out_dir, "_douyin_frame_overlay.png")
    ov = Image.new("RGBA", (vw, vh), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 上下香槟金极细电影画框线
    d.line([(60, vy1 - 1), (vw - 60, vy1 - 1)], fill=(210, 196, 168, 95), width=1)
    d.line([(60, vy2 + 1), (vw - 60, vy2 + 1)], fill=(210, 196, 168, 95), width=1)

    f_top_cn = load_cjk_font("xingkai", 64)
    f_top_sub = load_cjk_font("pingfang_light", 24)
    f_bot = load_cjk_font("songti_light", 26)

    def draw_centered(text: str, font, y: int, tracking: int, fill: tuple[int, int, int, int]) -> None:
        if not text:
            return
        ws = [d.textbbox((0, 0), c, font=font)[2] for c in text]
        tw = sum(ws) + tracking * max(0, len(text) - 1)
        x = vw / 2 - tw / 2
        for c, w in zip(text, ws):
            d.text((x, y), c, font=font, fill=fill)
            x += w + tracking

    draw_centered(top_title, f_top_cn, 446, 14, (248, 244, 236, 242))
    draw_centered(top_sub, f_top_sub, 536, 6, (195, 190, 182, 200))
    draw_centered(bot_sub, f_bot, 1344, 12, (208, 202, 192, 210))
    ov.save(ov_path)

    cmd = [
        ff_exe, "-y",
        "-i", master_mp4,
        "-i", ov_path,
        "-filter_complex",
        f"[0:v]scale=1080:608:flags=lanczos,pad={vw}:{vh}:0:{vy1}:color=#0B0D11[bg];[bg][1:v]overlay=0:0[v]",
        "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        out_9x16,
    ]
    subprocess.run(cmd, check=True)
    if os.path.exists(ov_path):
        os.remove(ov_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="城市弧线宣传片终版 1080p 横屏 + 9:16 抖音竖屏全自动合成")
    parser.add_argument("--project-dir", required=True, help="项目根目录（含 storyboard.json、videos/、keyframes/）")
    parser.add_argument("--ending-style", default="B", choices=["A", "B", "C", "D"], help="片尾字体方案 A/B/C/D")
    parser.add_argument("--audio", default="", help="可选 BGM 音频路径")
    parser.add_argument("--timings", default="", help="可选时长数组 JSON（由 snap_beats.py 生成）")
    parser.add_argument("--skip-9x16", action="store_true", help="跳过 9:16 抖音竖屏画框版渲染")
    parser.add_argument("--frame-top-title", default="", help="9:16 竖屏顶部主标题（默认自动取 发现<城市名>）")
    parser.add_argument("--frame-top-sub", default="以 一 条 弧 线 · 重 新 认 识 这 座 城", help="9:16 竖屏顶部副标题")
    parser.add_argument("--frame-bot-sub", default="", help="9:16 竖屏底部副标题（默认取 storyboard ending.subtitle_cn）")
    args = parser.parse_args()

    proj = os.path.abspath(args.project_dir)
    sb_path = os.path.join(proj, "storyboard.json")
    videos_dir = os.path.join(proj, "videos")
    keyframes_dir = os.path.join(proj, "keyframes")
    out_dir = os.path.join(proj, "output")
    os.makedirs(out_dir, exist_ok=True)

    with open(sb_path, "r", encoding="utf-8") as f:
        sb = json.load(f)

    shots = sb["shots"]
    ending = sb["ending"]
    if args.timings and os.path.exists(args.timings):
        with open(args.timings, "r", encoding="utf-8") as f:
            custom = json.load(f)
        for s, d in zip(shots, custom):
            s["duration_sec"] = float(d)

    ff_exe = imageio_ffmpeg.get_ffmpeg_exe()
    silent_mp4 = os.path.join(out_dir, "_tmp_video_only.mp4")
    master_mp4 = os.path.join(out_dir, "master_1080p.mp4")
    nosound_mp4 = os.path.join(out_dir, "master_1080p_nosound.mp4")

    cmd = [
        ff_exe, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        silent_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    last_id = shots[-1]["id"]
    total_frames = 0
    for shot in shots:
        sid = shot["id"]
        n_frames = max(1, int(round(float(shot.get("duration_sec", 1.0)) * FPS)))
        vid_path = os.path.join(videos_dir, f"shot_{sid}.mp4")

        if os.path.exists(vid_path):
            frames = read_video_frames(vid_path, n_frames, ff_exe)
            sample_pil = Image.fromarray(frames[0])
        else:
            kf = find_keyframe(keyframes_dir, sid)
            if not kf:
                raise FileNotFoundError(f"Missing both videos/shot_{sid}.mp4 and keyframes/shot_{sid}.*")
            sample_pil = Image.open(kf).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
            arr = np.asarray(sample_pil, dtype=np.uint8)
            frames = [arr] * n_frames

        if sid == last_id:
            ov_rgba = np.asarray(draw_ending_overlay(ending, style=args.ending_style), dtype=np.uint8)
            fade_in_len = int(0.40 * FPS)
            for i, fr in enumerate(frames):
                graded = subtle_film_grade(fr)
                if i < fade_in_len:
                    t = i / max(1, fade_in_len)
                    a = t * t * (3.0 - 2.0 * t)
                else:
                    a = 1.0
                proc.stdin.write(composite_rgba(graded, ov_rgba, a).tobytes())
        else:
            ov_rgba = np.asarray(draw_regular_shot_overlay(shot, sample_pil), dtype=np.uint8)
            for fr in frames:
                graded = subtle_film_grade(fr)
                proc.stdin.write(composite_rgba(graded, ov_rgba, 1.0).tobytes())

        total_frames += n_frames
        print(f"Encoded #{sid} {shot.get('title_cn', '')} ({n_frames} frames, {shot.get('duration_sec', 1.0):.2f}s)")

    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg encode failed")

    if args.audio and os.path.exists(args.audio):
        shutil.copy2(silent_mp4, nosound_mp4)
        subprocess.run([
            ff_exe, "-y",
            "-i", silent_mp4, "-i", args.audio,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-af", "afade=t=in:st=0:d=0.05,loudnorm=I=-14:TP=-1.0:LRA=11",
            "-c:a", "aac", "-b:a", "256k",
            "-shortest", "-movflags", "+faststart",
            master_mp4,
        ], check=True)
        os.remove(silent_mp4)
    else:
        os.replace(silent_mp4, master_mp4)
        shutil.copy2(master_mp4, nosound_mp4)

    print(f"Master ready ({total_frames / FPS:.2f}s): {master_mp4}")

    if not args.skip_9x16:
        city_short = ending.get("title_cn", "").split("·")[-1].strip() or "城市"
        top_title = args.frame_top_title or f"发现{city_short}"
        bot_sub = args.frame_bot_sub or ending.get("subtitle_cn", "").replace("  ", "  ·  ")
        out_9x16 = os.path.join(out_dir, "douyin_9x16.mp4")
        build_douyin_9x16(master_mp4, out_9x16, out_dir, ff_exe, top_title, args.frame_top_sub, bot_sub)
        print("Douyin 9x16 ready:", out_9x16)


if __name__ == "__main__":
    main()
