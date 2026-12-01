"""Folk-art materiality, textures, pigment palettes, and 5-scene Phad/Pattachitra backdrops.

Implements M2 visual materiality (`BR-01`, `BR-02`, `BR-03`, `BR-05`) using
``skia-python 144.1`` with strict Windows RGBA byte-order safety and cached
tileable Perlin paper grain + seamless ``2 * width`` parallax plates.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image as PILImage
import skia


SUPPORTED_SCENES: Tuple[str, ...] = (
    "trio_stage",
    "gurukul_rejection",
    "sabha_crown",
    "kavach_sacrifice",
    "kurukshetra_wheel",
)

# Canonical Rajasthani Phad / Pattachitra mineral & vegetable pigments (BR-02)
PALETTE_HEX: Dict[str, str] = {
    "parchment_cream": "#F4E4C1",
    "parchment_warm": "#E8D1A3",
    "parchment_edge": "#C7A66B",
    "lamp_black": "#1A120B",
    "turmeric_ochre": "#E39E18",
    "turmeric_gold": "#F2A900",
    "muted_gold": "#C89B3C",
    "sindoor_vermilion": "#D9381E",
    "deep_crimson": "#9E2414",
    "terracotta": "#A84A28",
    "indigo": "#1E1B4B",
    "dusty_indigo": "#353B6B",
    "forest_green": "#2A5C3B",
    "peacock_teal": "#0E7C7B",
    "krishna_blue": "#2B6CB0",
    "karna_bronze": "#C68642",
    "ivory_white": "#F8EED8",
}


def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    s = hex_str.lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Expected #RRGGBB hex color, got {hex_str!r}")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def hex_to_skia_color(hex_str: str, alpha: int = 255) -> int:
    r, g, b = hex_to_rgb(hex_str)
    a = max(0, min(255, int(alpha)))
    return skia.Color(r, g, b, a)


def blend_hex(hex_a: str, hex_b: str, t: float) -> str:
    t_clamped = max(0.0, min(1.0, float(t)))
    ra, ga, ba = hex_to_rgb(hex_a)
    rb, gb, bb = hex_to_rgb(hex_b)
    r = int(round(ra + (rb - ra) * t_clamped))
    g = int(round(ga + (gb - ga) * t_clamped))
    b = int(round(ba + (bb - ba) * t_clamped))
    return f"#{r:02X}{g:02X}{b:02X}"


PALETTE: Dict[str, int] = {k: hex_to_skia_color(v) for k, v in PALETTE_HEX.items()}

_PAPER_CACHE: Dict[Tuple[int, int, int], skia.Image] = {}
_TILE_CACHE: Dict[Tuple[int, int], skia.Image] = {}
_SCENE_PLATE_CACHE: Dict[Tuple[str, int, int], Dict[str, skia.Image]] = {}


def skia_image_to_rgba_array(img: skia.Image) -> np.ndarray:
    """Convert a Skia Image to an unpremultiplied HxWx4 uint8 RGBA numpy array.

    Explicitly enforces ``kRGBA_8888_ColorType`` so Windows ``kBGRA_8888``
    default surfaces never swap red and blue channels.
    """
    arr = img.toarray(
        colorType=skia.ColorType.kRGBA_8888_ColorType,
        alphaType=skia.AlphaType.kUnpremul_AlphaType,
    )
    return np.ascontiguousarray(arr, dtype=np.uint8)


def rgba_array_to_skia_image(arr: np.ndarray) -> skia.Image:
    """Create a Skia Image from an HxWx4 uint8 RGBA numpy array."""
    rgba = np.ascontiguousarray(arr, dtype=np.uint8)
    return skia.Image.fromarray(
        rgba,
        colorType=skia.ColorType.kRGBA_8888_ColorType,
        alphaType=skia.AlphaType.kUnpremul_AlphaType,
        copy=True,
    )


def save_skia_image_png(img: skia.Image, path: str | Path) -> None:
    """Write a Skia Image to PNG with verified RGBA channel order."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgba = skia_image_to_rgba_array(img)
    PILImage.fromarray(rgba, mode="RGBA").save(str(out_path), format="PNG")


def _warm_monochrome_matrix(low: float = 0.78, span: float = 0.22) -> list[float]:
    """Build a 4x5 Skia color matrix mapping Perlin RGB into warm parchment luminance."""
    # L = 0.30*R + 0.59*G + 0.11*B; warm tint scales (R=1.00, G=0.96, B=0.87)
    r_s = span * 1.00
    g_s = span * 0.96
    b_s = span * 0.87
    return [
        0.30 * r_s, 0.59 * r_s, 0.11 * r_s, 0.0, low * 1.00,
        0.30 * g_s, 0.59 * g_s, 0.11 * g_s, 0.0, low * 0.96,
        0.30 * b_s, 0.59 * b_s, 0.11 * b_s, 0.0, low * 0.87,
        0.0, 0.0, 0.0, 1.0, 0.0,
    ]


def get_paper_tile_image(seed: int = 42, tile_size: int = 512) -> skia.Image:
    """Return a cached, seamlessly tileable ``tile_size x tile_size`` handmade paper tooth tile."""
    key = (int(seed), int(tile_size))
    if key in _TILE_CACHE:
        return _TILE_CACHE[key]

    surf = skia.Surface.MakeRasterN32Premul(tile_size, tile_size)
    canvas = surf.getCanvas()
    rect = skia.Rect.MakeWH(float(tile_size), float(tile_size))

    # Warm neutral ivory-parchment base so multiply washes preserve pigment saturation
    canvas.clear(hex_to_skia_color("#F7EEDB"))

    tile_isize = skia.ISize.Make(tile_size, tile_size)
    fractal_shader = skia.PerlinNoiseShader.MakeFractalNoise(
        0.032, 0.032, 4, float(seed), tile_isize
    )
    cf_macro = skia.ColorFilters.Matrix(_warm_monochrome_matrix(0.76, 0.24))
    p_macro = skia.Paint(
        Shader=fractal_shader,
        ColorFilter=cf_macro,
        BlendMode=skia.BlendMode.kMultiply,
        Alpha=210,
    )
    canvas.drawRect(rect, p_macro)

    turb_shader = skia.PerlinNoiseShader.MakeTurbulence(
        0.13, 0.13, 3, float(seed + 19), tile_isize
    )
    cf_fine = skia.ColorFilters.Matrix(_warm_monochrome_matrix(0.83, 0.17))
    p_fine = skia.Paint(
        Shader=turb_shader,
        ColorFilter=cf_fine,
        BlendMode=skia.BlendMode.kMultiply,
        Alpha=135,
    )
    canvas.drawRect(rect, p_fine)

    # Seamless wrap-around cellulose fibers (drawn at 9 tile offsets so edges match)
    rng = np.random.default_rng(int(seed) + 101)
    umber_paint = skia.Paint(
        Color=hex_to_skia_color("#5C3D24", 34),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=1.0,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )
    cotton_paint = skia.Paint(
        Color=hex_to_skia_color("#FFF8E8", 44),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=1.1,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )

    for i in range(180):
        x0 = float(rng.uniform(0.0, tile_size))
        y0 = float(rng.uniform(0.0, tile_size))
        ang = float(rng.uniform(0.0, 2.0 * math.pi))
        length = float(rng.uniform(10.0, 30.0))
        ctrl_ang = ang + float(rng.uniform(-0.65, 0.65))
        x1 = x0 + math.cos(ctrl_ang) * (length * 0.5)
        y1 = y0 + math.sin(ctrl_ang) * (length * 0.5)
        x2 = x0 + math.cos(ang) * length
        y2 = y0 + math.sin(ang) * length
        paint = umber_paint if (i % 2 == 0) else cotton_paint
        paint.setStrokeWidth(float(rng.uniform(0.65, 1.35)))
        for ox in (-tile_size, 0, tile_size):
            for oy in (-tile_size, 0, tile_size):
                if (
                    max(x0, x1, x2) + ox < -4
                    or min(x0, x1, x2) + ox > tile_size + 4
                    or max(y0, y1, y2) + oy < -4
                    or min(y0, y1, y2) + oy > tile_size + 4
                ):
                    continue
                path = skia.Path()
                path.moveTo(x0 + ox, y0 + oy)
                path.quadTo(x1 + ox, y1 + oy, x2 + ox, y2 + oy)
                canvas.drawPath(path, paint)

    img = surf.makeImageSnapshot()
    _TILE_CACHE[key] = img
    return img


def get_paper_grain_shader(seed: int = 42, tile_size: int = 512) -> skia.Shader:
    """Return a repeating Skia shader bound to the cached tileable paper tooth."""
    tile = get_paper_tile_image(seed=seed, tile_size=tile_size)
    return tile.makeShader(
        skia.TileMode.kRepeat,
        skia.TileMode.kRepeat,
        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone),
    )


def make_ink_paint(
    stroke_width: float = 3.8,
    color_hex: str = "#1A120B",
    wobble_seg: float = 9.0,
    wobble_dev: float = 0.70,
    seed: int = 1,
    bleed_sigma: float = 0.35,
    delicate: bool = False,
) -> skia.Paint:
    """Return a hand-inked Phad calligraphic stroke Paint with subtle paper bleed."""
    seg = 5.0 if delicate else float(wobble_seg)
    dev = min(0.20, float(wobble_dev)) if delicate else float(wobble_dev)
    paint = skia.Paint(
        Color=hex_to_skia_color(color_hex),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=float(stroke_width),
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeJoin=skia.Paint.kRound_Join,
        AntiAlias=True,
    )
    if dev > 0.0 and seg > 0.0:
        paint.setPathEffect(skia.DiscretePathEffect.Make(seg, dev, int(seed)))
    if bleed_sigma > 0.0:
        paint.setMaskFilter(
            skia.MaskFilter.MakeBlur(skia.BlurStyle.kNormal_BlurStyle, float(bleed_sigma))
        )
    return paint


def make_cutout_shadow_filter(
    dx: float = 4.0,
    dy: float = 6.0,
    sigma: float = 4.5,
    alpha: int = 90,
) -> skia.ImageFilter:
    """Return a warm lamp-black cut-out DropShadow ImageFilter for physical paper depth."""
    return skia.ImageFilters.DropShadow(
        float(dx),
        float(dy),
        float(sigma),
        float(sigma),
        hex_to_skia_color("#1A120B", alpha),
    )


def fill_and_ink_path(
    canvas: skia.Canvas,
    path: skia.Path,
    fill_hex: str,
    ink_width: float = 3.8,
    seed: int = 1,
    delicate: bool = False,
    cutout_shadow: bool = False,
    grain_seed: int = 42,
    grain_alpha: int = 62,
    ink_hex: str = "#1A120B",
    fill_alpha: int = 255,
) -> None:
    """Paint a closed shape with mineral flat fill, local-CTM paper grain, and hand-inked outline."""
    fill_paint = skia.Paint(
        Color=hex_to_skia_color(fill_hex, fill_alpha),
        Style=skia.Paint.kFill_Style,
        AntiAlias=True,
    )
    if cutout_shadow:
        fill_paint.setImageFilter(make_cutout_shadow_filter())
    canvas.drawPath(path, fill_paint)

    if grain_alpha > 0:
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        grain_paint = skia.Paint(
            Shader=get_paper_grain_shader(seed=grain_seed),
            BlendMode=skia.BlendMode.kMultiply,
            Alpha=max(0, min(255, int(grain_alpha))),
            AntiAlias=True,
        )
        canvas.drawPaint(grain_paint)
        canvas.restore()

    if ink_width > 0.0:
        ink_paint = make_ink_paint(
            stroke_width=ink_width,
            color_hex=ink_hex,
            seed=seed,
            delicate=delicate,
        )
        canvas.drawPath(path, ink_paint)


def create_paper_texture(width: int, height: int, seed: int = 42) -> skia.Image:
    """Generate and cache a handmade cotton-parchment texture plate at ``width x height``."""
    w, h, s = int(width), int(height), int(seed)
    if w <= 0 or h <= 0:
        raise ValueError(f"Paper texture dimensions must be positive, got {w}x{h}")
    key = (w, h, s)
    if key in _PAPER_CACHE:
        return _PAPER_CACHE[key]

    surf = skia.Surface.MakeRasterN32Premul(w, h)
    canvas = surf.getCanvas()
    rect = skia.Rect.MakeWH(float(w), float(h))

    # Step 1: Radial aged parchment substrate wash
    cx, cy = w * 0.5, h * 0.48
    radius = math.hypot(w, h) * 0.62
    substrate_shader = skia.GradientShader.MakeRadial(
        (cx, cy),
        radius,
        [
            hex_to_skia_color("#F8EED6"),
            hex_to_skia_color("#EAD5A7"),
            hex_to_skia_color("#CCA96F"),
        ],
        [0.0, 0.62, 1.0],
        skia.TileMode.kClamp,
    )
    canvas.drawRect(rect, skia.Paint(Shader=substrate_shader))

    # Step 2: Tiled multi-octave Perlin paper tooth
    grain_shader = get_paper_grain_shader(seed=s, tile_size=512)
    canvas.drawRect(
        rect,
        skia.Paint(
            Shader=grain_shader,
            BlendMode=skia.BlendMode.kMultiply,
            Alpha=215,
        ),
    )
    canvas.drawRect(
        rect,
        skia.Paint(
            Shader=grain_shader,
            BlendMode=skia.BlendMode.kSoftLight,
            Alpha=75,
        ),
    )

    # Step 3: Macro-scale organic cellulose fibers across the full sheet
    rng = np.random.default_rng(s + 777)
    fiber_umber = skia.Paint(
        Color=hex_to_skia_color("#5C3D24", 26),
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )
    fiber_cotton = skia.Paint(
        Color=hex_to_skia_color("#FFF8E8", 34),
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )
    fiber_count = max(180, min(650, int((w * h) / 4600)))
    for i in range(fiber_count):
        x0 = float(rng.uniform(0.0, w))
        y0 = float(rng.uniform(0.0, h))
        ang = float(rng.uniform(0.0, 2.0 * math.pi))
        length = float(rng.uniform(8.0, 32.0))
        ctrl_ang = ang + float(rng.uniform(-0.7, 0.7))
        x1 = x0 + math.cos(ctrl_ang) * (length * 0.5)
        y1 = y0 + math.sin(ctrl_ang) * (length * 0.5)
        x2 = x0 + math.cos(ang) * length
        y2 = y0 + math.sin(ang) * length
        p = fiber_umber if (i % 2 == 0) else fiber_cotton
        p.setStrokeWidth(float(rng.uniform(0.6, 1.3)))
        path = skia.Path()
        path.moveTo(x0, y0)
        path.quadTo(x1, y1, x2, y2)
        canvas.drawPath(path, p)

    # Step 4: Subtle mineral pigment foxing blotches
    for _ in range(52):
        fx = float(rng.uniform(0.0, w))
        fy = float(rng.uniform(0.0, h))
        fr = float(rng.uniform(8.0, 36.0))
        fox_paint = skia.Paint(
            Color=hex_to_skia_color("#8C5D2B", int(rng.integers(10, 22))),
            MaskFilter=skia.MaskFilter.MakeBlur(
                skia.BlurStyle.kNormal_BlurStyle, float(rng.uniform(4.0, 10.0))
            ),
            AntiAlias=True,
        )
        canvas.drawOval(skia.Rect.MakeXYWH(fx - fr, fy - fr * 0.75, fr * 2, fr * 1.5), fox_paint)

    # Step 5: Warm vignette framing
    vig_shader = skia.GradientShader.MakeRadial(
        (w * 0.5, h * 0.5),
        math.hypot(w, h) * 0.56,
        [
            hex_to_skia_color("#1A120B", 0),
            hex_to_skia_color("#1A120B", 18),
            hex_to_skia_color("#1A120B", 72),
        ],
        [0.45, 0.78, 1.0],
        skia.TileMode.kClamp,
    )
    canvas.drawRect(rect, skia.Paint(Shader=vig_shader))

    img = surf.makeImageSnapshot()
    _PAPER_CACHE[key] = img
    return img


def apply_paper_overlay(
    canvas: skia.Canvas,
    width: int,
    height: int,
    seed: int = 42,
    strength: float = 0.25,
) -> None:
    """Composite cached handmade paper grain & vignette over the active canvas."""
    paper = create_paper_texture(width, height, seed=seed)
    alpha = max(0, min(255, int(round(float(strength) * 255.0))))
    paint = skia.Paint(BlendMode=skia.BlendMode.kMultiply, Alpha=alpha)
    canvas.drawImage(paper, 0.0, 0.0, skia.SamplingOptions(), paint)


# ---------------------------------------------------------------------------
# Folk-Art Scene Motif Helpers (Strictly Geometric/Botanical — Zero Text)
# ---------------------------------------------------------------------------

def _draw_phad_cloud(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    scale_x: float,
    scale_y: float,
    fill_hex: str,
    seed: int,
) -> None:
    path = skia.Path()
    path.moveTo(cx - 1.0 * scale_x, cy + 0.15 * scale_y)
    path.cubicTo(
        cx - 1.15 * scale_x, cy - 0.55 * scale_y,
        cx - 0.45 * scale_x, cy - 0.85 * scale_y,
        cx - 0.22 * scale_x, cy - 0.35 * scale_y,
    )
    path.cubicTo(
        cx - 0.05 * scale_x, cy - 1.05 * scale_y,
        cx + 0.45 * scale_x, cy - 0.95 * scale_y,
        cx + 0.48 * scale_x, cy - 0.38 * scale_y,
    )
    path.cubicTo(
        cx + 0.85 * scale_x, cy - 0.65 * scale_y,
        cx + 1.25 * scale_x, cy - 0.05 * scale_y,
        cx + 0.95 * scale_x, cy + 0.25 * scale_y,
    )
    path.cubicTo(
        cx + 0.45 * scale_x, cy + 0.38 * scale_y,
        cx - 0.55 * scale_x, cy + 0.38 * scale_y,
        cx - 1.0 * scale_x, cy + 0.15 * scale_y,
    )
    path.close()
    fill_and_ink_path(
        canvas, path, fill_hex, ink_width=2.6, seed=seed, grain_alpha=40
    )
    # Inner Phad scroll curl
    curl = skia.Path()
    curl.moveTo(cx - 0.38 * scale_x, cy + 0.02 * scale_y)
    curl.cubicTo(
        cx - 0.10 * scale_x, cy - 0.32 * scale_y,
        cx + 0.28 * scale_x, cy - 0.22 * scale_y,
        cx + 0.24 * scale_x, cy + 0.05 * scale_y,
    )
    canvas.drawPath(
        curl,
        make_ink_paint(2.0, "#1A120B", seed=seed + 3, delicate=True),
    )


def _draw_lotus_medallion(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    radius: float,
    petal_hex: str,
    center_hex: str,
    seed: int = 11,
    petals: int = 8,
) -> None:
    for i in range(petals):
        ang = (2.0 * math.pi * i) / petals
        ca, sa = math.cos(ang), math.sin(ang)
        na, nb = -sa, ca
        tip_x = cx + ca * radius
        tip_y = cy + sa * radius
        mid_x = cx + ca * (radius * 0.55)
        mid_y = cy + sa * (radius * 0.55)
        w = radius * 0.30
        p = skia.Path()
        p.moveTo(cx, cy)
        p.quadTo(mid_x + na * w, mid_y + nb * w, tip_x, tip_y)
        p.quadTo(mid_x - na * w, mid_y - nb * w, cx, cy)
        p.close()
        fill_and_ink_path(canvas, p, petal_hex, ink_width=1.8, seed=seed + i, delicate=True, grain_alpha=24)

    core = skia.Path()
    core.addCircle(cx, cy, radius * 0.28)
    fill_and_ink_path(canvas, core, center_hex, ink_width=1.8, seed=seed + 99, delicate=True, grain_alpha=20)


def _draw_cusped_arch(
    canvas: skia.Canvas,
    x0: float,
    x1: float,
    y_spring: float,
    y_apex: float,
    y_top: float,
    fill_hex: str,
    trim_hex: str,
    seed: int,
    cutout_shadow: bool = True,
) -> None:
    """Draw a decorative scalloped Mughal-Rajput arch spandrel filling from y_top down to the arch."""
    mid_x = 0.5 * (x0 + x1)
    span = x1 - x0
    arch = skia.Path()
    arch.moveTo(x0, y_top)
    arch.lineTo(x1, y_top)
    arch.lineTo(x1, y_spring)
    # Right side cusps up to apex
    steps = 4
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 1) / steps
        px0 = x1 - t0 * (span * 0.5)
        py0 = y_spring - math.sin(t0 * math.pi * 0.5) * (y_spring - y_apex)
        px1 = x1 - t1 * (span * 0.5)
        py1 = y_spring - math.sin(t1 * math.pi * 0.5) * (y_spring - y_apex)
        mx = 0.5 * (px0 + px1) - span * 0.028
        my = 0.5 * (py0 + py1) - (y_spring - y_apex) * 0.075
        arch.quadTo(mx, my, px1, py1)
    # Left side cusps down to spring
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 1) / steps
        px0 = mid_x - t0 * (span * 0.5)
        py0 = y_apex + (1.0 - math.cos(t0 * math.pi * 0.5)) * (y_spring - y_apex)
        px1 = mid_x - t1 * (span * 0.5)
        py1 = y_apex + (1.0 - math.cos(t1 * math.pi * 0.5)) * (y_spring - y_apex)
        mx = 0.5 * (px0 + px1) + span * 0.028
        my = 0.5 * (py0 + py1) - (y_spring - y_apex) * 0.075
        arch.quadTo(mx, my, px1, py1)
    arch.close()
    fill_and_ink_path(
        canvas,
        arch,
        fill_hex,
        ink_width=3.2,
        seed=seed,
        cutout_shadow=cutout_shadow,
        grain_alpha=54,
    )
    # Trim band along top edge
    trim = skia.Path()
    trim.addRect(skia.Rect.MakeXYWH(x0, y_top, span, max(10.0, (y_apex - y_top) * 0.25)))
    fill_and_ink_path(canvas, trim, trim_hex, ink_width=2.4, seed=seed + 5, grain_alpha=40)


def _draw_carved_pillar(
    canvas: skia.Canvas,
    cx: float,
    y_top: float,
    y_bottom: float,
    width: float,
    shaft_hex: str,
    cap_hex: str,
    seed: int,
    cutout_shadow: bool = True,
) -> None:
    half_w = width * 0.5
    shaft = skia.Path()
    shaft.addRect(skia.Rect.MakeXYWH(cx - half_w, y_top + width * 0.6, width, (y_bottom - y_top) - width * 1.2))
    fill_and_ink_path(
        canvas, shaft, shaft_hex, ink_width=3.2, seed=seed, cutout_shadow=cutout_shadow, grain_alpha=56
    )

    # Capital & base blocks
    for by in (y_top, y_bottom - width * 0.75):
        block = skia.Path()
        block.addRoundRect(
            skia.Rect.MakeXYWH(cx - half_w * 1.35, by, width * 1.35, width * 0.72),
            6.0,
            6.0,
        )
        fill_and_ink_path(canvas, block, cap_hex, ink_width=2.8, seed=seed + 9, grain_alpha=46)

    # Decorative vertical flute lines
    flute_paint = make_ink_paint(1.6, "#1A120B", seed=seed + 15, delicate=True)
    for fx in (cx - half_w * 0.42, cx + half_w * 0.42):
        canvas.drawLine(fx, y_top + width * 0.8, fx, y_bottom - width * 0.85, flute_paint)


def _draw_oil_lamp(
    canvas: skia.Canvas,
    cx: float,
    y_top: float,
    chain_len: float,
    scale: float,
    seed: int,
) -> None:
    chain_paint = make_ink_paint(2.2, "#1A120B", seed=seed, delicate=True)
    y_bowl = y_top + chain_len
    canvas.drawLine(cx, y_top, cx, y_bowl, chain_paint)

    # Soft radial glow
    glow_paint = skia.Paint(
        Shader=skia.GradientShader.MakeRadial(
            (cx, y_bowl - 8.0 * scale),
            34.0 * scale,
            [hex_to_skia_color("#F2A900", 125), hex_to_skia_color("#F2A900", 0)],
            [0.0, 1.0],
            skia.TileMode.kClamp,
        )
    )
    canvas.drawCircle(cx, y_bowl - 8.0 * scale, 34.0 * scale, glow_paint)

    # Brass diya bowl
    bowl = skia.Path()
    bowl.moveTo(cx - 18.0 * scale, y_bowl)
    bowl.quadTo(cx, y_bowl + 16.0 * scale, cx + 18.0 * scale, y_bowl)
    bowl.lineTo(cx + 12.0 * scale, y_bowl + 14.0 * scale)
    bowl.lineTo(cx - 12.0 * scale, y_bowl + 14.0 * scale)
    bowl.close()
    fill_and_ink_path(canvas, bowl, PALETTE_HEX["muted_gold"], ink_width=2.2, seed=seed + 1, delicate=True)

    # Flame teardrop
    flame = skia.Path()
    flame.moveTo(cx, y_bowl - 22.0 * scale)
    flame.cubicTo(
        cx + 9.0 * scale, y_bowl - 8.0 * scale,
        cx + 7.0 * scale, y_bowl + 1.0 * scale,
        cx, y_bowl + 2.0 * scale,
    )
    flame.cubicTo(
        cx - 7.0 * scale, y_bowl + 1.0 * scale,
        cx - 9.0 * scale, y_bowl - 8.0 * scale,
        cx, y_bowl - 22.0 * scale,
    )
    flame.close()
    fill_and_ink_path(canvas, flame, PALETTE_HEX["turmeric_gold"], ink_width=1.6, seed=seed + 2, delicate=True)


def _draw_peepal_cluster(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    radius: float,
    leaf_hex: str,
    seed: int,
) -> None:
    rng = np.random.default_rng(seed)
    for i in range(11):
        ang = -math.pi + (2.0 * math.pi * i) / 11.0
        lx = cx + math.cos(ang) * radius * float(rng.uniform(0.35, 0.72))
        ly = cy + math.sin(ang) * radius * 0.55
        lr = radius * float(rng.uniform(0.32, 0.48))
        leaf = skia.Path()
        leaf.moveTo(lx, ly - lr * 0.65)
        leaf.cubicTo(lx + lr * 0.75, ly - lr * 0.1, lx + lr * 0.35, ly + lr * 0.65, lx, ly + lr * 0.95)
        leaf.cubicTo(lx - lr * 0.35, ly + lr * 0.65, lx - lr * 0.75, ly - lr * 0.1, lx, ly - lr * 0.65)
        leaf.close()
        fill_and_ink_path(canvas, leaf, leaf_hex, ink_width=2.0, seed=seed + i, grain_alpha=36)


def _draw_surya_mandala(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    radius: float,
    seed: int,
) -> None:
    glow = skia.Paint(
        Shader=skia.GradientShader.MakeRadial(
            (cx, cy),
            radius * 2.1,
            [
                hex_to_skia_color(PALETTE_HEX["turmeric_gold"], 120),
                hex_to_skia_color(PALETTE_HEX["parchment_cream"], 0),
            ],
            [0.0, 1.0],
            skia.TileMode.kClamp,
        )
    )
    canvas.drawCircle(cx, cy, radius * 2.1, glow)

    ray_gold = blend_hex(PALETTE_HEX["turmeric_gold"], PALETTE_HEX["parchment_cream"], 0.20)
    ray_ver = blend_hex(PALETTE_HEX["sindoor_vermilion"], PALETTE_HEX["parchment_cream"], 0.25)
    num_rays = 16
    for i in range(num_rays):
        ang = (2.0 * math.pi * i) / num_rays
        a0 = ang - 0.12
        a1 = ang + 0.12
        r_tip = radius * (1.62 if i % 2 == 0 else 1.35)
        r_base = radius * 0.92
        p = skia.Path()
        p.moveTo(cx + math.cos(a0) * r_base, cy + math.sin(a0) * r_base)
        p.quadTo(
            cx + math.cos(ang + 0.08) * (r_base + r_tip) * 0.5,
            cy + math.sin(ang + 0.08) * (r_base + r_tip) * 0.5,
            cx + math.cos(ang) * r_tip,
            cy + math.sin(ang) * r_tip,
        )
        p.quadTo(
            cx + math.cos(ang - 0.08) * (r_base + r_tip) * 0.5,
            cy + math.sin(ang - 0.08) * (r_base + r_tip) * 0.5,
            cx + math.cos(a1) * r_base,
            cy + math.sin(a1) * r_base,
        )
        p.close()
        fill_and_ink_path(
            canvas, p, ray_gold if i % 2 == 0 else ray_ver, ink_width=2.0, seed=seed + i, delicate=True
        )

    disc = skia.Path()
    disc.addCircle(cx, cy, radius * 0.92)
    fill_and_ink_path(
        canvas,
        disc,
        blend_hex(PALETTE_HEX["turmeric_ochre"], PALETTE_HEX["parchment_cream"], 0.18),
        ink_width=3.0,
        seed=seed + 40,
    )
    inner = skia.Path()
    inner.addCircle(cx, cy, radius * 0.56)
    fill_and_ink_path(
        canvas,
        inner,
        blend_hex(PALETTE_HEX["turmeric_gold"], PALETTE_HEX["parchment_cream"], 0.28),
        ink_width=2.2,
        seed=seed + 41,
        delicate=True,
    )


def _draw_chariot_wheel(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    radius: float,
    mud_y: float,
    seed: int,
) -> None:
    """Draw a large sunken wooden/brass Rajasthani Phad chariot wheel clipped at mud_y."""
    canvas.save()
    canvas.clipRect(skia.Rect.MakeXYWH(cx - radius * 1.4, cy - radius * 1.4, radius * 2.8, mud_y - (cy - radius * 1.4)))

    wood_hex = blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["lamp_black"], 0.18)
    brass_hex = PALETTE_HEX["muted_gold"]

    # Outer rim ring
    rim = skia.Path()
    rim.addCircle(cx, cy, radius)
    rim.addCircle(cx, cy, radius * 0.78, skia.PathDirection.kCCW)
    fill_and_ink_path(canvas, rim, wood_hex, ink_width=3.6, seed=seed, cutout_shadow=True)

    # Spokes
    for i in range(12):
        ang = (2.0 * math.pi * i) / 12.0 + 0.14
        ca, sa = math.cos(ang), math.sin(ang)
        na, nb = -sa, ca
        sp = skia.Path()
        sp.moveTo(cx + na * radius * 0.055, cy + nb * radius * 0.055)
        sp.lineTo(cx + ca * radius * 0.80 + na * radius * 0.04, cy + sa * radius * 0.80 + nb * radius * 0.04)
        sp.lineTo(cx + ca * radius * 0.80 - na * radius * 0.04, cy + sa * radius * 0.80 - nb * radius * 0.04)
        sp.lineTo(cx - na * radius * 0.055, cy - nb * radius * 0.055)
        sp.close()
        fill_and_ink_path(canvas, sp, wood_hex, ink_width=2.6, seed=seed + i + 1)

    # Brass rim studs
    for i in range(12):
        ang = (2.0 * math.pi * i) / 12.0 + 0.14
        sx = cx + math.cos(ang) * radius * 0.89
        sy = cy + math.sin(ang) * radius * 0.89
        stud = skia.Path()
        stud.addCircle(sx, sy, radius * 0.045)
        fill_and_ink_path(canvas, stud, brass_hex, ink_width=1.8, seed=seed + 30 + i, delicate=True)

    # Brass axle hub
    hub = skia.Path()
    hub.addCircle(cx, cy, radius * 0.24)
    fill_and_ink_path(canvas, hub, brass_hex, ink_width=3.2, seed=seed + 50)
    axle = skia.Path()
    axle.addCircle(cx, cy, radius * 0.09)
    fill_and_ink_path(canvas, axle, PALETTE_HEX["deep_crimson"], ink_width=2.4, seed=seed + 51, delicate=True)

    canvas.restore()


# ---------------------------------------------------------------------------
# Scene Plate Builders (2 * width x height seamless periodic plates)
# ---------------------------------------------------------------------------

def _build_border_layer(width: int, height: int) -> skia.Image:
    surf = skia.Surface.MakeRasterN32Premul(width, height)
    canvas = surf.getCanvas()
    canvas.clear(0x00000000)

    b = max(24.0, round(44.0 * min(width, height) / 1080.0))
    outer_rect = skia.Rect.MakeWH(float(width), float(height))
    inner_rect = skia.Rect.MakeXYWH(b, b, width - 2.0 * b, height - 2.0 * b)

    # Frame path (outer minus inner hole)
    frame = skia.Path()
    frame.addRect(outer_rect)
    frame.addRect(inner_rect, skia.PathDirection.kCCW)

    # Cast soft cutout shadow from border inward onto scene
    shadow_paint = skia.Paint(
        Color=hex_to_skia_color(PALETTE_HEX["parchment_edge"]),
        ImageFilter=make_cutout_shadow_filter(0.0, 4.0, 6.0, 115),
    )
    canvas.drawPath(frame, shadow_paint)

    fill_and_ink_path(
        canvas,
        frame,
        PALETTE_HEX["parchment_edge"],
        ink_width=3.2,
        seed=801,
        grain_alpha=72,
    )

    # Inner vermilion & turmeric frieze strip
    band_inset = b * 0.26
    frieze_outer = skia.Rect.MakeXYWH(
        band_inset, band_inset, width - 2 * band_inset, height - 2 * band_inset
    )
    frieze_inner = skia.Rect.MakeXYWH(
        b - band_inset * 0.55,
        b - band_inset * 0.55,
        width - 2 * (b - band_inset * 0.55),
        height - 2 * (b - band_inset * 0.55),
    )
    frieze = skia.Path()
    frieze.addRect(frieze_outer)
    frieze.addRect(frieze_inner, skia.PathDirection.kCCW)
    fill_and_ink_path(
        canvas, frieze, PALETTE_HEX["deep_crimson"], ink_width=2.2, seed=802, delicate=True
    )

    # Alternating gold & ivory lotus triangles along horizontal & vertical edges
    step = max(28.0, b * 0.72)
    mid_top_y = 0.5 * (band_inset + (b - band_inset * 0.55))
    mid_bot_y = height - mid_top_y
    n_h = max(4, int((width - 2 * b) / step))
    dx = (width - 2 * b) / n_h
    for i in range(n_h):
        cx = b + (i + 0.5) * dx
        col = PALETTE_HEX["turmeric_gold"] if i % 2 == 0 else PALETTE_HEX["ivory_white"]
        for cy_edge, sign in ((mid_top_y, 1.0), (mid_bot_y, -1.0)):
            tri = skia.Path()
            tri.moveTo(cx - dx * 0.34, cy_edge - sign * b * 0.18)
            tri.lineTo(cx + dx * 0.34, cy_edge - sign * b * 0.18)
            tri.lineTo(cx, cy_edge + sign * b * 0.20)
            tri.close()
            fill_and_ink_path(canvas, tri, col, ink_width=1.4, seed=810 + i, delicate=True, grain_alpha=24)

    n_v = max(6, int((height - 2 * b) / step))
    dy = (height - 2 * b) / n_v
    mid_left_x = mid_top_y
    mid_right_x = width - mid_top_y
    for i in range(n_v):
        cy = b + (i + 0.5) * dy
        col = PALETTE_HEX["turmeric_gold"] if i % 2 == 0 else PALETTE_HEX["ivory_white"]
        for cx_edge, sign in ((mid_left_x, 1.0), (mid_right_x, -1.0)):
            tri = skia.Path()
            tri.moveTo(cx_edge - sign * b * 0.18, cy - dy * 0.34)
            tri.lineTo(cx_edge - sign * b * 0.18, cy + dy * 0.34)
            tri.lineTo(cx_edge + sign * b * 0.20, cy)
            tri.close()
            fill_and_ink_path(canvas, tri, col, ink_width=1.4, seed=910 + i, delicate=True, grain_alpha=24)

    # Corner 8-petal lotus medallions
    for idx, (cx, cy) in enumerate(
        ((b * 0.60, b * 0.60), (width - b * 0.60, b * 0.60), (b * 0.60, height - b * 0.60), (width - b * 0.60, height - b * 0.60))
    ):
        _draw_lotus_medallion(
            canvas,
            cx,
            cy,
            b * 0.50,
            PALETTE_HEX["sindoor_vermilion"],
            PALETTE_HEX["turmeric_gold"],
            seed=960 + idx * 10,
        )

    # Double lamp-black frame rule
    ink_outer = make_ink_paint(2.6, "#1A120B", seed=991, delicate=True)
    canvas.drawRect(inner_rect, ink_outer)
    return surf.makeImageSnapshot()


def _build_trio_stage(plate_w: int, height: int) -> Tuple[skia.Image, skia.Image]:
    # FAR layer
    far_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    fc = far_s.getCanvas()
    sky_paint = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            [(0.0, 0.0), (0.0, float(height))],
            [
                hex_to_skia_color(PALETTE_HEX["parchment_warm"]),
                hex_to_skia_color(PALETTE_HEX["parchment_cream"]),
                hex_to_skia_color(blend_hex(PALETTE_HEX["turmeric_ochre"], PALETTE_HEX["parchment_cream"], 0.68)),
            ],
            [0.0, 0.55, 1.0],
        )
    )
    fc.drawRect(skia.Rect.MakeWH(float(plate_w), float(height)), sky_paint)

    # Periodic clouds and distant pavilion domes (4 periods across 2*width)
    period = plate_w / 4.0
    dome_hex = blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_cream"], 0.48)
    foliage_hex = blend_hex(PALETTE_HEX["forest_green"], PALETTE_HEX["parchment_cream"], 0.45)
    cloud_hex = blend_hex(PALETTE_HEX["ivory_white"], PALETTE_HEX["parchment_cream"], 0.35)
    for k in range(-1, 5):
        bx = k * period
        _draw_phad_cloud(fc, bx + period * 0.30, height * 0.14, period * 0.24, height * 0.045, cloud_hex, 100 + k)
        _draw_phad_cloud(fc, bx + period * 0.78, height * 0.20, period * 0.19, height * 0.036, cloud_hex, 120 + k)

        # Distant pavilion chhatri silhouette
        dx = bx + period * 0.52
        dome = skia.Path()
        dome.moveTo(dx - period * 0.22, height * 0.56)
        dome.lineTo(dx - period * 0.16, height * 0.42)
        dome.cubicTo(dx - period * 0.06, height * 0.34, dx + period * 0.06, height * 0.34, dx + period * 0.16, height * 0.42)
        dome.lineTo(dx + period * 0.22, height * 0.56)
        dome.close()
        fill_and_ink_path(fc, dome, dome_hex, ink_width=2.2, seed=130 + k, grain_alpha=36)
        _draw_peepal_cluster(fc, bx + period * 0.12, height * 0.52, period * 0.22, foliage_hex, 140 + k)

    # MID layer (transparent upper, stage + painted curtain + toran + pillars)
    mid_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    mc = mid_s.getCanvas()
    mc.clear(0x00000000)

    # Painted Phad story-scroll backdrop curtain (FG-safe muted warm band)
    curtain = skia.Path()
    curtain.addRect(skia.Rect.MakeXYWH(0.0, height * 0.13, float(plate_w), height * 0.60))
    fill_and_ink_path(
        mc,
        curtain,
        blend_hex(PALETTE_HEX["parchment_cream"], PALETTE_HEX["parchment_warm"], 0.30),
        ink_width=0.0,
        seed=150,
        grain_alpha=68,
        fill_alpha=215,
    )

    # Subtle decorative geometric mandala bands on curtain (kept pale for FG contrast)
    bay_w = plate_w / 4.0
    for k in range(4):
        cx = (k + 0.5) * bay_w
        _draw_lotus_medallion(
            mc,
            cx,
            height * 0.36,
            min(bay_w, height) * 0.18,
            blend_hex(PALETTE_HEX["turmeric_ochre"], PALETTE_HEX["parchment_cream"], 0.62),
            blend_hex(PALETTE_HEX["sindoor_vermilion"], PALETTE_HEX["parchment_cream"], 0.65),
            seed=160 + k,
        )

    # Top carved wooden beam + marigold & mango-leaf toran festoons
    beam = skia.Path()
    beam.addRect(skia.Rect.MakeXYWH(-10.0, height * 0.11, float(plate_w) + 20.0, height * 0.032))
    fill_and_ink_path(
        mc,
        beam,
        blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_warm"], 0.20),
        ink_width=3.2,
        seed=170,
        cutout_shadow=True,
    )
    toran_step = plate_w / 24.0
    for i in range(-1, 25):
        tx = i * toran_step
        leaf = skia.Path()
        leaf.moveTo(tx, height * 0.142)
        leaf.quadTo(tx + toran_step * 0.25, height * 0.185, tx + toran_step * 0.5, height * 0.215)
        leaf.quadTo(tx + toran_step * 0.75, height * 0.185, tx + toran_step, height * 0.142)
        leaf.close()
        col = PALETTE_HEX["forest_green"] if i % 2 == 0 else PALETTE_HEX["turmeric_gold"]
        fill_and_ink_path(mc, leaf, blend_hex(col, PALETTE_HEX["parchment_cream"], 0.18), ink_width=1.8, seed=180 + i, delicate=True)

    # Carved wooden pillars every bay_w
    for k in range(5):
        px = k * bay_w
        _draw_carved_pillar(
            mc,
            px,
            height * 0.14,
            height * 0.74,
            bay_w * 0.14,
            blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_cream"], 0.22),
            PALETTE_HEX["muted_gold"],
            seed=190 + k,
        )

    # Stage floor (stacked flat-isometric wooden planks + lotus apron)
    stage_y = height * 0.725
    stage = skia.Path()
    stage.addRect(skia.Rect.MakeXYWH(-10.0, stage_y, float(plate_w) + 20.0, height - stage_y + 10.0))
    fill_and_ink_path(
        mc,
        stage,
        blend_hex(PALETTE_HEX["parchment_warm"], PALETTE_HEX["terracotta"], 0.28),
        ink_width=3.6,
        seed=205,
        cutout_shadow=True,
    )
    apron = skia.Path()
    apron.addRect(skia.Rect.MakeXYWH(-10.0, height * 0.835, float(plate_w) + 20.0, height * 0.18))
    fill_and_ink_path(
        mc,
        apron,
        blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_cream"], 0.24),
        ink_width=3.2,
        seed=206,
    )
    # Periodic rangoli petals along stage edge
    for i in range(16):
        rx = (i + 0.5) * (plate_w / 16.0)
        _draw_lotus_medallion(
            mc,
            rx,
            height * 0.885,
            min(plate_w / 16.0, height * 0.05) * 0.52,
            PALETTE_HEX["turmeric_ochre"],
            PALETTE_HEX["ivory_white"],
            seed=210 + i,
            petals=6,
        )

    return far_s.makeImageSnapshot(), mid_s.makeImageSnapshot()


def _build_gurukul_rejection(plate_w: int, height: int) -> Tuple[skia.Image, skia.Image]:
    far_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    fc = far_s.getCanvas()
    sky = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            [(0.0, 0.0), (0.0, float(height))],
            [
                hex_to_skia_color(blend_hex(PALETTE_HEX["turmeric_ochre"], PALETTE_HEX["parchment_cream"], 0.52)),
                hex_to_skia_color(PALETTE_HEX["parchment_cream"]),
                hex_to_skia_color(PALETTE_HEX["parchment_warm"]),
            ],
            [0.0, 0.55, 1.0],
        )
    )
    fc.drawRect(skia.Rect.MakeWH(float(plate_w), float(height)), sky)

    period = plate_w / 4.0
    thatch_hex = blend_hex(PALETTE_HEX["parchment_edge"], PALETTE_HEX["terracotta"], 0.30)
    wall_hex = blend_hex(PALETTE_HEX["parchment_warm"], PALETTE_HEX["parchment_cream"], 0.40)
    foliage_hex = blend_hex(PALETTE_HEX["forest_green"], PALETTE_HEX["parchment_cream"], 0.42)

    for k in range(-1, 5):
        bx = k * period
        _draw_phad_cloud(fc, bx + period * 0.25, height * 0.13, period * 0.22, height * 0.036, PALETTE_HEX["ivory_white"], 300 + k)
        _draw_peepal_cluster(fc, bx + period * 0.75, height * 0.38, period * 0.34, foliage_hex, 310 + k)

        # Distant ashram hut
        hx = bx + period * 0.35
        hut_wall = skia.Path()
        hut_wall.addRect(skia.Rect.MakeXYWH(hx - period * 0.18, height * 0.44, period * 0.36, height * 0.16))
        fill_and_ink_path(fc, hut_wall, wall_hex, ink_width=2.2, seed=320 + k)
        roof = skia.Path()
        roof.moveTo(hx - period * 0.24, height * 0.45)
        roof.quadTo(hx, height * 0.32, hx + period * 0.24, height * 0.45)
        roof.close()
        fill_and_ink_path(fc, roof, thatch_hex, ink_width=2.4, seed=330 + k)

    mid_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    mc = mid_s.getCanvas()
    mc.clear(0x00000000)

    bay_w = plate_w / 4.0
    sandstone = blend_hex(PALETTE_HEX["parchment_warm"], PALETTE_HEX["terracotta"], 0.22)
    sandstone_trim = blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_cream"], 0.26)

    # Repeating Rajasthani sandstone colonnade arches
    for k in range(4):
        x0 = k * bay_w
        x1 = (k + 1) * bay_w
        _draw_cusped_arch(
            mc,
            x0,
            x1,
            height * 0.38,
            height * 0.25,
            height * 0.12,
            sandstone,
            sandstone_trim,
            seed=340 + k,
        )
        # Archery target disc mounted inside every other bay
        if k % 2 == 1:
            tcx, tcy = 0.5 * (x0 + x1), height * 0.56
            tr = min(bay_w, height) * 0.12
            for r_mul, col in (
                (1.0, PALETTE_HEX["parchment_warm"]),
                (0.72, blend_hex(PALETTE_HEX["sindoor_vermilion"], PALETTE_HEX["parchment_cream"], 0.28)),
                (0.42, PALETTE_HEX["turmeric_gold"]),
                (0.18, PALETTE_HEX["lamp_black"]),
            ):
                ring = skia.Path()
                ring.addCircle(tcx, tcy, tr * r_mul)
                fill_and_ink_path(mc, ring, col, ink_width=2.0, seed=350 + k, delicate=True)

    for k in range(5):
        _draw_carved_pillar(
            mc, k * bay_w, height * 0.24, height * 0.72, bay_w * 0.13, sandstone, sandstone_trim, seed=360 + k
        )

    # Stacked flat sandstone courtyard slabs
    floor_y = height * 0.715
    courtyard = skia.Path()
    courtyard.addRect(skia.Rect.MakeXYWH(-10.0, floor_y, float(plate_w) + 20.0, height - floor_y + 10.0))
    fill_and_ink_path(
        mc,
        courtyard,
        blend_hex(PALETTE_HEX["parchment_warm"], PALETTE_HEX["parchment_cream"], 0.36),
        ink_width=3.4,
        seed=370,
        cutout_shadow=True,
    )
    # Courtyard slab grid lines (isometric stacked perspective)
    slab_ink = make_ink_paint(1.8, "#1A120B", seed=375, delicate=True)
    for row_y in (height * 0.77, height * 0.83, height * 0.90):
        mc.drawLine(0.0, row_y, float(plate_w), row_y, slab_ink)
    slab_step = plate_w / 12.0
    for i in range(13):
        sx = i * slab_step
        mc.drawLine(sx, floor_y, sx - slab_step * 0.35, float(height), slab_ink)

    return far_s.makeImageSnapshot(), mid_s.makeImageSnapshot()


def _build_sabha_crown(plate_w: int, height: int) -> Tuple[skia.Image, skia.Image]:
    far_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    fc = far_s.getCanvas()
    vault = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            [(0.0, 0.0), (0.0, float(height))],
            [
                hex_to_skia_color(PALETTE_HEX["dusty_indigo"]),
                hex_to_skia_color(blend_hex(PALETTE_HEX["dusty_indigo"], PALETTE_HEX["parchment_cream"], 0.42)),
                hex_to_skia_color(blend_hex(PALETTE_HEX["parchment_warm"], PALETTE_HEX["parchment_cream"], 0.30)),
            ],
            [0.0, 0.46, 1.0],
        )
    )
    fc.drawRect(skia.Rect.MakeWH(float(plate_w), float(height)), vault)

    # Stylized star rosettes in upper indigo vault
    bay_w = plate_w / 4.0
    for k in range(8):
        sx = (k + 0.5) * (plate_w / 8.0)
        sy = height * (0.19 if k % 2 == 0 else 0.26)
        _draw_lotus_medallion(
            fc, sx, sy, bay_w * 0.055, PALETTE_HEX["muted_gold"], PALETTE_HEX["turmeric_gold"], seed=410 + k, petals=6
        )
        _draw_oil_lamp(fc, sx, height * 0.12, height * (0.14 if k % 2 == 0 else 0.19), max(0.8, height / 1600.0), 420 + k)

    mid_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    mc = mid_s.getCanvas()
    mc.clear(0x00000000)

    arch_crimson = blend_hex(PALETTE_HEX["deep_crimson"], PALETTE_HEX["parchment_cream"], 0.22)
    pillar_teal = blend_hex(PALETTE_HEX["peacock_teal"], PALETTE_HEX["parchment_cream"], 0.28)
    for k in range(4):
        x0 = k * bay_w
        x1 = (k + 1) * bay_w
        _draw_cusped_arch(
            mc, x0, x1, height * 0.40, height * 0.24, height * 0.09, arch_crimson, PALETTE_HEX["muted_gold"], seed=440 + k
        )
        # Hanging royal pennant banner
        if k % 2 == 0:
            bx = 0.5 * (x0 + x1)
            pen = skia.Path()
            pen.moveTo(bx - bay_w * 0.08, height * 0.25)
            pen.lineTo(bx + bay_w * 0.08, height * 0.25)
            pen.lineTo(bx + bay_w * 0.08, height * 0.42)
            pen.lineTo(bx, height * 0.47)
            pen.lineTo(bx - bay_w * 0.08, height * 0.42)
            pen.close()
            fill_and_ink_path(
                mc, pen, blend_hex(PALETTE_HEX["sindoor_vermilion"], PALETTE_HEX["parchment_cream"], 0.25), ink_width=2.2, seed=450 + k
            )

    for k in range(5):
        _draw_carved_pillar(
            mc, k * bay_w, height * 0.22, height * 0.72, bay_w * 0.14, pillar_teal, PALETTE_HEX["muted_gold"], seed=460 + k
        )

    # Stepped royal marble-parchment dais + muted lotus carpet
    dais_y = height * 0.72
    dais = skia.Path()
    dais.addRect(skia.Rect.MakeXYWH(-10.0, dais_y, float(plate_w) + 20.0, height - dais_y + 10.0))
    fill_and_ink_path(mc, dais, PALETTE_HEX["parchment_cream"], ink_width=3.6, seed=470, cutout_shadow=True)

    step1 = skia.Path()
    step1.addRect(skia.Rect.MakeXYWH(-10.0, height * 0.80, float(plate_w) + 20.0, height * 0.045))
    fill_and_ink_path(mc, step1, PALETTE_HEX["muted_gold"], ink_width=2.8, seed=471)

    carpet = skia.Path()
    carpet.addRect(skia.Rect.MakeXYWH(-10.0, height * 0.845, float(plate_w) + 20.0, height * 0.16))
    fill_and_ink_path(
        mc,
        carpet,
        blend_hex(PALETTE_HEX["deep_crimson"], PALETTE_HEX["parchment_cream"], 0.30),
        ink_width=3.0,
        seed=472,
    )

    return far_s.makeImageSnapshot(), mid_s.makeImageSnapshot()


def _build_kavach_sacrifice(plate_w: int, height: int) -> Tuple[skia.Image, skia.Image]:
    far_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    fc = far_s.getCanvas()
    dawn = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            [(0.0, 0.0), (0.0, float(height))],
            [
                hex_to_skia_color(blend_hex(PALETTE_HEX["turmeric_gold"], PALETTE_HEX["parchment_cream"], 0.32)),
                hex_to_skia_color(PALETTE_HEX["parchment_warm"]),
                hex_to_skia_color(blend_hex(PALETTE_HEX["sindoor_vermilion"], PALETTE_HEX["parchment_cream"], 0.56)),
            ],
            [0.0, 0.52, 1.0],
        )
    )
    fc.drawRect(skia.Rect.MakeWH(float(plate_w), float(height)), dawn)

    # Periodic radiant Surya Mandala (twice per 2*width so centered at width/2 and 1.5*width)
    half_p = plate_w * 0.5
    for k in range(2):
        _draw_surya_mandala(fc, (k + 0.5) * half_p, height * 0.31, min(half_p, height) * 0.17, seed=500 + k * 50)

    # Stylized distant river horizon wave curls
    wave_hex = blend_hex(PALETTE_HEX["peacock_teal"], PALETTE_HEX["parchment_cream"], 0.44)
    wave_y = height * 0.58
    wave_path = skia.Path()
    wave_path.moveTo(-10.0, float(height))
    wave_path.lineTo(-10.0, wave_y)
    segs = 16
    seg_w = plate_w / segs
    for i in range(segs + 1):
        wx = i * seg_w
        wave_path.quadTo(wx + seg_w * 0.5, wave_y - height * 0.018, wx + seg_w, wave_y)
    wave_path.lineTo(float(plate_w) + 10.0, float(height))
    wave_path.close()
    fill_and_ink_path(fc, wave_path, wave_hex, ink_width=2.4, seed=530)

    mid_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    mc = mid_s.getCanvas()
    mc.clear(0x00000000)

    bay_w = plate_w / 4.0
    stone_hex = blend_hex(PALETTE_HEX["parchment_warm"], PALETTE_HEX["parchment_edge"], 0.35)
    for k in range(5):
        _draw_carved_pillar(
            mc, k * bay_w, height * 0.16, height * 0.70, bay_w * 0.12, stone_hex, PALETTE_HEX["muted_gold"], seed=540 + k
        )
        # Sacred yajna-kunda / temple urn silhouettes on alternating bays
        if k < 4 and k % 2 == 0:
            ax = (k + 0.5) * bay_w
            altar = skia.Path()
            altar.addRect(skia.Rect.MakeXYWH(ax - bay_w * 0.12, height * 0.64, bay_w * 0.24, height * 0.07))
            fill_and_ink_path(mc, altar, blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_cream"], 0.28), ink_width=2.4, seed=550 + k)

    # Stacked sandstone ghat steps + sacred river water curls
    ghat_y = height * 0.705
    ghat = skia.Path()
    ghat.addRect(skia.Rect.MakeXYWH(-10.0, ghat_y, float(plate_w) + 20.0, height * 0.14))
    fill_and_ink_path(mc, ghat, PALETTE_HEX["parchment_cream"], ink_width=3.2, seed=560, cutout_shadow=True)

    river_s = skia.Surface.MakeRasterN32Premul(plate_w, int(height * 0.18) + 8)
    rc = river_s.getCanvas()
    rc.clear(0x00000000)
    r_base = skia.Path()
    r_base.addRect(skia.Rect.MakeWH(float(plate_w), float(river_s.height())))
    fill_and_ink_path(
        rc,
        r_base,
        blend_hex(PALETTE_HEX["peacock_teal"], PALETTE_HEX["indigo"], 0.32),
        ink_width=2.8,
        seed=570,
    )
    # Folk-art river ripple scallops
    ripple_ink = make_ink_paint(2.2, PALETTE_HEX["ivory_white"], seed=575, delicate=True)
    for row in range(3):
        ry = 22.0 + row * (river_s.height() * 0.26)
        r_segs = 16
        rw = plate_w / r_segs
        rp = skia.Path()
        for i in range(r_segs):
            rx0 = i * rw + (rw * 0.5 if row % 2 else 0.0)
            rp.moveTo(rx0, ry)
            rp.quadTo(rx0 + rw * 0.5, ry + 11.0, rx0 + rw, ry)
        rc.drawPath(rp, ripple_ink)

    # Organic water ripple displacement using verified Skia ImageFilters.Image + Offset(0,0)
    disp_surf = skia.Surface.MakeRasterN32Premul(256, 256)
    disp_surf.getCanvas().drawRect(
        skia.Rect.MakeWH(256.0, 256.0),
        skia.Paint(
            Shader=skia.PerlinNoiseShader.MakeTurbulence(0.05, 0.08, 2, 57.0, skia.ISize.Make(256, 256))
        ),
    )
    disp_img = disp_surf.makeImageSnapshot()
    disp_filter = skia.ImageFilters.DisplacementMap(
        skia.ColorChannel.kR,
        skia.ColorChannel.kG,
        3.5,
        skia.ImageFilters.Image(disp_img),
        skia.ImageFilters.Offset(0.0, 0.0),
    )
    mc.drawImage(
        river_s.makeImageSnapshot(),
        0.0,
        height * 0.835,
        skia.SamplingOptions(),
        skia.Paint(ImageFilter=disp_filter),
    )

    return far_s.makeImageSnapshot(), mid_s.makeImageSnapshot()


def _build_kurukshetra_wheel(plate_w: int, height: int) -> Tuple[skia.Image, skia.Image]:
    far_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    fc = far_s.getCanvas()
    dusk = skia.Paint(
        Shader=skia.GradientShader.MakeLinear(
            [(0.0, 0.0), (0.0, float(height))],
            [
                hex_to_skia_color(blend_hex(PALETTE_HEX["dusty_indigo"], PALETTE_HEX["parchment_cream"], 0.16)),
                hex_to_skia_color(blend_hex(PALETTE_HEX["deep_crimson"], PALETTE_HEX["parchment_cream"], 0.34)),
                hex_to_skia_color(blend_hex(PALETTE_HEX["turmeric_ochre"], PALETTE_HEX["parchment_cream"], 0.36)),
            ],
            [0.0, 0.48, 1.0],
        )
    )
    fc.drawRect(skia.Rect.MakeWH(float(plate_w), float(height)), dusk)

    half_p = plate_w * 0.5
    sun_hex = blend_hex(PALETTE_HEX["sindoor_vermilion"], PALETTE_HEX["parchment_cream"], 0.25)
    dust_cloud = blend_hex(PALETTE_HEX["parchment_edge"], PALETTE_HEX["terracotta"], 0.28)
    for k in range(2):
        sx = (k + 0.5) * half_p
        sun = skia.Path()
        sun.addCircle(sx, height * 0.44, min(half_p, height) * 0.15)
        fill_and_ink_path(fc, sun, sun_hex, ink_width=2.8, seed=600 + k)

    period = plate_w / 4.0
    for k in range(-1, 5):
        bx = k * period
        _draw_phad_cloud(fc, bx + period * 0.32, height * 0.22, period * 0.25, height * 0.045, dust_cloud, 610 + k)
        _draw_phad_cloud(fc, bx + period * 0.78, height * 0.32, period * 0.20, height * 0.036, dust_cloud, 620 + k)

    mid_s = skia.Surface.MakeRasterN32Premul(plate_w, height)
    mc = mid_s.getCanvas()
    mc.clear(0x00000000)

    # Distant slanted broken battle standards & bare dhak silhouette branches
    pole_hex = blend_hex(PALETTE_HEX["lamp_black"], PALETTE_HEX["terracotta"], 0.45)
    flag_hex = blend_hex(PALETTE_HEX["deep_crimson"], PALETTE_HEX["parchment_cream"], 0.24)
    bay_w = plate_w / 4.0
    for k in range(4):
        px = (k + 0.18) * bay_w
        pole = skia.Path()
        pole.moveTo(px, height * 0.73)
        pole.lineTo(px + bay_w * 0.08, height * 0.30)
        pole.lineTo(px + bay_w * 0.10, height * 0.305)
        pole.lineTo(px + bay_w * 0.025, height * 0.73)
        pole.close()
        fill_and_ink_path(mc, pole, pole_hex, ink_width=2.0, seed=630 + k)

        flag = skia.Path()
        flag.moveTo(px + bay_w * 0.08, height * 0.31)
        flag.quadTo(px + bay_w * 0.28, height * 0.29, px + bay_w * 0.38, height * 0.35)
        flag.quadTo(px + bay_w * 0.24, height * 0.39, px + bay_w * 0.075, height * 0.38)
        flag.close()
        fill_and_ink_path(mc, flag, flag_hex, ink_width=2.0, seed=640 + k)

    # Cracked terracotta/ochre battlefield mud ground
    mud_y = height * 0.725
    earth_hex = blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["parchment_warm"], 0.42)
    earth_deep = blend_hex(PALETTE_HEX["terracotta"], PALETTE_HEX["lamp_black"], 0.30)
    ground = skia.Path()
    ground.addRect(skia.Rect.MakeXYWH(-10.0, mud_y, float(plate_w) + 20.0, height - mud_y + 10.0))
    fill_and_ink_path(mc, ground, earth_hex, ink_width=3.6, seed=650, cutout_shadow=True)

    # Sunken wooden/brass Phad chariot wheel (periodic twice across 2*width)
    wheel_r = min(half_p, height) * 0.155
    for k in range(2):
        wx = (k + 0.28) * half_p
        _draw_chariot_wheel(mc, wx, mud_y + wheel_r * 0.24, wheel_r, mud_y + wheel_r * 0.38, seed=660 + k * 70)

    # Mud ridge & cracks over bottom of wheel
    mud_ridge = skia.Path()
    mud_ridge.moveTo(-10.0, float(height))
    mud_ridge.lineTo(-10.0, mud_y + height * 0.045)
    segs = 12
    sw = plate_w / segs
    for i in range(segs + 1):
        mx = i * sw
        mud_ridge.quadTo(
            mx + sw * 0.5,
            mud_y + height * (0.032 if i % 2 == 0 else 0.058),
            mx + sw,
            mud_y + height * 0.045,
        )
    mud_ridge.lineTo(float(plate_w) + 10.0, float(height))
    mud_ridge.close()
    fill_and_ink_path(mc, mud_ridge, earth_deep, ink_width=2.8, seed=690)

    crack_ink = make_ink_paint(2.0, "#1A120B", seed=695, delicate=True)
    for i in range(10):
        cx = (i + 0.4) * (plate_w / 10.0)
        cp = skia.Path()
        cp.moveTo(cx, mud_y + height * 0.06)
        cp.lineTo(cx - 18.0, mud_y + height * 0.11)
        cp.lineTo(cx + 10.0, mud_y + height * 0.17)
        mc.drawPath(cp, crack_ink)

    return far_s.makeImageSnapshot(), mid_s.makeImageSnapshot()


_SCENE_BUILDERS = {
    "trio_stage": _build_trio_stage,
    "gurukul_rejection": _build_gurukul_rejection,
    "sabha_crown": _build_sabha_crown,
    "kavach_sacrifice": _build_kavach_sacrifice,
    "kurukshetra_wheel": _build_kurukshetra_wheel,
}

_SCENE_ALIASES = {
    "scroll_prologue": "trio_stage",
    "gurukul_court": "gurukul_rejection",
    "rangabhoomi": "sabha_crown",
    "riverbank_dawn": "kavach_sacrifice",
    "kurukshetra_dusk": "kurukshetra_wheel",
}


def _slice_seamless_horizontal(
    plate: skia.Image, width: int, height: int, offset_px: float
) -> skia.Image:
    """Slice a ``width x height`` viewport seamlessly from a ``2*width x height`` periodic plate."""
    plate_w = plate.width()
    off = float(offset_px) % float(plate_w)
    if abs(off) < 1e-6 and plate_w >= width:
        off = 0.0
    surf = skia.Surface.MakeRasterN32Premul(width, height)
    canvas = surf.getCanvas()
    sampling = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone)
    shader = plate.makeShader(
        skia.TileMode.kRepeat,
        skia.TileMode.kClamp,
        sampling,
        skia.Matrix.Translate(-off, 0.0),
    )
    canvas.drawRect(skia.Rect.MakeWH(float(width), float(height)), skia.Paint(Shader=shader))
    return surf.makeImageSnapshot()


def get_scene_plates(
    scene_id: str,
    width: int,
    height: int,
) -> Dict[str, skia.Image]:
    """Return cached seamless ``2*width x height`` plates, border, and paper overlay without slicing."""
    canonical_scene_id = _SCENE_ALIASES.get(scene_id, scene_id)
    if canonical_scene_id not in _SCENE_BUILDERS:
        raise ValueError(
            f"Unsupported scene_id {scene_id!r}; expected one of {SUPPORTED_SCENES}"
        )
    w, h = int(width), int(height)
    if w <= 0 or h <= 0:
        raise ValueError(f"Scene dimensions must be positive, got {w}x{h}")

    cache_key = (canonical_scene_id, w, h)
    if cache_key not in _SCENE_PLATE_CACHE:
        plate_w = 2 * w
        far_plate, mid_plate = _SCENE_BUILDERS[canonical_scene_id](plate_w, h)
        border_img = _build_border_layer(w, h)
        paper_img = create_paper_texture(w, h, seed=42)
        _SCENE_PLATE_CACHE[cache_key] = {
            "far_plate": far_plate,
            "mid_plate": mid_plate,
            "border": border_img,
            "paper_overlay": paper_img,
        }
    return _SCENE_PLATE_CACHE[cache_key]


def render_scene_backdrop(
    scene_id: str,
    width: int,
    height: int,
    scroll_offset: float = 0.0,
) -> Dict[str, skia.Image]:
    """Render cached multiplane Rajasthani Phad/Pattachitra backdrop layers for ``scene_id``.

    Args:
        scene_id: One of ``SUPPORTED_SCENES``.
        width: Output viewport width in pixels.
        height: Output viewport height in pixels.
        scroll_offset: Horizontal parallax pan distance in pixels (wraps seamlessly modulo ``2 * width``).

    Returns:
        Dictionary with keys ``"far"``, ``"mid"``, ``"border"``, ``"paper_overlay"``,
        each a ``skia.Image`` of size ``width x height``.
    """
    w, h = int(width), int(height)
    cached = get_scene_plates(scene_id, w, h)
    far_view = _slice_seamless_horizontal(cached["far_plate"], w, h, 0.35 * float(scroll_offset))
    mid_view = _slice_seamless_horizontal(cached["mid_plate"], w, h, 1.00 * float(scroll_offset))

    return {
        "far": far_view,
        "mid": mid_view,
        "border": cached["border"],
        "paper_overlay": cached["paper_overlay"],
    }


def composite_scene_backdrop(
    canvas: skia.Canvas,
    layers: Dict[str, skia.Image],
    width: int,
    height: int,
    paper_strength: float = 0.24,
) -> None:
    """Helper to composite ``far -> mid -> border -> paper_overlay`` onto a target canvas."""
    sampling = skia.SamplingOptions()
    canvas.drawImage(layers["far"], 0.0, 0.0, sampling, skia.Paint())
    canvas.drawImage(layers["mid"], 0.0, 0.0, sampling, skia.Paint())
    canvas.drawImage(layers["border"], 0.0, 0.0, sampling, skia.Paint())
    alpha = max(0, min(255, int(round(float(paper_strength) * 255.0))))
    canvas.drawImage(
        layers["paper_overlay"],
        0.0,
        0.0,
        sampling,
        skia.Paint(BlendMode=skia.BlendMode.kMultiply, Alpha=alpha),
    )
