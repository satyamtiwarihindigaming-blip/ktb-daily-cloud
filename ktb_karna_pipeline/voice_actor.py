"""Voice-locked Hindi character synthesis & 30fps lip-sync envelope extractor (`BR-10`).

Supports:
  1. ``offline=True`` deterministic formant-syllable synthesis (zero network, fast unit tests).
  2. ``offline=False`` neural Hindi TTS using ``edge-tts`` uniformly across all speakers
     (strict single-engine consistency per speaker & per reel, zero mid-reel fallback),
     passed through FFmpeg vocal warmth/presence DSP.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
from pathlib import Path
import subprocess
import time
from typing import Any, Dict, List, Tuple
import wave

import numpy as np

from .schemas import (
    TARGET_FPS,
    VALID_SPEAKERS,
    TimelineEntry,
    TimelineManifest,
    load_script_bible,
)

SAMPLE_RATE: int = 44100
SPEAKING_ENV_FPS: int = TARGET_FPS

# Locked per-character voice casting (uniform engine: edge_tts in live mode)
VOICE_PROFILES: Dict[str, Dict[str, Any]] = {
    "host_krish": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "+12%",
        "pitch": "+12Hz",
        "formant_f0": 175.0,
        "wpm_scale": 1.0,
    },
    "host_trish": {
        "edge_voice": "hi-IN-SwaraNeural",
        "rate": "+2%",
        "pitch": "+2Hz",
        "formant_f0": 235.0,
        "wpm_scale": 1.0,
    },
    "host_baltiboy": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "+5%",
        "pitch": "+18Hz",
        "formant_f0": 198.0,
        "wpm_scale": 1.0,
    },
    "karna": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "-6%",
        "pitch": "-8Hz",
        "formant_f0": 122.0,
        "wpm_scale": 1.0,
    },
    "drona": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "-8%",
        "pitch": "-12Hz",
        "formant_f0": 108.0,
        "wpm_scale": 1.0,
    },
    "duryodhana": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "-4%",
        "pitch": "-10Hz",
        "formant_f0": 115.0,
        "wpm_scale": 1.0,
    },
    "indra": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "-3%",
        "pitch": "+5Hz",
        "formant_f0": 152.0,
        "wpm_scale": 1.0,
    },
    "krishna": {
        "edge_voice": "hi-IN-MadhurNeural",
        "rate": "-10%",
        "pitch": "-6Hz",
        "formant_f0": 128.0,
        "wpm_scale": 1.0,
    },
}


def _word_count(text: str) -> int:
    return len([tok for tok in text.strip().split() if tok])


def _synthesize_offline_speech(
    text: str,
    speaker: str,
    sample_rate: int = SAMPLE_RATE,
) -> np.ndarray:
    """Synthesize deterministic syllable-modulated formant Hindi speech waves in NumPy."""
    prof = VOICE_PROFILES.get(speaker, VOICE_PROFILES["karna"])
    f0_base = float(prof["formant_f0"])
    words = max(1, _word_count(text))
    duration_s = max(0.85, min(6.0, 0.42 + words * 0.41))
    n = int(round(duration_s * sample_rate))
    t = np.arange(n, dtype=np.float64) / sample_rate

    seed_bytes = hashlib.sha256(f"{speaker}:{text}".encode("utf-8")).digest()
    seed = int.from_bytes(seed_bytes[:4], "little")
    rng = np.random.default_rng(seed)

    # Syllable amplitude modulation (~3.6 - 5.2 Hz cadence with micro-pauses)
    n_syl = max(2, min(28, int(round(words * 2.2))))
    syllable_env = np.zeros(n, dtype=np.float64)
    step = n / float(n_syl)
    for k in range(n_syl):
        s_idx = int(k * step)
        e_idx = min(n, int((k + 0.78) * step))
        if e_idx > s_idx:
            win = np.hanning(e_idx - s_idx)
            amp = rng.uniform(0.55, 1.0)
            syllable_env[s_idx:e_idx] = np.maximum(syllable_env[s_idx:e_idx], win * amp)

    # Intonation contour (gently dipping or rising at question/exclamation)
    pitch_mod = 1.0 + 0.08 * np.sin(2.0 * math.pi * 1.4 * t)
    if "?" in text:
        pitch_mod += 0.12 * (t / max(duration_s, 1e-6)) ** 2
    f0 = f0_base * pitch_mod
    phase = 2.0 * math.pi * np.cumsum(f0) / sample_rate

    # Glottal + formant approximation (F1 ~ 550Hz, F2 ~ 1450Hz, F3 ~ 2600Hz)
    sig = (
        0.55 * np.sin(phase)
        + 0.35 * np.sin(2.0 * phase + 0.4)
        + 0.25 * np.sin(3.0 * phase + 0.8)
        + 0.18 * np.sin(2.0 * math.pi * 560.0 * t)
        + 0.12 * np.sin(2.0 * math.pi * 1450.0 * t)
        + 0.06 * rng.normal(0.0, 1.0, size=n)
    )
    sig *= syllable_env

    # Normalize safely below clipping
    rms = float(np.sqrt(np.mean(sig ** 2))) + 1e-12
    sig = sig * (0.18 / rms)
    peak = float(np.max(np.abs(sig)))
    if peak > 0.85:
        sig = sig * (0.85 / peak)

    fade = min(int(0.015 * sample_rate), n // 10)
    if fade > 0:
        sig[:fade] *= np.linspace(0.0, 1.0, fade)
        sig[-fade:] *= np.linspace(1.0, 0.0, fade)
    return sig.astype(np.float32)


async def _edge_tts_to_mp3(text: str, voice: str, rate: str, pitch: str, out_mp3: Path) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await comm.save(str(out_mp3))


def _postprocess_mp3_to_wav(mp3_path: Path, wav_path: Path, speaker: str, pitch_factor: float = 1.0) -> np.ndarray:
    """Apply subtle broadcast warmth + presence DSP without any cross-engine fallback."""
    filters: List[str] = []
    if abs(pitch_factor - 1.0) > 0.01:
        shifted_sr = int(round(SAMPLE_RATE * pitch_factor))
        tempo_comp = max(0.7, min(1.4, 1.0 / pitch_factor))
        filters.append(f"asetrate={shifted_sr},aresample={SAMPLE_RATE},atempo={tempo_comp:.3f}")
    filters.extend([
        "lowshelf=f=75:g=-12",
        "equalizer=f=130:t=q:w=1.2:g=2.5",
        "equalizer=f=3200:t=q:w=1.5:g=2.0",
        "acompressor=threshold=-18dB:ratio=2.5:attack=15:release=120",
    ])
    if speaker == "krishna":
        filters.append("aecho=0.8:0.7:28:0.18")
    af = ",".join(filters)
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(mp3_path),
            "-af",
            af,
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "1",
            "-sample_fmt",
            "s16",
            str(wav_path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not wav_path.is_file():
        raise RuntimeError(f"FFmpeg voice DSP failed for {mp3_path.name}: {proc.stderr}")

    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return _trim_silence(pcm, SAMPLE_RATE)


def _synthesize_edge_tts(text: str, speaker: str, tmp_dir: Path, beat_id: str) -> np.ndarray:
    prof = VOICE_PROFILES.get(speaker, VOICE_PROFILES["karna"])
    mp3_path = tmp_dir / f"_{beat_id}_raw.mp3"
    wav_path = tmp_dir / f"_{beat_id}_dsp.wav"

    last_err: Exception | None = None
    configs = [
        (prof["rate"], prof["pitch"]),
        (prof["rate"], "+0Hz"),
        ("+0%", "+0Hz"),
    ]
    for attempt in range(4):
        rate, pitch = configs[min(attempt, len(configs) - 1)]
        try:
            if attempt > 0:
                time.sleep(1.5 * attempt)
            asyncio.run(_edge_tts_to_mp3(text, prof["edge_voice"], rate, pitch, mp3_path))
            if mp3_path.is_file() and mp3_path.stat().st_size > 0:
                break
        except Exception as exc:
            last_err = exc
    else:
        raise RuntimeError(f"edge_tts failed for beat {beat_id} ({speaker}): {last_err}")

    time.sleep(0.35)
    return _postprocess_mp3_to_wav(mp3_path, wav_path, speaker, pitch_factor=1.0)


def _synthesize_gtts(text: str, speaker: str, tmp_dir: Path, beat_id: str) -> np.ndarray:
    """Synthesize Hindi voice via gTTS + per-speaker pitch shaping (uniform cloud engine)."""
    from gtts import gTTS

    mp3_path = tmp_dir / f"_{beat_id}_gtts.mp3"
    wav_path = tmp_dir / f"_{beat_id}_gtts_dsp.wav"
    tts = gTTS(text=text, lang="hi", tld="co.in", slow=False)
    tts.save(str(mp3_path))
    pitch_map = {
        "host_krish": 1.08,
        "host_trish": 1.15,
        "host_baltiboy": 1.12,
        "karna": 0.90,
        "drona": 0.84,
        "duryodhana": 0.88,
        "indra": 1.03,
        "krishna": 0.92,
    }
    return _postprocess_mp3_to_wav(mp3_path, wav_path, speaker, pitch_factor=pitch_map.get(speaker, 1.0))


def _trim_silence(audio: np.ndarray, sr: int, thresh: float = 0.012) -> np.ndarray:
    if audio.size == 0:
        return audio
    idx = np.where(np.abs(audio) > thresh)[0]
    if idx.size == 0:
        return audio
    s0 = max(0, int(idx[0]) - int(0.03 * sr))
    s1 = min(audio.size, int(idx[-1]) + int(0.05 * sr))
    return audio[s0:s1].astype(np.float32)


def _extract_env_30fps(audio: np.ndarray, sr: int, duration_s: float) -> Tuple[List[float], List[float]]:
    n_frames = max(1, int(round(duration_s * SPEAKING_ENV_FPS)))
    hop = max(1, int(round(audio.size / n_frames)))
    vals: List[float] = []
    for i in range(n_frames):
        s_i = min(audio.size, i * hop)
        e_i = min(audio.size, s_i + hop)
        seg = audio[s_i:e_i]
        rms = float(np.sqrt(np.mean(seg ** 2))) if seg.size else 0.0
        vals.append(rms)

    arr = np.asarray(vals, dtype=np.float64)
    p_max = float(np.percentile(arr, 96)) if arr.size else 1.0
    if p_max <= 1e-6:
        norm = np.zeros_like(arr)
    else:
        norm = np.clip(arr / p_max, 0.0, 1.0)
    # Smooth slightly with 3-tap moving average while keeping dynamic range crisp
    if norm.size >= 3:
        smoothed = np.convolve(norm, np.array([0.2, 0.6, 0.2]), mode="same")
        norm = np.clip(smoothed, 0.0, 1.0)

    env_list = [round(float(v), 4) for v in norm]
    # Accent peaks (>= 0.55, separated by >= 0.25s = 8 frames)
    accent_peaks_rel: List[float] = []
    last_peak_frame = -10
    for idx, val in enumerate(env_list):
        if val >= 0.55 and (idx - last_peak_frame) >= 8:
            accent_peaks_rel.append(round(idx / float(SPEAKING_ENV_FPS), 3))
            last_peak_frame = idx
    return env_list, accent_peaks_rel


def _write_pcm16_wav(path: Path, samples: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) if samples.size else 0.0
    if peak > 0.92:
        samples = samples * (0.92 / peak)
    pcm16 = np.clip(np.round(samples * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def synthesize_dialogue(
    script_path: str | Path,
    output_dir: str | Path | None = None,
    work_dir: str | Path | None = None,
    timeline_path: str | Path | None = None,
    dialogue_wav_path: str | Path | None = None,
    offline: bool = False,
    test_mode: bool = False,
    use_offline: bool = False,
    deterministic: bool = True,
    allow_cloud_fallback: bool = False,
) -> Dict[str, Any]:
    """Synthesize dialogue WAV per beat, write ``timeline.json`` and ``dialogue_master.wav``.

    Never falls back silently mid-reel between TTS engines (`BR-10`). If ``allow_cloud_fallback``
    is enabled and ``edge_tts`` is blocked on a cloud runner, the entire reel is cleanly restarted
    from Beat 1 using ``gtts`` uniformly for every speaker.
    """
    sc_p = Path(script_path)
    if not sc_p.is_file():
        raise FileNotFoundError(f"Script file not found: {sc_p}")

    out_root = Path(work_dir or output_dir or (sc_p.parent))
    out_root.mkdir(parents=True, exist_ok=True)
    beats_dir = out_root / "voice_beats"
    beats_dir.mkdir(parents=True, exist_ok=True)

    tl_out = Path(timeline_path) if timeline_path else (out_root / "timeline.json")
    dlg_out = Path(dialogue_wav_path) if dialogue_wav_path else (out_root / "dialogue_master.wav")

    raw_data = json.loads(sc_p.read_text(encoding="utf-8"))
    # Strict semantic validation of beat fields (even on compact 2-beat test fixtures)
    beats = raw_data.get("beats", [])
    if not isinstance(beats, list) or not beats:
        raise ValueError("Script JSON has no beats")

    is_offline = bool(offline or test_mode or use_offline)
    engine_name = "offline" if is_offline else "edge_tts"

    # Sort beats sequentially
    beats_sorted = sorted(beats, key=lambda b: int(b.get("order", 0)))

    def _synthesize_all_beats(active_engine: str) -> Tuple[List[Dict[str, Any]], List[Tuple[float, np.ndarray]], float]:
        entries_loc: List[Dict[str, Any]] = []
        audio_loc: List[Tuple[float, np.ndarray]] = []
        cursor_s = 0.0
        for idx, beat in enumerate(beats_sorted):
            beat_id = str(beat.get("beat_id", f"beat_{idx + 1}"))
            speaker = str(beat.get("speaker", ""))
            if speaker not in VALID_SPEAKERS:
                raise ValueError(f"Invalid speaker {speaker!r} in beat {beat_id!r}")

            text = str(beat.get("hindi_text", ""))
            if not text.strip():
                raise ValueError(f"Empty hindi_text in beat {beat_id!r}")

            pause_s = float(beat.get("target_pause_s", 0.2))
            if pause_s < 0.0:
                raise ValueError(f"Negative target_pause_s ({pause_s}) in beat {beat_id!r}")

            beat_wav = beats_dir / f"{beat_id}.wav"
            if active_engine == "offline":
                samples = _synthesize_offline_speech(text, speaker, SAMPLE_RATE)
            elif active_engine == "gtts":
                samples = _synthesize_gtts(text, speaker, beats_dir, beat_id)
            else:
                samples = _synthesize_edge_tts(text, speaker, beats_dir, beat_id)

            _write_pcm16_wav(beat_wav, samples, SAMPLE_RATE)
            dur_s = round(samples.size / float(SAMPLE_RATE), 4)
            start_s = round(cursor_s, 4)
            end_s = round(start_s + dur_s, 4)

            env_30fps, rel_peaks = _extract_env_30fps(samples, SAMPLE_RATE, dur_s)
            global_peaks = [round(start_s + p, 3) for p in rel_peaks]

            te = TimelineEntry(
                beat_id=beat_id,
                speaker=speaker,
                wav_path=str(beat_wav),
                start_s=start_s,
                end_s=end_s,
                duration_s=dur_s,
                pause_after_s=round(pause_s, 4),
                env_30fps=env_30fps,
                accent_peaks_s=global_peaks,
                tts_engine=active_engine,
            ).validate()

            ent_dict = te.to_dict()
            ent_dict["scene_id"] = str(beat.get("scene_id", "trio_stage"))
            ent_dict["music_cue"] = str(beat.get("music_cue", "folk_drone"))
            ent_dict["is_tragic_peak"] = bool(beat.get("is_tragic_peak", False))
            ent_dict["trio_active"] = bool(beat.get("trio_active", False))
            entries_loc.append(ent_dict)

            audio_loc.append((start_s, samples))
            cursor_s = end_s + pause_s
        return entries_loc, audio_loc, cursor_s

    try:
        entries, audio_segments, cursor_s = _synthesize_all_beats(engine_name)
    except Exception as exc:
        if allow_cloud_fallback and not is_offline:
            print(f"[VoiceActor] edge_tts unavailable on cloud runner ({exc}); restarting ALL beats uniformly with gTTS...")
            engine_name = "gtts"
            entries, audio_segments, cursor_s = _synthesize_all_beats(engine_name)
        else:
            raise

    total_dur_s = round(max(cursor_s, 0.1), 4)
    total_samples = max(1, int(round(total_dur_s * SAMPLE_RATE)))
    master_dlg = np.zeros(total_samples, dtype=np.float32)

    for start_s, seg in audio_segments:
        s_i = int(round(start_s * SAMPLE_RATE))
        e_i = min(total_samples, s_i + seg.size)
        if e_i > s_i:
            master_dlg[s_i:e_i] += seg[: e_i - s_i]

    _write_pcm16_wav(dlg_out, master_dlg, SAMPLE_RATE)

    manifest = TimelineManifest(
        total_duration_s=total_dur_s,
        fps=TARGET_FPS,
        sample_rate=SAMPLE_RATE,
        entries=entries,
    ).validate()

    manifest_dict = manifest.to_dict()
    manifest_dict["entries"] = entries
    tl_out.write_text(json.dumps(manifest_dict, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "timeline_path": str(tl_out),
        "dialogue_master_path": str(dlg_out),
        "total_duration_s": total_dur_s,
        "tts_engine": engine_name,
        "beat_count": len(entries),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="KTB Karna Voice Actor Synthesizer")
    parser.add_argument("--script", required=True, help="Path to script_beats.json")
    parser.add_argument("--work-dir", required=True, help="Output work directory")
    parser.add_argument("--offline", action="store_true", help="Use deterministic offline formant synthesis")
    args = parser.parse_args()
    res = synthesize_dialogue(args.script, work_dir=args.work_dir, offline=args.offline)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
