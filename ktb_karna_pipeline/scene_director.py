"""Multiplane Phad/Pattachitra Scene Director (`BR-01`, `BR-03`, `BR-04`, `BR-05`).

High-speed zero-copy N32 compositor: draws cached ``2*W x H`` multiplane parallax plates
(``far``, ``mid``), stepped on-2s FK puppets with timeline-locked jaw envelopes, unified
parchment materiality (``paper_overlay``), and stationary Phad border directly into FFmpeg
``bgra`` rawvideo pipe without any captions or subtitles.
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
from typing import Any, Dict, List, Tuple

import skia

from .folk_art_textures import get_scene_plates
from .puppet_rig_engine import draw_puppet
from .schemas import SchemaValidationError, TARGET_FPS, TARGET_RESOLUTION

W, H = TARGET_RESOLUTION
FPS = TARGET_FPS


def _resolve_beat_at_time(
    t: float,
    beats: List[Dict[str, Any]],
    entries: List[Dict[str, Any]],
) -> Tuple[int, Dict[str, Any], Dict[str, Any], float]:
    """Locate active beat, timeline entry, and beat-relative time."""
    if not entries:
        b = beats[0]
        return 0, b, {"start_s": 0.0, "end_s": 2.0, "pause_after_s": 0.0, "env_30fps": [0.0]}, 0.0

    for idx, ent in enumerate(entries):
        s_t = float(ent.get("start_s", 0.0))
        e_t = float(ent.get("end_s", s_t))
        p_t = float(ent.get("pause_after_s", 0.0))
        span_end = e_t + p_t
        if t < span_end or idx == len(entries) - 1:
            b = beats[idx] if idx < len(beats) else beats[-1]
            return idx, b, ent, max(0.0, t - s_t)

    idx = len(entries) - 1
    b = beats[idx] if idx < len(beats) else beats[-1]
    return idx, b, entries[idx], 0.0


def _camera_pan_px(raw_pan: float) -> float:
    """Convert normalized scroll fraction in [-1, 1] or pixel pan into stage scroll pixels."""
    val = float(raw_pan)
    if abs(val) <= 1.0:
        return val * float(W) * 0.65
    return val


def _draw_seamless_plate(
    canvas: skia.Canvas,
    plate: skia.Image,
    offset_px: float,
    sampling: skia.SamplingOptions,
) -> None:
    """Draw a ``2*W x H`` horizontal repeating plate onto canvas in O(1) zero-alloc calls."""
    plate_w = float(plate.width())
    off = float(offset_px) % plate_w
    paint = skia.Paint()
    canvas.drawImage(plate, -off, 0.0, sampling, paint)
    if plate_w - off < float(W) + 2.0:
        canvas.drawImage(plate, plate_w - off, 0.0, sampling, paint)


def render_episode(
    script_path: str | Path,
    timeline_path: str | Path,
    master_audio_path: str | Path,
    output_mp4: str | Path,
    work_dir: str | Path | None = None,
) -> Dict[str, Any]:
    """Render full 1080x1920 30fps zero-caption KTB episode MP4 from pipeline artifacts."""
    sc_p = Path(script_path)
    tl_p = Path(timeline_path)
    aud_p = Path(master_audio_path)
    out_p = Path(output_mp4)
    if not sc_p.is_file():
        raise FileNotFoundError(f"Script file not found: {sc_p}")
    if not tl_p.is_file():
        raise FileNotFoundError(f"Timeline file not found: {tl_p}")
    if not aud_p.is_file():
        raise FileNotFoundError(f"Master audio file not found: {aud_p}")

    sc_data = json.loads(sc_p.read_text(encoding="utf-8"))
    if sc_data.get("captions_enabled") is not False:
        raise SchemaValidationError(
            f"Zero-caption enforcement: captions_enabled must be False, got {sc_data.get('captions_enabled')!r}"
        )

    tl_data = json.loads(tl_p.read_text(encoding="utf-8"))
    entries = list(tl_data.get("entries", []))
    beats = sorted(list(sc_data.get("beats", [])), key=lambda b: int(b.get("order", 0)))
    if not beats:
        raise ValueError("Script JSON has no beats to render")

    total_dur_s = float(tl_data.get("total_duration_s", 0.0))
    if total_dur_s <= 0.0:
        raise ValueError(f"Timeline total_duration_s must be positive, got {total_dur_s}")

    n_frames = max(2, int(round(total_dur_s * FPS)))
    exact_video_dur_s = n_frames / float(FPS)

    out_p.parent.mkdir(parents=True, exist_ok=True)
    w_dir = Path(work_dir) if work_dir else out_p.parent
    w_dir.mkdir(parents=True, exist_ok=True)

    # Pre-warm backdrop plates once per distinct scene in the script
    for b in beats:
        get_scene_plates(str(b.get("scene_id", "trio_stage")), W, H)

    # Native N32 (BGRA on Windows) zero-copy backing buffer for ultra-fast compositing
    info = skia.ImageInfo.MakeN32Premul(W, H)
    bgra_buf = bytearray(W * H * 4)
    surface = skia.Surface.MakeRasterDirect(info, bgra_buf, W * 4)
    canvas = surface.getCanvas()
    sampling = skia.SamplingOptions()
    paper_paint = skia.Paint(Alpha=44)

    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(aud_p),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-ar",
        "44100",
        "-b:a",
        "192k",
        "-t",
        f"{exact_video_dur_s:.4f}",
        str(out_p),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    cached_step_key: Tuple[int, int] | None = None
    last_written_bytes: bytes = b""

    try:
        for f_idx in range(n_frames):
            # Stepped KTB film exposure cadence: update poses & scroll camera on 2s (15Hz inside 30fps)
            step_idx = f_idx // 2
            step_t = (step_idx * 2) / float(FPS)
            b_idx, beat, ent, rel_t = _resolve_beat_at_time(step_t, beats, entries)

            step_key = (step_idx, b_idx)
            if cached_step_key == step_key and last_written_bytes:
                proc.stdin.write(last_written_bytes)
                continue

            sid = str(beat.get("scene_id", "trio_stage"))
            cue = beat.get("camera_cue", {})
            s_t = float(ent.get("start_s", 0.0))
            e_t = float(ent.get("end_s", s_t + 1.0))
            p_t = float(ent.get("pause_after_s", 0.0))
            beat_dur = max(0.25, (e_t - s_t) + p_t)
            prog = max(0.0, min(1.0, rel_t / beat_dur))

            p0 = _camera_pan_px(float(cue.get("pan_x0", 0.0)))
            p1 = _camera_pan_px(float(cue.get("pan_x1", 0.0)))
            base_off = float(b_idx) * 32.0
            scroll_px = base_off + p0 + (p1 - p0) * prog + 24.0 * prog
            z0 = float(cue.get("zoom0", 1.0))
            z1 = float(cue.get("zoom1", 1.0))
            zoom = z0 + (z1 - z0) * prog

            plates = get_scene_plates(sid, W, H)

            canvas.clear(0xFFF4E4C1)
            canvas.save()
            canvas.translate(W * 0.5, H * 0.56)
            canvas.scale(zoom, zoom)
            canvas.translate(-W * 0.5, -H * 0.56)

            _draw_seamless_plate(canvas, plates["far_plate"], 0.35 * scroll_px, sampling)
            _draw_seamless_plate(canvas, plates["mid_plate"], 1.00 * scroll_px, sampling)

            active_speaker = str(beat.get("speaker", ""))
            env_list = ent.get("env_30fps", [0.0])
            speech_dur = max(0.05, e_t - s_t)
            is_speaking_now = step_t < e_t
            if is_speaking_now and env_list:
                env_pos = int(min(len(env_list) - 1, max(0, round((rel_t / speech_dur) * (len(env_list) - 1)))))
                speech_amp = float(env_list[env_pos])
            else:
                speech_amp = 0.0

            is_tragic = bool(beat.get("is_tragic_peak", False))
            emotion = str(beat.get("emotion", ""))
            for act in beat.get("puppet_actions", []):
                char_id = str(act.get("character", ""))
                pose_state = dict(act)
                pose_state["emotion"] = emotion
                pose_state["is_tragic_peak"] = is_tragic
                if char_id == active_speaker and is_speaking_now:
                    pose_state["speech_amp"] = speech_amp
                    pose_state.pop("mouth", None)
                else:
                    pose_state["speech_amp"] = 0.0
                draw_puppet(canvas, char_id, pose_state, t=step_t, frame_idx=f_idx)

            canvas.restore()

            # Unify scene & puppets under parchment grain & stationary Phad border (`BR-01`, `BR-03`)
            canvas.drawImage(plates["paper_overlay"], 0.0, 0.0, sampling, paper_paint)
            canvas.drawImage(plates["border"], 0.0, 0.0, sampling, skia.Paint())
            surface.flushAndSubmit()

            last_written_bytes = bytes(bgra_buf)
            cached_step_key = step_key
            proc.stdin.write(last_written_bytes)

        proc.stdin.close()
        stderr_out = ""
        if proc.stderr is not None:
            stderr_out = proc.stderr.read().decode("utf-8", errors="replace")
            proc.stderr.close()
        rc = proc.wait()
        if rc != 0 or not out_p.is_file():
            raise RuntimeError(f"FFmpeg MP4 render failed (rc={rc}): {stderr_out}")
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise

    return {
        "mp4_path": str(out_p),
        "frames_rendered": n_frames,
        "duration_s": round(exact_video_dur_s, 4),
        "fps": FPS,
        "resolution": [W, H],
        "captions_enabled": False,
        "beats_rendered": len(beats),
    }
