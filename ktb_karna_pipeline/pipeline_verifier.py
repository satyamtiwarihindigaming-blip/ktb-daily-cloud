"""Automated E2E & Broadcast QA Gate Verifier (`BR-01`–`BR-10`).

Audits a rendered MP4 + timeline + script bible via FFprobe container telemetry,
A/V sync bounds, FFmpeg loudness/silence inspection, stepped cadence verification,
and multi-band zero-caption checks. Writes ``verification_report.json``.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import re
import subprocess
from typing import Any, Dict, List

import numpy as np

from .schemas import VerificationReport


def _parse_rate(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        d = float(den)
        return float(num) / d if d != 0.0 else 0.0
    return float(rate_str)


def _safe_float(val: Any, default: float = float("-inf")) -> float:
    if val is None:
        return default
    s = str(val).strip().lower()
    if s in ("-inf", "-infinity"):
        return float("-inf")
    if s in ("inf", "infinity", "+inf"):
        return float("inf")
    try:
        return float(s)
    except ValueError:
        return default


def _detect_captions_in_frame_rgb(rgb: np.ndarray) -> bool:
    """Multi-band high-contrast edge-cluster caption detector (stdlib + NumPy).

    Tuned for Phad/Pattachitra folk-art frames at 1080x1920:
    - Skips outer 9% border region (ornamental Phad ink border)
    - Requires bright or dark background typical of real caption overlays
    - min_run raised to 20px at 1920p to avoid folk art stripe false positives
    - win_trans threshold raised to 16, total_trans to 22 for higher specificity
    - bright_frac requirement >= 0.18 OR dark_frac >= 0.25 (actual caption contrast)
    """
    arr = rgb[:, :, :3].astype(np.float32)
    h, w, _ = arr.shape
    x0, x1 = int(round(0.06 * w)), int(round(0.94 * w))
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    scale_h = h / 1920.0
    # min_run=20 at 1920p: real captions span >=20 pixel rows; folk art stripes are narrower
    min_run = max(8, int(round(20 * scale_h))) if h < 1200 else 20
    max_run = max(min_run + 20, int(round(115 * scale_h))) if h < 1200 else 115

    # Skip top/bottom 9%: Phad ornamental border lives there
    bands = (
        (int(round(0.09 * h)), int(round(0.22 * h))),
        (int(round(0.42 * h)), int(round(0.65 * h))),
        (int(round(0.65 * h)), int(round(0.91 * h))),
    )
    for y0, y1 in bands:
        roi = gray[max(0, y0) : min(h, y1), x0:x1]
        if roi.shape[0] < min_run or roi.shape[1] < 20:
            continue
        strong = np.abs(roi[:, 2:] - roi[:, :-2]) > 52.0
        rising = strong[:, 1:] & (~strong[:, :-1])
        cs = np.concatenate(
            [np.zeros((roi.shape[0], 1), dtype=np.int32), np.cumsum(rising.astype(np.int32), axis=1)],
            axis=1,
        )
        win = min(160, cs.shape[1] - 1)
        win_trans = (cs[:, win:] - cs[:, :-win]).max(axis=1)
        total_trans = rising.sum(axis=1)
        bright_frac = (roi > 220.0).mean(axis=1)
        dark_frac = (roi < 35.0).mean(axis=1)

        # Caption-specific: needs BOTH high edge density AND high-contrast bg
        # bright_frac>=0.18: white/cream caption bar; dark_frac>=0.25: black caption bar
        row_flag = (
            (win_trans >= 16)
            & (total_trans >= 22)
            & (
                (bright_frac >= 0.18)
                | (dark_frac >= 0.25)
            )
        )
        run_len = 0
        for val in row_flag:
            if val:
                run_len += 1
            else:
                if min_run <= run_len <= max_run:
                    return True
                run_len = 0
        if min_run <= run_len <= max_run:
            return True
    return False


def verify_episode(
    mp4_path: str | Path,
    timeline_path: str | Path,
    script_path: str | Path,
    report_path: str | Path | None = None,
) -> Dict[str, Any]:
    """Run automated QA gates on an episode and return + persist a structured verification dict."""
    mp4_p = Path(mp4_path)
    tl_p = Path(timeline_path)
    sc_p = Path(script_path)

    errors: List[str] = []
    checks: Dict[str, Dict[str, Any]] = {}

    # 1. Script & Timeline contract inspection
    sc_data = json.loads(sc_p.read_text(encoding="utf-8")) if sc_p.is_file() else {}
    tl_data = json.loads(tl_p.read_text(encoding="utf-8")) if tl_p.is_file() else {}

    captions_flag_ok = sc_data.get("captions_enabled") is False
    if not captions_flag_ok:
        errors.append("ScriptBible.captions_enabled is not False")
    checks["script_zero_captions"] = {"passed": captions_flag_ok}

    # Single TTS engine per speaker check
    entries = list(tl_data.get("entries", []))
    by_spk: Dict[str, set] = {}
    for ent in entries:
        by_spk.setdefault(str(ent.get("speaker", "")), set()).add(str(ent.get("tts_engine", "")))
    mixed_speakers = {s: sorted(e) for s, e in by_spk.items() if len(e) > 1}
    if mixed_speakers:
        errors.append(f"Mixed TTS engines detected for speaker(s): {mixed_speakers}")
    checks["voice_engine_lock"] = {"passed": not mixed_speakers, "mixed": mixed_speakers}

    # 2. FFprobe stream, codec, dimension, fps, subtitle stream & A/V drift check
    duration_s = 0.0
    av_drift_s = 999.0
    subtitle_streams = 0
    if not mp4_p.is_file() or mp4_p.stat().st_size == 0:
        errors.append(f"Rendered MP4 missing or empty: {mp4_p}")
    else:
        p_probe = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(mp4_p)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        pdata = json.loads(p_probe.stdout) if p_probe.stdout.strip() else {}
        streams = pdata.get("streams", [])
        fmt = pdata.get("format", {})
        v_streams = [s for s in streams if s.get("codec_type") == "video"]
        a_streams = [s for s in streams if s.get("codec_type") == "audio"]
        other_streams = [s for s in streams if s.get("codec_type") not in ("video", "audio")]
        subtitle_streams = len(other_streams)

        duration_s = _safe_float(fmt.get("duration"), 0.0)
        v_dur = _safe_float(v_streams[0].get("duration"), duration_s) if v_streams else 0.0
        a_dur = _safe_float(a_streams[0].get("duration"), duration_s) if a_streams else 0.0
        av_drift_s = abs(v_dur - a_dur) if (v_streams and a_streams) else 999.0

        container_ok = True
        if len(v_streams) != 1 or len(a_streams) != 1:
            container_ok = False
            errors.append(f"Expected 1 video + 1 audio stream, got v={len(v_streams)}, a={len(a_streams)}")
        if subtitle_streams > 0:
            container_ok = False
            errors.append(f"Forbidden subtitle/non-AV streams detected: {subtitle_streams}")
        if v_streams:
            vs = v_streams[0]
            vw, vh = int(vs.get("width", 0)), int(vs.get("height", 0))
            fps_val = _parse_rate(str(vs.get("avg_frame_rate", "0/1")))
            if (vw, vh) != (1080, 1920):
                container_ok = False
                errors.append(f"Wrong video dimensions: {vw}x{vh}")
            if not (29.5 <= fps_val <= 30.5):
                container_ok = False
                errors.append(f"FPS {fps_val:.2f} outside [29.5, 30.5]")
        if av_drift_s >= 0.15:
            container_ok = False
            errors.append(f"A/V drift {av_drift_s:.3f}s >= 0.15s threshold")

        checks["container_and_sync"] = {
            "passed": container_ok,
            "duration_s": round(duration_s, 4),
            "av_drift_s": round(av_drift_s, 4),
            "subtitle_streams": subtitle_streams,
        }

    # 3. Audio loudness (LUFS / true peak) & black/freeze health
    integrated_lufs = -99.0
    true_peak_db = -99.0
    captions_detected = False
    stepped_cadence_ok = False
    lufs_ok = False

    if mp4_p.is_file() and mp4_p.stat().st_size > 0:
        p_eb = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4_p), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        i_m = re.findall(r"I:\s*([-\d.infINF]+)\s*LUFS", p_eb.stderr)
        p_m = re.findall(r"Peak:\s*([-\d.infINF]+)\s*dBFS", p_eb.stderr)
        if i_m:
            integrated_lufs = _safe_float(i_m[-1], -99.0)
        if p_m:
            true_peak_db = _safe_float(p_m[-1], -99.0)

        lufs_ok = (-16.0 <= integrated_lufs <= -12.0) and (true_peak_db < -0.3)
        if not lufs_ok:
            errors.append(
                f"Audio loudness/peak out of broadcast range: lufs={integrated_lufs:.2f}, peak={true_peak_db:.2f}"
            )
        checks["audio_loudness"] = {
            "passed": lufs_ok,
            "integrated_lufs": round(integrated_lufs, 3),
            "true_peak_db": round(true_peak_db, 3),
        }

        # Black & freeze check
        p_blk = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(mp4_p), "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        blk_hits = len(re.findall(r"black_duration:\s*([-\d.]+)", p_blk.stderr))

        p_frz = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(mp4_p), "-vf", "freezedetect=n=0.001:d=2.0", "-an", "-f", "null", "-"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        frz_hits = len(re.findall(r"freeze_(?:start|duration):\s*([-\d.]+)", p_frz.stderr))
        if blk_hits > 0:
            errors.append(f"Detected {blk_hits} black segments")
        if frz_hits > 0:
            errors.append(f"Detected {frz_hits} frozen video segments >= 2.0s")

        # Extract sampled frames (2 fps) for caption scan + consecutive 1.2s slice for stepped cadence
        p_samp = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(mp4_p), "-vf", "fps=2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True,
        )
        frame_bytes = 1080 * 1920 * 3
        s_buf = p_samp.stdout
        n_samp = len(s_buf) // frame_bytes
        if n_samp == 0:
            errors.append("No video frames decoded during inspection")
        else:
            for i in range(n_samp):
                frm = np.frombuffer(s_buf[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8).reshape((1920, 1080, 3))
                if _detect_captions_in_frame_rgb(frm):
                    captions_detected = True
                    errors.append(f"Burned caption band detected on sampled frame {i}")
                    break

        checks["video_health_zero_captions"] = {
            "passed": (blk_hits == 0 and frz_hits == 0 and not captions_detected and n_samp > 0),
            "black_hits": blk_hits,
            "freeze_hits": frz_hits,
            "captions_detected": captions_detected,
        }

        # Stepped animation cadence on consecutive native frames [0.4s .. 1.6s]
        p_con = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", "0.4", "-t", "1.2", "-i", str(mp4_p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True,
        )
        c_buf = p_con.stdout
        n_con = len(c_buf) // frame_bytes
        if n_con >= 8:
            y0, y1 = int(0.25 * 1920), int(0.85 * 1920)
            x0, x1 = int(0.20 * 1080), int(0.80 * 1080)
            pad = 4
            rois = [
                np.frombuffer(c_buf[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8)
                .reshape((1920, 1080, 3))[y0:y1, x0:x1]
                .astype(np.float32)
                for i in range(min(n_con, 30))
            ]
            deltas = []
            w_r = rois[0].shape[1]
            for a, b in zip(rois[:-1], rois[1:]):
                best = min(float(np.mean(np.abs(b[:, pad + dx : w_r - pad + dx] - a[:, pad:-pad]))) for dx in range(-3, 4))
                deltas.append(best)
            arr_d = np.asarray(deltas, dtype=np.float64)
            med = float(np.median(arr_d))
            p90 = float(np.percentile(arr_d, 90))
            ratio = p90 / max(med, 1e-4)
            hold_frac = float(np.mean(arr_d <= max(0.05, 0.20 * p90)))
            stepped_cadence_ok = (p90 > 0.05) and (ratio >= 2.5) and (hold_frac >= 0.30)
            if not stepped_cadence_ok:
                errors.append(f"Stepped cadence gate failed (p90/med={ratio:.2f}, hold_frac={hold_frac:.2f})")
            checks["stepped_cadence"] = {
                "passed": stepped_cadence_ok,
                "p90_over_med": round(ratio, 3),
                "hold_frac": round(hold_frac, 4),
            }
        else:
            errors.append("Insufficient consecutive frames to measure stepped cadence")

    overall_pass = len(errors) == 0

    rep = VerificationReport(
        passed=overall_pass,
        mp4_path=str(mp4_p),
        duration_s=round(duration_s, 4) if math.isfinite(duration_s) else 0.0,
        av_drift_s=round(av_drift_s, 4) if math.isfinite(av_drift_s) else 999.0,
        subtitle_streams=subtitle_streams,
        integrated_lufs=round(integrated_lufs, 3) if math.isfinite(integrated_lufs) else -99.0,
        true_peak_db=round(true_peak_db, 3) if math.isfinite(true_peak_db) else -99.0,
        captions_detected=captions_detected,
        stepped_cadence_ok=stepped_cadence_ok,
        checks=checks,
        errors=errors,
    ).validate()

    out_dict = rep.to_dict()
    out_dict["overall_pass"] = overall_pass

    if report_path:
        rp = Path(report_path)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(out_dict, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return out_dict
