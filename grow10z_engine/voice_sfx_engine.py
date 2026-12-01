"""Voice, Millisecond Word-Sync, Studio SFX & -13.5 LUFS Audio Engine for Grow10z V2.

Produces tight, high-energy Hindi/Hinglish creator narration (edge_tts with uniform
gTTS cloud fallback + offline deterministic test mode), crisp procedural SFX hits
(sub-bass drop, risers, whooshes, glass pops, climax impacts), dark atmospheric
synth/sub-pulse BGM, and FFmpeg loudnorm (-13.5 LUFS, TP < -1.0 dBFS).
"""

from __future__ import annotations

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

SAMPLE_RATE: int = 44100


def _write_wav(path: Path, samples: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) if samples.size else 0.0
    if peak > 0.94:
        samples = samples * (0.94 / peak)
    pcm16 = np.clip(np.round(samples * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def _trim_silence(pcm: np.ndarray, sr: int = SAMPLE_RATE, thresh: float = 0.015) -> np.ndarray:
    if pcm.size == 0:
        return pcm
    idx = np.where(np.abs(pcm) > thresh)[0]
    if idx.size == 0:
        return pcm
    pad = int(0.03 * sr)
    s0 = max(0, int(idx[0]) - pad)
    s1 = min(pcm.size, int(idx[-1]) + pad)
    return pcm[s0:s1]


def _ffmpeg_voice_polish(in_mp3: Path, out_wav: Path, tempo_factor: float = 1.0) -> np.ndarray:
    filters = []
    if abs(tempo_factor - 1.0) > 0.02:
        filters.append(f"atempo={max(0.75, min(1.35, tempo_factor)):.3f}")
    filters.extend([
        "lowshelf=f=70:g=-12",
        "equalizer=f=125:t=q:w=1.2:g=3.0",
        "equalizer=f=3400:t=q:w=1.4:g=2.5",
        "acompressor=threshold=-16dB:ratio=3.0:attack=10:release=90",
    ])
    proc = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(in_mp3), "-af", ",".join(filters),
            "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
            str(out_wav),
        ],
        capture_output=True, text=True,
    )
    if proc.returncode != 0 or not out_wav.is_file():
        raise RuntimeError(f"FFmpeg voice polish failed: {proc.stderr}")
    with wave.open(str(out_wav), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return _trim_silence(pcm)


async def _edge_stream_to_file(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> List[Tuple[str, float, float]]:
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    word_marks: List[Tuple[str, float, float]] = []
    audio_bytes = bytearray()
    async for chunk in comm.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_bytes.extend(chunk["data"])
        elif ctype == "WordBoundary":
            st = float(chunk["offset"]) / 10_000_000.0
            dur = float(chunk["duration"]) / 10_000_000.0
            word_marks.append((str(chunk.get("text", "")), st, st + dur))
    if not audio_bytes:
        raise RuntimeError("No audio bytes received from edge_tts")
    out_mp3.write_bytes(bytes(audio_bytes))
    return word_marks


def _synth_beat_edge(text: str, beat_dir: Path, beat_id: str) -> Tuple[np.ndarray, List[Tuple[str, float, float]]]:
    mp3 = beat_dir / f"_{beat_id}_edge.mp3"
    wav = beat_dir / f"_{beat_id}_edge.wav"
    configs = [("+16%", "+2Hz"), ("+16%", "+0Hz"), ("+0%", "+0Hz")]
    last_err: Exception | None = None
    marks: List[Tuple[str, float, float]] = []
    for attempt in range(4):
        rate, pitch = configs[min(attempt, len(configs) - 1)]
        try:
            if attempt > 0:
                time.sleep(1.5 * attempt)
            marks = asyncio.run(_edge_stream_to_file(text, mp3, "hi-IN-MadhurNeural", rate, pitch))
            if mp3.is_file() and mp3.stat().st_size > 0:
                break
        except Exception as exc:
            last_err = exc
    else:
        raise RuntimeError(f"edge_tts failed for {beat_id}: {last_err}")
    time.sleep(0.25)
    pcm = _ffmpeg_voice_polish(mp3, wav, tempo_factor=1.0)
    return pcm, marks


def _synth_beat_gtts(text: str, beat_dir: Path, beat_id: str) -> np.ndarray:
    from gtts import gTTS

    mp3 = beat_dir / f"_{beat_id}_gtts.mp3"
    wav = beat_dir / f"_{beat_id}_gtts.wav"
    gTTS(text=text, lang="hi", tld="co.in", slow=False).save(str(mp3))
    return _ffmpeg_voice_polish(mp3, wav, tempo_factor=1.18)


def _synth_beat_offline(text: str, beat_id: str) -> np.ndarray:
    words = max(2, len(text.split()))
    dur_s = max(1.6, words * 0.34)
    n = int(round(dur_s * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    seed = int.from_bytes(hashlib.sha256(f"{beat_id}:{text}".encode()).digest()[:4], "little")
    rng = np.random.default_rng(seed)
    env = np.clip(0.45 + 0.45 * np.sin(2.0 * math.pi * 4.2 * t), 0.1, 1.0)
    f0 = 132.0 + 14.0 * np.sin(2.0 * math.pi * 1.4 * t)
    phase = np.cumsum(2.0 * math.pi * f0 / SAMPLE_RATE)
    sig = (0.6 * np.sin(phase) + 0.3 * np.sin(2.0 * phase) + 0.05 * rng.normal(0.0, 1.0, n)) * env
    sig *= 0.22 / (float(np.sqrt(np.mean(sig ** 2))) + 1e-9)
    return sig.astype(np.float32)


def _align_caption_words(
    caption_text: str,
    beat_start_s: float,
    beat_dur_s: float,
    highlight_words: List[str],
    word_marks: List[Tuple[str, float, float]],
) -> List[Dict[str, Any]]:
    """Map Roman Hinglish caption words tightly across [beat_start_s, beat_start_s + beat_dur_s]."""
    words = [w for w in caption_text.strip().split() if w]
    if not words:
        return []
    hl_set = {w.strip(".,!?:;").upper() for w in highlight_words}

    # Proportional timing weighted by spoken character count (robust across Devanagari->Hinglish)
    weights = [max(2.0, float(len(re_clean(w)))) for w in words]
    if word_marks and len(word_marks) == len(words):
        total_mark = max(0.2, word_marks[-1][2] - word_marks[0][1])
        scale = beat_dur_s / total_mark
        base = word_marks[0][1]
        out = []
        for idx, (w, (_, ms, me)) in enumerate(zip(words, word_marks)):
            ws = beat_start_s + max(0.0, (ms - base) * scale)
            we = beat_start_s + min(beat_dur_s, (me - base) * scale)
            if we <= ws:
                we = ws + 0.08
            out.append({
                "word": w,
                "start_s": round(ws, 4),
                "end_s": round(we, 4),
                "highlight": w.strip(".,!?:;").upper() in hl_set,
                "idx": idx,
            })
        return out

    tot_w = sum(weights)
    cur = beat_start_s
    out = []
    for idx, (w, wt) in enumerate(zip(words, weights)):
        dur = beat_dur_s * (wt / tot_w)
        out.append({
            "word": w,
            "start_s": round(cur, 4),
            "end_s": round(cur + dur, 4),
            "highlight": w.strip(".,!?:;").upper() in hl_set,
            "idx": idx,
        })
        cur += dur
    return out


def re_clean(word: str) -> str:
    return "".join(ch for ch in word if ch.isalnum())


def _render_sfx_event(kind: str, sr: int = SAMPLE_RATE, seed: int = 42) -> np.ndarray:
    """Synthesize punchy creator SFX hits cleanly in NumPy."""
    rng = np.random.default_rng(seed)
    if kind == "boom_riser":
        dur = 0.65
        n = int(dur * sr)
        t = np.arange(n) / sr
        freq = 105.0 * np.exp(-5.0 * t) + 36.0
        sub = np.sin(np.cumsum(2.0 * math.pi * freq / sr)) * np.exp(-4.2 * t)
        # Short metallic snap at t=0
        click = np.sin(2.0 * math.pi * 1400.0 * t) * np.exp(-45.0 * t)
        return (0.48 * sub + 0.16 * click).astype(np.float32)

    if kind == "pop":
        dur = 0.14
        n = int(dur * sr)
        t = np.arange(n) / sr
        f = 520.0 + 480.0 * np.exp(-35.0 * t)
        sig = np.sin(np.cumsum(2.0 * math.pi * f / sr)) * np.exp(-28.0 * t)
        return (0.30 * sig).astype(np.float32)

    if kind in ("whoosh", "whoosh_pop"):
        dur = 0.28
        n = int(dur * sr)
        t = np.arange(n) / sr
        noise = rng.normal(0.0, 1.0, n)
        # Simple 1-pole swept band smoothing
        env = np.sin(math.pi * (t / dur)) ** 1.4
        alpha = 0.18
        filt = np.zeros(n, dtype=np.float64)
        for i in range(1, n):
            filt[i] = filt[i - 1] + alpha * (noise[i] - filt[i - 1])
        sig = 0.22 * filt * env
        if kind == "whoosh_pop":
            pop_sig = _render_sfx_event("pop", sr, seed + 1)
            m = min(n, pop_sig.size)
            sig[-m:] += pop_sig[:m]
        return sig.astype(np.float32)

    # impact_pop
    dur = 0.45
    n = int(dur * sr)
    t = np.arange(n) / sr
    freq = 90.0 * np.exp(-6.0 * t) + 38.0
    sub = np.sin(np.cumsum(2.0 * math.pi * freq / sr)) * np.exp(-5.5 * t)
    bell = np.sin(2.0 * math.pi * 880.0 * t) * np.exp(-12.0 * t)
    return (0.40 * sub + 0.14 * bell).astype(np.float32)


def _render_dark_bgm(total_s: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Generate a moody dark atmospheric synth pad + 96 BPM subtle sub-pulse bed."""
    n = max(1, int(round(total_s * sr)))
    t = np.arange(n, dtype=np.float64) / sr
    # Dark minor chord progression (C minor -> Ab -> F minor -> G) cycling every 8s
    roots = [65.41, 51.91, 43.65, 49.00]
    pad = np.zeros(n, dtype=np.float64)
    beat_dur = 60.0 / 96.0

    for i in range(0, n, int(2.0 * sr)):
        seg_idx = (i // int(2.0 * sr)) % len(roots)
        f0 = roots[seg_idx]
        j = min(n, i + int(2.0 * sr))
        tt = t[i:j] - t[i]
        env = np.minimum(1.0, tt / 0.15) * np.minimum(1.0, (2.0 - tt) / 0.15 + 0.05)
        chord = (
            0.45 * np.sin(2.0 * math.pi * f0 * tt)
            + 0.30 * np.sin(2.0 * math.pi * (f0 * 2.0) * tt)
            + 0.18 * np.sin(2.0 * math.pi * (f0 * 2.378) * tt)  # minor third octave up
            + 0.15 * np.sin(2.0 * math.pi * (f0 * 3.0) * tt)
        )
        pad[i:j] = chord * env

    # Subtle 96 BPM muted low-end pulse
    pulse = np.zeros(n, dtype=np.float64)
    step = int(round(beat_dur * sr))
    klen = int(0.18 * sr)
    kt = np.arange(klen) / sr
    kick = np.sin(2.0 * math.pi * (55.0 * np.exp(-14.0 * kt) + 34.0) * kt) * np.exp(-12.0 * kt)
    for pos in range(0, n - klen, step):
        pulse[pos : pos + klen] += 0.25 * kick

    bgm = 0.08 * pad + 0.14 * pulse
    # Smooth fade-in and clean fade-out so loop repeats softly
    fade = min(int(0.25 * sr), n // 6)
    if fade > 0:
        bgm[:fade] *= np.linspace(0.2, 1.0, fade)
        bgm[-fade:] *= np.linspace(1.0, 0.2, fade)
    return bgm.astype(np.float32)


def build_audio_and_timeline(
    episode: Dict[str, Any],
    work_dir: Path,
    offline: bool = False,
) -> Dict[str, Any]:
    """Synthesize voiceover, align captions, mix SFX+BGM at -13.5 LUFS, and write timeline."""
    work_dir.mkdir(parents=True, exist_ok=True)
    beats_dir = work_dir / "voice_beats"
    beats_dir.mkdir(parents=True, exist_ok=True)

    beats = list(episode["beats"])

    def _run_tts(mode: str) -> Tuple[List[np.ndarray], List[List[Tuple[str, float, float]]]]:
        pcms: List[np.ndarray] = []
        marks_all: List[List[Tuple[str, float, float]]] = []
        for b in beats:
            bid = b["beat_id"]
            txt = b["spoken_text"]
            if mode == "offline":
                pcms.append(_synth_beat_offline(txt, bid))
                marks_all.append([])
            elif mode == "gtts":
                pcms.append(_synth_beat_gtts(txt, beats_dir, bid))
                marks_all.append([])
            else:
                pcm, marks = _synth_beat_edge(txt, beats_dir, bid)
                pcms.append(pcm)
                marks_all.append(marks)
        return pcms, marks_all

    engine_used = "offline" if offline else "edge_tts"
    try:
        pcms, marks_all = _run_tts(engine_used)
    except Exception as exc:
        if not offline:
            print(f"[AudioEngine] edge_tts failed ({exc}); restarting ALL beats uniformly with gTTS...")
            engine_used = "gtts"
            pcms, marks_all = _run_tts("gtts")
        else:
            raise

    # Stitch tight timeline (0.06s micro-breath gap for relentless short-form pace)
    gap_s = 0.06
    cursor_s = 0.08
    timeline_beats: List[Dict[str, Any]] = []
    all_words: List[Dict[str, Any]] = []
    sfx_events: List[Tuple[float, str]] = []
    segments: List[Tuple[float, np.ndarray]] = []

    for idx, (b, pcm, marks) in enumerate(zip(beats, pcms, marks_all)):
        dur_s = round(pcm.size / float(SAMPLE_RATE), 4)
        st = round(cursor_s, 4)
        en = round(st + dur_s, 4)
        segments.append((st, pcm))
        if b.get("sfx"):
            sfx_events.append((0.0 if idx == 0 else max(0.0, st - 0.04), str(b["sfx"])))

        w_list = _align_caption_words(
            b["caption_text"],
            st,
            dur_s,
            b.get("highlight_words", []),
            marks,
        )
        all_words.extend(w_list)

        # Envelope for subtle pulse animation at 30fps
        n_frames = max(1, int(round(dur_s * 30.0)))
        env = []
        win = max(1, pcm.size // n_frames)
        for fi in range(n_frames):
            sl = pcm[fi * win : min(pcm.size, (fi + 1) * win)]
            rms = float(np.sqrt(np.mean(sl ** 2))) if sl.size else 0.0
            env.append(round(min(1.0, rms * 5.0), 3))

        timeline_beats.append({
            "beat_id": b["beat_id"],
            "badge": b.get("badge", ""),
            "backdrop": b["backdrop"],
            "crop_mode": b.get("crop_mode", "center"),
            "start_s": st,
            "end_s": en,
            "duration_s": dur_s,
            "env_30fps": env,
            "words": w_list,
        })
        cursor_s = en + gap_s

    total_dur_s = round(cursor_s + 0.15, 3)
    n_tot = max(1, int(round(total_dur_s * SAMPLE_RATE)))

    voice_mix = np.zeros(n_tot, dtype=np.float32)
    for st, pcm in segments:
        s0 = int(round(st * SAMPLE_RATE))
        e0 = min(n_tot, s0 + pcm.size)
        if e0 > s0:
            voice_mix[s0:e0] += pcm[: e0 - s0]

    bgm_sfx = _render_dark_bgm(total_dur_s, SAMPLE_RATE)
    for idx, (ts, kind) in enumerate(sfx_events):
        sfx_arr = _render_sfx_event(kind, SAMPLE_RATE, seed=100 + idx)
        s0 = int(round(ts * SAMPLE_RATE))
        e0 = min(n_tot, s0 + sfx_arr.size)
        if e0 > s0:
            bgm_sfx[s0:e0] += sfx_arr[: e0 - s0]

    voice_wav = work_dir / "voice_track.wav"
    bgm_wav = work_dir / "bgm_sfx_track.wav"
    master_wav = work_dir / "master_audio.wav"
    _write_wav(voice_wav, voice_mix, SAMPLE_RATE)
    _write_wav(bgm_wav, bgm_sfx, SAMPLE_RATE)

    # Sidechain duck BGM under voice + loudnorm to -13.5 LUFS (crisp mobile punch)
    fc = (
        "[1:a]asplit=2[sc][v];"
        "[0:a][sc]sidechaincompress=threshold=0.025:ratio=5.5:attack=15:release=180[ducked];"
        "[v][ducked]amix=inputs=2:weights=1.0 0.85:normalize=0,"
        "loudnorm=I=-13.5:TP=-1.0:LRA=8[out]"
    )
    proc = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(bgm_wav), "-i", str(voice_wav),
            "-filter_complex", fc, "-map", "[out]",
            "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
            str(master_wav),
        ],
        capture_output=True, text=True,
    )
    if proc.returncode != 0 or not master_wav.is_file():
        raise RuntimeError(f"FFmpeg audio master failed: {proc.stderr}")

    tl = {
        "episode_id": episode["episode_id"],
        "tts_engine": engine_used,
        "total_duration_s": total_dur_s,
        "beats": timeline_beats,
        "words": all_words,
    }
    tl_path = work_dir / "timeline_v2.json"
    tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"timeline_path": tl_path, "master_audio_path": master_wav, "timeline": tl}
