"""Automated QA Broadcast & Retention Gate for Grow10z V2 Videos."""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
from typing import Any, Dict, List


def _safe_float(val: Any, default: float = -99.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _parse_rate(rate_str: str) -> float:
    if "/" in rate_str:
        a, b = rate_str.split("/", 1)
        d = float(b)
        return float(a) / d if d != 0 else 0.0
    return _safe_float(rate_str, 0.0)


def verify_v2_episode(
    mp4_path: Path,
    cover_path: Path,
    report_path: Path,
) -> Dict[str, Any]:
    errors: List[str] = []
    if not mp4_path.is_file() or mp4_path.stat().st_size == 0:
        errors.append(f"MP4 missing or empty: {mp4_path}")
    if not cover_path.is_file() or cover_path.stat().st_size < 10_000:
        errors.append(f"Cover image missing or too small: {cover_path}")

    dur_s = 0.0
    av_drift_s = 99.0
    lufs = -99.0
    peak_db = -99.0
    blk_hits = 0
    frz_hits = 0

    if mp4_path.is_file() and mp4_path.stat().st_size > 0:
        p = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(mp4_path)],
            capture_output=True, text=True,
        )
        pdata = json.loads(p.stdout) if p.stdout.strip() else {}
        streams = pdata.get("streams", [])
        fmt = pdata.get("format", {})
        vs = [s for s in streams if s.get("codec_type") == "video"]
        aus = [s for s in streams if s.get("codec_type") == "audio"]
        dur_s = _safe_float(fmt.get("duration"), 0.0)

        if len(vs) != 1 or len(aus) != 1:
            errors.append(f"Expected 1 video + 1 audio stream, got v={len(vs)} a={len(aus)}")
        if vs:
            w, h = int(vs[0].get("width", 0)), int(vs[0].get("height", 0))
            fps = _parse_rate(str(vs[0].get("avg_frame_rate", "0/1")))
            if (w, h) != (1080, 1920):
                errors.append(f"Invalid resolution {w}x{h}")
            if not (29.5 <= fps <= 30.5):
                errors.append(f"FPS {fps:.2f} outside [29.5, 30.5]")
            v_dur = _safe_float(vs[0].get("duration"), dur_s)
            a_dur = _safe_float(aus[0].get("duration"), dur_s) if aus else dur_s
            av_drift_s = abs(v_dur - a_dur)
            if av_drift_s >= 0.15:
                errors.append(f"A/V drift {av_drift_s:.3f}s >= 0.15s")
        if not (15.0 <= dur_s <= 40.0):
            errors.append(f"Duration {dur_s:.2f}s outside high-retention band [15, 40]s")

        eb = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4_path), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        im = re.findall(r"I:\s*([-\d.]+)\s*LUFS", eb.stderr)
        pm = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", eb.stderr)
        if im:
            lufs = _safe_float(im[-1])
        if pm:
            peak_db = _safe_float(pm[-1])
        if not (-16.0 <= lufs <= -11.5) or peak_db >= -0.3:
            errors.append(f"Audio loudness/peak out of target: lufs={lufs:.2f}, peak={peak_db:.2f}")

        blk = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(mp4_path), "-vf", "blackdetect=d=0.5:pix_th=0.05", "-an", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        blk_hits = len(re.findall(r"black_duration:", blk.stderr))
        if blk_hits > 0:
            errors.append(f"Detected {blk_hits} black segments")

        frz = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(mp4_path), "-vf", "freezedetect=n=0.001:d=2.0", "-an", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        frz_hits = len(re.findall(r"freeze_(?:start|duration):", frz.stderr))
        if frz_hits > 0:
            errors.append(f"Detected {frz_hits} frozen video segments >= 2.0s")

    rep = {
        "overall_pass": len(errors) == 0,
        "duration_s": round(dur_s, 3),
        "av_drift_s": round(av_drift_s, 4),
        "integrated_lufs": round(lufs, 2),
        "true_peak_db": round(peak_db, 2),
        "black_hits": blk_hits,
        "freeze_hits": frz_hits,
        "errors": errors,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    return rep
