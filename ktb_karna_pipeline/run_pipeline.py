"""End-to-End Orchestrator for ``ktb_karna_pipeline`` ("Karna galat nahi tha").

Runs M1 (narrative_script) -> M3 (voice_actor + folk_audio_engine) -> M4 (scene_director +
pipeline_verifier), generating ``output/karna_ktb_episode.mp4`` and QA report.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
from typing import Any, Dict

from .folk_audio_engine import synthesize_folk_audio
from .narrative_script import generate_script_beats
from .pipeline_verifier import verify_episode
from .scene_director import render_episode
from .voice_actor import synthesize_dialogue

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_WORK_DIR = BASE_DIR / "work"
DEFAULT_OUTPUT_DIR = BASE_DIR / "output"


def run_full_pipeline(
    work_dir: str | Path = DEFAULT_WORK_DIR,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    offline: bool = False,
) -> Dict[str, Any]:
    """Execute full end-to-end KTB Karna episode generation & QA verification."""
    w_dir = Path(work_dir)
    o_dir = Path(output_dir)
    w_dir.mkdir(parents=True, exist_ok=True)
    o_dir.mkdir(parents=True, exist_ok=True)

    script_path = w_dir / "script_beats.json"
    print(f"[1/5] Generating KTB Karna 12-beat script -> {script_path}")
    generate_script_beats(script_path)

    print(f"[2/5] Synthesizing Hindi voice-locked dialogue (offline={offline})...")
    va_res = synthesize_dialogue(script_path, work_dir=w_dir, offline=offline)

    print("[3/5] Synthesizing multi-harmonic Indian folk instruments + -14 LUFS ducking...")
    fa_res = synthesize_folk_audio(
        va_res["timeline_path"],
        dialogue_wav_path=va_res["dialogue_master_path"],
        work_dir=w_dir,
    )

    out_mp4 = o_dir / "karna_ktb_episode.mp4"
    print(f"[4/5] Rendering Phad/Pattachitra puppet episode (zero captions) -> {out_mp4}")
    sd_res = render_episode(
        script_path=script_path,
        timeline_path=va_res["timeline_path"],
        master_audio_path=fa_res["master_audio_path"],
        output_mp4=out_mp4,
        work_dir=w_dir,
    )

    rep_path = o_dir / "verification_report.json"
    print(f"[5/5] Running automated E2E QA verification -> {rep_path}")
    rep = verify_episode(
        mp4_path=out_mp4,
        timeline_path=va_res["timeline_path"],
        script_path=script_path,
        report_path=rep_path,
    )
    # Also persist canonical copy inside work/verification_report.json
    (w_dir / "verification_report.json").write_text(
        json.dumps(rep, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Extract 6 representative preview stills for visual inspection
    previews_dir = o_dir / "previews"
    previews_dir.mkdir(parents=True, exist_ok=True)
    dur_total = float(rep.get("duration_s", 45.0))
    stamps = [
        ("01_trio_hook", min(1.0, dur_total * 0.03)),
        ("02_drona_rejection", min(dur_total * 0.30, dur_total - 2.0)),
        ("03_duryodhana_crown", min(dur_total * 0.45, dur_total - 2.0)),
        ("04_kavach_sacrifice", min(dur_total * 0.65, dur_total - 2.0)),
        ("05_kurukshetra_wheel", min(dur_total * 0.80, dur_total - 1.5)),
        ("06_trio_reverent_loop", max(0.5, dur_total - 1.2)),
    ]
    preview_paths = []
    for name, ts in stamps:
        jpg = previews_dir / f"{name}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", str(out_mp4), "-vframes", "1", "-q:v", "2", str(jpg)],
            capture_output=True,
        )
        if jpg.is_file():
            preview_paths.append(str(jpg))

    return {
        "overall_pass": rep.get("overall_pass", False),
        "mp4_path": str(out_mp4),
        "report_path": str(rep_path),
        "previews": preview_paths,
        "voice": va_res,
        "audio": fa_res,
        "render": sd_res,
        "verification": rep,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run KTB Karna Galat Nahi Tha End-to-End Pipeline")
    parser.add_argument("--work-dir", default=str(DEFAULT_WORK_DIR), help="Working artifacts directory")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR), help="Output episode directory")
    parser.add_argument("--offline", action="store_true", help="Use deterministic offline speech synthesis")
    args = parser.parse_args()

    result = run_full_pipeline(work_dir=args.work_dir, output_dir=args.output_dir, offline=args.offline)
    print(json.dumps({"overall_pass": result["overall_pass"], "mp4_path": result["mp4_path"], "report_path": result["report_path"]}, indent=2))
    if not result["overall_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
