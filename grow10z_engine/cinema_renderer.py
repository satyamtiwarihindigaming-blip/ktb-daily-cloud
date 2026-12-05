"""Grow10z V3 Motion Graphics, Vector UI & Kinetic Caption Renderer (1080x1920 @ 30fps).

Zero static slideshow feel — renders bespoke 1:1 audio-synced Skia vector motion graphics:
- Animated Phone DM/Chat Cards, "SEEN ✓✓", "Typing..." & Slammed Red "IGNORED ❌" Stamp
- Hypnotic Illuminated Eye + Precision Focus Reticle + Live 00.00s -> 03.00s Stopwatch
- Broken Neural Open-Loop Circuit & Climbing Mental Tension Overload Gauge
- Split "UNKA EGO vs TUMHARI VALUE" Power Shift Bar Chart with Animated Crown Bounce
- Live Countdown "24H DELETE" Warning + Typing "MIND" -> Grow10z Auto-DM Card Reveal
- Exam/PDF Workflow Cards (PDF Drop Scan, Mindmap Nodes, Top 10 Expected Questions)
- Native Twemoji PNG compositing so color emojis never render as missing-glyph boxes
"""

from __future__ import annotations

import math
from pathlib import Path
import subprocess
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
import skia

W, H = 1080, 1920
FPS = 30
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets" / "backdrops"
EMOJI_DIR = BASE_DIR / "assets" / "emojis"
APPS_DIR = BASE_DIR / "assets" / "apps"
DP_PATH = BASE_DIR / "assets" / "dp" / "grow10z_dp.png"

EMOJI_CODEPOINTS: Dict[str, str] = {
    "👁": "1f441",
    "🔥": "1f525",
    "🤫": "1f92b",
    "📩": "1f4e9",
    "👑": "1f451",
    "⚠": "26a0",
    "🧠": "1f9e0",
    "😰": "1f630",
    "❌": "274c",
    "⚡": "26a1",
    "💬": "1f4ac",
    "📄": "1f4c4",
}


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _ease_out_cubic(x: float) -> float:
    t = _clamp01(x)
    return 1.0 - (1.0 - t) ** 3


def _ease_out_back(x: float, overshoot: float = 1.7) -> float:
    t = _clamp01(x) - 1.0
    return 1.0 + (overshoot + 1.0) * (t ** 3) + overshoot * (t ** 2)


def _resolve_bold_typeface() -> skia.Typeface:
    candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            tf = skia.Typeface.MakeFromFile(p)
            if tf is not None:
                return tf
    return skia.Typeface.MakeDefault()


def _pil_rgba_to_skia_bgra(img: Image.Image, dim: float = 1.0) -> skia.Image:
    """Convert RGBA PIL image into native little-endian kBGRA_8888 Premul Skia image."""
    arr_rgba = np.asarray(img.convert("RGBA"), dtype=np.uint8).astype(np.float32)
    alpha = (arr_rgba[:, :, 3:4] / 255.0) * dim
    rgb_pm = np.clip(np.round(arr_rgba[:, :, :3] * alpha), 0, 255).astype(np.uint8)
    arr_bgra = np.empty_like(rgb_pm, shape=(arr_rgba.shape[0], arr_rgba.shape[1], 4))
    arr_bgra[:, :, 0] = rgb_pm[:, :, 2]
    arr_bgra[:, :, 1] = rgb_pm[:, :, 1]
    arr_bgra[:, :, 2] = rgb_pm[:, :, 0]
    arr_bgra[:, :, 3] = 255 if dim < 1.0 else arr_rgba[:, :, 3].astype(np.uint8)
    arr_bgra = np.ascontiguousarray(arr_bgra)
    sk_img = skia.Image.fromarray(
        arr_bgra,
        colorType=skia.kBGRA_8888_ColorType,
        alphaType=skia.kPremul_AlphaType,
    )
    assert sk_img is not None
    return sk_img


def _load_asset_caches(is_tech: bool = False) -> Dict[str, Any]:
    backdrops: Dict[str, skia.Image] = {}
    if ASSETS_DIR.is_dir():
        # Pre-bake ambient dim + dark grid + edge vignette once on load for zero per-frame blit overhead
        info = skia.ImageInfo.MakeN32Premul(W, H)
        surf = skia.Surface.MakeRaster(info)
        vc = surf.getCanvas()
        vig = skia.Paint(
            Shader=skia.GradientShader.MakeRadial(
                center=(W * 0.5, H * 0.42),
                radius=H * 0.58,
                colors=[skia.ColorSetARGB(40, 22, 10, 14) if not is_tech else skia.ColorSetARGB(40, 8, 22, 34), skia.ColorSetARGB(225, 4, 5, 9)],
            )
        )
        gp = skia.Paint(Color=skia.ColorSetARGB(42, 255, 212, 59) if not is_tech else skia.ColorSetARGB(42, 0, 229, 255), StrokeWidth=1.8, AntiAlias=True)
        samp = skia.SamplingOptions(skia.FilterMode.kLinear)
        for jpg in ASSETS_DIR.glob("*.jpg"):
            img = Image.open(jpg).resize((W, H), Image.LANCZOS)
            dimmed = _pil_rgba_to_skia_bgra(img, dim=0.34)
            vc.clear(skia.ColorSetRGB(6, 7, 12))
            vc.drawImage(dimmed, 0.0, 0.0, samp)
            vc.drawRect(skia.Rect.MakeWH(W, H), vig)
            for gx in range(0, W + 1, 90):
                vc.drawLine(float(gx), 0.0, float(gx), float(H), gp)
            for gy in range(0, H + 1, 90):
                vc.drawLine(0.0, float(gy), float(W), float(gy), gp)
            backdrops[jpg.stem] = surf.makeImageSnapshot()

    emojis: Dict[str, skia.Image] = {}
    if EMOJI_DIR.is_dir():
        for ch, code in EMOJI_CODEPOINTS.items():
            p = EMOJI_DIR / f"{code}.png"
            if p.is_file():
                emojis[ch] = _pil_rgba_to_skia_bgra(Image.open(p))

    dp_img = None
    if DP_PATH.is_file():
        dp_img = _pil_rgba_to_skia_bgra(Image.open(DP_PATH).resize((160, 160), Image.LANCZOS))

    apps: Dict[str, skia.Image] = {}
    if APPS_DIR.is_dir():
        for p in APPS_DIR.glob("*.png"):
            im = Image.open(p)
            if p.stem.endswith("_logo"):
                im = im.resize((64, 64), Image.LANCZOS)
            else:
                im = im.resize((780, 524), Image.LANCZOS)
            apps[p.stem] = _pil_rgba_to_skia_bgra(im)

    return {"backdrops": backdrops, "emojis": emojis, "dp": dp_img, "apps": apps}


def _tokenize_with_emojis(text: str, font: skia.Font, emojis: Dict[str, skia.Image]) -> List[Tuple[str, str]]:
    """Split text into ('txt', s) and ('emj', char) tokens while dropping unsupported tofu glyphs."""
    tf = font.getTypeface()
    tokens: List[Tuple[str, str]] = []
    buf: List[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        # Skip variation selector-16 / ZWJ
        if ch in ("\ufe0f", "\u200d"):
            i += 1
            continue
        if ch in emojis:
            if buf:
                s = " ".join("".join(buf).split())
                if s:
                    tokens.append(("txt", s))
                buf = []
            tokens.append(("emj", ch))
            i += 1
            continue
        if ch.isspace():
            buf.append(" ")
        elif tf is None or tf.unicharToGlyph(ord(ch)) != 0:
            buf.append(ch)
        elif ch == "•":
            buf.append("|")
        i += 1
    if buf:
        s = " ".join("".join(buf).split())
        if s:
            tokens.append(("txt", s))
    return tokens


def _measure_rich_width(tokens: List[Tuple[str, str]], font: skia.Font) -> float:
    if not tokens:
        return 0.0
    emj_sz = font.getSize() * 1.05
    gap = font.getSize() * 0.25
    total = 0.0
    for idx, (kind, val) in enumerate(tokens):
        if idx > 0:
            total += gap
        total += emj_sz if kind == "emj" else font.measureText(val)
    return total


def _draw_rich_centered(
    canvas: skia.Canvas,
    text: str,
    cx: float,
    baseline_y: float,
    font: skia.Font,
    color: int,
    emojis: Dict[str, skia.Image],
    stroke_w: float = 0.0,
) -> None:
    tokens = _tokenize_with_emojis(text, font, emojis)
    if not tokens:
        return
    tot_w = _measure_rich_width(tokens, font)
    emj_sz = font.getSize() * 1.05
    gap = font.getSize() * 0.25
    cur_x = cx - tot_w * 0.5
    samp = skia.SamplingOptions(skia.FilterMode.kLinear)

    for idx, (kind, val) in enumerate(tokens):
        if idx > 0:
            cur_x += gap
        if kind == "emj":
            emj = emojis[val]
            dst = skia.Rect.MakeXYWH(cur_x, baseline_y - emj_sz * 0.82, emj_sz, emj_sz)
            canvas.drawImageRect(emj, dst, samp)
            cur_x += emj_sz
        else:
            if stroke_w > 0:
                _draw_text_with_stroke(canvas, val, cur_x, baseline_y, font, color, stroke_w=stroke_w)
            else:
                canvas.drawString(val, cur_x, baseline_y, font, skia.Paint(Color=color, AntiAlias=True))
            cur_x += font.measureText(val)


def _draw_text_with_stroke(
    canvas: skia.Canvas,
    text: str,
    x: float,
    y: float,
    font: skia.Font,
    fill_color: int,
    stroke_w: float = 10.0,
) -> None:
    tf = font.getTypeface()
    clean = "".join(
        ch if (ch.isspace() or tf is None or tf.unicharToGlyph(ord(ch)) != 0) else ("|" if ch == "•" else "")
        for ch in text
    )
    clean = " ".join(clean.split())
    if not clean:
        return
    shadow = skia.Paint(Color=skia.ColorSetARGB(210, 0, 0, 0), AntiAlias=True)
    canvas.drawString(clean, x + 3.0, y + 6.0, font, shadow)

    outline = skia.Paint(
        Color=skia.ColorSetRGB(8, 10, 14),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=stroke_w,
        StrokeJoin=skia.Paint.kRound_Join,
        AntiAlias=True,
    )
    canvas.drawString(clean, x, y, font, outline)
    canvas.drawString(clean, x, y, font, skia.Paint(Color=fill_color, AntiAlias=True))


def _draw_pill_badge(
    canvas: skia.Canvas,
    label: str,
    cx: float,
    cy: float,
    font: skia.Font,
    accent_color: int,
    emojis: Dict[str, skia.Image],
    scale_anim: float = 1.0,
    fill_argb: int = skia.ColorSetARGB(225, 14, 16, 26),
) -> None:
    tokens = _tokenize_with_emojis(label, font, emojis)
    if not tokens:
        return
    tw = _measure_rich_width(tokens, font)
    pad_x, pad_y = 36.0, 22.0
    bw = tw + pad_x * 2.0
    bh = font.getSize() + pad_y * 1.4

    canvas.save()
    canvas.translate(cx, cy)
    canvas.scale(scale_anim, scale_anim)

    rrect = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-bw * 0.5, -bh * 0.5, bw * 0.5, bh * 0.5), 24.0, 24.0)
    canvas.drawRRect(rrect, skia.Paint(Color=fill_argb, AntiAlias=True))
    canvas.drawRRect(
        rrect,
        skia.Paint(Color=accent_color, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, AntiAlias=True),
    )
    _draw_rich_centered(canvas, label, 0.0, font.getSize() * 0.35, font, skia.ColorSetRGB(255, 255, 255), emojis)
    canvas.restore()


def _draw_glass_card(canvas: skia.Canvas, x: float, y: float, w: float, h: float, border_col: int, rad: float = 34.0, alpha_bg: int = 232) -> None:
    shadow = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 8, y + 18, w, h), rad, rad)
    canvas.drawRRect(shadow, skia.Paint(Color=skia.ColorSetARGB(150, 0, 0, 0), AntiAlias=True))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), rad, rad)
    canvas.drawRRect(rr, skia.Paint(Color=skia.ColorSetARGB(alpha_bg, 14, 17, 26), AntiAlias=True))
    canvas.drawRRect(rr, skia.Paint(Color=border_col, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, AntiAlias=True))


# ==================== MOTION GRAPHICS SCENES ====================

def _scene_chat_ignored(c: skia.Canvas, bt: float, dur: float, prog: float, fonts: Dict[str, skia.Font], emojis: Dict[str, skia.Image], accent: int) -> None:
    s = _ease_out_back(bt / 0.35)
    cw, ch = 820.0, 560.0
    cx, cy = W * 0.5, H * 0.445
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)

    crimson = skia.ColorSetRGB(255, 59, 88)
    _draw_glass_card(c, -cw * 0.5, -ch * 0.5, cw, ch, skia.ColorSetARGB(180, 255, 59, 88))

    # Top Phone Header
    hdr_rect = skia.Rect.MakeXYWH(-cw * 0.5 + 4, -ch * 0.5 + 4, cw - 8, 94)
    c.drawRect(hdr_rect, skia.Paint(Color=skia.ColorSetARGB(255, 22, 26, 38), AntiAlias=True))
    pulse_r = 10.0 + 3.0 * math.sin(bt * 8.0)
    c.drawCircle(-cw * 0.5 + 52, -ch * 0.5 + 51, pulse_r, skia.Paint(Color=crimson, AntiAlias=True))
    c.drawString("CHAT • ACTIVE NOW", -cw * 0.5 + 84, -ch * 0.5 + 62, fonts["ui_sm"], skia.Paint(Color=skia.ColorSetRGB(220, 225, 235), AntiAlias=True))

    # Sent Blue Message Bubble (appears cleanly at 0.25s)
    m_scale = _ease_out_back((bt - 0.15) / 0.28)
    if m_scale > 0.05:
        c.save()
        c.translate(45.0, -90.0)
        c.scale(m_scale, m_scale)
        b_rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-240, -48, 490, 96), 28, 28)
        c.drawRRect(b_rr, skia.Paint(Color=skia.ColorSetRGB(35, 92, 245), AntiAlias=True))
        c.drawString("Hey, free ho abhi?", -205, 14, fonts["ui_md"], skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True))
        c.restore()

    # SEEN status + crisp vector double checkmark
    seen_alpha = int(255 * _clamp01((bt - 0.55) / 0.25))
    if seen_alpha > 0:
        cyan_a = skia.ColorSetARGB(seen_alpha, 0, 229, 255)
        c.drawString("SEEN  02:14 AM", 55, -2, fonts["ui_xs"], skia.Paint(Color=cyan_a, AntiAlias=True))
        tick_p = skia.Paint(Color=cyan_a, Style=skia.Paint.kStroke_Style, StrokeWidth=3.2, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, AntiAlias=True)
        for dx in (28, 38):
            tp = skia.Path()
            tp.moveTo(dx - 8, -10)
            tp.lineTo(dx - 2, -4)
            tp.lineTo(dx + 8, -18)
            c.drawPath(tp, tick_p)

    # Animated Typing... dots between 0.7s and 1.85s that abruptly vanish!
    if 0.65 <= bt <= 1.85:
        typ_rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-cw * 0.5 + 48, 35, 210, 78), 26, 26)
        c.drawRRect(typ_rr, skia.Paint(Color=skia.ColorSetRGB(38, 43, 56), AntiAlias=True))
        for k in range(3):
            dy = -6.0 * abs(math.sin(bt * 9.0 + k * 0.9))
            c.drawCircle(-cw * 0.5 + 108 + k * 44, 74 + dy, 9.0, skia.Paint(Color=skia.ColorSetRGB(185, 195, 210), AntiAlias=True))

    # Slammed Red "IGNORED ❌" Stamp after 1.75s
    if bt >= 1.70:
        st_p = _clamp01((bt - 1.70) / 0.16)
        st_scale = 2.4 - 1.4 * _ease_out_cubic(st_p)
        c.save()
        c.translate(0.0, 125.0)
        c.rotate(-7.0)
        c.scale(st_scale, st_scale)
        st_rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-240, -58, 240, 58), 18, 18)
        c.drawRRect(st_rr, skia.Paint(Color=skia.ColorSetARGB(235, 36, 8, 14), AntiAlias=True))
        c.drawRRect(st_rr, skia.Paint(Color=crimson, Style=skia.Paint.kStroke_Style, StrokeWidth=7.0, AntiAlias=True))
        _draw_rich_centered(c, "IGNORED ❌", 0.0, 18.0, fonts["ui_lg"], crimson, emojis)
        c.restore()

    c.restore()


def _scene_eye_stare_3s(c: skia.Canvas, bt: float, dur: float, prog: float, fonts: Dict[str, skia.Font], emojis: Dict[str, skia.Image], accent: int) -> None:
    cx, cy = W * 0.5, H * 0.39
    crimson = skia.ColorSetRGB(255, 59, 88)
    gold = skia.ColorSetRGB(255, 212, 59)

    # Outer Radar Crosshair Rings rotating cleanly
    for rad, spd, col in [(250.0, 18.0, skia.ColorSetARGB(85, 255, 212, 59)), (200.0, -28.0, skia.ColorSetARGB(120, 255, 59, 88))]:
        c.save()
        c.translate(cx, cy)
        c.rotate(bt * spd)
        p_ring = skia.Paint(Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, AntiAlias=True)
        for seg in range(4):
            c.drawArc(skia.Rect.MakeLTRB(-rad, -rad, rad, rad), seg * 90 + 12, 66, False, p_ring)
        c.restore()

    # Illuminated Eye Almond Shape opening cleanly from 0 -> 1
    open_f = _ease_out_cubic(bt / 0.55)
    ew = 310.0
    eh = 150.0 * (0.15 + 0.85 * open_f)
    eye_path = skia.Path()
    eye_path.moveTo(cx - ew, cy)
    eye_path.quadTo(cx, cy - eh * 1.45, cx + ew, cy)
    eye_path.quadTo(cx, cy + eh * 1.45, cx - ew, cy)
    eye_path.close()

    c.drawPath(eye_path, skia.Paint(Color=skia.ColorSetARGB(220, 12, 14, 22), AntiAlias=True))
    c.drawPath(eye_path, skia.Paint(Color=gold, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5, AntiAlias=True))

    # Hypnotic Iris + Locked Crimson Pupil
    c.drawCircle(cx, cy, 74.0 * open_f, skia.Paint(Color=skia.ColorSetARGB(235, 255, 195, 45), Style=skia.Paint.kStroke_Style, StrokeWidth=6.0, AntiAlias=True))
    c.drawCircle(cx, cy, 42.0 * open_f, skia.Paint(Color=crimson, AntiAlias=True))
    c.drawCircle(cx + 12, cy - 12, 12.0 * open_f, skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True))

    # Crosshair lock ticks
    if prog > 0.35:
        lp = _ease_out_cubic((prog - 0.35) / 0.25)
        dist = 140.0 - 45.0 * lp
        tp = skia.Paint(Color=crimson, StrokeWidth=4.5, AntiAlias=True)
        c.drawLine(cx - dist - 30, cy, cx - dist, cy, tp)
        c.drawLine(cx + dist, cy, cx + dist + 30, cy, tp)
        c.drawLine(cx, cy - dist - 30, cx, cy - dist, tp)
        c.drawLine(cx, cy + dist, cx, cy + dist + 30, tp)

    # Live Digital 3.00s Stopwatch Card below eye
    sw_w, sw_h = 560.0, 185.0
    sw_y = H * 0.56
    _draw_glass_card(c, cx - sw_w * 0.5, sw_y, sw_w, sw_h, gold if prog < 0.72 else crimson, rad=28)

    sec_val = min(3.00, 3.00 * _clamp01(bt / max(1.2, dur * 0.72)))
    time_txt = f"0{sec_val:.2f}s"
    col_t = gold if sec_val < 2.99 else crimson
    tw = fonts["timer"].measureText(time_txt)
    _draw_text_with_stroke(c, time_txt, cx - tw * 0.5, sw_y + 106, fonts["timer"], col_t, stroke_w=8.0)

    # Progress Bar inside Timer
    pb_w = sw_w - 80.0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - pb_w * 0.5, sw_y + 138, pb_w, 16), 8, 8), skia.Paint(Color=skia.ColorSetRGB(35, 40, 52), AntiAlias=True))
    fill_w = max(16.0, pb_w * (sec_val / 3.0))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - pb_w * 0.5, sw_y + 138, fill_w, 16), 8, 8), skia.Paint(Color=col_t, AntiAlias=True))


def _scene_brain_open_loop(c: skia.Canvas, bt: float, dur: float, prog: float, fonts: Dict[str, skia.Font], emojis: Dict[str, skia.Image], accent: int) -> None:
    cx, cy = W * 0.5, H * 0.42
    crimson = skia.ColorSetRGB(255, 59, 88)
    gold = skia.ColorSetRGB(255, 212, 59)

    cw, ch = 820.0, 560.0
    s = _ease_out_back(bt / 0.30)
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    _draw_glass_card(c, -cw * 0.5, -ch * 0.5, cw, ch, skia.ColorSetARGB(190, 255, 212, 59))

    # Incomplete Open-Loop Ring (Stops stubbornly at 78%)
    ring_cx, ring_cy, rad = 0.0, -75.0, 145.0
    c.drawCircle(ring_cx, ring_cy, rad, skia.Paint(Color=skia.ColorSetARGB(70, 255, 255, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=20.0, AntiAlias=True))
    sweep = 280.0 * _ease_out_cubic(bt / 1.1)
    arc_p = skia.Paint(Color=gold if prog < 0.6 else crimson, Style=skia.Paint.kStroke_Style, StrokeWidth=22.0, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True)
    c.drawArc(skia.Rect.MakeLTRB(-rad, ring_cy - rad, rad, ring_cy + rad), -60.0, sweep, False, arc_p)

    # Question mark pulsing in center
    q_s = 1.0 + 0.12 * math.sin(bt * 8.0)
    c.save()
    c.translate(0.0, ring_cy + 38.0)
    c.scale(q_s, q_s)
    qw = fonts["timer"].measureText("?")
    _draw_text_with_stroke(c, "?", -qw * 0.5, 0.0, fonts["timer"], crimson, stroke_w=8.0)
    c.restore()

    # Label + Pressure Bar climbing -> 96% OVERLOAD
    pct = int(20 + 76 * _ease_out_cubic(bt / max(1.0, dur * 0.78)))
    lbl = f"UNFINISHED LOOP • TENSION {pct}%"
    lw = fonts["ui_sm"].measureText(lbl)
    c.drawString(lbl, -lw * 0.5, 138.0, fonts["ui_sm"], skia.Paint(Color=skia.ColorSetRGB(240, 244, 250), AntiAlias=True))

    shake_x = math.sin(bt * 42.0) * (6.0 if pct > 80 else 0.0)
    bar_w = 640.0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bar_w * 0.5 + shake_x, 168.0, bar_w, 34), 17, 17), skia.Paint(Color=skia.ColorSetRGB(35, 38, 50), AntiAlias=True))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bar_w * 0.5 + shake_x, 168.0, bar_w * (pct / 100.0), 34), 17, 17), skia.Paint(Color=crimson if pct > 70 else gold, AntiAlias=True))
    c.restore()


def _scene_ego_power_scale(c: skia.Canvas, bt: float, dur: float, prog: float, fonts: Dict[str, skia.Font], emojis: Dict[str, skia.Image], accent: int) -> None:
    cx, cy = W * 0.5, H * 0.435
    gold = skia.ColorSetRGB(255, 212, 59)
    crimson = skia.ColorSetRGB(255, 59, 88)
    cw, ch = 820.0, 560.0
    _draw_glass_card(c, cx - cw * 0.5, cy - ch * 0.5, cw, ch, gold)

    shift = _ease_out_cubic(bt / max(1.2, dur * 0.65))
    left_pct = 0.92 - 0.76 * shift
    right_pct = 0.22 + 0.78 * shift

    base_y = cy + 188.0
    max_h = 235.0
    bw = 190.0

    # Left Bar: UNKA EGO
    lx = cx - 200.0
    lh = max_h * left_pct
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(lx - bw * 0.5, base_y - lh, bw, lh), 20, 20), skia.Paint(Color=skia.ColorSetRGB(130, 48, 62), AntiAlias=True))
    _draw_rich_centered(c, f"{int(left_pct*100)}%", lx, base_y - lh - 18, fonts["ui_md"], crimson, emojis)
    _draw_rich_centered(c, "UNKA EGO", lx, base_y + 46, fonts["ui_sm"], skia.ColorSetRGB(190, 198, 215), emojis)

    # Right Bar: TUMHARI VALUE
    rx = cx + 200.0
    rh = max_h * right_pct
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rx - bw * 0.5, base_y - rh, bw, rh), 20, 20), skia.Paint(Color=gold, AntiAlias=True))
    _draw_rich_centered(c, f"{int(right_pct*100)}%", rx, base_y - rh - 18, fonts["ui_md"], gold, emojis)
    _draw_rich_centered(c, "YOUR VALUE", rx, base_y + 46, fonts["ui_sm"], skia.ColorSetRGB(255, 255, 255), emojis)

    # Crown Pop on Top of Right Bar with clean vertical clearance above %!
    if shift > 0.65 and "👑" in emojis:
        cs = _ease_out_back((shift - 0.65) / 0.35)
        c.save()
        c.translate(rx, base_y - rh - 115)
        c.scale(cs, cs)
        c.drawCircle(0, 0, 50, skia.Paint(Color=skia.ColorSetARGB(70, 255, 212, 59), AntiAlias=True))
        c.drawImageRect(emojis["👑"], skia.Rect.MakeLTRB(-40, -40, 40, 40), skia.SamplingOptions(skia.FilterMode.kLinear))
        c.restore()


def _scene_dm_delete_loop(c: skia.Canvas, bt: float, dur: float, prog: float, fonts: Dict[str, skia.Font], emojis: Dict[str, skia.Image], accent: int, dp_img: skia.Image | None, kw: str) -> None:
    cx, cy = W * 0.5, H * 0.44
    crimson = skia.ColorSetRGB(255, 59, 88)
    gold = skia.ColorSetRGB(255, 212, 59)
    cw, ch = 840.0, 570.0
    s = _ease_out_back(bt / 0.30)
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    _draw_glass_card(c, -cw * 0.5, -ch * 0.5, cw, ch, crimson)

    # Warning Banner
    ms_rem = max(0, 999 - int(bt * 410) % 1000)
    sec_rem = max(0, 59 - int(bt * 2) % 60)
    warn_txt = f"⚠ AUTO-DELETE IN 23:{sec_rem:02d}.{ms_rem:03d}"
    _draw_rich_centered(c, warn_txt, 0.0, -ch * 0.5 + 64, fonts["ui_sm"], crimson, emojis)

    # Step 1 & Step 2 Pills: FOLLOW + COMMENT
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -182, 310, 88), 22, 22), skia.Paint(Color=skia.ColorSetRGB(26, 30, 44), AntiAlias=True))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -182, 310, 88), 22, 22), skia.Paint(Color=gold, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
    _draw_rich_centered(c, "1. FOLLOW ⚡", -190.0, -126.0, fonts["ui_sm"], gold, emojis)

    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-15, -182, 360, 88), 22, 22), skia.Paint(Color=skia.ColorSetRGB(26, 30, 44), AntiAlias=True))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-15, -182, 360, 88), 22, 22), skia.Paint(Color=skia.ColorSetARGB(140, 255, 255, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
    typed_n = max(1, min(len(kw), int(_clamp01(bt / 1.0) * (len(kw) + 1))))
    typed_str = f"2. {kw[:typed_n]}" + ("|" if int(bt * 4) % 2 == 0 and bt < 1.25 else "")
    c.drawString(typed_str, 8, -126, fonts["ui_sm"], skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True))

    # Send Pill Button
    post_col = gold if bt < 1.20 else skia.ColorSetRGB(46, 213, 115)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(218, -166, 112, 56), 28, 28), skia.Paint(Color=post_col, AntiAlias=True))
    ptxt = "SENT" if bt >= 1.20 else "GO"
    pw = fonts["ui_xs"].measureText(ptxt)
    c.drawString(ptxt, 274.0 - pw * 0.5, -128, fonts["ui_xs"], skia.Paint(Color=skia.ColorSetRGB(10, 12, 18), AntiAlias=True))

    # Animated Arrow + Auto-DM Card popping in after 1.15s
    dm_p = _ease_out_back((bt - 1.10) / 0.35)
    if dm_p > 0.05:
        c.save()
        c.translate(0.0, 92.0)
        c.scale(dm_p, dm_p)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -110, 690, 220), 28, 28), skia.Paint(Color=skia.ColorSetRGB(24, 28, 42), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -110, 690, 220), 28, 28), skia.Paint(Color=gold, Style=skia.Paint.kStroke_Style, StrokeWidth=4.0, AntiAlias=True))
        if dp_img is not None:
            c.save()
            circ = skia.Path()
            circ.addCircle(-262, -10, 48)
            c.clipPath(circ, doAntiAlias=True)
            c.drawImageRect(dp_img, skia.Rect.MakeXYWH(-310, -58, 96, 96), skia.SamplingOptions(skia.FilterMode.kLinear))
            c.restore()
        c.drawString("@grow10z • Instant DM", -185, -28, fonts["ui_sm"], skia.Paint(Color=gold, AntiAlias=True))
        _draw_rich_centered(c, f"Secret {kw} Guide Sent 📩🤫", 54.0, 32.0, fonts["ui_sm"], skia.ColorSetRGB(255, 255, 255), emojis)
        c.restore()

    c.restore()


def _scene_app_screen_demo(
    c: skia.Canvas,
    bt: float,
    dur: float,
    prog: float,
    app_key: str,
    app_label: str,
    app_sub: str,
    fonts: Dict[str, skia.Font],
    emojis: Dict[str, skia.Image],
    apps: Dict[str, skia.Image],
    accent: int,
) -> None:
    """Display official PNG App Logo + live real website screenshot with Ken Burns pan + animated cursor click."""
    cx, cy = W * 0.5, H * 0.44
    cw, ch = 840.0, 620.0
    s = _ease_out_back(bt / 0.28)
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    _draw_glass_card(c, -cw * 0.5, -ch * 0.5, cw, ch, accent)

    # Top Browser Bar with Official Logo + App Name + FREE Tag
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-cw * 0.5 + 4, -ch * 0.5 + 4, cw - 8, 86), 24, 24), skia.Paint(Color=skia.ColorSetRGB(18, 24, 38), AntiAlias=True))
    samp = skia.SamplingOptions(skia.FilterMode.kLinear)
    logo_img = apps.get(f"{app_key}_logo")
    if logo_img is not None:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-388, -ch * 0.5 + 15, 62, 62), 14, 14), skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True))
        c.drawImageRect(logo_img, skia.Rect.MakeXYWH(-383, -ch * 0.5 + 20, 52, 52), samp)
    c.drawString(app_label or app_key.title(), -310, -ch * 0.5 + 58, fonts["ui_md"], skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True))

    # FREE Pill Badge on top right
    tag_txt = app_sub or "100% FREE"
    tw = fonts["ui_xs"].measureText(tag_txt)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(375 - tw - 30, -ch * 0.5 + 24, tw + 30, 44), 22, 22), skia.Paint(Color=skia.ColorSetARGB(45, 0, 229, 255), AntiAlias=True))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(375 - tw - 30, -ch * 0.5 + 24, tw + 30, 44), 22, 22), skia.Paint(Color=accent, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
    c.drawString(tag_txt, 375 - tw - 15, -ch * 0.5 + 55, fonts["ui_xs"], skia.Paint(Color=accent, AntiAlias=True))

    # Live Website Screen Viewport with 2.5D Ken Burns + Animated Cursor Click
    scr_img = apps.get(f"{app_key}_screen")
    vp = skia.Rect.MakeXYWH(-390, -ch * 0.5 + 102, 780, 492)
    vp_rr = skia.RRect.MakeRectXY(vp, 18, 18)
    if scr_img is not None:
        c.save()
        c.clipRRect(vp_rr, doAntiAlias=True)
        z = 1.02 + 0.16 * _ease_out_cubic(prog)
        pan_x = math.sin(prog * math.pi) * 28.0
        c.translate(pan_x, 38.0 - 28.0 * prog)
        c.scale(z, z)
        c.drawImageRect(scr_img, skia.Rect.MakeXYWH(-390, -210, 780, 524), samp)
        c.restore()
    c.drawRRect(vp_rr, skia.Paint(Color=skia.ColorSetARGB(120, 255, 255, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))

    # Animated Cursor Arrow + Ripple Click near center
    cur_t = _ease_out_cubic(bt / 1.1)
    mx = 160.0 - 150.0 * cur_t
    my = 170.0 - 120.0 * cur_t
    if bt > 1.0:
        rp = _clamp01((bt - 1.0) / 0.5)
        c.drawCircle(mx, my, 12.0 + 48.0 * rp, skia.Paint(Color=skia.ColorSetARGB(int(200 * (1 - rp)), 0, 229, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=4.5, AntiAlias=True))
    cp = skia.Path()
    cp.moveTo(mx, my); cp.lineTo(mx, my + 34); cp.lineTo(mx + 10, my + 24); cp.lineTo(mx + 22, my + 28); cp.close()
    c.drawPath(cp, skia.Paint(Color=skia.ColorSetRGB(0, 229, 255), AntiAlias=True))
    c.drawPath(cp, skia.Paint(Color=skia.ColorSetRGB(8, 12, 18), Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))

    c.restore()


def _draw_tool_logo_header(c: skia.Canvas, tool_name: str, sub_tag: str, fonts: Dict[str, skia.Font], accent: int) -> None:
    """Draw sleek official-style AI Tool Logo badge + name inside UI card header."""
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-411, -271, 822, 82), 20, 20), skia.Paint(Color=skia.ColorSetRGB(18, 24, 38), AntiAlias=True))
    # Geometric vector spark/notebook icon
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-382, -254, 48, 48), 12, 12), skia.Paint(Color=accent, AntiAlias=True))
    star = skia.Path()
    star.moveTo(-358, -244); star.lineTo(-352, -234); star.lineTo(-342, -230); star.lineTo(-352, -226); star.lineTo(-358, -216); star.lineTo(-364, -226); star.lineTo(-374, -230); star.lineTo(-364, -234); star.close()
    c.drawPath(star, skia.Paint(Color=skia.ColorSetRGB(8, 12, 18), AntiAlias=True))
    c.drawString(tool_name, -318, -221, fonts["ui_sm"], skia.Paint(Color=skia.ColorSetRGB(255, 255, 255), AntiAlias=True))
    sw = fonts["ui_xs"].measureText(sub_tag)
    c.drawString(sub_tag, 380 - sw, -223, fonts["ui_xs"], skia.Paint(Color=accent, AntiAlias=True))


def _scene_generic_tech_card(c: skia.Canvas, bt: float, dur: float, prog: float, scene_type: str, badge: str, fonts: Dict[str, skia.Font], emojis: Dict[str, skia.Image], accent: int, beat: Dict[str, Any] | None = None) -> None:
    cx, cy = W * 0.5, H * 0.435
    cw, ch = 830.0, 550.0
    s = _ease_out_back(bt / 0.30)
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    crimson = skia.ColorSetRGB(255, 59, 88)
    gold = skia.ColorSetRGB(255, 212, 59)
    border_c = crimson if scene_type == "exam_pdf_panic" else accent
    _draw_glass_card(c, -cw * 0.5, -ch * 0.5, cw, ch, border_c)

    if scene_type == "stop_chatgpt_hook":
        _draw_tool_logo_header(c, "STOP ONLY CHATGPT", "TIME WASTE ALERT", fonts, crimson)
        _draw_rich_centered(c, "100% LOG SIRF CHATGPT PAR ATKE HAIN ❌", 0.0, -70.0, fonts["ui_sm"], skia.ColorSetRGB(235, 240, 248), emojis)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -10, 660, 145), 22, 22), skia.Paint(Color=skia.ColorSetRGB(16, 26, 40), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -10, 660, 145), 22, 22), skia.Paint(Color=accent, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, AntiAlias=True))
        _draw_rich_centered(c, "3 FREE APPS = 10X SPEED ⚡", 0.0, 74.0, fonts["ui_lg"], accent, emojis)
    elif scene_type == "exam_pdf_panic":
        _draw_tool_logo_header(c, "EXAM ALERT", "0% PREPARED", fonts, crimson)
        # Animated 100-Page PDF stack shaking
        shk = math.sin(bt * 35.0) * 7.0
        for idx, off in enumerate([(18, -14), (9, -7), (0, 0)]):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-140 + off[0] + shk, -135 + off[1], 280, 220), 18, 18), skia.Paint(Color=skia.ColorSetRGB(26 + idx * 8, 30 + idx * 8, 44 + idx * 8), AntiAlias=True))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-140 + off[0] + shk, -135 + off[1], 280, 220), 18, 18), skia.Paint(Color=crimson if idx == 2 else skia.ColorSetRGB(70, 80, 105), Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, AntiAlias=True))
        _draw_rich_centered(c, "100 PAGES 📄", shk, -30.0, fonts["ui_md"], skia.ColorSetRGB(255, 255, 255), emojis)
        _draw_rich_centered(c, "KAL EXAM HAI 😰", 0.0, 170.0, fonts["ui_lg"], crimson, emojis)
    elif scene_type == "pdf_drop_scan":
        _draw_tool_logo_header(c, "NotebookLM", "FREE GOOGLE AI", fonts, accent)
        pct = int(min(100, 100 * _ease_out_cubic(bt / max(1.0, dur * 0.72))))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -130, 660, 190), 22, 22), skia.Paint(Color=skia.ColorSetRGB(16, 26, 38), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -130, 660, 190), 22, 22), skia.Paint(Color=accent, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, AntiAlias=True))
        _draw_rich_centered(c, "Syllabus_100Pages.pdf 📄", 0.0, -45.0, fonts["ui_md"], skia.ColorSetRGB(255, 255, 255), emojis)
        # Sweeping Neon Scan Laser
        scan_y = -115.0 + 160.0 * (0.5 + 0.5 * math.sin(bt * 6.0))
        c.drawLine(-315.0, scan_y, 315.0, scan_y, skia.Paint(Color=accent, StrokeWidth=4.5, AntiAlias=True))
        _draw_rich_centered(c, f"SCANNING & INDEXING... {pct}% ⚡", 0.0, 130.0, fonts["ui_sm"], accent, emojis)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, 162, 660, 26), 13, 13), skia.Paint(Color=skia.ColorSetRGB(30, 38, 52), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, 162, max(24.0, 660 * (pct / 100.0)), 26), 13, 13), skia.Paint(Color=accent, AntiAlias=True))
    elif scene_type == "mindmap_notes_pop":
        _draw_tool_logo_header(c, "NotebookLM", "MINDMAP READY", fonts, accent)
        # Connected Visual Mindmap Nodes
        lp = skia.Paint(Color=accent, StrokeWidth=3.5, AntiAlias=True)
        for nx, ny in [(-220, 95), (0, 155), (220, 95)]:
            c.drawLine(0.0, -65.0, float(nx), float(ny), lp)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-155, -110, 310, 72), 18, 18), skia.Paint(Color=accent, AntiAlias=True))
        _draw_rich_centered(c, "CORE TOPIC 🧠", 0.0, -62.0, fonts["ui_sm"], skia.ColorSetRGB(8, 12, 18), emojis)
        nodes = [("FLOWCHART", -220, 95), ("KEY FORMULAS", 0, 155), ("SHORT NOTES", 220, 95)]
        for idx, (ntxt, nx, ny) in enumerate(nodes):
            np_s = _ease_out_back((bt - idx * 0.25) / 0.28)
            if np_s > 0.05:
                c.save(); c.translate(nx, ny); c.scale(np_s, np_s)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-115, -34, 230, 68), 16, 16), skia.Paint(Color=skia.ColorSetRGB(22, 32, 48), AntiAlias=True))
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-115, -34, 230, 68), 16, 16), skia.Paint(Color=accent, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
                _draw_rich_centered(c, ntxt, 0.0, 10.0, fonts["ui_xs"], skia.ColorSetRGB(255, 255, 255), emojis)
                c.restore()
    elif scene_type == "chatgpt_boring_hook":
        _draw_tool_logo_header(c, "ChatGPT OUTPUT", "BORING vs 10X", fonts, crimson)
        # Left/Top Boring generic bubble
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -135, 690, 120), 20, 20), skia.Paint(Color=skia.ColorSetRGB(24, 24, 34), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -135, 690, 120), 20, 20), skia.Paint(Color=crimson, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
        _draw_rich_centered(c, "❌ 'Write a resume / plan...'", 0.0, -90.0, fonts["ui_sm"], skia.ColorSetRGB(255, 130, 145), emojis)
        _draw_rich_centered(c, "Robot jaisa generic reply 🤖💤", 0.0, -42.0, fonts["ui_xs"], skia.ColorSetRGB(165, 172, 188), emojis)
        # Bottom 10X locked reveal
        pulse = 0.96 + 0.04 * math.sin(bt * 8.0)
        c.save(); c.translate(0.0, 95.0); c.scale(pulse, pulse)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -75, 690, 150), 22, 22), skia.Paint(Color=skia.ColorSetRGB(14, 32, 42), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -75, 690, 150), 22, 22), skia.Paint(Color=accent, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, AntiAlias=True))
        _draw_rich_centered(c, "⚡ 3-LINE SECRET FORMULA", 0.0, -16.0, fonts["ui_md"], accent, emojis)
        _draw_rich_centered(c, "99% LOG YE GHALTI KARTE HAIN", 0.0, 36.0, fonts["ui_xs"], gold, emojis)
        c.restore()
    elif scene_type == "chatgpt_role_prompt":
        _draw_tool_logo_header(c, "STEP 01 • ROLE", "EXPERT PERSONA", fonts, accent)
        # Simulated ChatGPT dark input box with typing highlight
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -135, 690, 195), 22, 22), skia.Paint(Color=skia.ColorSetRGB(16, 22, 34), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-345, -135, 690, 195), 22, 22), skia.Paint(Color=accent, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, AntiAlias=True))
        _draw_rich_centered(c, "ACT AS A 20-YR EXPERT 🧠", 0.0, -78.0, fonts["ui_md"], gold, emojis)
        _draw_rich_centered(c, "Jawab dene se pehle mujhse", 0.0, -16.0, fonts["ui_sm"], skia.ColorSetRGB(235, 240, 248), emojis)
        _draw_rich_centered(c, "3 CLEAR SAWAL PUCHHO ⚡", 0.0, 30.0, fonts["ui_sm"], accent, emojis)
        # Quality meter bar rising
        pct = int(min(100, 100 * _ease_out_cubic(bt / max(0.8, dur * 0.7))))
        _draw_rich_centered(c, f"IQ ACCURACY: {pct}%", 0.0, 118.0, fonts["ui_sm"], accent, emojis)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-320, 148, 640, 24), 12, 12), skia.Paint(Color=skia.ColorSetRGB(28, 36, 50), AntiAlias=True))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-320, 148, max(24.0, 640 * (pct / 100.0)), 24), 12, 12), skia.Paint(Color=accent, AntiAlias=True))
    elif scene_type == "chatgpt_10x_output":
        _draw_tool_logo_header(c, "STEP 02 • NO FLUFF", "10X ACTION PLAN", fonts, gold)
        rows = [
            ("1. Zero Boring Theory ❌", crimson),
            ("2. Exact Step-by-Step Plan ✅", accent),
            ("3. Real Examples + Metrics 🔥", gold),
        ]
        for idx, (txt, col) in enumerate(rows):
            ip = _ease_out_back((bt - idx * 0.25) / 0.28)
            if ip > 0.05:
                yy = -85.0 + idx * 96.0
                c.save(); c.translate(0.0, yy); c.scale(ip, ip)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-340, -34, 680, 68), 16, 16), skia.Paint(Color=skia.ColorSetRGB(20, 28, 42), AntiAlias=True))
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-340, -34, 14, 68), 6, 6), skia.Paint(Color=col, AntiAlias=True))
                _draw_rich_centered(c, txt, 10.0, 10.0, fonts["ui_sm"], skia.ColorSetRGB(245, 248, 255), emojis)
                c.restore()
    elif scene_type == "expected_qs_highlight":
        _draw_tool_logo_header(c, "NotebookLM + AI", "TOP 10 EXAM Qs", fonts, gold)
        items = ["Q1. High-Weightage Derivation ⚡", "Q2. 5-Mark Repeated Concept 🔥", "Q3. 2-Min Model Answer Sheet ✅"]
        for idx, line in enumerate(items):
            ip = _ease_out_back((bt - idx * 0.32) / 0.30)
            if ip > 0.05:
                yy = -80.0 + idx * 98.0
                c.save(); c.translate(0.0, yy); c.scale(ip, ip)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-340, -35, 680, 70), 16, 16), skia.Paint(Color=skia.ColorSetRGB(24, 30, 44), AntiAlias=True))
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-340, -35, 14, 70), 6, 6), skia.Paint(Color=gold if idx == 0 else accent, AntiAlias=True))
                _draw_rich_centered(c, line, 10.0, 11.0, fonts["ui_sm"], skia.ColorSetRGB(245, 248, 255), emojis)
                c.restore()
    else:
        bdata = beat or {}
        vtitle = str(bdata.get("visual_title") or badge or "GROW10Z PLAYBOOK").strip()[:28]
        vsub = str(bdata.get("visual_sub") or ("ALERT" if bdata.get("beat_id") == "b1_hook" else "ACTION STEP")).strip()[:26]
        is_hook = bdata.get("beat_id") == "b1_hook" or scene_type == "hook_alert"
        _draw_tool_logo_header(c, vtitle, vsub, fonts, crimson if is_hook else accent)
        pts = bdata.get("visual_points")
        if not isinstance(pts, list) or not pts:
            cap_words = str(bdata.get("caption_text", "")).split()
            pts = [" ".join(cap_words[i : i + 4]) for i in range(0, min(len(cap_words), 12), 4)] or [vtitle]
        for idx, raw_line in enumerate(pts[:3]):
            line = str(raw_line).strip()[:36]
            ip = _ease_out_back((bt - idx * 0.28) / 0.28)
            if ip > 0.05:
                yy = -80.0 + idx * 98.0
                c.save(); c.translate(0.0, yy); c.scale(ip, ip)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-340, -35, 680, 70), 16, 16), skia.Paint(Color=skia.ColorSetRGB(24, 30, 44), AntiAlias=True))
                bar_col = crimson if (is_hook and idx == 0) else (gold if idx == 0 else accent)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-340, -35, 14, 70), 6, 6), skia.Paint(Color=bar_col, AntiAlias=True))
                _draw_rich_centered(c, line, 10.0, 11.0, fonts["ui_sm"], skia.ColorSetRGB(245, 248, 255), emojis)
                c.restore()

    c.restore()


# ==================== CHROMATIC CAPTIONS ====================

def _chunk_caption_words(words: List[Dict[str, Any]], max_words: int = 3, max_chars: int = 16) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    cur: List[Dict[str, Any]] = []
    cur_chars = 0
    for w in words:
        if w["word"].strip() in ("—", "-", "|", "+"):
            continue
        wlen = len(w["word"])
        if cur and (len(cur) >= max_words or cur_chars + wlen + 1 > max_chars):
            chunks.append({"start_s": cur[0]["start_s"], "end_s": cur[-1]["end_s"], "words": cur})
            cur = []
            cur_chars = 0
        cur.append(w)
        cur_chars += wlen + (1 if len(cur) > 1 else 0)
    if cur:
        chunks.append({"start_s": cur[0]["start_s"], "end_s": cur[-1]["end_s"], "words": cur})
    for i in range(len(chunks) - 1):
        if chunks[i + 1]["start_s"] - chunks[i]["end_s"] < 0.25:
            chunks[i]["end_s"] = chunks[i + 1]["start_s"]
    return chunks


# ==================== COVER + FULL RENDER ====================

def render_cover_image(
    episode: Dict[str, Any],
    caches: Dict[str, Any],
    fonts: Dict[str, skia.Font],
    out_cover_path: Path,
) -> Path:
    info = skia.ImageInfo.MakeN32Premul(W, H)
    surf = skia.Surface.MakeRaster(info)
    c = surf.getCanvas()
    c.clear(skia.ColorSetRGB(6, 7, 12))

    backdrops = caches["backdrops"]
    emojis = caches["emojis"]
    bd_name = episode.get("cover_backdrop", "psych_01_neon_rain")
    img = backdrops.get(bd_name)
    samp = skia.SamplingOptions(skia.FilterMode.kLinear)
    if img is not None:
        c.drawImage(img, 0.0, 0.0, samp)

    is_tech = episode.get("slot") == "ai_hacks"
    accent = skia.ColorSetRGB(0, 229, 255) if is_tech else skia.ColorSetRGB(255, 212, 59)

    scrim = skia.Paint(
        Shader=skia.GradientShader.MakeRadial(
            center=(W * 0.5, H * 0.45),
            radius=H * 0.65,
            colors=[skia.ColorSetARGB(80, 28, 10, 16) if not is_tech else skia.ColorSetARGB(80, 10, 28, 38), skia.ColorSetARGB(238, 5, 6, 10)],
        )
    )
    c.drawRect(skia.Rect.MakeWH(W, H), scrim)

    # Render central vector hero eye/app screen inside cover safe zone
    if episode.get("cover_visual") == "eye_stare_3s":
        _scene_eye_stare_3s(c, 1.85, 2.0, 0.85, fonts, emojis, accent)
    elif episode.get("cover_visual") == "app_screen_demo":
        _scene_app_screen_demo(c, 1.2, 2.0, 0.55, "perplexity", "Perplexity + 2 Apps", "100% FREE", fonts, emojis, caches.get("apps", {}), accent)
    else:
        _scene_generic_tech_card(c, 1.4, 2.0, 0.75, episode.get("cover_visual", ""), episode.get("hook_badge", ""), fonts, emojis, accent)

    _draw_pill_badge(c, str(episode.get("hook_badge", "GROW10Z")), W * 0.5, H * 0.19, fonts["badge"], accent, emojis)

    head = str(episode.get("cover_headline", "IGNORE KARE TOH?")).upper()
    f_head = skia.Font(fonts["cap"].getTypeface(), 92.0)
    _draw_rich_centered(c, head, W * 0.5, H * 0.745, f_head, skia.ColorSetRGB(255, 255, 255), emojis, stroke_w=14.0)

    sub = str(episode.get("cover_sub", "3s EGO TRAP ⚡")).upper()
    f_sub = skia.Font(fonts["cap"].getTypeface(), 64.0)
    _draw_rich_centered(c, sub, W * 0.5, H * 0.81, f_sub, accent, emojis, stroke_w=12.0)

    snap = surf.makeImageSnapshot()
    jpg_bytes = snap.encodeToData(skia.EncodedImageFormat.kJPEG, 92)
    out_cover_path.parent.mkdir(parents=True, exist_ok=True)
    out_cover_path.write_bytes(bytes(jpg_bytes))
    return out_cover_path


def _generate_story_visuals(episode: Dict[str, Any], out_dir: Path) -> Dict[str, skia.Image]:
    """Generate bespoke 9:16 story-matched visuals via Gemini Image API for beats b1..b4."""
    import base64, json, os, urllib.request
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return {}
    story_imgs: Dict[str, skia.Image] = {}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={api_key}"
    char_ref_b64: str | None = None
    char_desc = str(episode.get("character_bible", "")).strip()
    loc_desc = str(episode.get("location_bible", "")).strip()
    for b in episode.get("beats", []):
        bid = str(b.get("beat_id", ""))
        st = str(b.get("scene_type", ""))
        if st in ("dm_delete_loop", "app_screen_demo"):
            continue
        vprompt = str(b.get("visual_prompt", "")).strip()
        if not vprompt:
            cap = str(b.get("caption_text", "")).strip()
            if not cap:
                continue
            mood = "moody dark horror mystery" if episode.get("slot") == "horror_mystery" else "moody dark cinematic drama"
            vprompt = f"9:16 vertical photorealistic movie still illustrating: {cap}. {mood}, dramatic lighting, NO text or words."
        full_prompt = vprompt
        if char_desc:
            full_prompt = f"Character: {char_desc}. " + full_prompt
        if loc_desc:
            full_prompt = f"Location: {loc_desc}. " + full_prompt
        parts_req: List[Dict[str, Any]] = []
        if char_ref_b64 is not None:
            parts_req.append({"inlineData": {"mimeType": "image/png", "data": char_ref_b64}})
            full_prompt = "Keep the EXACT same character face, hair, and outfit from the reference image. " + full_prompt
        parts_req.append({"text": full_prompt})
        body = {
            "contents": [{"parts": parts_req}],
            "generationConfig": {"responseModalities": ["IMAGE"]},
        }
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            parts = data["candidates"][0]["content"]["parts"]
            b64 = next((p["inlineData"]["data"] for p in parts if "inlineData" in p), None)
            if b64:
                if char_ref_b64 is None:
                    char_ref_b64 = b64
                img_path = out_dir / f"story_{bid}.png"
                img_path.write_bytes(base64.b64decode(b64))
                pil = Image.open(img_path).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
                story_imgs[bid] = _pil_rgba_to_skia_bgra(pil, dim=0.90)
        except Exception as exc:
            print(f"[StoryVisual] Skipped {bid}: {exc}")
    return story_imgs


def render_v2_video(
    episode: Dict[str, Any],
    timeline: Dict[str, Any],
    master_audio_path: Path,
    output_mp4: Path,
    cover_path: Path,
) -> Dict[str, Any]:
    is_tech = episode.get("slot") == "ai_hacks"
    caches = _load_asset_caches(is_tech=is_tech)
    backdrops = caches["backdrops"]
    emojis = caches["emojis"]
    dp_img = caches["dp"]
    apps = caches.get("apps", {})
    story_imgs = {} if episode.get("slot") in ("horror_mystery", "dark_psychology") else _generate_story_visuals(episode, output_mp4.parent)
    tf = _resolve_bold_typeface()

    fonts = {
        "badge": skia.Font(tf, 40.0),
        "cap": skia.Font(tf, 74.0),
        "cap_pop": skia.Font(tf, 84.0),
        "brand": skia.Font(tf, 28.0),
        "ui_lg": skia.Font(tf, 64.0),
        "ui_md": skia.Font(tf, 44.0),
        "ui_sm": skia.Font(tf, 34.0),
        "ui_xs": skia.Font(tf, 27.0),
        "timer": skia.Font(tf, 96.0),
    }
    render_cover_image(episode, caches, fonts, cover_path)

    total_dur_s = float(timeline["total_duration_s"])
    total_frames = max(1, int(math.ceil(total_dur_s * FPS)))
    beats = list(timeline["beats"])
    chunks = _chunk_caption_words(timeline.get("words", []), max_words=3, max_chars=16)
    accent = skia.ColorSetRGB(0, 229, 255) if is_tech else skia.ColorSetRGB(255, 212, 59)
    crimson = skia.ColorSetRGB(255, 59, 88)

    rng = np.random.default_rng(2026)
    particles = [
        (
            float(rng.uniform(0.05, 0.95) * W),
            float(rng.uniform(0.0, 1.0) * H),
            float(rng.uniform(40.0, 105.0)),
            float(rng.uniform(2.5, 6.5)),
            int(rng.integers(55, 130)),
        )
        for _ in range(28)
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

    frame_buf = np.empty((H, W, 4), dtype=np.uint8)
    info = skia.ImageInfo.MakeN32Premul(W, H)
    surface = skia.Surface.MakeRasterDirect(info, frame_buf)
    canvas = surface.getCanvas()
    samp = skia.SamplingOptions(skia.FilterMode.kLinear)

    try:
        for fi in range(total_frames):
            t = fi / float(FPS)
            act_idx = len(beats) - 1
            for idx, b in enumerate(beats):
                if t <= float(b["end_s"]) + 0.04 or idx == len(beats) - 1:
                    act_idx = idx
                    break
            b = beats[act_idx]
            bt = max(0.0, t - float(b["start_s"]))
            bdur = max(0.5, float(b["duration_s"]))
            b_prog = min(1.0, bt / bdur)

            # Pattern-interrupt impact micro-shake on beat transitions
            shake_y = math.sin(bt * 85.0) * 14.0 * (1.0 - bt / 0.16) if bt < 0.16 else 0.0
            canvas.clear(skia.ColorSetRGB(6, 7, 12))

            story_img = story_imgs.get(str(b.get("beat_id", "")))
            use_25d = (episode.get("slot") in ("horror_mystery", "dark_psychology")) and str(b.get("scene_type", "")) not in ("dm_delete_loop", "app_screen_demo")
            if use_25d:
                from grow10z_engine.anim_2d_engine import draw_25d_scene
                kinds = ["exterior_building", "elevator_inside", "dark_corridor", "night_street"]
                skind = str(b.get("anim_scene") or kinds[sum(ord(ch) for ch in str(b.get("beat_id", "0"))) % len(kinds)])
                draw_25d_scene(canvas, skind, bt, bdur, t, is_horror=(episode.get("slot") == "horror_mystery"))
            else:
                bd_img = story_img if story_img is not None else backdrops.get(b.get("backdrop", ""))
                if bd_img is not None:
                    z = (1.03 if story_img is not None else 1.05) + 0.08 * b_prog
                    canvas.save()
                    canvas.translate(W * 0.5, H * 0.5 + shake_y)
                    canvas.scale(z, z)
                    canvas.drawImage(bd_img, -W * 0.5, -H * 0.5, samp)
                    canvas.restore()
            if story_img is not None:
                # Living Video FX: drifting fog bands + subtle horror light flicker + bottom caption gradient
                fog_x = math.sin(t * 0.9) * 90.0
                fog_grad = skia.GradientShader.MakeLinear(
                    points=[(fog_x - 200.0, H * 0.45), (fog_x + W + 200.0, H * 0.85)],
                    colors=[skia.ColorSetARGB(0, 180, 200, 220), skia.ColorSetARGB(28, 180, 200, 220), skia.ColorSetARGB(0, 180, 200, 220)],
                )
                canvas.drawRect(skia.Rect.MakeXYWH(0.0, H * 0.35, W, H * 0.55), skia.Paint(Shader=fog_grad))
                if not is_tech and (int(t * 14) % 19 == 0):
                    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.ColorSetARGB(24, 210, 230, 255)))
                grad = skia.GradientShader.MakeLinear(
                    points=[(0.0, H * 0.58), (0.0, H)],
                    colors=[skia.ColorSetARGB(0, 4, 7, 14), skia.ColorSetARGB(225, 4, 7, 14)],
                )
                canvas.drawRect(skia.Rect.MakeXYWH(0.0, H * 0.58, W, H * 0.42), skia.Paint(Shader=grad))

            # Floating Bokeh Embers
            ar, ag, ab = skia.ColorGetR(accent), skia.ColorGetG(accent), skia.ColorGetB(accent)
            for px0, py0, spd, rad, palpha in particles:
                py = (py0 - t * spd) % H
                px = px0 + math.sin(t * 1.4 + py0 * 0.02) * 16.0
                canvas.drawCircle(px, py, rad, skia.Paint(Color=skia.ColorSetARGB(palpha, ar, ag, ab), AntiAlias=True))

            # Top Section / Hook Badge
            badge_txt = str(b.get("badge", "") or episode.get("hook_badge", ""))
            if badge_txt:
                pop_s = 0.88 + 0.12 * _ease_out_back(bt / 0.22)
                b_col = crimson if b.get("scene_type") in ("chat_ignored", "dm_delete_loop", "exam_pdf_panic", "stop_chatgpt_hook", "chatgpt_boring_hook", "hook_alert") else accent
                _draw_pill_badge(canvas, badge_txt, W * 0.5, H * 0.145 + shake_y * 0.4, fonts["badge"], b_col, emojis, scale_anim=pop_s)

            # Bespoke Screen-Synced Motion Graphics Scene Stage (skipped when 2.5D or full-bleed story_img is active)
            if (not use_25d) and (story_img is None):
                canvas.save()
                canvas.translate(0.0, shake_y)
                st_type = str(b.get("scene_type", ""))
                if st_type == "chat_ignored":
                    _scene_chat_ignored(canvas, bt, bdur, b_prog, fonts, emojis, accent)
                elif st_type == "eye_stare_3s":
                    _scene_eye_stare_3s(canvas, bt, bdur, b_prog, fonts, emojis, accent)
                elif st_type == "brain_open_loop":
                    _scene_brain_open_loop(canvas, bt, bdur, b_prog, fonts, emojis, accent)
                elif st_type == "ego_power_scale":
                    _scene_ego_power_scale(canvas, bt, bdur, b_prog, fonts, emojis, accent)
                elif st_type == "dm_delete_loop":
                    _scene_dm_delete_loop(canvas, bt, bdur, b_prog, fonts, emojis, accent, dp_img, str(b.get("dm_keyword", "MIND")))
                elif st_type == "app_screen_demo":
                    _scene_app_screen_demo(canvas, bt, bdur, b_prog, str(b.get("app_key", "perplexity")), str(b.get("app_label", "")), str(b.get("app_sub", "")), fonts, emojis, apps, accent)
                else:
                    _scene_generic_tech_card(canvas, bt, bdur, b_prog, st_type, badge_txt, fonts, emojis, accent, beat=b)
                canvas.restore()

            # Beat transition micro-flash
            if bt < 0.12:
                fa = int(round(75 * (1.0 - bt / 0.12)))
                if fa > 0:
                    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.ColorSetARGB(fa, ar, ag, ab)))

            # Bold Hormozi Kinetic Captions cleanly placed below stage (y = 0.77H)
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
                for cw in cwords:
                    is_act = cw["start_s"] <= t <= cw["end_s"]
                    active_flags.append(is_act)
                    widths.append((fonts["cap_pop"] if is_act else fonts["cap"]).measureText(cw["word"]))

                total_line_w = sum(widths) + gap_px * max(0, len(cwords) - 1)
                scale_line = min(1.0, (W - 105.0) / max(1.0, total_line_w))
                canvas.save()
                canvas.translate(W * 0.5, H * 0.775)
                canvas.scale(scale_line, scale_line)
                cur_x = -total_line_w * 0.5
                for cw, ww, is_act in zip(cwords, widths, active_flags):
                    font_use = fonts["cap_pop"] if is_act else fonts["cap"]
                    col_use = accent if (is_act or cw.get("highlight")) else skia.ColorSetRGB(255, 255, 255)
                    y_off = -6.0 if is_act else 0.0
                    _draw_text_with_stroke(canvas, cw["word"], cur_x, y_off, font_use, col_use, stroke_w=12.0)
                    cur_x += ww + gap_px
                canvas.restore()

            # Audio-reactive pulse bar + @GROW10Z bottom watermark
            env_list = b.get("env_30fps", [0.2])
            ef = min(len(env_list) - 1, max(0, int(b_prog * max(1, len(env_list) - 1))))
            amp = float(env_list[ef]) if env_list else 0.2
            bar_w = 180.0 + amp * 340.0
            canvas.drawRRect(
                skia.RRect.MakeRectXY(skia.Rect.MakeLTRB((W - bar_w) * 0.5, H * 0.845, (W + bar_w) * 0.5, H * 0.845 + 6.0), 3.0, 3.0),
                skia.Paint(Color=skia.ColorSetARGB(185, ar, ag, ab), AntiAlias=True),
            )
            btw = fonts["brand"].measureText("@GROW10Z")
            canvas.drawString("@GROW10Z", (W - btw) * 0.5, H * 0.885, fonts["brand"], skia.Paint(Color=skia.ColorSetARGB(145, 255, 255, 255), AntiAlias=True))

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
