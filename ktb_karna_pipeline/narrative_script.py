"""KTB-style "Karna galat nahi tha" story bible and 12-beat script generator.

Constructs a 45–55s zero-caption narrative anchored by a 3-host Sutradhar
comic trio (Krish, Trish, Baltiboy) who hook curiosity in 0–3s, clarify
systemic injustice, step silent during tragic peaks (`BR-07`), and loop
reverently back to Beat 1.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .schemas import (
    TARGET_DURATION_RANGE,
    TARGET_FPS,
    TARGET_RESOLUTION,
    EmotionalBeat,
    ScriptBible,
    save_script_bible,
    validate_script_bible,
)

DEFAULT_OUTPUT_PATH: Path = Path(__file__).resolve().parent / "work" / "script_beats.json"

# Empirically calibrated against Gemini 2.5 Flash Hindi TTS measurements in workspace:
# ~2.40 words/s energetic Sutradhar banter, ~2.10-2.25 words/s dramatic/tragic delivery.
SPEAKER_WPS: dict[str, float] = {
    "host_krish": 2.55,
    "host_trish": 2.40,
    "host_baltiboy": 2.45,
    "drona": 2.20,
    "duryodhana": 2.25,
    "karna": 2.15,
    "indra": 2.25,
    "krishna": 2.15,
}

KTB_HOSTS: list[dict[str, Any]] = [
    {
        "character_id": "host_krish",
        "name": "Krish",
        "species": "monkey",
        "archetype": "cheeky_wit",
        "prop": "yellow_dhoti",
        "voice_profile": {
            "gemini_voice": "Puck",
            "register": "agile_mischievous_storyteller",
        },
    },
    {
        "character_id": "host_trish",
        "name": "Trish",
        "species": "cat",
        "archetype": "wise_anchor",
        "prop": "traditional_ghagra_blouse",
        "voice_profile": {
            "gemini_voice": "Kore",
            "register": "warm_poised_sutradhar",
        },
    },
    {
        "character_id": "host_baltiboy",
        "name": "Baltiboy",
        "species": "donkey",
        "archetype": "naive_comic_foil",
        "prop": "inverted_metal_balti",
        "voice_profile": {
            "gemini_voice": "Fenrir",
            "register": "earnest_goofy_inquisitor",
        },
    },
]


def _word_count(text: str) -> int:
    return len([tok for tok in text.strip().split() if tok])


def estimate_beat_duration_s(
    beat: dict[str, Any] | EmotionalBeat,
    margin_s: float = 0.0,
) -> float:
    """Estimate spoken + pause duration (seconds) for a single beat."""
    if isinstance(beat, EmotionalBeat):
        speaker = beat.speaker
        hindi_text = beat.hindi_text
        pause_s = beat.target_pause_s
    else:
        speaker = str(beat["speaker"])
        hindi_text = str(beat["hindi_text"])
        pause_s = float(beat["target_pause_s"])

    wps = SPEAKER_WPS.get(speaker, 2.30)
    words = _word_count(hindi_text)
    speech_s = words / wps
    return round(speech_s + pause_s + margin_s, 3)


def estimate_total_duration_s(bible: ScriptBible, margin_s: float = 0.30) -> float:
    """Estimate total episode duration (seconds) across all beats plus lead-in/tail."""
    total = margin_s + sum(estimate_beat_duration_s(b) for b in bible.beats)
    return round(total, 3)


def _build_raw_beats() -> list[dict[str, Any]]:
    return [
        {
            "beat_id": "b01_hook_krish",
            "order": 1,
            "scene_id": "trio_stage",
            "speaker": "host_krish",
            "role": "sutradhar_hook",
            "emotion": "curious_urgent",
            "voice_direction": (
                "Speak in Hindi as Krish, a nimble folk storyteller: bright, brisk, "
                "playfully urgent curiosity hook in the first 3 seconds without shouting."
            ),
            "hindi_text": "रुकिए! क्या सूर्यपुत्र कर्ण सचमुच गलत था?",
            "target_pause_s": 0.15,
            "is_tragic_peak": False,
            "trio_active": True,
            "music_cue": "ektara_dholak_hook",
            "camera_cue": {
                "pan_x0": -0.04,
                "pan_x1": 0.0,
                "zoom0": 1.06,
                "zoom1": 1.0,
            },
            "puppet_actions": [
                {
                    "character": "host_krish",
                    "pose": "point",
                    "facing": "right",
                    "x": 0.24,
                    "y": 0.78,
                    "scale": 0.92,
                    "action": "lean_forward_hook",
                    "mouth": "open",
                    "brow": "raised",
                },
                {
                    "character": "host_trish",
                    "pose": "idle",
                    "facing": "left",
                    "x": 0.50,
                    "y": 0.77,
                    "scale": 0.92,
                    "action": "attentive_listen",
                    "mouth": "closed",
                    "brow": "raised",
                },
                {
                    "character": "host_baltiboy",
                    "pose": "shock",
                    "facing": "left",
                    "x": 0.76,
                    "y": 0.79,
                    "scale": 0.92,
                    "action": "balti_tilt_startle",
                    "mouth": "half",
                    "brow": "raised",
                },
            ],
        },
        {
            "beat_id": "b02_trio_baltiboy",
            "order": 2,
            "scene_id": "trio_stage",
            "speaker": "host_baltiboy",
            "role": "sutradhar_naive_foil",
            "emotion": "earnest_puzzled",
            "voice_direction": (
                "Speak in Hindi as Baltiboy: innocent, warm, slightly goofy folk "
                "wonder, genuinely confused why a great giver would lose."
            ),
            "hindi_text": "अरे कृष! वो तो महादानी था, फिर हारा क्यों?",
            "target_pause_s": 0.18,
            "is_tragic_peak": False,
            "trio_active": True,
            "music_cue": "dholak_ektara_banter",
            "camera_cue": {
                "pan_x0": 0.0,
                "pan_x1": 0.04,
                "zoom0": 1.0,
                "zoom1": 1.02,
            },
            "puppet_actions": [
                {
                    "character": "host_krish",
                    "pose": "idle",
                    "facing": "right",
                    "x": 0.24,
                    "y": 0.78,
                    "scale": 0.92,
                    "action": "watch_baltiboy",
                    "mouth": "closed",
                    "brow": "neutral",
                },
                {
                    "character": "host_trish",
                    "pose": "idle",
                    "facing": "right",
                    "x": 0.50,
                    "y": 0.77,
                    "scale": 0.92,
                    "action": "calm_nod",
                    "mouth": "closed",
                    "brow": "neutral",
                },
                {
                    "character": "host_baltiboy",
                    "pose": "talk",
                    "facing": "left",
                    "x": 0.76,
                    "y": 0.79,
                    "scale": 0.92,
                    "action": "scratch_ear_ask",
                    "mouth": "open",
                    "brow": "raised",
                },
            ],
        },
        {
            "beat_id": "b03_trio_trish_setup",
            "order": 3,
            "scene_id": "trio_stage",
            "speaker": "host_trish",
            "role": "sutradhar_anchor",
            "emotion": "poised_empathetic",
            "voice_direction": (
                "Speak in Hindi as Trish: warm, grounded Sutradhar anchor naming the "
                "systemic injustice calmly before the story scroll opens."
            ),
            "hindi_text": "बाल्टीबॉय, उसकी लड़ाई अर्जुन से नहीं, अन्याय से थी।",
            "target_pause_s": 0.60,
            "is_tragic_peak": False,
            "trio_active": True,
            "music_cue": "bansuri_transition_drop",
            "camera_cue": {
                "pan_x0": 0.04,
                "pan_x1": 0.08,
                "zoom0": 1.02,
                "zoom1": 1.06,
            },
            "puppet_actions": [
                {
                    "character": "host_krish",
                    "pose": "idle",
                    "facing": "right",
                    "x": 0.24,
                    "y": 0.78,
                    "scale": 0.92,
                    "action": "sober_listen",
                    "mouth": "closed",
                    "brow": "sad",
                },
                {
                    "character": "host_trish",
                    "pose": "talk",
                    "facing": "left",
                    "x": 0.50,
                    "y": 0.77,
                    "scale": 0.94,
                    "action": "frame_systemic_injustice",
                    "mouth": "open",
                    "brow": "sad",
                },
                {
                    "character": "host_baltiboy",
                    "pose": "idle",
                    "facing": "left",
                    "x": 0.76,
                    "y": 0.79,
                    "scale": 0.92,
                    "action": "quiet_respectful_tilt",
                    "mouth": "closed",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b04_birth_drona_rej",
            "order": 4,
            "scene_id": "gurukul_rejection",
            "speaker": "host_trish",
            "role": "story_narrator_pillar_1",
            "emotion": "somber_compassionate",
            "voice_direction": (
                "Speak in Hindi as a gentle, deeply empathetic Kathakar narrator: "
                "restrained sorrow over abandonment at birth and caste rejection at the gurukul."
            ),
            "hindi_text": "माँ ने नदी में त्यागा, गुरु ने कुल पूछ ठुकराया।",
            "target_pause_s": 0.18,
            "is_tragic_peak": False,
            "trio_active": False,
            "music_cue": "sarangi_melancholy_drone",
            "camera_cue": {
                "pan_x0": -0.06,
                "pan_x1": 0.02,
                "zoom0": 1.0,
                "zoom1": 1.05,
            },
            "puppet_actions": [
                {
                    "character": "drona",
                    "pose": "idle",
                    "facing": "right",
                    "x": 0.30,
                    "y": 0.77,
                    "scale": 0.95,
                    "action": "stern_gatekeep",
                    "mouth": "closed",
                    "brow": "furrowed",
                },
                {
                    "character": "karna",
                    "pose": "salute",
                    "facing": "left",
                    "x": 0.70,
                    "y": 0.78,
                    "scale": 0.94,
                    "action": "humble_archery_plea",
                    "kavach_on": True,
                    "mouth": "sad",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b05_drona_insult",
            "order": 5,
            "scene_id": "gurukul_rejection",
            "speaker": "drona",
            "role": "antagonist_gatekeeper",
            "emotion": "cold_dismissive",
            "voice_direction": (
                "Speak in Hindi as Guru Drona: severe, aristocratic, unforgiving "
                "authority denying a gifted student solely by birth."
            ),
            "hindi_text": "सूतपुत्र! यह राजकुमारों की भूमि है, तुम्हारी नहीं!",
            "target_pause_s": 0.70,
            "is_tragic_peak": True,
            "trio_active": False,
            "music_cue": "sarangi_sting_silence",
            "camera_cue": {
                "pan_x0": 0.02,
                "pan_x1": 0.08,
                "zoom0": 1.02,
                "zoom1": 1.12,
            },
            "puppet_actions": [
                {
                    "character": "drona",
                    "pose": "point",
                    "facing": "right",
                    "x": 0.30,
                    "y": 0.77,
                    "scale": 0.96,
                    "action": "caste_banish_gesture",
                    "mouth": "fierce",
                    "brow": "furrowed",
                },
                {
                    "character": "karna",
                    "pose": "shock",
                    "facing": "left",
                    "x": 0.70,
                    "y": 0.78,
                    "scale": 0.94,
                    "action": "wounded_recoil",
                    "kavach_on": True,
                    "mouth": "sad",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b06_duryodhana_crown",
            "order": 6,
            "scene_id": "sabha_crown",
            "speaker": "duryodhana",
            "role": "patron_of_dignity",
            "emotion": "warm_defiant",
            "voice_direction": (
                "Speak in Hindi as Duryodhana: resonant, proud, defiant warmth "
                "bestowing instant dignity and kingship on a humiliated friend."
            ),
            "hindi_text": "मित्र कर्ण, आज से तुम अंगराज हो!",
            "target_pause_s": 0.18,
            "is_tragic_peak": False,
            "trio_active": False,
            "music_cue": "dholak_proud_rise",
            "camera_cue": {
                "pan_x0": -0.05,
                "pan_x1": 0.03,
                "zoom0": 1.0,
                "zoom1": 1.06,
            },
            "puppet_actions": [
                {
                    "character": "duryodhana",
                    "pose": "bless",
                    "facing": "right",
                    "x": 0.32,
                    "y": 0.78,
                    "scale": 0.96,
                    "action": "bestow_anga_crown",
                    "mouth": "open",
                    "brow": "raised",
                },
                {
                    "character": "karna",
                    "pose": "salute",
                    "facing": "left",
                    "x": 0.68,
                    "y": 0.78,
                    "scale": 0.94,
                    "action": "accept_dignity",
                    "kavach_on": True,
                    "mouth": "closed",
                    "brow": "neutral",
                },
            ],
        },
        {
            "beat_id": "b07_karna_loyalty",
            "order": 7,
            "scene_id": "sabha_crown",
            "speaker": "karna",
            "role": "protagonist_loyalty_vow",
            "emotion": "grateful_resolute",
            "voice_direction": (
                "Speak in Hindi as Karna: deeply moved, quiet gratitude turning "
                "into an unbreakable lifelong vow of loyalty, never boastful."
            ),
            "hindi_text": "सम्मान दिया है तुमने, प्राण दे कर भी साथ निभाऊँगा।",
            "target_pause_s": 0.25,
            "is_tragic_peak": True,
            "trio_active": False,
            "music_cue": "sarangi_warm_resolve",
            "camera_cue": {
                "pan_x0": 0.03,
                "pan_x1": 0.06,
                "zoom0": 1.04,
                "zoom1": 1.12,
            },
            "puppet_actions": [
                {
                    "character": "duryodhana",
                    "pose": "proud",
                    "facing": "right",
                    "x": 0.32,
                    "y": 0.78,
                    "scale": 0.95,
                    "action": "steadfast_witness",
                    "mouth": "closed",
                    "brow": "neutral",
                },
                {
                    "character": "karna",
                    "pose": "proud",
                    "facing": "left",
                    "x": 0.68,
                    "y": 0.78,
                    "scale": 0.96,
                    "action": "heartfelt_loyalty_vow",
                    "kavach_on": True,
                    "mouth": "open",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b08_indra_trap",
            "order": 8,
            "scene_id": "kavach_sacrifice",
            "speaker": "indra",
            "role": "disguised_mendicant",
            "emotion": "hesitant_deceptive",
            "voice_direction": (
                "Speak in Hindi as Indra disguised as a humble Brahmin: soft, "
                "pleading reverence masking a calculated request for Karna's armor."
            ),
            "hindi_text": "हे सूर्यपुत्र, भिक्षा में कवच कुंडल दे दो।",
            "target_pause_s": 0.60,
            "is_tragic_peak": False,
            "trio_active": False,
            "music_cue": "bansuri_poignant_drop",
            "camera_cue": {
                "pan_x0": -0.06,
                "pan_x1": 0.0,
                "zoom0": 1.0,
                "zoom1": 1.06,
            },
            "puppet_actions": [
                {
                    "character": "indra",
                    "pose": "plead",
                    "facing": "right",
                    "x": 0.30,
                    "y": 0.77,
                    "scale": 0.94,
                    "action": "outstretched_alms_hands",
                    "mouth": "open",
                    "brow": "raised",
                },
                {
                    "character": "karna",
                    "pose": "proud",
                    "facing": "left",
                    "x": 0.70,
                    "y": 0.78,
                    "scale": 0.96,
                    "action": "recognize_trap_calmly",
                    "kavach_on": True,
                    "mouth": "closed",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b09_karna_kavach_gift",
            "order": 9,
            "scene_id": "kavach_sacrifice",
            "speaker": "karna",
            "role": "protagonist_sacrifice",
            "emotion": "serene_tragic_generosity",
            "voice_direction": (
                "Speak in Hindi as Karna: serene, heartbreakingly noble acceptance—knowing "
                "the deception yet choosing generosity over self-preservation."
            ),
            "hindi_text": "छल जानता हूँ देव, फिर भी खाली हाथ न लौटोगे।",
            "target_pause_s": 0.65,
            "is_tragic_peak": True,
            "trio_active": False,
            "music_cue": "sarangi_sacrifice_weep",
            "camera_cue": {
                "pan_x0": 0.0,
                "pan_x1": 0.06,
                "zoom0": 1.04,
                "zoom1": 1.15,
            },
            "puppet_actions": [
                {
                    "character": "indra",
                    "pose": "shock",
                    "facing": "right",
                    "x": 0.30,
                    "y": 0.77,
                    "scale": 0.94,
                    "action": "humbled_by_charity",
                    "mouth": "closed",
                    "brow": "raised",
                },
                {
                    "character": "karna",
                    "pose": "bless",
                    "facing": "left",
                    "x": 0.70,
                    "y": 0.78,
                    "scale": 0.96,
                    "action": "surrender_kavach_kundal",
                    "kavach_on": False,
                    "mouth": "open",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b10_kurukshetra_wheel",
            "order": 10,
            "scene_id": "kurukshetra_wheel",
            "speaker": "karna",
            "role": "protagonist_tragic_fall",
            "emotion": "anguished_plea",
            "voice_direction": (
                "Speak in Hindi as Karna straining beside his sunken chariot wheel: "
                "exhausted, unarmed, appealing to fairness and warrior dharma."
            ),
            "hindi_text": "पहिया धँसा है, निहत्थे पर वार मत करो!",
            "target_pause_s": 0.20,
            "is_tragic_peak": True,
            "trio_active": False,
            "music_cue": "sarangi_tragic_climax",
            "camera_cue": {
                "pan_x0": -0.04,
                "pan_x1": 0.05,
                "zoom0": 1.05,
                "zoom1": 1.16,
            },
            "puppet_actions": [
                {
                    "character": "krishna",
                    "pose": "idle",
                    "facing": "right",
                    "x": 0.28,
                    "y": 0.77,
                    "scale": 0.94,
                    "action": "still_divine_witness",
                    "mouth": "closed",
                    "brow": "sad",
                },
                {
                    "character": "karna",
                    "pose": "wheel_lift",
                    "facing": "left",
                    "x": 0.66,
                    "y": 0.80,
                    "scale": 0.96,
                    "action": "lift_sunken_chariot_wheel",
                    "kavach_on": False,
                    "mouth": "open",
                    "brow": "furrowed",
                },
            ],
        },
        {
            "beat_id": "b11_krishna_witness",
            "order": 11,
            "scene_id": "kurukshetra_wheel",
            "speaker": "krishna",
            "role": "compassionate_witness",
            "emotion": "solemn_reverent",
            "voice_direction": (
                "Speak in Hindi as Krishna: gentle, compassionate, unhurried solemnity "
                "honoring Karna's immortal sacrifice without triumphalism."
            ),
            "hindi_text": "नियति कठोर थी कर्ण, पर तुम्हारा त्याग अमर है।",
            "target_pause_s": 0.75,
            "is_tragic_peak": True,
            "trio_active": False,
            "music_cue": "bansuri_solemn_fade",
            "camera_cue": {
                "pan_x0": 0.05,
                "pan_x1": 0.0,
                "zoom0": 1.10,
                "zoom1": 1.02,
            },
            "puppet_actions": [
                {
                    "character": "krishna",
                    "pose": "bless",
                    "facing": "right",
                    "x": 0.28,
                    "y": 0.77,
                    "scale": 0.95,
                    "action": "reverent_tribute",
                    "mouth": "open",
                    "brow": "sad",
                },
                {
                    "character": "karna",
                    "pose": "kneel",
                    "facing": "left",
                    "x": 0.66,
                    "y": 0.80,
                    "scale": 0.95,
                    "action": "noble_fallen_bow",
                    "kavach_on": False,
                    "mouth": "sad",
                    "brow": "sad",
                },
            ],
        },
        {
            "beat_id": "b12_trio_loop_outro",
            "order": 12,
            "scene_id": "trio_stage",
            "speaker": "host_krish",
            "role": "sutradhar_reverent_loop",
            "emotion": "reflective_reverent",
            "voice_direction": (
                "Speak in Hindi as Krish: quiet, reflective, deeply respectful closing "
                "question that leaves the listener pondering and loops naturally to Beat 1."
            ),
            "hindi_text": "नियमों ने युद्ध जीता, पर अब आप ही सोचिए...",
            "target_pause_s": 0.20,
            "is_tragic_peak": False,
            "trio_active": True,
            "music_cue": "ektara_reverent_loop",
            "camera_cue": {
                "pan_x0": 0.04,
                "pan_x1": -0.04,
                "zoom0": 1.02,
                "zoom1": 1.06,
            },
            "puppet_actions": [
                {
                    "character": "host_krish",
                    "pose": "talk",
                    "facing": "right",
                    "x": 0.24,
                    "y": 0.78,
                    "scale": 0.92,
                    "action": "reflective_loop_prompt",
                    "mouth": "sad",
                    "brow": "sad",
                },
                {
                    "character": "host_trish",
                    "pose": "idle",
                    "facing": "left",
                    "x": 0.50,
                    "y": 0.77,
                    "scale": 0.92,
                    "action": "solemn_hand_heart",
                    "mouth": "closed",
                    "brow": "sad",
                },
                {
                    "character": "host_baltiboy",
                    "pose": "idle",
                    "facing": "left",
                    "x": 0.76,
                    "y": 0.79,
                    "scale": 0.92,
                    "action": "humbled_silent_nod",
                    "mouth": "closed",
                    "brow": "sad",
                },
            ],
        },
    ]


def build_script_bible() -> ScriptBible:
    """Build and validate the complete 12-beat KTB-style Karna `ScriptBible`."""
    bible = ScriptBible(
        title="कर्ण गलत नहीं था — सूत्रधार की अनकही कथा",
        thesis=(
            "Karna galat nahi tha: innate talent vs. birth/caste gatekeeping, "
            "gratitude-born loyalty to Duryodhana, selfless Kavach-Kundal charity, "
            "and tragic nobility — framed with KTB Sutradhar relief and zero captions."
        ),
        target_duration_s=TARGET_DURATION_RANGE,
        fps=TARGET_FPS,
        resolution=TARGET_RESOLUTION,
        captions_enabled=False,
        hosts=[dict(h) for h in KTB_HOSTS],
        beats=_build_raw_beats(),
    )
    return validate_script_bible(bible)


def generate_script_beats(output_path: str | Path = DEFAULT_OUTPUT_PATH) -> Path:
    """Build, validate, and write `script_beats.json` to `output_path`."""
    bible = build_script_bible()
    return save_script_bible(bible, output_path)


if __name__ == "__main__":
    written_path = generate_script_beats()
    loaded = build_script_bible()
    total_words = sum(_word_count(b["hindi_text"]) for b in loaded.beats)
    est_dur = estimate_total_duration_s(loaded)
    print(
        f"Generated {written_path} | beats={len(loaded.beats)} | "
        f"words={total_words} | est_duration_s={est_dur:.2f} | "
        f"captions_enabled={loaded.captions_enabled}"
    )
