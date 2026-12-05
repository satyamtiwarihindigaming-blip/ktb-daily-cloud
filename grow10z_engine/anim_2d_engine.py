"""
Grow10z V5 — Procedural 2D / 2.5D Animated Storytelling Engine (Skia).
Zero static photos: true multi-layer parallax locations, animated 2D characters,
flashlight cones, opening doors, moving vehicles, rain, and horror lighting.
"""
from __future__ import annotations

import math
from typing import Dict

import skia

W, H = 1080, 1920


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _draw_2d_character(
    c: skia.Canvas,
    x: float,
    y: float,
    scale: float,
    t: float,
    pose: str = "idle",
    flashlight: bool = False,
    shadow_only: bool = False,
) -> None:
    """Draw an animated 2D character (hoodie protagonist or shadowy entity)."""
    breath = math.sin(t * 3.2) * 4.0
    walk = math.sin(t * 7.5) if pose == "walk" else 0.0
    c.save()
    c.translate(x, y + breath)
    c.scale(scale, scale)

    body_col = skia.ColorSetRGB(10, 12, 18) if shadow_only else skia.ColorSetRGB(24, 30, 44)
    hood_col = skia.ColorSetRGB(8, 10, 16) if shadow_only else skia.ColorSetRGB(34, 42, 62)
    skin_col = skia.ColorSetRGB(12, 14, 20) if shadow_only else skia.ColorSetRGB(215, 175, 145)
    rim_col = skia.ColorSetARGB(150, 255, 60, 90) if shadow_only else skia.ColorSetARGB(140, 110, 210, 255)

    # Legs (walking swing)
    leg_p = skia.Paint(Color=skia.ColorSetRGB(16, 20, 30), AntiAlias=True)
    for side in (-1, 1):
        ang = walk * 16.0 * side
        c.save()
        c.translate(side * 22.0, 95.0)
        c.rotate(ang)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-13, 0, 26, 115), 12, 12), leg_p)
        c.restore()

    # Torso / Hoodie
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-52, -40, 104, 145), 28, 28), skia.Paint(Color=body_col, AntiAlias=True))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-52, -40, 104, 145), 28, 28), skia.Paint(Color=rim_col, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))

    # Head + Hood
    c.drawCircle(0.0, -78.0, 42.0, skia.Paint(Color=hood_col, AntiAlias=True))
    c.drawCircle(0.0, -74.0, 30.0, skia.Paint(Color=skin_col, AntiAlias=True))

    # Eyes (blinking or glowing for shadow)
    blink = 0.15 if (int(t * 2.0) % 7 == 0 and (t * 2.0) % 1.0 < 0.12) else 1.0
    eye_col = skia.ColorSetRGB(255, 45, 75) if shadow_only else skia.ColorSetRGB(240, 248, 255)
    for ex in (-11.0, 11.0):
        c.drawOval(skia.Rect.MakeXYWH(ex - 4.5, -78.0 - 4.0 * blink, 9.0, 8.0 * blink), skia.Paint(Color=eye_col, AntiAlias=True))

    # Flashlight beam if held
    if flashlight and not shadow_only:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(44, 8, 26, 14), 5, 5), skia.Paint(Color=skia.ColorSetRGB(190, 200, 215), AntiAlias=True))
        beam = skia.Path()
        beam.moveTo(68.0, 15.0)
        beam.lineTo(520.0, -180.0 + math.sin(t * 2.2) * 35.0)
        beam.lineTo(520.0, 210.0 + math.sin(t * 2.2) * 35.0)
        beam.close()
        grad = skia.GradientShader.MakeLinear(
            points=[(68.0, 15.0), (520.0, 15.0)],
            colors=[skia.ColorSetARGB(135, 255, 245, 190), skia.ColorSetARGB(0, 255, 245, 190)],
        )
        c.drawPath(beam, skia.Paint(Shader=grad, AntiAlias=True))

    c.restore()


def draw_25d_scene(c: skia.Canvas, scene_kind: str, bt: float, dur: float, t: float, is_horror: bool = True) -> None:
    """Render a full 1080x1920 2.5D multi-layer animated scene."""
    prog = _clamp01(bt / max(0.1, dur))

    # Sky / Base Atmosphere
    sky_top = skia.ColorSetRGB(6, 9, 18) if is_horror else skia.ColorSetRGB(10, 14, 26)
    sky_bot = skia.ColorSetRGB(18, 24, 42) if is_horror else skia.ColorSetRGB(22, 30, 52)
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [sky_top, sky_bot])))

    # Moon + drifting clouds (Layer 1: Far Parallax)
    moon_x = W * 0.74 - prog * 28.0
    c.drawCircle(moon_x, H * 0.20, 82.0, skia.Paint(Color=skia.ColorSetARGB(35, 220, 235, 255), AntiAlias=True))
    c.drawCircle(moon_x, H * 0.20, 54.0, skia.Paint(Color=skia.ColorSetRGB(235, 242, 255), AntiAlias=True))

    if scene_kind in ("exterior_building", "hook_building"):
        # Multi-floor dark apartment building + lit 13th floor window
        bx = W * 0.22 - prog * 35.0
        c.drawRect(skia.Rect.MakeXYWH(bx, H * 0.24, 600, H * 0.62), skia.Paint(Color=skia.ColorSetRGB(14, 18, 30), AntiAlias=True))
        for row in range(8):
            for col in range(4):
                wx, wy = bx + 55 + col * 130, H * 0.28 + row * 110
                lit = (row == 1 and col == 2)
                wcol = skia.ColorSetRGB(255, 70, 90) if lit else skia.ColorSetRGB(24, 30, 46)
                c.drawRect(skia.Rect.MakeXYWH(wx, wy, 70, 68), skia.Paint(Color=wcol, AntiAlias=True))
        # Ground + Hero walking toward building
        c.drawRect(skia.Rect.MakeXYWH(0, H * 0.78, W, H * 0.22), skia.Paint(Color=skia.ColorSetRGB(9, 11, 18), AntiAlias=True))
        _draw_2d_character(c, W * 0.28 + prog * 140.0, H * 0.70, 1.35, t, pose="walk", flashlight=True)

    elif scene_kind in ("elevator_inside", "lift_13"):
        # Elevator metallic walls + opening/closing doors + glowing 13 button
        c.drawRect(skia.Rect.MakeXYWH(120, H * 0.20, 840, H * 0.64), skia.Paint(Color=skia.ColorSetRGB(24, 28, 38), AntiAlias=True))
        gap = 20.0 + 220.0 * _clamp01((bt - 0.4) / 1.4)
        c.drawRect(skia.Rect.MakeXYWH(140, H * 0.22, 400 - gap * 0.5, H * 0.60), skia.Paint(Color=skia.ColorSetRGB(38, 44, 58), AntiAlias=True))
        c.drawRect(skia.Rect.MakeXYWH(540 + gap * 0.5, H * 0.22, 400 - gap * 0.5, H * 0.60), skia.Paint(Color=skia.ColorSetRGB(38, 44, 58), AntiAlias=True))
        # Glowing 13 panel
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(850, H * 0.44, 70, 160), 12, 12), skia.Paint(Color=skia.ColorSetRGB(16, 18, 26), AntiAlias=True))
        pulse = 180 + int(75 * math.sin(t * 8.0))
        c.drawCircle(885, H * 0.49, 16.0, skia.Paint(Color=skia.ColorSetARGB(pulse, 255, 45, 75), AntiAlias=True))
        _draw_2d_character(c, W * 0.44, H * 0.68, 1.45, t, pose="idle", flashlight=False)

    elif scene_kind in ("dark_corridor", "shadow_behind"):
        # 2.5D Perspective hallway + flickering overhead light + shadow entity
        for i in range(5):
            inset = i * 75.0
            col = skia.ColorSetRGB(18 + i * 4, 22 + i * 4, 34 + i * 6)
            c.drawRect(skia.Rect.MakeXYWH(inset, H * 0.16 + inset * 0.55, W - inset * 2, H * 0.72 - inset), skia.Paint(Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=4.0, AntiAlias=True))
        if int(t * 11) % 7 != 0:
            c.drawCircle(W * 0.5, H * 0.25, 110.0, skia.Paint(Color=skia.ColorSetARGB(40, 210, 230, 255), AntiAlias=True))
        _draw_2d_character(c, W * 0.50, H * 0.56, 0.85 + prog * 0.45, t, pose="walk", shadow_only=True)
        _draw_2d_character(c, W * 0.30, H * 0.72, 1.45, t, pose="idle", flashlight=True)

    else:
        # Highway / Night Street 2.5D parallax
        c.drawRect(skia.Rect.MakeXYWH(0, H * 0.68, W, H * 0.32), skia.Paint(Color=skia.ColorSetRGB(12, 15, 22), AntiAlias=True))
        for i in range(6):
            lx = ((i * 220.0) - t * 260.0) % (W + 200) - 100
            c.drawRect(skia.Rect.MakeXYWH(lx, H * 0.78, 95, 12), skia.Paint(Color=skia.ColorSetRGB(235, 195, 65), AntiAlias=True))
        _draw_2d_character(c, W * 0.34 + prog * 90.0, H * 0.69, 1.38, t, pose="walk", flashlight=True)

    # Foreground Moving Rain / Mist Streaks (Layer 3: Fast Parallax)
    rain_p = skia.Paint(Color=skia.ColorSetARGB(55, 190, 215, 255), StrokeWidth=2.0, AntiAlias=True)
    for i in range(22):
        rx = (i * 53.0 + t * 140.0) % W
        ry = (i * 97.0 + t * 920.0) % H
        c.drawLine(rx, ry, rx - 14.0, ry + 48.0, rain_p)
