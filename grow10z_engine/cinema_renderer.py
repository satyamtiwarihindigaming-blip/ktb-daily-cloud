"""High-Retention 1080x1920 30fps Cinema & Kinetic Caption Renderer for Grow10z V2.

Uses Skia zero-copy N32 surface streaming directly into FFmpeg H.264 High CRF 18:
- Cinema dark photography backdrops + procedural cyber-grid/pulse plates
- Sub-2.5s visual shot pacing (2.5D Ken Burns zoom, camera sway, macro crops, flash cuts)
- Floating golden/cyan bokeh embers + audio-reactive subtle energy bar + dark vignette
- Glassmorphic top Hook & [01][02][03] callout pills
- Millisecond-synced Hormozi-style 2-3 word kinetic Hinglish captions
- Custom 1080x1920 `cover.jpg` with 4:5 grid-safe headline
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import subprocess
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
import skia

W, H = 1080, 1920
FPS = 30
ASSETS_DIR = Path(__file__).resolve().parent / "assets" / "backdrops"


def _resolve_bold_typeface() -> skia.Typeface:
    candidates = [
        # Linux / Ubuntu GitHub Actions
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        # Windows
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            tf = skia.Typeface.MakeFromFile(p)
            if tf is not None:
                return tf
    return skia.Typeface.MakeDefault()


def _make_procedural_backdrop(kind: str) -> skia.Image:
    """Create crisp dark cyber motion-graphics plate on Skia N32 surface."""
    info = skia.ImageInfo.MakeN32Premul(W, H)
    surf = skia.Surface.MakeRaster(info)
    c = surf.getCanvas()

    is_gold = kind == "cyber_pulse_gold"
    accent = skia.ColorSetRGB(255, 212, 59) if is_gold else skia.ColorSetRGB(0, 229, 255)
    accent_dim = skia.ColorSetARGB(88, 255, 212, 59) if is_gold else skia.ColorSetARGB(88, 0, 229, 255)

    bg_paint = skia.Paint(
        Shader=skia.GradientShader.MakeRadial(
            center=(W * 0.5, H * 0.38),
            radius=H * 0.55,
            colors=[
                skia.ColorSetRGB(58, 44, 16) if is_gold else skia.ColorSetRGB(16, 46, 68),
                skia.ColorSetRGB(8, 10, 16),
            ],
        )
    )
    c.drawRect(skia.Rect.MakeWH(W, H), bg_paint)

    # Perspective cyber grid
    grid_p = skia.Paint(Color=accent_dim, StrokeWidth=2.4, Style=skia.Paint.kStroke_Style, AntiAlias=True)
    horizon_y = H * 0.44
    for i in range(-8, 9):
        c.drawLine(W * 0.5 + i * 25.0, horizon_y, W * 0.5 + i * 195.0, float(H), grid_p)
    for j in range(1, 16):
        y = horizon_y + (j ** 1.65) * 14.0
        if y <= H:
            c.drawLine(0.0, y, float(W), y, grid_p)

    # Concentric energy halo
    for r in (130, 220, 330, 460):
        hp = skia.Paint(
            Color=skia.ColorSetARGB(72, skia.ColorGetR(accent), skia.ColorGetG(accent), skia.ColorGetB(accent)),
            StrokeWidth=3.0,
            Style=skia.Paint.kStroke_Style,
            AntiAlias=True,
        )
        c.drawCircle(W * 0.5, H * 0.38, float(r), hp)

    return surf.makeImageSnapshot()


def _load_backdrop_images() -> Dict[str, skia.Image]:
    """Load packed cinema JPGs + procedural cyber plates into Skia memory cache (native BGRA premul)."""
    cache: Dict[str, skia.Image] = {}
    if ASSETS_DIR.is_dir():
        for jpg in ASSETS_DIR.glob("*.jpg"):
            img = Image.open(jpg).convert("RGBA").resize((W, H), Image.LANCZOS)
            arr_rgba = np.asarray(img)
            # Native N32 on little-endian CPU is kBGRA_8888 + kPremul (49x faster Skia blit)
            arr_bgra = np.ascontiguousarray(arr_rgba[:, :, [2, 1, 0, 3]])
            sk_img = skia.Image.fromarray(
                arr_bgra,
                colorType=skia.kBGRA_8888_ColorType,
                alphaType=skia.kPremul_AlphaType,
            )
            if sk_img is not None:
                cache[jpg.stem] = sk_img

    for proc_name in ("cyber_grid_dark", "cyber_pulse_gold"):
        if proc_name not in cache:
            cache[proc_name] = _make_procedural_backdrop(proc_name)
    return cache


def _chunk_caption_words(words: List[Dict[str, Any]], max_words: int = 3, max_chars: int = 16) -> List[Dict[str, Any]]:
    """Group synced words into bold 2-3 word display chunks."""
    chunks: List[Dict[str, Any]] = []
    cur: List[Dict[str, Any]] = []
    cur_chars = 0
    for w in words:
        wlen = len(w["word"])
        if cur and (len(cur) >= max_words or cur_chars + wlen + 1 > max_chars):
            chunks.append({
                "start_s": cur[0]["start_s"],
                "end_s": cur[-1]["end_s"],
                "words": cur,
            })
            cur = []
            cur_chars = 0
        cur.append(w)
        cur_chars += wlen + (1 if len(cur) > 1 else 0)
    if cur:
        chunks.append({
            "start_s": cur[0]["start_s"],
            "end_s": cur[-1]["end_s"],
            "words": cur,
        })
    # Extend gaps seamlessly between adjacent chunks inside same video
    for i in range(len(chunks) - 1):
        if chunks[i + 1]["start_s"] - chunks[i]["end_s"] < 0.25:
            chunks[i]["end_s"] = chunks[i + 1]["start_s"]
    return chunks


def _clean_display_text(text: str, font: skia.Font) -> str:
    """Strip glyphs unsupported by the active typeface (prevents missing-glyph boxes)."""
    tf = font.getTypeface()
    if tf is None:
        return " ".join(text.split())
    kept: List[str] = []
    for ch in text:
        if ch.isspace():
            kept.append(" ")
        elif tf.unicharToGlyph(ord(ch)) != 0:
            kept.append(ch)
        elif ch == "•":
            kept.append("|")
    return " ".join("".join(kept).split())


def _draw_text_with_stroke(
    canvas: skia.Canvas,
    text: str,
    x: float,
    y: float,
    font: skia.Font,
    fill_color: int,
    stroke_w: float = 10.0,
) -> None:
    text = _clean_display_text(text, font)
    if not text:
        return
    shadow = skia.Paint(Color=skia.ColorSetARGB(200, 0, 0, 0), AntiAlias=True)
    canvas.drawString(text, x + 3.0, y + 6.0, font, shadow)

    outline = skia.Paint(
        Color=skia.ColorSetRGB(8, 10, 14),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=stroke_w,
        StrokeJoin=skia.Paint.kRound_Join,
        AntiAlias=True,
    )
    canvas.drawString(text, x, y, font, outline)

    fill = skia.Paint(Color=fill_color, AntiAlias=True)
    canvas.drawString(text, x, y, font, fill)


def _draw_pill_badge(
    canvas: skia.Canvas,
    label: str,
    cx: float,
    cy: float,
    font: skia.Font,
    accent_color: int,
    scale_anim: float = 1.0,
) -> None:
    txt = _clean_display_text(label, font)
    if not txt:
        return
    tw = font.measureText(txt)
    pad_x, pad_y = 34.0, 20.0
    bw = tw + pad_x * 2.0
    bh = font.getSize() + pad_y * 1.4

    canvas.save()
    canvas.translate(cx, cy)
    canvas.scale(scale_anim, scale_anim)

    rect = skia.Rect.MakeLTRB(-bw * 0.5, -bh * 0.5, bw * 0.5, bh * 0.5)
    rrect = skia.RRect.MakeRectXY(rect, 22.0, 22.0)

    # Glassmorphic dark fill + accent border
    bg = skia.Paint(Color=skia.ColorSetARGB(210, 10, 14, 24), AntiAlias=True)
    canvas.drawRRect(rrect, bg)
    border = skia.Paint(
        Color=accent_color,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=3.5,
        AntiAlias=True,
    )
    canvas.drawRRect(rrect, border)

    tp = skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True)
    canvas.drawString(txt, -tw * 0.5, font.getSize() * 0.36, font, tp)
    canvas.restore()


def render_cover_image(
    episode: Dict[str, Any],
    backdrops: Dict[str, skia.Image],
    tf: skia.Typeface,
    out_cover_path: Path,
) -> Path:
    """Render a crisp 1080x1920 profile-grid-safe cover image (`cover.jpg`)."""
    info = skia.ImageInfo.MakeN32Premul(W, H)
    surf = skia.Surface.MakeRaster(info)
    c = surf.getCanvas()
    c.clear(skia.ColorSetRGB(7, 9, 14))

    bd_name = episode.get("cover_backdrop", "tech_01_ai_brain")
    img = backdrops.get(bd_name) or next(iter(backdrops.values()))
    samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

    c.save()
    c.translate(W * 0.5, H * 0.5)
    c.scale(1.06, 1.06)
    c.drawImage(img, -W * 0.5, -H * 0.5, samp)
    c.restore()

    # Dark moody center contrast scrim
    scrim = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            points=[(0.0, 0.0), (0.0, float(H))],
            colors=[
                skia.ColorSetARGB(150, 5, 7, 12),
                skia.ColorSetARGB(120, 5, 7, 12),
                skia.ColorSetARGB(210, 5, 7, 12),
            ],
            positions=[0.0, 0.45, 1.0],
        )
    )
    c.drawRect(skia.Rect.MakeWH(W, H), scrim)

    is_tech = episode.get("slot") == "ai_hacks"
    accent = skia.ColorSetRGB(0, 229, 255) if is_tech else skia.ColorSetRGB(255, 212, 59)

    f_brand = skia.Font(tf, 36.0)
    _draw_pill_badge(c, "GROW10Z • DAILY 10X", W * 0.5, H * 0.30, f_brand, accent)

    f_head = skia.Font(tf, 96.0)
    headline = _clean_display_text(str(episode.get("cover_headline", "SECRET TRICK")).upper(), f_head)
    hw = f_head.measureText(headline)
    if hw > W - 100:
        f_head.setSize(76.0)
        hw = f_head.measureText(headline)
    _draw_text_with_stroke(c, headline, (W - hw) * 0.5, H * 0.48, f_head, skia.ColorSetRGB(255, 255, 255), stroke_w=14.0)

    f_sub = skia.Font(tf, 64.0)
    sub = _clean_display_text(str(episode.get("cover_sub", "SAVE KAR LO")).upper(), f_sub)
    sw = f_sub.measureText(sub)
    if sw > W - 120:
        f_sub.setSize(52.0)
        sw = f_sub.measureText(sub)
    _draw_text_with_stroke(c, sub, (W - sw) * 0.5, H * 0.57, f_sub, accent, stroke_w=12.0)

    snap = surf.makeImageSnapshot()
    png_bytes = snap.encodeToData(skia.EncodedImageFormat.kJPEG, 92)
    out_cover_path.parent.mkdir(parents=True, exist_ok=True)
    out_cover_path.write_bytes(bytes(png_bytes))
    return out_cover_path


def render_v2_video(
    episode: Dict[str, Any],
    timeline: Dict[str, Any],
    master_audio_path: Path,
    output_mp4: Path,
    cover_path: Path,
) -> Dict[str, Any]:
    """Composite 1080x1920 30fps viral video with Ken Burns, embers, callout pills, and kinetic captions."""
    backdrops = _load_backdrop_images()
    tf = _resolve_bold_typeface()
    render_cover_image(episode, backdrops, tf, cover_path)

    total_dur_s = float(timeline["total_duration_s"])
    total_frames = max(1, int(math.ceil(total_dur_s * FPS)))
    beats = list(timeline["beats"])
    chunks = _chunk_caption_words(timeline.get("words", []), max_words=3, max_chars=16)
    is_tech = episode.get("slot") == "ai_hacks"
    accent = skia.ColorSetRGB(0, 229, 255) if is_tech else skia.ColorSetRGB(255, 212, 59)

    # Pre-seed 32 drifting bokeh embers
    rng = np.random.default_rng(2026)
    particles = [
        (
            float(rng.uniform(0.05, 0.95) * W),
            float(rng.uniform(0.0, 1.0) * H),
            float(rng.uniform(35.0, 95.0)),
            float(rng.uniform(2.5, 7.0)),
            int(rng.integers(55, 130)),
        )
        for _ in range(32)
    ]

    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-i", str(master_audio_path),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-shortest",
        str(output_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    # N32 raster buffer (zero-copy raw bgra output to FFmpeg)
    frame_buf = np.empty((H, W, 4), dtype=np.uint8)
    info = skia.ImageInfo.MakeN32Premul(W, H)
    surface = skia.Surface.MakeRasterDirect(info, frame_buf)
    canvas = surface.getCanvas()
    samp = skia.SamplingOptions(skia.FilterMode.kLinear)

    f_badge = skia.Font(tf, 42.0)
    f_hook = skia.Font(tf, 46.0)
    f_cap = skia.Font(tf, 76.0)
    f_cap_pop = skia.Font(tf, 86.0)
    f_brand = skia.Font(tf, 28.0)

    vignette = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            points=[(0.0, 0.0), (0.0, float(H))],
            colors=[
                skia.ColorSetARGB(140, 4, 6, 10),
                skia.ColorSetARGB(55, 4, 6, 10),
                skia.ColorSetARGB(170, 4, 6, 10),
                skia.ColorSetARGB(225, 4, 6, 10),
            ],
            positions=[0.0, 0.35, 0.72, 1.0],
        )
    )
    # Pre-bake vignette shader into a cached N32 snapshot once (avoids per-frame gradient math)
    vig_surf = skia.Surface.MakeRaster(info)
    vig_surf.getCanvas().drawRect(skia.Rect.MakeWH(W, H), vignette)
    vignette_img = vig_surf.makeImageSnapshot()

    try:
        for fi in range(total_frames):
            t = fi / float(FPS)
            # Locate active beat
            act_idx = len(beats) - 1
            for idx, b in enumerate(beats):
                if t <= float(b["end_s"]) + 0.06 or idx == len(beats) - 1:
                    act_idx = idx
                    break
            b = beats[act_idx]
            bt = max(0.0, t - float(b["start_s"]))
            bdur = max(0.5, float(b["duration_s"]))
            b_prog = min(1.0, bt / bdur)

            # Sub-cut visual flip every ~2.2s inside longer beats so motion never feels static
            sub_idx = int(bt // 2.2)
            bd_img = backdrops.get(b["backdrop"]) or next(iter(backdrops.values()))

            # 2.5D Ken Burns zoom + crop mode + subtle sway
            crop_mode = b.get("crop_mode", "center")
            base_zoom = 1.04 if crop_mode == "center" else 1.24
            if sub_idx % 2 == 1:
                base_zoom += 0.12
            zoom = base_zoom + 0.10 * b_prog
            offset_y = 0.0 if crop_mode != "macro_top" else H * 0.10
            pan_x = math.sin(t * 0.9 + act_idx) * 18.0

            canvas.clear(skia.ColorSetRGB(7, 9, 14))
            canvas.save()
            canvas.translate(W * 0.5 + pan_x, H * 0.5 + offset_y)
            canvas.scale(zoom, zoom)
            canvas.drawImage(bd_img, -W * 0.5, -H * 0.5, samp)
            canvas.restore()

            # Dark contrast scrim (pre-baked N32 overlay)
            canvas.drawImage(vignette_img, 0.0, 0.0)

            # Crisp micro-flash on beat cut (0.0s .. 0.14s)
            sub_local_t = bt - sub_idx * 2.2
            if bt < 0.14 or (sub_idx > 0 and sub_local_t < 0.10):
                alpha = int(round(90 * (1.0 - min(bt, sub_local_t) / 0.14)))
                if alpha > 0:
                    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.ColorSetARGB(alpha, 255, 255, 255)))

            # Drifting bokeh particles
            ar, ag, ab = skia.ColorGetR(accent), skia.ColorGetG(accent), skia.ColorGetB(accent)
            for px0, py0, spd, rad, palpha in particles:
                py = (py0 - t * spd) % H
                px = px0 + math.sin(t * 1.4 + py0 * 0.02) * 14.0
                pp = skia.Paint(Color=skia.ColorSetARGB(palpha, ar, ag, ab), AntiAlias=True)
                canvas.drawCircle(px, py, rad, pp)

            # Hook / Point Pill Badge
            if act_idx == 0 and t <= 2.5 and episode.get("hook_badge"):
                pop_s = min(1.0, 0.85 + 0.25 * math.sin(min(1.0, t / 0.18) * math.pi * 0.5))
                _draw_pill_badge(canvas, episode["hook_badge"], W * 0.5, H * 0.18, f_hook, accent, scale_anim=pop_s)
            elif b.get("badge"):
                pop_s = 0.90 + 0.10 * min(1.0, bt / 0.18)
                _draw_pill_badge(canvas, b["badge"], W * 0.5, H * 0.20, f_badge, accent, scale_anim=pop_s)

            # Subtle audio-reactive wave bar near bottom
            env_list = b.get("env_30fps", [0.2])
            ef = min(len(env_list) - 1, max(0, int(bt * FPS)))
            amp = float(env_list[ef]) if env_list else 0.2
            bar_w = 180.0 + amp * 340.0
            bar_p = skia.Paint(Color=skia.ColorSetARGB(170, ar, ag, ab), AntiAlias=True)
            canvas.drawRRect(
                skia.RRect.MakeRectXY(skia.Rect.MakeLTRB((W - bar_w) * 0.5, H * 0.82, (W + bar_w) * 0.5, H * 0.82 + 6.0), 3.0, 3.0),
                bar_p,
            )

            # Tiny subtle @grow10z watermark tag at bottom safe zone
            bw_lbl = "@GROW10Z"
            b_tw = f_brand.measureText(bw_lbl)
            canvas.drawString(bw_lbl, (W - b_tw) * 0.5, H * 0.865, f_brand, skia.Paint(Color=skia.ColorSetARGB(130, 255, 255, 255), AntiAlias=True))

            # Hormozi-style kinetic captions (2-3 bold words, active word glowing & popped)
            active_chunk = None
            for ch in chunks:
                if ch["start_s"] - 0.02 <= t <= ch["end_s"] + 0.04:
                    active_chunk = ch
                    break

            if active_chunk:
                cwords = active_chunk["words"]
                gap_px = 22.0
                widths = []
                active_flags = []
                clean_words = []
                for cw in cwords:
                    is_act = cw["start_s"] <= t <= cw["end_s"]
                    active_flags.append(is_act)
                    w_txt = _clean_display_text(cw["word"], f_cap_pop if is_act else f_cap)
                    clean_words.append(w_txt)
                    widths.append((f_cap_pop if is_act else f_cap).measureText(w_txt))

                total_line_w = sum(widths) + gap_px * max(0, len(cwords) - 1)
                # Auto-scale down if ultra long line
                scale_line = min(1.0, (W - 110.0) / max(1.0, total_line_w))
                canvas.save()
                canvas.translate(W * 0.5, H * 0.65)
                canvas.scale(scale_line, scale_line)
                cur_x = -total_line_w * 0.5
                for cw, w_txt, ww, is_act in zip(cwords, clean_words, widths, active_flags):
                    font_use = f_cap_pop if is_act else f_cap
                    col_use = accent if (is_act or cw.get("highlight")) else skia.ColorSetRGB(255, 255, 255)
                    y_off = -6.0 if is_act else 0.0
                    _draw_text_with_stroke(canvas, w_txt, cur_x, y_off, font_use, col_use, stroke_w=12.0)
                    cur_x += ww + gap_px
                canvas.restore()

            surface.flushAndSubmit()
            assert proc.stdin is not None
            proc.stdin.write(memoryview(frame_buf))

        if proc.stdin:
            proc.stdin.close()
        ret = proc.wait()
        err_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        if ret != 0:
            raise RuntimeError(f"FFmpeg encode failed (rc={ret}): {err_out}")
    finally:
        if proc.poll() is None:
            proc.kill()

    return {
        "mp4_path": str(output_mp4),
        "cover_path": str(cover_path),
        "frames": total_frames,
        "duration_s": round(total_dur_s, 3),
    }
