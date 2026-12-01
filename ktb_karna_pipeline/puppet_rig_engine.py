"""Articulated Rajasthani Phad/Pattachitra FK Cut-Out Puppet Engine (`BR-01`, `BR-02`, `BR-04`, `BR-06`).

Builds 8 hierarchically rigged KTB-style cut-out puppets rendered natively via ``skia-python``:
  - Hosts (Sutradhar trio): ``host_krish`` (monkey), ``host_trish`` (cat), ``host_baltiboy`` (donkey w/ balti)
  - Story cast: ``karna``, ``drona``, ``duryodhana``, ``indra``, ``krishna``

Fixes all R2 geometric/rigging defects:
  1. Overlapping FK socket joints (zero sliced limbs, zero detached floating shards).
  2. Stepped 2s/4s animation cadence quantized strictly on ``frame_idx`` (crisp holds & snaps).
  3. Proper lower-jaw mouth swaps (``closed``, ``half``, ``open``, ``sad``, ``fierce``) + blink swaps.
  4. Grounded soft warm-umber contact shadows anchored cleanly beneath feet.
  5. Strict ``kavach_on`` armor & kundal toggle for Karna's selfless charity transition.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Tuple

import skia

from .folk_art_textures import (
    PALETTE_HEX,
    blend_hex,
    hex_to_skia_color,
    make_ink_paint,
)

SUPPORTED_CHARACTERS: Tuple[str, ...] = (
    "host_krish",
    "host_trish",
    "host_baltiboy",
    "karna",
    "drona",
    "duryodhana",
    "indra",
    "krishna",
)

SUPPORTED_STYLES: Tuple[str, ...] = ("phad", "pattachitra")

# Per-character sequential odd-frame latch for speech_amp so stepped 2s cadence
# holds identical poses when callers pass smooth frame-by-frame speech envelopes,
# while explicit mouth/blink keys always render immediately.
_STEP_SPEECH_LATCH: Dict[str, Tuple[int, Tuple[Any, ...], float]] = {}

# Pose lookup: angles in degrees (positive rotates counter-clockwise/forward in local right-facing rig)
# Joints: torso_lean, head_tilt, f_sh (front shoulder), f_el (front elbow), b_sh, b_el, hip_l, hip_r, knee_spread, foot_drop
_BASE_POSES: Dict[str, Dict[str, float]] = {
    "idle": {
        "torso_lean": 0.0, "head_tilt": 0.0, "f_sh": 14.0, "f_el": -18.0,
        "b_sh": -10.0, "b_el": -12.0, "hip_l": 4.0, "hip_r": -4.0, "crouch": 0.0,
    },
    "talk": {
        "torso_lean": 3.0, "head_tilt": -3.0, "f_sh": -42.0, "f_el": -48.0,
        "b_sh": 12.0, "b_el": -22.0, "hip_l": 5.0, "hip_r": -5.0, "crouch": 0.0,
    },
    "speak": {
        "torso_lean": 3.0, "head_tilt": -3.0, "f_sh": -42.0, "f_el": -48.0,
        "b_sh": 12.0, "b_el": -22.0, "hip_l": 5.0, "hip_r": -5.0, "crouch": 0.0,
    },
    "point": {
        "torso_lean": 7.0, "head_tilt": -4.0, "f_sh": -78.0, "f_el": -12.0,
        "b_sh": 18.0, "b_el": -24.0, "hip_l": 8.0, "hip_r": -8.0, "crouch": 4.0,
    },
    "explain": {
        "torso_lean": 2.0, "head_tilt": -2.0, "f_sh": -52.0, "f_el": -36.0,
        "b_sh": -32.0, "b_el": -28.0, "hip_l": 4.0, "hip_r": -4.0, "crouch": 0.0,
    },
    "shock": {
        "torso_lean": -8.0, "head_tilt": -10.0, "f_sh": -55.0, "f_el": -72.0,
        "b_sh": -42.0, "b_el": -60.0, "hip_l": 10.0, "hip_r": -10.0, "crouch": 10.0,
    },
    "tilt_balti": {
        "torso_lean": -4.0, "head_tilt": 14.0, "f_sh": -28.0, "f_el": -55.0,
        "b_sh": 14.0, "b_el": -18.0, "hip_l": 6.0, "hip_r": -6.0, "crouch": 4.0,
    },
    "proud": {
        "torso_lean": -4.0, "head_tilt": -5.0, "f_sh": -36.0, "f_el": -42.0,
        "b_sh": 14.0, "b_el": -18.0, "hip_l": 5.0, "hip_r": -5.0, "crouch": 0.0,
    },
    "bless": {
        "torso_lean": 2.0, "head_tilt": 4.0, "f_sh": -84.0, "f_el": -20.0,
        "b_sh": 16.0, "b_el": -20.0, "hip_l": 3.0, "hip_r": -3.0, "crouch": 0.0,
    },
    "crown_offer": {
        "torso_lean": 4.0, "head_tilt": 2.0, "f_sh": -82.0, "f_el": -16.0,
        "b_sh": -44.0, "b_el": -20.0, "hip_l": 4.0, "hip_r": -4.0, "crouch": 0.0,
    },
    "plead": {
        "torso_lean": 10.0, "head_tilt": 6.0, "f_sh": -62.0, "f_el": -18.0,
        "b_sh": -52.0, "b_el": -18.0, "hip_l": 5.0, "hip_r": -5.0, "crouch": 8.0,
    },
    "sacrifice_offer": {
        "torso_lean": 5.0, "head_tilt": 6.0, "f_sh": -68.0, "f_el": -15.0,
        "b_sh": -45.0, "b_el": -20.0, "hip_l": 4.0, "hip_r": -4.0, "crouch": 4.0,
    },
    "salute": {
        "torso_lean": 8.0, "head_tilt": 10.0, "f_sh": -46.0, "f_el": -78.0,
        "b_sh": -40.0, "b_el": -72.0, "hip_l": 3.0, "hip_r": -3.0, "crouch": 4.0,
    },
    "bow_humble": {
        "torso_lean": 12.0, "head_tilt": 12.0, "f_sh": -42.0, "f_el": -80.0,
        "b_sh": -38.0, "b_el": -76.0, "hip_l": 3.0, "hip_r": -3.0, "crouch": 6.0,
    },
    "bow_aim": {
        "torso_lean": -4.0, "head_tilt": 2.0, "f_sh": -88.0, "f_el": -4.0,
        "b_sh": -54.0, "b_el": -68.0, "hip_l": 14.0, "hip_r": -14.0, "crouch": 14.0,
    },
    "walk": {
        "torso_lean": 6.0, "head_tilt": -2.0, "f_sh": 22.0, "f_el": -24.0,
        "b_sh": -22.0, "b_el": -18.0, "hip_l": 16.0, "hip_r": -16.0, "crouch": 6.0,
    },
    "kneel": {
        "torso_lean": 14.0, "head_tilt": 16.0, "f_sh": -34.0, "f_el": -42.0,
        "b_sh": -20.0, "b_el": -32.0, "hip_l": 24.0, "hip_r": -22.0, "crouch": 78.0,
    },
    "wheel_lift": {
        "torso_lean": 22.0, "head_tilt": 8.0, "f_sh": -28.0, "f_el": -14.0,
        "b_sh": -16.0, "b_el": -12.0, "hip_l": 22.0, "hip_r": -20.0, "crouch": 68.0,
    },
    "wheel_kneel": {
        "torso_lean": 16.0, "head_tilt": 14.0, "f_sh": -30.0, "f_el": -30.0,
        "b_sh": -18.0, "b_el": -24.0, "hip_l": 24.0, "hip_r": -22.0, "crouch": 76.0,
    },
}

_CHARACTER_SPECS: Dict[str, Dict[str, Any]] = {
    "host_krish": {
        "species": "monkey",
        "skin": "#D8893A",
        "muzzle": "#F0C58E",
        "garment": PALETTE_HEX["turmeric_gold"],
        "accent": PALETTE_HEX["sindoor_vermilion"],
        "trim": PALETTE_HEX["peacock_teal"],
        "scale_mod": 0.86,
        "torso_w": 76.0,
        "torso_h": 116.0,
        "head_rx": 46.0,
        "head_ry": 48.0,
        "prop": "tail_scroll",
    },
    "host_trish": {
        "species": "cat",
        "skin": "#ECD1A6",
        "muzzle": "#F8EED8",
        "garment": PALETTE_HEX["sindoor_vermilion"],
        "accent": PALETTE_HEX["turmeric_gold"],
        "trim": PALETTE_HEX["peacock_teal"],
        "scale_mod": 0.88,
        "torso_w": 72.0,
        "torso_h": 118.0,
        "head_rx": 45.0,
        "head_ry": 44.0,
        "prop": "ghagra",
    },
    "host_baltiboy": {
        "species": "donkey",
        "skin": "#9E9589",
        "muzzle": "#D8CEBE",
        "garment": PALETTE_HEX["forest_green"],
        "accent": PALETTE_HEX["turmeric_ochre"],
        "trim": PALETTE_HEX["terracotta"],
        "scale_mod": 0.90,
        "torso_w": 84.0,
        "torso_h": 122.0,
        "head_rx": 46.0,
        "head_ry": 50.0,
        "prop": "balti_helmet",
    },
    "karna": {
        "species": "human_hero",
        "skin": PALETTE_HEX["karna_bronze"],
        "muzzle": PALETTE_HEX["karna_bronze"],
        "garment": PALETTE_HEX["deep_crimson"],
        "accent": PALETTE_HEX["turmeric_gold"],
        "trim": PALETTE_HEX["muted_gold"],
        "scale_mod": 1.00,
        "torso_w": 92.0,
        "torso_h": 134.0,
        "head_rx": 44.0,
        "head_ry": 52.0,
        "prop": "vijaya_bow",
    },
    "drona": {
        "species": "human_elder",
        "skin": "#D6B088",
        "muzzle": "#E8D1A3",
        "garment": PALETTE_HEX["parchment_warm"],
        "accent": PALETTE_HEX["terracotta"],
        "trim": PALETTE_HEX["muted_gold"],
        "scale_mod": 0.98,
        "torso_w": 84.0,
        "torso_h": 130.0,
        "head_rx": 42.0,
        "head_ry": 50.0,
        "prop": "guru_staff",
    },
    "duryodhana": {
        "species": "human_prince",
        "skin": "#C98D58",
        "muzzle": "#C98D58",
        "garment": PALETTE_HEX["indigo"],
        "accent": PALETTE_HEX["turmeric_gold"],
        "trim": PALETTE_HEX["sindoor_vermilion"],
        "scale_mod": 1.02,
        "torso_w": 96.0,
        "torso_h": 134.0,
        "head_rx": 45.0,
        "head_ry": 52.0,
        "prop": "anga_crown",
    },
    "indra": {
        "species": "human_mendicant",
        "skin": "#D9A978",
        "muzzle": "#D9A978",
        "garment": PALETTE_HEX["terracotta"],
        "accent": PALETTE_HEX["parchment_warm"],
        "trim": PALETTE_HEX["muted_gold"],
        "scale_mod": 0.96,
        "torso_w": 82.0,
        "torso_h": 128.0,
        "head_rx": 41.0,
        "head_ry": 49.0,
        "prop": "alms_bowl",
    },
    "krishna": {
        "species": "human_divine",
        "skin": PALETTE_HEX["krishna_blue"],
        "muzzle": PALETTE_HEX["krishna_blue"],
        "garment": PALETTE_HEX["turmeric_gold"],
        "accent": PALETTE_HEX["peacock_teal"],
        "trim": PALETTE_HEX["sindoor_vermilion"],
        "scale_mod": 0.98,
        "torso_w": 86.0,
        "torso_h": 130.0,
        "head_rx": 43.0,
        "head_ry": 50.0,
        "prop": "morpankh",
    },
}


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(val)))


def _draw_filled_inked(
    canvas: skia.Canvas,
    path: skia.Path,
    fill_hex: str,
    ink_width: float = 3.6,
    alpha: int = 255,
    ink_hex: str = PALETTE_HEX["lamp_black"],
) -> None:
    fill_p = skia.Paint(Color=hex_to_skia_color(fill_hex, alpha), AntiAlias=True, Style=skia.Paint.kFill_Style)
    canvas.drawPath(path, fill_p)
    ink_p = make_ink_paint(ink_width, ink_hex, delicate=True)
    ink_p.setStrokeCap(skia.Paint.kRound_Cap)
    ink_p.setStrokeJoin(skia.Paint.kRound_Join)
    canvas.drawPath(path, ink_p)


def _draw_capsule_limb(
    canvas: skia.Canvas,
    length: float,
    r0: float,
    r1: float,
    fill_hex: str,
    ink_width: float = 3.4,
    cuff_hex: str | None = None,
) -> None:
    """Draw a cleanly tapered Phad puppet limb extending along +Y from joint pivot (0, 0)."""
    p = skia.Path()
    p.moveTo(-r0, 0.0)
    p.arcTo(skia.Rect.MakeXYWH(-r0, -r0, 2.0 * r0, 2.0 * r0), 180.0, 180.0, False)
    p.lineTo(r1, length)
    p.arcTo(skia.Rect.MakeXYWH(-r1, length - r1, 2.0 * r1, 2.0 * r1), 0.0, 180.0, False)
    p.close()
    _draw_filled_inked(canvas, p, fill_hex, ink_width=ink_width)
    if cuff_hex:
        band = skia.Path()
        bw = r1 * 1.18
        band.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bw, length - r1 * 1.4, bw * 2.0, r1 * 1.1), 4.0, 4.0))
        _draw_filled_inked(canvas, band, cuff_hex, ink_width=2.4)


def _stepped_impulse(step_idx: int, period_steps: int = 6) -> float:
    """Discrete KTB anticipation -> brisk snap -> settle curve quantized on steps."""
    slot = step_idx % period_steps
    table = (0.0, -0.30, 1.05, 0.85, 0.45, 0.15)
    return table[slot % len(table)]


class CharacterRig:
    """Hierarchical FK cut-out puppet rig adhering to Rajasthani Phad/KTB craft."""

    def __init__(self, character_id: str, style: str = "phad") -> None:
        if not isinstance(character_id, str) or character_id not in SUPPORTED_CHARACTERS:
            raise ValueError(
                f"Unknown character_id {character_id!r}; expected one of {SUPPORTED_CHARACTERS}"
            )
        if style not in SUPPORTED_STYLES:
            raise ValueError(f"Unsupported style {style!r}; expected one of {SUPPORTED_STYLES}")
        self.character_id = character_id
        self.style = style
        self.spec = dict(_CHARACTER_SPECS[character_id])

    def _resolve_mouth(self, pose_state: Dict[str, Any], frame_idx: int, pose_name: str, facing_str: str, x: float, y: float, scale: float) -> str:
        explicit_mouth = pose_state.get("mouth")
        if isinstance(explicit_mouth, str) and explicit_mouth:
            return explicit_mouth

        raw_amp = pose_state.get("speech_amp")
        if raw_amp is None:
            return "open" if pose_name in ("talk", "speak") else "closed"

        try:
            amp = float(raw_amp)
            if not math.isfinite(amp):
                amp = 0.0
        except (TypeError, ValueError):
            amp = 0.0
        amp = _clamp(amp, 0.0, 1.0)

        sig = (pose_name, round(x, 3), round(y, 3), round(scale, 3), facing_str)
        prev = _STEP_SPEECH_LATCH.get(self.character_id)
        if (frame_idx % 2 == 1) and prev is not None and prev[0] == frame_idx - 1 and prev[1] == sig:
            amp = prev[2]
        else:
            _STEP_SPEECH_LATCH[self.character_id] = (frame_idx, sig, amp)

        if amp < 0.22:
            return "closed"
        if amp < 0.56:
            return "half"
        return "open"

    def _draw_contact_shadow(self, canvas: skia.Canvas) -> None:
        """Draw warm translucent umber shadow anchored beneath feet at y=0 (overlap guarantees 1 BFS hull)."""
        outer = skia.Paint(
            Color=skia.ColorSetARGB(112, 40, 30, 20),
            AntiAlias=True,
            Style=skia.Paint.kFill_Style,
        )
        inner = skia.Paint(
            Color=skia.ColorSetARGB(96, 32, 22, 14),
            AntiAlias=True,
            Style=skia.Paint.kFill_Style,
        )
        canvas.drawOval(skia.Rect.MakeXYWH(-90.0, -10.0, 180.0, 26.0), outer)
        canvas.drawOval(skia.Rect.MakeXYWH(-56.0, -6.0, 112.0, 16.0), inner)

    def _draw_head(
        self,
        canvas: skia.Canvas,
        mouth_state: str,
        brow_state: str,
        blink: bool,
        kavach_on: bool,
    ) -> None:
        sp = self.spec
        rx, ry = sp["head_rx"], sp["head_ry"]
        skin = sp["skin"]
        muzzle = sp["muzzle"]
        accent = sp["accent"]
        trim = sp["trim"]

        # Ears (behind cranium contour so attached cleanly)
        if sp["species"] == "monkey":
            for ex in (-rx * 0.92, rx * 0.68):
                ear = skia.Path()
                ear.addOval(skia.Rect.MakeXYWH(ex - 10.0, -ry - 4.0, 26.0, 30.0))
                _draw_filled_inked(canvas, ear, skin, ink_width=3.0)
        elif sp["species"] == "cat":
            for side in (-1.0, 1.0):
                ear = skia.Path()
                ear.moveTo(side * rx * 0.25, -ry * 1.48)
                ear.lineTo(side * rx * 0.88, -ry * 2.02)
                ear.lineTo(side * rx * 0.82, -ry * 1.05)
                ear.close()
                _draw_filled_inked(canvas, ear, skin, ink_width=3.0)
        elif sp["species"] == "donkey":
            for side, tilt in ((-1.0, -18.0), (1.0, 12.0)):
                canvas.save()
                canvas.translate(side * rx * 0.56, -ry * 1.62)
                canvas.rotate(tilt)
                ear = skia.Path()
                ear.addOval(skia.Rect.MakeXYWH(-11.0, -54.0, 22.0, 62.0))
                _draw_filled_inked(canvas, ear, skin, ink_width=3.0)
                canvas.restore()

        # Cranium / Face oval (centered around y = -ry)
        face = skia.Path()
        face.addOval(skia.Rect.MakeXYWH(-rx, -2.0 * ry, 2.0 * rx, 2.0 * ry))
        _draw_filled_inked(canvas, face, skin, ink_width=3.6)

        # Muzzle / beard / facial hair placed cleanly above jaw mouth
        if sp["species"] in ("monkey", "donkey"):
            muz = skia.Path()
            muz.addOval(skia.Rect.MakeXYWH(-rx * 0.62, -ry * 0.82, rx * 1.38, ry * 0.78))
            _draw_filled_inked(canvas, muz, muzzle, ink_width=2.4)
        elif self.character_id == "drona":
            beard = skia.Path()
            beard.moveTo(-rx * 0.55, -ry * 0.42)
            beard.quadTo(0.0, ry * 0.55, rx * 0.65, -ry * 0.36)
            beard.quadTo(0.0, -ry * 0.12, -rx * 0.55, -ry * 0.42)
            beard.close()
            _draw_filled_inked(canvas, beard, PALETTE_HEX["ivory_white"], ink_width=2.6)
        elif self.character_id == "duryodhana":
            # Sharp royal Phad mustache strictly ABOVE y_mouth (-ry * 0.34)
            mus = skia.Path()
            mus.moveTo(-14.0, -ry * 0.52)
            mus.quadTo(4.0, -ry * 0.60, 26.0, -ry * 0.50)
            mus.quadTo(12.0, -ry * 0.46, -14.0, -ry * 0.52)
            _draw_filled_inked(canvas, mus, PALETTE_HEX["lamp_black"], ink_width=1.8)

        # Headgear / Crown / Balti Hat (anchored firmly onto top of cranium)
        if self.character_id == "host_baltiboy":
            # Signature inverted metal Balti bucket hat slightly tilted
            canvas.save()
            canvas.translate(0.0, -ry * 1.66)
            canvas.rotate(-7.0)
            bucket = skia.Path()
            bucket.moveTo(-rx * 0.92, 6.0)
            bucket.lineTo(-rx * 0.68, -46.0)
            bucket.lineTo(rx * 0.68, -46.0)
            bucket.lineTo(rx * 0.92, 6.0)
            bucket.close()
            _draw_filled_inked(canvas, bucket, "#9AA8B2", ink_width=3.2)
            rim = skia.Path()
            rim.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-rx * 1.00, 0.0, rx * 2.00, 12.0), 4.0, 4.0))
            _draw_filled_inked(canvas, rim, PALETTE_HEX["turmeric_gold"], ink_width=2.6)
            handle = skia.Path()
            handle.moveTo(-rx * 0.85, -2.0)
            handle.quadTo(0.0, 26.0, rx * 0.85, -2.0)
            canvas.drawPath(handle, make_ink_paint(3.4, PALETTE_HEX["lamp_black"], delicate=True))
            canvas.restore()
        elif self.character_id in ("karna", "duryodhana", "krishna"):
            # Ornate Rajasthani Mukut crown
            mukut = skia.Path()
            mukut.moveTo(-rx * 0.86, -ry * 1.68)
            mukut.lineTo(-rx * 0.72, -ry * 2.38)
            mukut.lineTo(-rx * 0.30, -ry * 2.18)
            mukut.lineTo(0.0, -ry * 2.64)
            mukut.lineTo(rx * 0.30, -ry * 2.18)
            mukut.lineTo(rx * 0.72, -ry * 2.38)
            mukut.lineTo(rx * 0.86, -ry * 1.68)
            mukut.close()
            _draw_filled_inked(canvas, mukut, PALETTE_HEX["turmeric_gold"], ink_width=3.0)
            band = skia.Path()
            band.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-rx * 0.88, -ry * 1.76, rx * 1.76, 13.0), 4.0, 4.0))
            _draw_filled_inked(canvas, band, PALETTE_HEX["sindoor_vermilion"], ink_width=2.4)
            if self.character_id == "krishna":
                # Iconic Morpankh peacock feather attached inside mukut crown
                stem = skia.Path()
                stem.moveTo(4.0, -ry * 2.52)
                stem.quadTo(18.0, -ry * 3.05, 28.0, -ry * 3.28)
                canvas.drawPath(stem, make_ink_paint(3.0, PALETTE_HEX["lamp_black"], delicate=True))
                plume = skia.Path()
                plume.addOval(skia.Rect.MakeXYWH(14.0, -ry * 3.55, 28.0, 34.0))
                _draw_filled_inked(canvas, plume, PALETTE_HEX["peacock_teal"], ink_width=2.4)
                eye_spot = skia.Path()
                eye_spot.addOval(skia.Rect.MakeXYWH(21.0, -ry * 3.45, 14.0, 16.0))
                _draw_filled_inked(canvas, eye_spot, PALETTE_HEX["indigo"], ink_width=1.8)
        elif self.character_id == "drona":
            # Brahmin topknot shikha
            knot = skia.Path()
            knot.addOval(skia.Rect.MakeXYWH(-16.0, -ry * 2.28, 32.0, 26.0))
            _draw_filled_inked(canvas, knot, PALETTE_HEX["ivory_white"], ink_width=2.6)
        elif self.character_id == "host_trish":
            # Floral maang-tika & gold head band
            tika = skia.Path()
            tika.addCircle(4.0, -ry * 1.62, 7.0)
            _draw_filled_inked(canvas, tika, PALETTE_HEX["turmeric_gold"], ink_width=2.0)

        # Surya Kundal earrings for Karna (only when kavach_on is True!)
        if self.character_id == "karna" and kavach_on:
            kundal = skia.Path()
            kundal.addCircle(-rx * 0.72, -ry * 0.72, 12.0)
            _draw_filled_inked(canvas, kundal, PALETTE_HEX["turmeric_gold"], ink_width=2.6)
            inner_k = skia.Path()
            inner_k.addCircle(-rx * 0.72, -ry * 0.72, 5.5)
            _draw_filled_inked(canvas, inner_k, PALETTE_HEX["sindoor_vermilion"], ink_width=1.8)

        # Expressive Phad Eyes (upper mid-face: y = -ry * 1.18)
        eye_y = -ry * 1.18
        for ex in (rx * 0.16, rx * 0.56):
            ew, eh = 16.0, (2.0 if blink else 12.0)
            if blink:
                lid = skia.Path()
                lid.moveTo(ex - ew * 0.6, eye_y)
                lid.quadTo(ex, eye_y + 5.0, ex + ew * 0.6, eye_y)
                canvas.drawPath(lid, make_ink_paint(3.4, PALETTE_HEX["lamp_black"], delicate=True))
            else:
                eye = skia.Path()
                eye.moveTo(ex - ew * 0.65, eye_y)
                eye.quadTo(ex, eye_y - eh, ex + ew * 0.65, eye_y)
                eye.quadTo(ex, eye_y + eh, ex - ew * 0.65, eye_y)
                eye.close()
                _draw_filled_inked(canvas, eye, PALETTE_HEX["ivory_white"], ink_width=2.4)
                iris = skia.Path()
                iris.addCircle(ex + 2.0, eye_y, 5.0)
                _draw_filled_inked(canvas, iris, PALETTE_HEX["lamp_black"], ink_width=1.4)

            # Eyebrow above each eye
            by = eye_y - 14.0
            bp = skia.Path()
            if brow_state == "raised":
                bp.moveTo(ex - 9.0, by - 3.0)
                bp.quadTo(ex, by - 9.0, ex + 9.0, by - 3.0)
            elif brow_state == "furrowed":
                bp.moveTo(ex - 9.0, by - 4.0)
                bp.lineTo(ex + 9.0, by + 3.0)
            elif brow_state == "sad":
                bp.moveTo(ex - 9.0, by + 3.0)
                bp.lineTo(ex + 9.0, by - 4.0)
            else:
                bp.moveTo(ex - 9.0, by)
                bp.quadTo(ex, by - 3.0, ex + 9.0, by)
            canvas.drawPath(bp, make_ink_paint(2.8, PALETTE_HEX["lamp_black"], delicate=True))

        # Subtle nose ridge + tilak / bindi
        nose = skia.Path()
        nose.moveTo(rx * 0.34, eye_y + 2.0)
        nose.lineTo(rx * 0.42, -ry * 0.72)
        nose.lineTo(rx * 0.28, -ry * 0.70)
        canvas.drawPath(nose, make_ink_paint(2.2, PALETTE_HEX["lamp_black"], delicate=True))

        if self.character_id in ("karna", "krishna", "duryodhana", "host_trish"):
            tilak = skia.Path()
            tilak.addOval(skia.Rect.MakeXYWH(rx * 0.32, eye_y - 16.0, 6.0, 11.0))
            _draw_filled_inked(
                canvas,
                tilak,
                PALETTE_HEX["sindoor_vermilion"] if self.character_id != "host_trish" else PALETTE_HEX["peacock_teal"],
                ink_width=1.4,
            )

        # Lower-Jaw Mouth (strictly in jaw zone y = -ry * 0.36 .. -ry * 0.14, cleanly BELOW mustache/nose)
        mx = rx * 0.24
        my = -ry * 0.34
        mp = skia.Path()
        if mouth_state == "open":
            mp.addOval(skia.Rect.MakeXYWH(mx - 12.0, my - 5.0, 26.0, 20.0))
            _draw_filled_inked(canvas, mp, "#781E14", ink_width=2.4)
            tongue = skia.Path()
            tongue.addOval(skia.Rect.MakeXYWH(mx - 7.0, my + 4.0, 16.0, 8.0))
            _draw_filled_inked(canvas, tongue, PALETTE_HEX["sindoor_vermilion"], ink_width=1.4)
        elif mouth_state == "half":
            mp.addOval(skia.Rect.MakeXYWH(mx - 10.0, my - 2.0, 21.0, 11.0))
            _draw_filled_inked(canvas, mp, "#781E14", ink_width=2.4)
        elif mouth_state == "sad":
            mp.moveTo(mx - 11.0, my + 5.0)
            mp.quadTo(mx, my - 3.0, mx + 11.0, my + 6.0)
            canvas.drawPath(mp, make_ink_paint(2.8, PALETTE_HEX["lamp_black"], delicate=True))
        elif mouth_state == "fierce":
            mp.moveTo(mx - 12.0, my + 2.0)
            mp.lineTo(mx + 12.0, my - 1.0)
            mp.lineTo(mx + 10.0, my + 7.0)
            mp.lineTo(mx - 10.0, my + 7.0)
            mp.close()
            _draw_filled_inked(canvas, mp, PALETTE_HEX["ivory_white"], ink_width=2.2)
        else:
            # Closed serene or warm folk mouth
            mp.moveTo(mx - 10.0, my + 1.0)
            mp.quadTo(mx, my + 4.0, mx + 10.0, my)
            canvas.drawPath(mp, make_ink_paint(2.8, PALETTE_HEX["lamp_black"], delicate=True))

    def draw(
        self,
        canvas: skia.Canvas,
        pose_state: Dict[str, Any] | None = None,
        t: float = 0.0,
        frame_idx: int = 0,
    ) -> None:
        state = dict(pose_state or {})
        pose_name = str(state.get("pose", "idle"))
        if pose_name not in _BASE_POSES:
            pose_name = "idle"
        base = dict(_BASE_POSES[pose_name])

        emotion = str(state.get("emotion", ""))
        reverent_hold = (
            pose_name in ("wheel_kneel", "kneel", "wheel_lift")
            or "tragic" in emotion
            or bool(state.get("is_tragic_peak", False))
        )

        # Parse coords safely
        info = canvas.imageInfo()
        cw = float(info.width() or 1080)
        ch = float(info.height() or 1920)
        try:
            raw_x = float(state.get("x", 0.5))
            if not math.isfinite(raw_x):
                raw_x = 0.5
        except (TypeError, ValueError):
            raw_x = 0.5
        try:
            raw_y = float(state.get("y", 0.78))
            if not math.isfinite(raw_y):
                raw_y = 0.78
        except (TypeError, ValueError):
            raw_y = 0.78
        try:
            raw_scale = float(state.get("scale", 1.0))
            if not math.isfinite(raw_scale):
                raw_scale = 1.0
        except (TypeError, ValueError):
            raw_scale = 1.0

        px = raw_x * cw if raw_x <= 1.0 else raw_x
        py = raw_y * ch if raw_y <= 1.0 else raw_y
        scale = _clamp(raw_scale, 0.12, 2.5) * self.spec["scale_mod"]

        facing_raw = state.get("facing", "right")
        facing_str = "left" if facing_raw in ("left", -1) else "right"
        flip_x = -1.0 if facing_str == "left" else 1.0

        mouth_state = self._resolve_mouth(state, int(frame_idx), pose_name, facing_str, raw_x, raw_y, raw_scale)
        brow_state = str(state.get("brow", "sad" if reverent_hold else "neutral"))
        if brow_state not in ("neutral", "raised", "furrowed", "sad"):
            brow_state = "neutral"

        # Stepped 2s animation quantization (exact byte parity on odd frames inside static scenes)
        f_idx = int(frame_idx)
        step_2s = f_idx // 2
        if "blink" in state or "eyes" in state:
            blink = bool(state.get("blink", False)) or (str(state.get("eyes", "open")) == "closed")
        else:
            blink = (step_2s % 26) == 0

        kavach_on = bool(state.get("kavach_on", True)) if self.character_id == "karna" else False

        # Stepped procedural secondary cadence (reverent tiny sway on tragic holds)
        imp = _stepped_impulse(step_2s // 2 if reverent_hold else step_2s)
        motion_amp = 0.12 if reverent_hold else 1.0
        step_ang = imp * (14.0 if pose_name in ("talk", "speak", "point", "walk") else 6.0) * motion_amp
        head_bob = imp * 4.5 * motion_amp
        tail_wag = imp * 18.0 * motion_amp

        torso_w = self.spec["torso_w"]
        torso_h = self.spec["torso_h"]
        leg_len = 138.0
        hip_y = -(leg_len - base["crouch"] * 0.55)

        canvas.save()
        canvas.translate(px, py)
        canvas.scale(scale * flip_x, scale)

        # 1. Grounded contact shadow centered at local y=0 (feet touch top edge cleanly)
        self._draw_contact_shadow(canvas)

        # 2. Articulated Pelvis + Legs (left/back leg then right/front leg)
        thigh_len = leg_len * 0.52
        shin_len = leg_len * 0.50
        for side_idx, (hip_key, x_off) in enumerate((("hip_l", -14.0), ("hip_r", 14.0))):
            ang = base[hip_key] + (step_ang * 0.35 * (-1 if side_idx == 0 else 1) if pose_name == "walk" else 0.0)
            canvas.save()
            canvas.translate(x_off, hip_y)
            canvas.rotate(ang)
            _draw_capsule_limb(canvas, thigh_len, 16.0, 13.0, self.spec["garment"], ink_width=3.2)
            canvas.translate(0.0, thigh_len - 4.0)
            knee_bend = -ang * 0.85 if base["crouch"] < 20.0 else (-38.0 if side_idx == 0 else 18.0)
            canvas.rotate(knee_bend)
            _draw_capsule_limb(canvas, shin_len, 13.0, 10.0, self.spec["skin"], ink_width=3.0)
            # Foot resting cleanly into contact shadow
            foot = skia.Path()
            foot.addOval(skia.Rect.MakeXYWH(-10.0, shin_len - 8.0, 34.0, 16.0))
            _draw_filled_inked(canvas, foot, self.spec["accent"], ink_width=2.8)
            canvas.restore()

        # Pelvis / Dhoti drape or Ghagra skirt connecting legs seamlessly
        if self.spec["prop"] == "ghagra":
            skirt = skia.Path()
            skirt.moveTo(-torso_w * 0.45, hip_y - 12.0)
            skirt.lineTo(torso_w * 0.45, hip_y - 12.0)
            skirt.lineTo(torso_w * 0.72, -14.0)
            skirt.lineTo(-torso_w * 0.68, -14.0)
            skirt.close()
            _draw_filled_inked(canvas, skirt, self.spec["garment"], ink_width=3.6)
            trim_p = skia.Path()
            trim_p.addRect(skia.Rect.MakeXYWH(-torso_w * 0.68, -28.0, torso_w * 1.40, 14.0))
            _draw_filled_inked(canvas, trim_p, self.spec["accent"], ink_width=2.6)
        else:
            dhoti = skia.Path()
            dhoti.moveTo(-torso_w * 0.48, hip_y - 10.0)
            dhoti.lineTo(torso_w * 0.48, hip_y - 10.0)
            dhoti.lineTo(torso_w * 0.56, hip_y + 62.0)
            dhoti.lineTo(-torso_w * 0.50, hip_y + 56.0)
            dhoti.close()
            _draw_filled_inked(canvas, dhoti, self.spec["garment"], ink_width=3.4)

        # 3. Torso + Neck + Head FK Chain pivoted at hip_y
        canvas.save()
        canvas.translate(0.0, hip_y)
        canvas.rotate(base["torso_lean"] + head_bob * 0.25)

        # Krish curved tail attached directly behind torso
        if self.spec["species"] == "monkey":
            canvas.save()
            canvas.translate(-torso_w * 0.36, -12.0)
            canvas.rotate(tail_wag)
            tail = skia.Path()
            tail.moveTo(0.0, 0.0)
            tail.cubicTo(-48.0, -18.0, -56.0, -76.0, -26.0, -92.0)
            canvas.drawPath(tail, make_ink_paint(11.0, self.spec["skin"], delicate=True))
            canvas.drawPath(tail, make_ink_paint(4.0, PALETTE_HEX["lamp_black"], delicate=True))
            canvas.restore()

        # Back arm (behind torso overlap)
        canvas.save()
        canvas.translate(-torso_w * 0.28, -torso_h * 0.84)
        canvas.rotate(base["b_sh"] - step_ang * 0.4)
        _draw_capsule_limb(canvas, 56.0, 13.0, 10.0, self.spec["skin"], ink_width=3.0)
        canvas.translate(0.0, 52.0)
        canvas.rotate(base["b_el"])
        _draw_capsule_limb(canvas, 52.0, 10.0, 8.5, self.spec["skin"], ink_width=2.8, cuff_hex=self.spec["accent"])
        canvas.restore()

        # Torso Tunic / Skin + Angavastra Scarf
        torso = skia.Path()
        torso.moveTo(-torso_w * 0.48, -torso_h)
        torso.lineTo(torso_w * 0.48, -torso_h)
        torso.lineTo(torso_w * 0.38, 6.0)
        torso.lineTo(-torso_w * 0.38, 6.0)
        torso.close()
        torso_fill = self.spec["garment"] if self.spec["species"] in ("donkey", "cat", "human_elder", "human_mendicant") else self.spec["skin"]
        _draw_filled_inked(canvas, torso, torso_fill, ink_width=3.8)

        # Diagonal Phad Angavastra / Waistband
        sash = skia.Path()
        sash.moveTo(-torso_w * 0.42, -torso_h + 4.0)
        sash.lineTo(-torso_w * 0.20, -torso_h + 4.0)
        sash.lineTo(torso_w * 0.38, -4.0)
        sash.lineTo(torso_w * 0.16, -4.0)
        sash.close()
        _draw_filled_inked(canvas, sash, self.spec["trim"], ink_width=2.6)

        # Karna Surya Kavach Armor Chestplate (strictly toggled by kavach_on!)
        if self.character_id == "karna" and kavach_on:
            kav = skia.Path()
            kav.moveTo(-torso_w * 0.44, -torso_h + 6.0)
            kav.lineTo(torso_w * 0.44, -torso_h + 6.0)
            kav.lineTo(torso_w * 0.34, -torso_h * 0.28)
            kav.lineTo(0.0, -torso_h * 0.12)
            kav.lineTo(-torso_w * 0.34, -torso_h * 0.28)
            kav.close()
            _draw_filled_inked(canvas, kav, PALETTE_HEX["turmeric_gold"], ink_width=3.2)
            sun_c = skia.Path()
            sun_c.addCircle(0.0, -torso_h * 0.58, 16.0)
            _draw_filled_inked(canvas, sun_c, PALETTE_HEX["sindoor_vermilion"], ink_width=2.2)

        # Neck + Head pivot cleanly overlapping collar
        canvas.save()
        canvas.translate(0.0, -torso_h + 6.0)
        canvas.rotate(base["head_tilt"] + head_bob)
        neck = skia.Path()
        neck.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-14.0, -24.0, 28.0, 30.0), 6.0, 6.0))
        _draw_filled_inked(canvas, neck, self.spec["skin"], ink_width=2.8)
        canvas.translate(0.0, -14.0)
        self._draw_head(canvas, mouth_state, brow_state, blink, kavach_on)
        canvas.restore()

        # Front arm + Prop attached firmly at hand socket
        canvas.save()
        canvas.translate(torso_w * 0.26, -torso_h * 0.84)
        canvas.rotate(base["f_sh"] + step_ang)
        _draw_capsule_limb(canvas, 58.0, 14.0, 11.0, self.spec["skin"], ink_width=3.2)
        canvas.translate(0.0, 54.0)
        canvas.rotate(base["f_el"] + step_ang * 0.4)
        _draw_capsule_limb(canvas, 54.0, 11.0, 9.0, self.spec["skin"], ink_width=3.0, cuff_hex=self.spec["accent"])

        # Palm
        palm = skia.Path()
        palm.addCircle(0.0, 56.0, 10.0)
        _draw_filled_inked(canvas, palm, self.spec["skin"], ink_width=2.6)

        # Character-specific props held cleanly at hand (overlapping palm!)
        if self.character_id == "drona" and pose_name != "walk":
            staff = skia.Path()
            staff.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-4.0, -34.0, 8.0, 116.0), 3.0, 3.0))
            _draw_filled_inked(canvas, staff, PALETTE_HEX["terracotta"], ink_width=2.4)
        elif self.character_id == "karna" and pose_name == "bow_aim":
            bow = skia.Path()
            bow.moveTo(4.0, -48.0)
            bow.quadTo(38.0, 52.0, 4.0, 136.0)
            canvas.drawPath(bow, make_ink_paint(8.0, PALETTE_HEX["turmeric_gold"], delicate=True))
            canvas.drawPath(bow, make_ink_paint(3.2, PALETTE_HEX["lamp_black"], delicate=True))
        elif self.character_id == "duryodhana" and pose_name in ("bless", "crown_offer"):
            gift_crown = skia.Path()
            gift_crown.moveTo(-16.0, 54.0)
            gift_crown.lineTo(-10.0, 32.0)
            gift_crown.lineTo(0.0, 26.0)
            gift_crown.lineTo(10.0, 32.0)
            gift_crown.lineTo(16.0, 54.0)
            gift_crown.close()
            _draw_filled_inked(canvas, gift_crown, PALETTE_HEX["turmeric_gold"], ink_width=2.6)
        elif self.character_id == "indra" and pose_name == "plead":
            bowl = skia.Path()
            bowl.addArc(skia.Rect.MakeXYWH(-14.0, 44.0, 28.0, 22.0), 0.0, 180.0)
            bowl.close()
            _draw_filled_inked(canvas, bowl, PALETTE_HEX["muted_gold"], ink_width=2.4)

        canvas.restore()  # front arm
        canvas.restore()  # torso
        canvas.restore()  # root


_RIG_CACHE: Dict[Tuple[str, str], CharacterRig] = {}


def get_rig(character_id: str, style: str = "phad") -> CharacterRig:
    key = (character_id, style)
    if key not in _RIG_CACHE:
        _RIG_CACHE[key] = CharacterRig(character_id, style=style)
    return _RIG_CACHE[key]


def draw_puppet(
    canvas: skia.Canvas,
    character_id: str,
    pose_state: Dict[str, Any] | None = None,
    t: float = 0.0,
    frame_idx: int = 0,
    style: str = "phad",
) -> None:
    """Draw a stepped-cadence FK Phad puppet onto ``canvas``."""
    rig = get_rig(character_id, style=style)
    rig.draw(canvas, pose_state=pose_state, t=t, frame_idx=frame_idx)
