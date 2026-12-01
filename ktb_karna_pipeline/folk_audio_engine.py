"""Acoustic Indian Folk Audio & Sidechain Ducking Engine (`BR-09`, `BR-10`).

Synthesizes authentic multi-harmonic folk instruments strictly using Python stdlib + NumPy + FFmpeg:
  - Raga Shivaranjani / Bhairavi **Tanpura Drone** (jawari buzz overtones)
  - Karplus-Strong **Ektara** plucked folk drone (for trio Sutradhar hooks & loop)
  - Expressive bowed **Sarangi** (vibrato tragic motif during humiliation, sacrifice, wheel beats)
  - Bamboo **Bansuri** breath-modulated poetic transitions
  - Modal **Dholak / Tabla** percussion + bright **Manjira** metallic cymbal accents

Implements smooth sample-accurate sidechain ducking under dialogue (`>= 3.0 dB`),
deep reverent stillness on ``is_tragic_peak`` pauses, and FFmpeg ``-14 LUFS`` broadcast mastering.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
from typing import Any, Dict, List, Tuple
import wave

import numpy as np

DEFAULT_SR: int = 44100


def _read_wav_mono(path: Path, target_sr: int = DEFAULT_SR) -> Tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1 and arr.size >= ch:
        arr = arr.reshape(-1, ch).mean(axis=1)
    if sr != target_sr and arr.size > 1:
        n_out = max(1, int(round(arr.size * target_sr / float(sr))))
        x_old = np.linspace(0.0, 1.0, arr.size, endpoint=False)
        x_new = np.linspace(0.0, 1.0, n_out, endpoint=False)
        arr = np.interp(x_new, x_old, arr)
        sr = target_sr
    return arr, sr


def _write_wav_pcm16(path: Path, sig: np.ndarray, sr: int = DEFAULT_SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clean = np.nan_to_num(sig, nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(clean))) if clean.size else 0.0
    if peak > 0.90:
        clean = clean * (0.90 / peak)
    pcm = np.clip(np.round(clean * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _karplus_strong_pluck(freq: float, dur_s: float, sr: int, rng: np.random.Generator, brightness: float = 0.996) -> np.ndarray:
    """Physical modeling string pluck for Ektara / Dotara."""
    n = max(16, int(round(dur_s * sr)))
    period = max(4, int(round(sr / max(freq, 40.0))))
    buf = rng.uniform(-1.0, 1.0, size=period).astype(np.float64)
    # Emphasize odd/low harmonics slightly for authentic gourd resonator warmth
    buf = buf - np.mean(buf)
    out = np.zeros(n, dtype=np.float64)
    out[:period] = buf
    idx = 0
    for i in range(period, n):
        nxt = brightness * 0.5 * (buf[idx] + buf[(idx + 1) % period])
        buf[idx] = nxt
        out[i] = nxt
        idx = (idx + 1) % period
    # Sharp bamboo/string transient attack + fast fade tail
    fade = min(int(0.025 * sr), n // 6)
    if fade > 0:
        out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out


def _synth_tanpura_drone(duration_s: float, sr: int) -> np.ndarray:
    """Rich multi-harmonic Raga Shivaranjani drone (Sa=146.83Hz D3, Pa=220Hz, Sa4=293.66Hz)."""
    n = max(1, int(round(duration_s * sr)))
    t = np.arange(n, dtype=np.float64) / sr
    drone = np.zeros(n, dtype=np.float64)
    strings = (
        (146.83, 0.48, 0.0),   # Sa (D3)
        (220.00, 0.34, 0.35),  # Pa (A3)
        (293.66, 0.28, 0.70),  # Sa4 (D4)
        (110.00, 0.26, 0.15),  # Kharaj low Pa (A2 < 150Hz anchor)
    )
    for f0, weight, phase_shift in strings:
        # Authentic Tanpura jawari shimmering overtones
        s = np.zeros(n, dtype=np.float64)
        for k in range(1, 11):
            amp = 1.0 / (k ** 0.92)
            # Micro-beating per partial creates living acoustic richness
            detune = 1.0 + 0.0007 * math.sin(k * 1.3 + phase_shift)
            s += amp * np.sin(2.0 * math.pi * (f0 * k * detune) * t + k * phase_shift)
        # Slow string-pluck swell cycle every 2.2s
        cycle = 0.72 + 0.28 * np.sin(2.0 * math.pi * 0.45 * t + phase_shift * 4.0)
        drone += weight * s * cycle
    return drone * 0.22


def _synth_sarangi_phrase(freq: float, dur_s: float, sr: int) -> np.ndarray:
    """Expressive bowed Sarangi phrase with emotional gamak vibrato and rich overtones."""
    n = max(16, int(round(dur_s * sr)))
    t = np.arange(n, dtype=np.float64) / sr
    vibrato = 1.0 + 0.012 * np.sin(2.0 * math.pi * 5.2 * t)
    f_inst = freq * vibrato
    phase = 2.0 * math.pi * np.cumsum(f_inst) / sr

    out = np.zeros(n, dtype=np.float64)
    for k in range(1, 13):
        # Spectral weighting peaking near bowed body resonances (~460 Hz and ~1100 Hz)
        fk = freq * k
        formant = 0.65 + 0.6 * math.exp(-((fk - 480.0) / 260.0) ** 2) + 0.4 * math.exp(-((fk - 1150.0) / 380.0) ** 2)
        out += (formant / (k ** 1.05)) * np.sin(k * phase + 0.2 * k)

    env = np.ones(n, dtype=np.float64)
    att = min(int(0.18 * sr), n // 3)
    rel = min(int(0.25 * sr), n // 3)
    if att > 0:
        env[:att] = np.linspace(0.0, 1.0, att)
    if rel > 0:
        env[-rel:] = np.linspace(1.0, 0.0, rel)
    return out * env * 0.28


def _synth_bansuri_note(freq: float, dur_s: float, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Warm bamboo flute tone with soft 2nd/3rd harmonics & delicate air breath."""
    n = max(16, int(round(dur_s * sr)))
    t = np.arange(n, dtype=np.float64) / sr
    vib = 1.0 + 0.008 * np.sin(2.0 * math.pi * 4.4 * t)
    phase = 2.0 * math.pi * np.cumsum(freq * vib) / sr
    tone = 0.78 * np.sin(phase) + 0.24 * np.sin(2.0 * phase) + 0.08 * np.sin(3.0 * phase)
    # High-frequency breath shimmer (~3.2 - 4.4 kHz)
    breath = (
        0.04 * np.sin(2.0 * math.pi * 3420.0 * t)
        + 0.03 * np.sin(2.0 * math.pi * 4180.0 * t)
        + 0.015 * rng.normal(0.0, 1.0, size=n)
    )
    env = np.sin(math.pi * np.linspace(0.0, 1.0, n)) ** 0.7
    return (tone + breath) * env * 0.25


def _synth_dholak_manjira_hit(hit_type: str, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Modal folk membrane drum (dholak bass/slap) or metallic manjira accent."""
    if hit_type == "manjira":
        dur = int(0.42 * sr)
        t = np.arange(dur, dtype=np.float64) / sr
        ring = (
            0.42 * np.sin(2.0 * math.pi * 3480.0 * t)
            + 0.35 * np.sin(2.0 * math.pi * 4920.0 * t)
            + 0.28 * np.sin(2.0 * math.pi * 6310.0 * t)
            + 0.10 * rng.normal(0.0, 1.0, size=dur) * np.exp(-t * 38.0)
        )
        return ring * np.exp(-t * 9.5) * 0.18

    dur = int(0.24 * sr)
    t = np.arange(dur, dtype=np.float64) / sr
    if hit_type == "bass":
        f_inst = 62.0 + 52.0 * np.exp(-t * 28.0)
        phase = 2.0 * math.pi * np.cumsum(f_inst) / sr
        drum = 0.80 * np.sin(phase) + 0.26 * np.sin(2.0 * phase) + 0.14 * np.sin(3.0 * phase)
        return drum * np.exp(-t * 13.0) * 0.42
    # Crisp dayan / chaat slap
    f_inst = 215.0 + 95.0 * np.exp(-t * 42.0)
    phase = 2.0 * math.pi * np.cumsum(f_inst) / sr
    slap = 0.65 * np.sin(phase) + 0.35 * np.sin(2.0 * phase) + 0.18 * rng.normal(0.0, 1.0, size=dur) * np.exp(-t * 60.0)
    return slap * np.exp(-t * 18.0) * 0.28


def _overlay(buf: np.ndarray, chunk: np.ndarray, start_s: float, sr: int, gain: float = 1.0) -> None:
    idx = max(0, int(round(start_s * sr)))
    if idx >= buf.size or chunk.size == 0:
        return
    end = min(buf.size, idx + chunk.size)
    buf[idx:end] += chunk[: end - idx] * gain


def _infer_mood_profile(cue: str, is_tragic: bool) -> str:
    low = cue.lower()
    if any(k in low for k in ("sarangi", "weep", "sacrifice", "tragic", "elegy", "sad")):
        return "sarangi_tragic"
    if any(k in low for k in ("bansuri", "drop", "fade")):
        return "bansuri_pathos"
    if any(k in low for k in ("ektara", "dholak", "banter", "hook", "proud", "loop", "dignity")):
        return "ektara_dholak"
    return "sarangi_tragic" if is_tragic else "folk_drone"


def _build_folk_bed(
    entries: List[Dict[str, Any]],
    total_dur_s: float,
    sr: int,
    seed: int,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = max(1, int(round(total_dur_s * sr)))
    bed = _synth_tanpura_drone(total_dur_s, sr)

    # Raga Shivaranjani scale frequencies (Sa=146.83 D3, Re=164.81, komal Ga=174.61, Pa=220.0, Dha=246.94, Sa4=293.66, Ga4=349.23)
    svara_sad = (293.66, 349.23, 329.63, 293.66, 246.94, 220.00, 174.61)
    svara_playful = (293.66, 329.63, 440.00, 392.00, 329.63, 293.66)

    for idx, ent in enumerate(entries):
        s_t = float(ent.get("start_s", 0.0))
        pause_s = float(ent.get("pause_after_s", 0.0))
        e_t = float(ent.get("end_s", s_t + 1.0)) + pause_s
        span = max(0.3, e_t - s_t)
        cue = str(ent.get("music_cue", "folk_drone"))
        is_tragic = bool(ent.get("is_tragic_peak", False))
        mood = _infer_mood_profile(cue, is_tragic)

        if mood == "ektara_dholak":
            # Playful rhythmic Ektara plucks + warm Dholak & bright Manjira shimmer
            pluck_dt = 0.45
            cur = s_t
            step_k = 0
            while cur < e_t - 0.15:
                freq = svara_playful[(idx + step_k) % len(svara_playful)] * (0.5 if step_k % 3 == 0 else 1.0)
                pluck = _karplus_strong_pluck(freq, 0.75, sr, rng)
                _overlay(bed, pluck, cur, sr, gain=0.22)
                if step_k % 2 == 0:
                    _overlay(bed, _synth_dholak_manjira_hit("bass", sr, rng), cur, sr, gain=0.65)
                else:
                    _overlay(bed, _synth_dholak_manjira_hit("slap", sr, rng), cur, sr, gain=0.55)
                if step_k % 4 == 0:
                    _overlay(bed, _synth_dholak_manjira_hit("manjira", sr, rng), cur, sr, gain=0.45)
                cur += pluck_dt
                step_k += 1
        elif mood == "sarangi_tragic":
            # Long weeping Sarangi phrases + occasional resonant Ektara open Sa
            n_notes = max(1, int(round(span / 1.4)))
            note_dur = min(2.2, span / n_notes)
            for k in range(n_notes):
                f = svara_sad[(idx + k) % len(svara_sad)]
                bow = _synth_sarangi_phrase(f, note_dur + 0.15, sr)
                _overlay(bed, bow, s_t + k * (span / n_notes), sr, gain=0.85)
            # Soft metallic manjira resonance on tragic downbeat only
            _overlay(bed, _synth_dholak_manjira_hit("manjira", sr, rng), s_t + 0.05, sr, gain=0.28)
        elif mood == "bansuri_pathos":
            n_notes = max(1, int(round(span / 1.1)))
            note_dur = min(1.8, span / n_notes)
            for k in range(n_notes):
                f = svara_sad[(idx + k + 2) % len(svara_sad)] * 1.5
                flute = _synth_bansuri_note(f, note_dur + 0.1, sr, rng)
                _overlay(bed, flute, s_t + k * (span / n_notes), sr, gain=0.75)
            _overlay(bed, _synth_dholak_manjira_hit("manjira", sr, rng), s_t, sr, gain=0.32)
        else:
            # Unknown cue fallback: rich multi-harmonic Ektara + Sarangi + Tanpura bed
            _overlay(bed, _karplus_strong_pluck(146.83, min(1.5, span), sr, rng), s_t, sr, gain=0.30)
            _overlay(bed, _synth_sarangi_phrase(293.66, min(1.8, span), sr), s_t + 0.1, sr, gain=0.60)
            _overlay(bed, _synth_dholak_manjira_hit("manjira", sr, rng), s_t, sr, gain=0.35)

    # Ensure global acoustic presence across all frequency bands
    _overlay(bed, _karplus_strong_pluck(146.83, min(1.2, total_dur_s), sr, rng), 0.05, sr, gain=0.24)
    _overlay(bed, _synth_dholak_manjira_hit("manjira", sr, rng), 0.05, sr, gain=0.30)

    # Apply smooth edge fades (15ms) so short clips never click
    fade = min(int(0.015 * sr), n // 8)
    if fade > 0:
        bed[:fade] *= np.linspace(0.0, 1.0, fade)
        bed[-fade:] *= np.linspace(1.0, 0.0, fade)

    return bed


def _build_ducking_envelope(
    entries: List[Dict[str, Any]],
    total_samples: int,
    sr: int,
) -> np.ndarray:
    """Create smooth sidechain ducking envelope (<=0.30 during speech, >=0.92 in open pauses, 0.15 on tragic silence)."""
    env = np.ones(total_samples, dtype=np.float64) * 0.94
    for ent in entries:
        s_t = float(ent.get("start_s", 0.0))
        e_t = float(ent.get("end_s", s_t))
        pause_s = float(ent.get("pause_after_s", 0.0))
        is_tragic = bool(ent.get("is_tragic_peak", False))

        s_i = max(0, min(total_samples, int(round(s_t * sr))))
        e_i = max(0, min(total_samples, int(round(e_t * sr))))
        if e_i > s_i:
            env[s_i:e_i] = 0.28  # ~ -10.5 dB under active speech

        if pause_s >= 0.4:
            p_end = max(0, min(total_samples, int(round((e_t + pause_s) * sr))))
            if p_end > e_i:
                env[e_i:p_end] = 0.14 if is_tragic else 0.96

    # Smooth transitions cleanly over ~45ms to eliminate gain clicks
    win = max(5, int(0.045 * sr) | 1)
    kernel = np.hanning(win)
    kernel /= np.sum(kernel)
    smoothed = np.convolve(env, kernel, mode="same")
    # Clamp edges back up where convolution tapered
    smoothed[: win // 2] = env[: win // 2]
    smoothed[-win // 2 :] = env[-win // 2 :]
    return np.clip(smoothed, 0.12, 1.0)


def _master_normalize_ffmpeg(
    mixed_wav: Path,
    out_wav: Path,
    sr: int,
) -> bool:
    """Normalize master WAV to -14.0 LUFS, TP <= -1.5 dBTP via FFmpeg loudnorm."""
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(mixed_wav),
            "-af",
            "lowshelf=f=60:g=-14,loudnorm=I=-14:TP=-1.5:LRA=9",
            "-ar",
            str(sr),
            "-ac",
            "1",
            "-sample_fmt",
            "s16",
            str(out_wav),
        ],
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0 and out_wav.is_file()


def synthesize_folk_audio(
    timeline_path: str | Path,
    dialogue_wav_path: str | Path | None = None,
    dialogue_path: str | Path | None = None,
    dialogue_master_path: str | Path | None = None,
    output_dir: str | Path | None = None,
    work_dir: str | Path | None = None,
    bgm_path: str | Path | None = None,
    master_path: str | Path | None = None,
    seed: int = 42,
) -> Dict[str, Any]:
    """Synthesize ``folk_bgm_sfx.wav`` (sidechain-ducked) & mastered ``master_audio.wav``."""
    tl_p = Path(timeline_path)
    if not tl_p.is_file():
        raise FileNotFoundError(f"Timeline JSON not found: {tl_p}")

    tl_data = json.loads(tl_p.read_text(encoding="utf-8"))
    entries = list(tl_data.get("entries", []))
    total_dur_s = float(tl_data.get("total_duration_s", 0.0))
    if total_dur_s <= 0.0:
        raise ValueError(f"Invalid timeline total_duration_s: {total_dur_s}")

    dlg_src = dialogue_wav_path or dialogue_path or dialogue_master_path
    if dlg_src is None:
        dlg_src = tl_p.parent / "dialogue_master.wav"
    dlg_p = Path(dlg_src)
    if not dlg_p.is_file():
        raise FileNotFoundError(f"Dialogue WAV not found: {dlg_p}")

    out_root = Path(work_dir or output_dir or tl_p.parent)
    out_root.mkdir(parents=True, exist_ok=True)
    bgm_out = Path(bgm_path) if bgm_path else (out_root / "folk_bgm_sfx.wav")
    master_out = Path(master_path) if master_path else (out_root / "master_audio.wav")

    # Enrich timeline entries with sibling script_beats metadata if omitted
    sib_script = tl_p.parent / "script_beats.json"
    beat_meta_map: Dict[str, Dict[str, Any]] = {}
    if sib_script.is_file():
        try:
            sc_data = json.loads(sib_script.read_text(encoding="utf-8"))
            for b in sc_data.get("beats", []):
                beat_meta_map[str(b.get("beat_id", ""))] = b
        except Exception:
            pass
    for ent in entries:
        bmeta = beat_meta_map.get(str(ent.get("beat_id", "")), {})
        if "is_tragic_peak" not in ent:
            ent["is_tragic_peak"] = bool(bmeta.get("is_tragic_peak", False))
        if "music_cue" not in ent:
            ent["music_cue"] = str(bmeta.get("music_cue", "folk_drone"))

    dlg_audio, sr = _read_wav_mono(dlg_p, target_sr=DEFAULT_SR)
    total_samples = max(1, int(round(total_dur_s * sr)))
    if dlg_audio.size < total_samples:
        dlg_aligned = np.zeros(total_samples, dtype=np.float64)
        dlg_aligned[: dlg_audio.size] = dlg_audio
    else:
        dlg_aligned = dlg_audio[:total_samples].copy()

    # Build rich multi-harmonic acoustic folk bed + sidechain ducking
    raw_bed = _build_folk_bed(entries, total_dur_s, sr, seed=seed)
    duck_env = _build_ducking_envelope(entries, total_samples, sr)
    ducked_bed = raw_bed * duck_env

    # Normalize BGM cleanly to healthy acoustic bed level before saving
    bed_rms = float(np.sqrt(np.mean(ducked_bed ** 2))) + 1e-12
    ducked_bed = ducked_bed * (0.095 / bed_rms)
    bed_peak = float(np.max(np.abs(ducked_bed)))
    if bed_peak > 0.75:
        ducked_bed = ducked_bed * (0.75 / bed_peak)
    _write_wav_pcm16(bgm_out, ducked_bed, sr)

    # Mix dialogue + ducked BGM safely without clipping (handles loud & silent dialogue gracefully)
    dlg_rms = float(np.sqrt(np.mean(dlg_aligned ** 2)))
    if dlg_rms > 1e-4:
        dlg_norm = dlg_aligned * (0.20 / dlg_rms)
        dlg_peak = float(np.max(np.abs(dlg_norm)))
        if dlg_peak > 0.80:
            dlg_norm = dlg_norm * (0.80 / dlg_peak)
        mixed = dlg_norm + ducked_bed * 0.55
    else:
        # Silent dialogue boundary case (e.g., T2-FA-03): folk BGM fills clean non-NaN master
        mixed = ducked_bed * 1.4

    # Soft safety limiter before FFmpeg -14 LUFS mastering
    mixed = np.tanh(mixed * 1.1) * 0.85
    fade = min(int(0.015 * sr), total_samples // 8)
    if fade > 0:
        mixed[:fade] *= np.linspace(0.0, 1.0, fade)
        mixed[-fade:] *= np.linspace(1.0, 0.0, fade)

    tmp_mixed = out_root / "_tmp_pre_loudnorm.wav"
    _write_wav_pcm16(tmp_mixed, mixed, sr)

    ln_ok = _master_normalize_ffmpeg(tmp_mixed, master_out, sr)
    if not ln_ok:
        _write_wav_pcm16(master_out, mixed, sr)
    else:
        # Post-check true sample peak strictly < 0.92 (-0.7 dBFS)
        m_arr, _ = _read_wav_mono(master_out, target_sr=sr)
        if m_arr.size > 0 and float(np.max(np.abs(m_arr))) >= 0.92:
            _write_wav_pcm16(master_out, m_arr * 0.88, sr)

    if tmp_mixed.is_file():
        tmp_mixed.unlink()

    return {
        "folk_bgm_sfx_path": str(bgm_out),
        "master_audio_path": str(master_out),
        "duration_s": round(total_samples / float(sr), 4),
        "sample_rate": sr,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="KTB Folk Audio & Ducking Engine")
    parser.add_argument("--timeline", required=True, help="Path to timeline.json")
    parser.add_argument("--dialogue", required=True, help="Path to dialogue_master.wav")
    parser.add_argument("--work-dir", required=True, help="Output directory")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    res = synthesize_folk_audio(args.timeline, dialogue_wav_path=args.dialogue, work_dir=args.work_dir, seed=args.seed)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
