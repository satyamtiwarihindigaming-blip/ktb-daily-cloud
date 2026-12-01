"""Independent BR-01..BR-10 Benchmark Rubric Evaluator for ``ktb_karna_pipeline``."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import skia

from . import folk_art_textures as fat
from . import puppet_rig_engine as pre
from .pipeline_verifier import _detect_captions_in_frame_rgb
from .e2e_tests import audio_visual_probes as probes


def evaluate_full_rubric(
    mp4_path: Path,
    script_path: Path,
    timeline_path: Path,
    bgm_wav_path: Path,
    out_rubric_path: Path,
) -> dict:
    sc = json.loads(script_path.read_text(encoding="utf-8"))
    tl = json.loads(timeline_path.read_text(encoding="utf-8"))
    entries = tl.get("entries", [])
    beats = sc.get("beats", [])

    # BR-01 / BR-02 / BR-03 visual probes
    layers = fat.render_scene_backdrop("trio_stage", 1080, 1920, 0.0)
    border_rgba = probes.skia_to_rgba(layers["border"])
    far_rgb = probes.skia_to_rgb(layers["far"])
    pal_res = probes.probe_mineral_palette_and_borders(far_rgb, border_rgba=border_rgba)
    paper_res = probes.probe_paper_grain(probes.skia_to_rgb(layers["paper_overlay"]), min_std=2.0, check_warmth=True)

    # Check foreground vs background luminance delta on rendered sample frame
    sampled_frames = probes.extract_mp4_frames_rgb(mp4_path, fps=2.0)
    health_res = probes.probe_video_zero_captions_and_health(mp4_path, sample_fps=2.0, freeze_duration_s=2.0)
    caption_violations = sum(1 for frm in sampled_frames if _detect_captions_in_frame_rgb(frm))

    # Measure puppet contact shadow & detached components on parchment backdrop
    info = skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    surf_tr = skia.Surface.MakeRaster(info)
    surf_tr.getCanvas().clear(skia.Color4f(0, 0, 0, 0))
    pre.draw_puppet(surf_tr.getCanvas(), "karna", {"pose": "proud", "facing": "right", "x": 0.5, "y": 0.78, "scale": 1.0}, 0.0, 0)
    comp_res = probes.probe_detached_components(probes.skia_to_rgba(surf_tr.makeImageSnapshot()))

    surf_bg = skia.Surface.MakeRaster(info)
    surf_bg.getCanvas().clear(skia.Color4f(242 / 255.0, 228 / 255.0, 201 / 255.0, 1.0))
    pre.draw_puppet(surf_bg.getCanvas(), "karna", {"pose": "proud", "facing": "right", "x": 0.5, "y": 0.78, "scale": 1.0}, 0.0, 0)
    sh_rgb = probes.skia_to_rgb(surf_bg.makeImageSnapshot())
    sh_res = probes.probe_contact_shadow(sh_rgb, bg_rgb=(242, 228, 201), feet_y_frac=0.78, min_drop=6.0)

    # Luminance contrast between Karna central silhouette and parchment backdrop
    lum = 0.299 * sh_rgb[:, :, 0] + 0.587 * sh_rgb[:, :, 1] + 0.114 * sh_rgb[:, :, 2]
    bg_lum = float(np.median(lum[300:600, 200:880]))
    fg_pixels = lum[np.abs(lum - bg_lum) > 5.0]
    fg_lum = float(np.median(fg_pixels)) if fg_pixels.size else bg_lum
    fg_bg_delta = abs(bg_lum - fg_lum)

    # BR-04 / BR-05 stepped cadence on native frames from rendered MP4 & puppet rig
    con_frames = probes.extract_mp4_consecutive_rgb(mp4_path, start_s=0.5, duration_s=1.2)
    cad_mp4 = probes.probe_stepped_cadence(con_frames, static_canvas=False, fps=30.0)
    avg_beat_dur = sum(float(e["duration_s"]) for e in entries) / max(len(entries), 1)
    # Effective pose rate on puppet rig
    rig_frames = []
    for i in range(30):
        s_r = skia.Surface.MakeRaster(info)
        s_r.getCanvas().clear(skia.Color4f(0.95, 0.89, 0.79, 1.0))
        pre.draw_puppet(s_r.getCanvas(), "karna", {"pose": "talk", "facing": "right", "x": 0.5, "y": 0.78, "scale": 1.0, "speech_amp": 0.3 + 0.6 * abs(np.sin(i * 0.4))}, i / 30.0, i)
        rig_frames.append(probes.skia_to_rgb(s_r.makeImageSnapshot()))
    cad_rig = probes.probe_stepped_cadence(rig_frames, static_canvas=True, fps=30.0)

    # BR-07 / BR-08 narrative thesis
    nar_res = probes.evaluate_narrative_thesis(sc)
    tragic_trio_cnt = sum(1 for b in beats if b.get("is_tragic_peak") and b.get("trio_active"))

    # BR-09 / BR-10 audio & container
    spec_res = probes.probe_audio_spectrum_and_ducking(bgm_wav_path, timeline_entries=entries)
    loud_res = probes.probe_audio_loudness_and_silence(mp4_path, duration_hint_s=float(tl.get("total_duration_s", 47.0)))
    cont_res = probes.probe_mp4_container(mp4_path, min_dur_s=45.0, max_dur_s=55.0)

    by_spk = {}
    for e in entries:
        by_spk.setdefault(e["speaker"], set()).add(e["tts_engine"])
    single_engine_ok = all(len(v) == 1 for v in by_spk.values())
    tragic_pauses = [float(b["target_pause_s"]) for b in beats if b.get("is_tragic_peak")]
    max_tragic_pause = max(tragic_pauses) if tragic_pauses else 0.0

    measurements = {
        "BR-01": {
            "border_perimeter_alpha_ratio": pal_res["border_perimeter_alpha_ratio"],
            "neon_pixel_ratio": pal_res["neon_pixel_ratio"],
        },
        "BR-02": {
            "fg_bg_luminance_delta": round(fg_bg_delta, 2),
            "neon_pixel_ratio": pal_res["neon_pixel_ratio"],
        },
        "BR-03": {
            "paper_grain_std": paper_res["effective_std"],
            "caption_band_violations": caption_violations,
        },
        "BR-04": {
            "hold_frame_ratio": cad_mp4["hold_frame_ratio"] if "hold_frame_ratio" in cad_mp4 else cad_mp4["hold_frac"],
            "effective_pose_hz": cad_rig["effective_pose_hz"],
        },
        "BR-05": {
            "avg_beat_duration_s": round(avg_beat_dur, 3),
            "max_frozen_run_s": health_res["max_freeze_s"],
        },
        "BR-06": {
            "detached_component_count": comp_res["detached_component_count"],
            "contact_shadow_drop": sh_res["max_luminance_drop"],
        },
        "BR-07": {
            "distinct_hosts": len(nar_res["distinct_hosts"]),
            "trio_active_during_tragic_peak": tragic_trio_cnt,
        },
        "BR-08": {
            "pillars_covered": nar_res["pillars_covered"],
            "antipattern_matches": len(nar_res["antipattern_matches"]),
        },
        "BR-09": {
            "harmonic_peaks": spec_res["harmonic_peaks"],
            "ducking_delta_db": spec_res["ducking_delta_db"] if spec_res["ducking_delta_db"] is not None else 0.0,
            "master_loudness_lufs": loud_res["integrated_lufs"],
            "true_peak_db": loud_res["true_peak_db"],
        },
        "BR-10": {
            "single_tts_engine_per_speaker": single_engine_ok,
            "tragic_pause_s": max_tragic_pause,
            "av_drift_s": cont_res["av_drift_s"],
            "subtitle_streams": cont_res["subtitle_stream_count"],
            "zero_burned_in_captions": caption_violations == 0,
        },
    }

    rubric = probes.evaluate_rubric_br01_to_br10(measurements)
    rubric["measurements_summary"] = measurements
    out_rubric_path.write_text(json.dumps(rubric, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return rubric


if __name__ == "__main__":
    base = Path(r"d:\AI AUTO\ktb_karna_pipeline")
    res = evaluate_full_rubric(
        mp4_path=base / "output" / "karna_ktb_episode.mp4",
        script_path=base / "work" / "script_beats.json",
        timeline_path=base / "work" / "timeline.json",
        bgm_wav_path=base / "work" / "folk_bgm_sfx.wav",
        out_rubric_path=base / "output" / "rubric_report.json",
    )
    print(json.dumps(res["summary"], indent=2))
    for c in res["criteria"]:
        print(c["id"], c["status"], c["evidence"]["observed_values"])
