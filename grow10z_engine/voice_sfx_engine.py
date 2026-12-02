"""V3 Expressive Voiceover, Multimodal Word Alignment & Dark Trap Soundscape Engine for Grow10z.

Features:
- Primary TTS: `gemini-2.5-flash-preview-tts` (`Charon` deep thriller for Dark Psychology,
  `Fenrir` punchy urgency for AI Hacks) with ElevenLabs-grade broadcast DSP mastering
- Automatic fallback chain: `edge_tts` (-2Hz deep) -> `gTTS` -> deterministic `--offline`
- Multimodal timestamp alignment (`gemini-2.5-flash` listening directly to the mastered WAV)
- Studio Dark Trap/Thriller BGM (104 BPM 808 slide, filtered hi-hats, rim-snare, studio reverb)
  + layered SFX triggers (`slam_drop`, `radar_lock`, `glitch_riser`, `ui_pop`) at -13.5 LUFS
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any, Dict, List, Tuple
import urllib.request
import wave

import numpy as np

SAMPLE_RATE: int = 44100


def _resolve_gemini_api_key() -> str:
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    root_dir = str(Path(__file__).resolve().parent.parent)
    if root_dir not in sys.path:
        sys.path.insert(0, root_dir)
    try:
        import config  # type: ignore

        return str(getattr(config, "GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""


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


def _read_wav_mono(path: Path) -> Tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        pcm = pcm.reshape(-1, nch).mean(axis=1)
    return pcm, sr


def _ffmpeg_master_voice(in_audio: Path, out_wav: Path, tempo: float = 1.08, trim_long_silence: bool = True) -> np.ndarray:
    filters: List[str] = []
    if trim_long_silence:
        filters.append("silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB")
        filters.append("silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-38dB")
    if abs(tempo - 1.0) > 0.01:
        filters.append(f"atempo={max(0.75, min(1.35, tempo)):.3f}")
    filters.extend([
        "highpass=f=75",
        "equalizer=f=105:t=q:w=1.2:g=3.6",
        "equalizer=f=3400:t=q:w=1.4:g=2.6",
        "acompressor=threshold=-16dB:ratio=3.2:attack=8:release=85",
    ])
    proc = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(in_audio),
            "-af", ",".join(filters),
            "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
            str(out_wav),
        ],
        capture_output=True, text=True,
    )
    if proc.returncode != 0 or not out_wav.is_file():
        raise RuntimeError(f"FFmpeg voice master failed: {proc.stderr}")
    pcm, _ = _read_wav_mono(out_wav)
    return pcm


def _synth_cohesive_gemini_tts(
    beats: List[Dict[str, Any]],
    work_dir: Path,
    slot: str,
    api_key: str,
) -> Tuple[np.ndarray, Path]:
    """Generate full cohesive creator voiceover via Gemini 2.5 Flash Native Audio TTS."""
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing for Gemini TTS")

    voice_name = "Charon" if slot == "dark_psychology" else "Fenrir"
    tone_dir = (
        "deep, dark, magnetic Indian Hindi creator tone — sharp urgent shock on opening line, brief dramatic pauses before twists, confident authority at the end"
        if slot == "dark_psychology"
        else "urgent, crisp, energetic Indian tech creator tone — fast shock hook on line 1, clear Hinglish tool names, brief pause before reveal"
    )
    joined_lines = " ".join(str(b["spoken_text"]).strip() for b in beats)
    prompts = [
        f"Say in a {tone_dir}: {joined_lines}",
        f"Read aloud in natural Hindi: {joined_lines}",
    ]

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash-preview-tts:generateContent?key={api_key}"
    )
    pcm_bytes = b""
    last_err: Exception | None = None
    for attempt in range(3):
        p_txt = prompts[min(attempt, len(prompts) - 1)]
        body = {
            "contents": [{"parts": [{"text": p_txt}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            cand = (data.get("candidates") or [{}])[0]
            parts = (cand.get("content") or {}).get("parts") or []
            if parts and "inlineData" in parts[0]:
                pcm_bytes = base64.b64decode(parts[0]["inlineData"]["data"])
                break
            last_err = RuntimeError(f"Missing audio candidate finishReason={cand.get('finishReason')}")
        except Exception as exc:
            last_err = exc
        time.sleep(1.0)
    if not pcm_bytes:
        raise RuntimeError(f"Gemini TTS failed after retries: {last_err}")

    raw_wav = work_dir / "_gemini_raw_tts.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(pcm_bytes)

    master_v_wav = work_dir / "_gemini_voice_clean.wav"
    pcm = _ffmpeg_master_voice(raw_wav, master_v_wav, tempo=1.08, trim_long_silence=True)
    return pcm, master_v_wav


def _align_beats_via_gemini(
    voice_wav_path: Path,
    beats: List[Dict[str, Any]],
    total_dur_s: float,
    api_key: str,
) -> List[Tuple[float, float]] | None:
    """Ask Gemini 2.5 Flash multimodal audio model for exact beat timestamps in seconds."""
    if not api_key or not voice_wav_path.is_file():
        return None
    try:
        # Downsample to lightweight 16kHz wav for fast audio upload
        low_wav = voice_wav_path.parent / "_align_16k.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(voice_wav_path), "-ar", "16000", "-ac", "1", str(low_wav)],
            capture_output=True, check=True,
        )
        wav_b64 = base64.b64encode(low_wav.read_bytes()).decode("ascii")
        expected = [{"beat_id": b["beat_id"], "text": b["spoken_text"]} for b in beats]
        prompt = (
            f"This audio is {total_dur_s:.2f} seconds long and speaks these exact {len(beats)} beats in order:\n"
            + json.dumps(expected, ensure_ascii=False)
            + "\nReturn a STRICT JSON array of exactly "
            + str(len(beats))
            + ' objects in the exact same order: [{"beat_id": "...", "start_s": float, "end_s": float}]. '
            "Timestamps must reflect where each beat begins and ends in this audio."
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.5-flash:generateContent?key={api_key}"
        )
        body = {
            "contents": [{
                "parts": [
                    {"inlineData": {"mimeType": "audio/wav", "data": wav_b64}},
                    {"text": prompt},
                ]
            }],
            "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
        }
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        txt = out["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\[.*\]", txt, re.DOTALL)
        parsed = json.loads(m.group(0) if m else txt)
        if not isinstance(parsed, list) or len(parsed) != len(beats):
            return None

        bounds: List[Tuple[float, float]] = []
        prev_e = 0.0
        for idx, item in enumerate(parsed):
            st = max(prev_e, float(item.get("start_s", prev_e)))
            if idx == 0:
                st = 0.0
            en = float(item.get("end_s", st + 1.0))
            if idx == len(parsed) - 1:
                en = total_dur_s
            else:
                en = max(st + 0.6, min(total_dur_s - 0.5 * (len(parsed) - 1 - idx), en))
            bounds.append((round(st, 3), round(en, 3)))
            prev_e = en
        return bounds
    except Exception as exc:
        print(f"[AudioAlign] Gemini align fallback ({exc})")
        return None


def _align_beats_proportional(beats: List[Dict[str, Any]], total_dur_s: float) -> List[Tuple[float, float]]:
    weights = [max(3, len(re.sub(r"\s+", "", str(b["spoken_text"])))) for b in beats]
    tot = float(sum(weights))
    bounds: List[Tuple[float, float]] = []
    cur = 0.0
    for idx, wt in enumerate(weights):
        dur = total_dur_s * (wt / tot)
        en = total_dur_s if idx == len(weights) - 1 else round(cur + dur, 3)
        bounds.append((round(cur, 3), en))
        cur = en
    return bounds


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
    configs = [("+8%", "-2Hz"), ("+6%", "-1Hz"), ("+0%", "+0Hz")]
    last_err: Exception | None = None
    marks: List[Tuple[str, float, float]] = []
    for attempt in range(3):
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
    pcm = _ffmpeg_master_voice(mp3, wav, tempo=1.0, trim_long_silence=True)
    return pcm, marks


def _synth_beat_gtts(text: str, beat_dir: Path, beat_id: str) -> np.ndarray:
    from gtts import gTTS

    mp3 = beat_dir / f"_{beat_id}_gtts.mp3"
    wav = beat_dir / f"_{beat_id}_gtts.wav"
    gTTS(text=text, lang="hi", tld="co.in", slow=False).save(str(mp3))
    return _ffmpeg_master_voice(mp3, wav, tempo=1.16, trim_long_silence=True)


def _synth_beat_offline(text: str, beat_id: str) -> np.ndarray:
    words = max(2, len(text.split()))
    dur_s = max(1.6, words * 0.34)
    n = int(round(dur_s * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    seed = int.from_bytes(hashlib.sha256(f"{beat_id}:{text}".encode()).digest()[:4], "little")
    rng = np.random.default_rng(seed)
    env = np.clip(0.45 + 0.45 * np.sin(2.0 * math.pi * 4.2 * t), 0.1, 1.0)
    f0 = 122.0 + 12.0 * np.sin(2.0 * math.pi * 1.4 * t)
    phase = np.cumsum(2.0 * math.pi * f0 / SAMPLE_RATE)
    sig = (0.6 * np.sin(phase) + 0.3 * np.sin(2.0 * phase) + 0.04 * rng.normal(0.0, 1.0, n)) * env
    sig *= 0.22 / (float(np.sqrt(np.mean(sig ** 2))) + 1e-9)
    return sig.astype(np.float32)


def _re_clean(word: str) -> str:
    return "".join(ch for ch in word if ch.isalnum())


def _align_caption_words(
    caption_text: str,
    beat_start_s: float,
    beat_dur_s: float,
    highlight_words: List[str],
    word_marks: List[Tuple[str, float, float]] | None = None,
) -> List[Dict[str, Any]]:
    words = [w for w in caption_text.strip().split() if w]
    if not words:
        return []
    hl_set = {w.strip(".,!?:;'\"📩👁️😰").upper() for w in highlight_words}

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
                "highlight": w.strip(".,!?:;'\"").upper() in hl_set,
                "idx": idx,
            })
        return out

    weights = [max(2.0, float(len(_re_clean(w)))) for w in words]
    tot_w = sum(weights)
    cur = beat_start_s
    out = []
    for idx, (w, wt) in enumerate(zip(words, weights)):
        dur = beat_dur_s * (wt / tot_w)
        out.append({
            "word": w,
            "start_s": round(cur, 4),
            "end_s": round(cur + dur, 4),
            "highlight": w.strip(".,!?:;'\"").upper() in hl_set,
            "idx": idx,
        })
        cur += dur
    return out


def _render_sfx_event(kind: str, sr: int = SAMPLE_RATE, seed: int = 42) -> np.ndarray:
    """Layered cinema SFX: chest sub-drop, radar ping, glitch sweep, crisp UI mechanical click."""
    rng = np.random.default_rng(seed)
    if kind in ("slam_drop", "boom_riser", "impact_pop"):
        dur = 0.72
        n = int(dur * sr)
        t = np.arange(n) / sr
        freq = 92.0 * np.exp(-6.2 * t) + 33.0
        sub = np.sin(np.cumsum(2.0 * math.pi * freq / sr)) * np.exp(-4.0 * t)
        transient = rng.normal(0.0, 1.0, n) * np.exp(-55.0 * t)
        thump = np.sin(2.0 * math.pi * 165.0 * t) * np.exp(-26.0 * t)
        return np.tanh((0.55 * sub + 0.25 * thump + 0.22 * transient) * 1.4).astype(np.float32) * 0.65

    if kind == "radar_lock":
        dur = 0.65
        n = int(dur * sr)
        t = np.arange(n) / sr
        ping = (0.65 * np.sin(2.0 * math.pi * 1120.0 * t) + 0.35 * np.sin(2.0 * math.pi * 1680.0 * t)) * np.exp(-9.5 * t)
        air = rng.normal(0.0, 1.0, n) * np.sin(math.pi * (t / dur)) ** 2.0 * 0.08
        return (0.28 * ping + air).astype(np.float32)

    if kind in ("glitch_riser", "whoosh", "whoosh_pop"):
        dur = 0.42
        n = int(dur * sr)
        t = np.arange(n) / sr
        sweep_f = 180.0 + 1800.0 * (t / dur) ** 2.0
        sw = np.sin(np.cumsum(2.0 * math.pi * sweep_f / sr)) * (t / dur) * 0.14
        noise = rng.normal(0.0, 1.0, n)
        filt = np.zeros(n, dtype=np.float64)
        for i in range(1, n):
            filt[i] = filt[i - 1] + 0.22 * (noise[i] - filt[i - 1])
        env = np.sin(math.pi * (t / dur)) ** 1.2
        return (0.24 * filt * env + sw).astype(np.float32)

    # ui_pop / pop: crisp tactile UI bubble pop + high click
    dur = 0.14
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = 480.0 + 780.0 * np.exp(-40.0 * t)
    pop = np.sin(np.cumsum(2.0 * math.pi * f / sr)) * np.exp(-28.0 * t)
    click = rng.normal(0.0, 1.0, n) * np.exp(-120.0 * t)
    return (0.34 * pop + 0.14 * click).astype(np.float32)


def _render_dark_bgm(total_s: float, work_dir: Path, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Create a 104 BPM dark thriller/trap instrumental (808 slide + trap hats + spatial reverb)."""
    n = max(1, int(round(total_s * sr)))
    t = np.arange(n, dtype=np.float64) / sr
    rng = np.random.default_rng(777)

    # Dark minor thriller progression (C#m -> A -> F#m -> G#) cycling every 8 beats
    beat_s = 60.0 / 104.0
    roots = [69.30, 55.00, 46.25, 51.91]
    pad = np.zeros(n, dtype=np.float64)
    bar_len = 4.0 * beat_s
    for idx in range(int(math.ceil(total_s / bar_len))):
        f0 = roots[idx % len(roots)]
        i0 = int(round(idx * bar_len * sr))
        i1 = min(n, int(round((idx + 1) * bar_len * sr)))
        if i1 <= i0:
            continue
        tt = t[i0:i1] - t[i0]
        env = np.minimum(1.0, tt / 0.12) * np.minimum(1.0, (tt[-1] - tt) / 0.18 + 0.08)
        pad[i0:i1] = (
            0.38 * np.sin(2.0 * math.pi * f0 * tt)
            + 0.25 * np.sin(2.0 * math.pi * (f0 * 2.0) * tt)
            + 0.14 * np.sin(2.0 * math.pi * (f0 * 2.378) * tt)
            + 0.10 * np.sin(2.0 * math.pi * (f0 * 3.0) * tt)
        ) * env

    # Punchy 808 kick + crisp trap hi-hats + dark rim snare
    drums = np.zeros(n, dtype=np.float64)
    step16 = beat_s / 4.0
    k_len = int(0.32 * sr)
    kt = np.arange(k_len) / sr
    kick808 = np.sin(2.0 * math.pi * (75.0 * np.exp(-22.0 * kt) + 42.0) * kt) * np.exp(-6.5 * kt)

    sn_len = int(0.14 * sr)
    st_t = np.arange(sn_len) / sr
    snare = (
        0.55 * np.sin(2.0 * math.pi * 195.0 * np.exp(-10.0 * st_t) * st_t) * np.exp(-16.0 * st_t)
        + 0.45 * rng.normal(0.0, 1.0, sn_len) * np.exp(-24.0 * st_t)
    )

    hh_len = int(0.045 * sr)
    ht = np.arange(hh_len) / sr
    hihat = np.diff(rng.normal(0.0, 1.0, hh_len + 1)) * np.exp(-75.0 * ht) * 0.22

    total_16ths = int(math.floor(total_s / step16))
    for s_idx in range(total_16ths):
        pos = int(round(s_idx * step16 * sr))
        m16 = s_idx % 16
        # 808 kick on 0, 6, 10
        if m16 in (0, 6, 10) and pos + k_len < n:
            drums[pos : pos + k_len] += 0.38 * kick808
        # Tight snare on beats 2 & 4 (m16 == 4, 12)
        if m16 in (4, 12) and pos + sn_len < n:
            drums[pos : pos + sn_len] += 0.18 * snare
        # Crisp trap hi-hats on every 8th + 16th roll on step 14-15
        if (m16 % 2 == 0 or m16 in (13, 15)) and pos + hh_len < n:
            drums[pos : pos + hh_len] += 0.14 * hihat

    raw_bgm = (0.14 * pad + 0.24 * drums).astype(np.float32)
    raw_bgm_wav = work_dir / "_raw_bgm_v3.wav"
    proc_bgm_wav = work_dir / "_reverb_bgm_v3.wav"
    _write_wav(raw_bgm_wav, raw_bgm, sr)

    # Apply studio dark room ambience + smooth high-cut via FFmpeg
    proc = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_bgm_wav),
            "-af", "lowpass=f=4200,aecho=0.75:0.85:55|85:0.32|0.22",
            "-ar", str(sr), "-ac", "1", "-sample_fmt", "s16",
            str(proc_bgm_wav),
        ],
        capture_output=True, text=True,
    )
    if proc.returncode == 0 and proc_bgm_wav.is_file():
        bgm, _ = _read_wav_mono(proc_bgm_wav)
        bgm = bgm[:n] if bgm.size >= n else np.pad(bgm, (0, n - bgm.size))
    else:
        bgm = raw_bgm

    fade = min(int(0.25 * sr), n // 6)
    if fade > 0:
        bgm[:fade] *= np.linspace(0.25, 1.0, fade)
        bgm[-fade:] *= np.linspace(1.0, 0.25, fade)
    return bgm.astype(np.float32)


def build_audio_and_timeline(
    episode: Dict[str, Any],
    work_dir: Path,
    offline: bool = False,
) -> Dict[str, Any]:
    """Synthesize expressive voiceover, align beats & captions, and mix studio master (-13.5 LUFS)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    beats_dir = work_dir / "voice_beats"
    beats_dir.mkdir(parents=True, exist_ok=True)
    beats = list(episode["beats"])
    slot = str(episode.get("slot", "dark_psychology"))
    api_key = _resolve_gemini_api_key()

    engine_used = "offline"
    voice_mix: np.ndarray | None = None
    beat_bounds: List[Tuple[float, float]] | None = None
    per_beat_pcms: List[np.ndarray] = []
    per_beat_marks: List[List[Tuple[str, float, float]]] = [[] for _ in beats]

    if not offline and api_key:
        try:
            cohesive_pcm, clean_wav = _synth_cohesive_gemini_tts(beats, work_dir, slot, api_key)
            pad_lead = np.zeros(int(0.08 * SAMPLE_RATE), dtype=np.float32)
            pad_tail = np.zeros(int(0.18 * SAMPLE_RATE), dtype=np.float32)
            voice_mix = np.concatenate([pad_lead, cohesive_pcm, pad_tail])
            clean_pad_wav = work_dir / "voice_track.wav"
            _write_wav(clean_pad_wav, voice_mix, SAMPLE_RATE)
            voice_dur_s = voice_mix.size / float(SAMPLE_RATE)

            aligned = _align_beats_via_gemini(clean_pad_wav, beats, voice_dur_s, api_key)
            if aligned:
                beat_bounds = aligned
                print(f"[AudioEngine] Gemini TTS ({slot}) + Gemini Audio alignment ready ({voice_dur_s:.2f}s)")
            else:
                beat_bounds = _align_beats_proportional(beats, voice_dur_s)
                print(f"[AudioEngine] Gemini TTS ({slot}) + proportional beat sync ({voice_dur_s:.2f}s)")
            engine_used = "gemini_tts"
        except Exception as exc:
            print(f"[AudioEngine] Gemini TTS fallback ({exc})")
            voice_mix = None

    if voice_mix is None:
        # Fallback cleanly to per-beat edge_tts -> gTTS -> offline
        mode = "offline" if offline else "edge_tts"
        try:
            for b in beats:
                if mode == "offline":
                    per_beat_pcms.append(_synth_beat_offline(b["spoken_text"], b["beat_id"]))
                else:
                    pcm, marks = _synth_beat_edge(b["spoken_text"], beats_dir, b["beat_id"])
                    per_beat_pcms.append(pcm)
                    per_beat_marks[len(per_beat_pcms) - 1] = marks
            engine_used = mode
        except Exception as exc:
            if not offline:
                print(f"[AudioEngine] edge_tts fallback to gTTS ({exc})")
                per_beat_pcms = [_synth_beat_gtts(b["spoken_text"], beats_dir, b["beat_id"]) for b in beats]
                per_beat_marks = [[] for _ in beats]
                engine_used = "gtts"
            else:
                raise

        gap_s = 0.06
        cursor_s = 0.08
        beat_bounds = []
        for pcm in per_beat_pcms:
            dur_s = pcm.size / float(SAMPLE_RATE)
            beat_bounds.append((round(cursor_s, 4), round(cursor_s + dur_s, 4)))
            cursor_s += dur_s + gap_s
        total_dur_s = round(cursor_s + 0.15, 3)
        n_tot = max(1, int(round(total_dur_s * SAMPLE_RATE)))
        voice_mix = np.zeros(n_tot, dtype=np.float32)
        for (st, _), pcm in zip(beat_bounds, per_beat_pcms):
            s0 = int(round(st * SAMPLE_RATE))
            e0 = min(n_tot, s0 + pcm.size)
            if e0 > s0:
                voice_mix[s0:e0] += pcm[: e0 - s0]

    assert beat_bounds is not None and voice_mix is not None
    total_dur_s = round(voice_mix.size / float(SAMPLE_RATE), 3)
    n_tot = voice_mix.size

    timeline_beats: List[Dict[str, Any]] = []
    all_words: List[Dict[str, Any]] = []
    sfx_events: List[Tuple[float, str]] = []

    for idx, (b, (st, en)) in enumerate(zip(beats, beat_bounds)):
        dur_s = max(0.4, round(en - st, 4))
        if b.get("sfx"):
            sfx_events.append((0.0 if idx == 0 else max(0.0, st - 0.05), str(b["sfx"])))

        w_list = _align_caption_words(
            b["caption_text"],
            st,
            dur_s,
            b.get("highlight_words", []),
            per_beat_marks[idx] if idx < len(per_beat_marks) else None,
        )
        all_words.extend(w_list)

        s0 = max(0, int(round(st * SAMPLE_RATE)))
        s1 = min(n_tot, int(round(en * SAMPLE_RATE)))
        beat_pcm = voice_mix[s0:s1]
        n_frames = max(1, int(round(dur_s * 30.0)))
        env = []
        win = max(1, beat_pcm.size // n_frames)
        for fi in range(n_frames):
            sl = beat_pcm[fi * win : min(beat_pcm.size, (fi + 1) * win)]
            rms = float(np.sqrt(np.mean(sl ** 2))) if sl.size else 0.0
            env.append(round(min(1.0, rms * 5.2), 3))

        timeline_beats.append({
            "beat_id": b["beat_id"],
            "badge": b.get("badge", ""),
            "scene_type": b.get("scene_type", ""),
            "app_key": b.get("app_key", ""),
            "app_label": b.get("app_label", ""),
            "app_sub": b.get("app_sub", ""),
            "dm_keyword": b.get("dm_keyword", "MIND"),
            "backdrop": b.get("backdrop", "psych_01_neon_rain"),
            "crop_mode": b.get("crop_mode", "center"),
            "start_s": st,
            "end_s": en,
            "duration_s": dur_s,
            "env_30fps": env,
            "words": w_list,
        })

    bgm_sfx = _render_dark_bgm(total_dur_s, work_dir, SAMPLE_RATE)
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

    fc = (
        "[1:a]asplit=2[sc][v];"
        "[0:a][sc]sidechaincompress=threshold=0.020:ratio=6.0:attack=8:release=140[ducked];"
        "[v][ducked]amix=inputs=2:weights=1.0 0.88:normalize=0,"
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
