#!/usr/bin/env python3
"""
读取任意 BGM 音频，通过短时频谱通量（Spectral Flux Onset）自动检测音乐重拍，
将分镜切换时间点吸附到精确节拍上，并输出可直接传给 compose_film.py 的 JSON 时长数组。

用法：
    python3 snap_beats.py ./audio/bgm.wav --out ./audio/snapped_timings.json
    python3 snap_beats.py ./audio/bgm.mp3 --shots 18 --window 0.14 --out ./audio/snapped_timings.json
"""
import argparse
import json
import subprocess
import numpy as np
import imageio_ffmpeg


DEFAULT_18_DURS = [
    2.300, 1.000, 1.100,
    1.333, 0.867, 1.233, 0.867,
    1.000, 0.900, 0.933, 0.667,
    0.700, 0.800, 0.400, 1.000, 0.900, 1.200,
    2.000,
]


def detect_beats(audio_path: str, sr: int = 22050, hop: int = 256) -> tuple[np.ndarray, np.ndarray, float]:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    raw = subprocess.check_output([
        ff, "-i", audio_path,
        "-ac", "1", "-ar", str(sr),
        "-f", "f32le", "-v", "error", "-",
    ])
    y = np.frombuffer(raw, dtype=np.float32)
    duration = len(y) / sr
    n_fft = 1024
    win = np.hanning(n_fft)
    n_frames = max(1, (len(y) - n_fft) // hop)
    spec = np.empty((n_frames, n_fft // 2 + 1), dtype=np.float32)
    for i in range(n_frames):
        seg = y[i * hop : i * hop + n_fft] * win
        spec[i] = np.abs(np.fft.rfft(seg))
    diff = np.maximum(0.0, np.diff(np.log1p(spec * 10.0), axis=0))
    flux = diff.mean(axis=1)
    times = (np.arange(len(flux)) + 1) * hop / sr
    return times, flux, duration


def snap_cut_times(
    times: np.ndarray,
    flux: np.ndarray,
    target_durs: list[float],
    window_sec: float = 0.14,
) -> list[float]:
    cum = []
    acc = 0.0
    for d in target_durs[:-1]:
        acc += d
        cum.append(acc)
    total = acc + target_durs[-1]

    snapped = []
    prev = 0.0
    for tc in cum:
        mask = (times >= tc - window_sec) & (times <= tc + window_sec)
        if np.any(mask):
            idx = int(np.argmax(flux[mask]))
            best_t = float(times[mask][idx])
        else:
            best_t = tc
        best_t = max(prev + 0.36, best_t)
        snapped.append(best_t)
        prev = best_t

    durs = []
    p = 0.0
    for t in snapped:
        durs.append(round(t - p, 3))
        p = t
    durs.append(round(max(1.8, total - p), 3))
    return durs


def main() -> None:
    parser = argparse.ArgumentParser(description="音频重拍检测与 18 镜切点吸附工具")
    parser.add_argument("audio", help="BGM 音频或参考视频路径")
    parser.add_argument("--out", required=True, help="输出 timings JSON 文件路径")
    parser.add_argument("--window", type=float, default=0.14, help="吸附搜索窗口半径（秒）")
    parser.add_argument("--base-timings", default="", help="可选基准时长 JSON 路径")
    args = parser.parse_args()

    if args.base_timings:
        with open(args.base_timings, "r", encoding="utf-8") as f:
            base_durs = [float(x) for x in json.load(f)]
    else:
        base_durs = list(DEFAULT_18_DURS)

    times, flux, dur = detect_beats(args.audio)
    snapped = snap_cut_times(times, flux, base_durs, window_sec=args.window)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(snapped, f, indent=2)
    print(f"Audio duration={dur:.2f}s | Snapped {len(snapped)} shot durations (sum={sum(snapped):.2f}s):")
    print(snapped)


if __name__ == "__main__":
    main()
