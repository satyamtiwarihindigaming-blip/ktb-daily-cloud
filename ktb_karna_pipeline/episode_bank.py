"""Dynamic & Curated Multi-Episode Story Engine for Daily 2x KTB Cloud Pipeline.

Generates fresh 12-beat Hindi ScriptBibles + viral Hinglish YouTube / Hindi Instagram
metadata tailored around relatable middle-class & human emotions in the KTB
Sutradhar folk-art style (zero captions, 3 Sutradhar hosts, silent tragic peaks).
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List
import urllib.request

from .narrative_script import KTB_HOSTS, _word_count
from .schemas import TARGET_DURATION_RANGE, TARGET_FPS, TARGET_RESOLUTION, ScriptBible, validate_script_bible


# High-retention episode bank: after Episode 01 (already live), Cycles through fresh angles.
# Each entry acts both as a Gemini prompt seed AND a validated 12-beat fallback template.
EPISODE_CATALOG: List[Dict[str, Any]] = [
    {
        "episode_id": "ep_002_parashuram_curse",
        "pillar": "injustice",
        "title": "परशुराम का श्राप — दर्द छुपाकर गुरु सेवा करने वाले कर्ण की कथा",
        "thesis": (
            "Silent endurance vs unfair punishment: Karna endured an insect boring "
            "into his thigh so Guru Parashurama could sleep, yet lost everything to a curse."
        ),
        "yt_title": "Guru Ne Shraap Diya Jab Khoon Bah Raha Tha 😱💔 | Karna Ka Dard #shorts #karna",
        "yt_desc": (
            "Bhai ek baat seriously soch — tu apne guru ki neend bachane ke liye khud ka khoon behne de, "
            "aur wahi guru uth kar tujhe zindagi ka sabse bada shraap de de! 😭💔\n\n"
            "Yahi hua tha Suryaputra Karna ke saath:\n"
            "1️⃣ Guru Parashurama unki jangha par sar rakh kar so rahe the\n"
            "2️⃣ Ek zehreela keeda unka maans cheer raha tha — par Karna hile tak nahi\n"
            "3️⃣ Khoon dekh kar guru jaage aur bole: 'Ant samay jab sabse zyada zarurat hogi, vidya bhool jayega!'\n\n"
            "Apne dil par haath rakh kar bata: Kya us din Karna ki koi galti thi? Haan ya Nahi? 👇\n\n"
            "#Karna #KarnaGalatNahiTha #Mahabharat #HinglishShorts #ViralShorts #EmotionalStory #SuryaputraKarna"
        ),
        "yt_tags": [
            "karna", "parashurama curse karna", "karna galat nahi tha", "mahabharat hindi",
            "hindi shorts", "emotional story", "suryaputra karna", "shorts", "viral shorts",
        ],
        "ig_caption": (
            "Apni takleef chhupa kar kisi ki seva karna... aur badle mein sabse bada shraap paana! 💔🏹\n\n"
            "Suryaputra Karna ki jangha ko keeda cheerta raha, khoon behta raha, par guru ki neend na toote "
            "isliye woh hile tak nahi.\n"
            "Aur jaagte hi guru ne shraap de diya ki yuddh ke sabse bade waqt mein woh sab bhool jayenge! 🥺\n\n"
            "\"Jab sab kuch sahi karke bhi zindagi tumhe galat thehra de — kya us din Karna sach mein galat tha?\" 👇\n\n"
            "Agar tumne bhi kabhi chupchaap apno ke liye dard saha hai, toh ye Reel Save aur Share zaroor karna! ❤️‍🩹\n\n.\n.\n"
            "#Karna #KarnaGalatNahiTha #SuryaputraKarna #Mahabharat #HindiReels #HinglishReels #ReelsIndia "
            "#EmotionalStory #IndianFolklore #Mythology #Sanatan #ExplorePage #ViralReels"
        ),
        "pinned_comment": "Agar tum Karna ki jagah hote toh itne dard mein bhi chup rehte? Haan ya Nahi? 👇",
        "beats": [
            {
                "beat_id": "b01_trio_hook",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "sutradhar_hook",
                "emotion": "curious_urgent",
                "voice_direction": "Fast, punchy hook as Krish in Hindi.",
                "hindi_text": "रुको! क्या दर्द छुपाना भी गुनाह है?",
                "target_pause_s": 0.18,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_hook",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.05, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "point", "facing": "right", "x": 0.25, "y": 0.78, "scale": 0.92, "action": "hook_point", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "attentive", "mouth": "closed", "brow": "raised"},
                    {"character": "host_baltiboy", "pose": "shock", "facing": "left", "x": 0.75, "y": 0.79, "scale": 0.92, "action": "surprise", "mouth": "half", "brow": "raised"},
                ],
            },
            {
                "beat_id": "b02_baltiboy_ask",
                "scene_id": "trio_stage",
                "speaker": "host_baltiboy",
                "role": "comic_foil_question",
                "emotion": "perplexed",
                "voice_direction": "Earnest goofy curiosity as Baltiboy.",
                "hindi_text": "भैया, सेवा करने पर भी श्राप कैसे मिलता है?",
                "target_pause_s": 0.16,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "dholak_light",
                "camera_cue": {"pan_x0": 0.05, "pan_x1": 0.10, "zoom0": 1.04, "zoom1": 1.0},
                "puppet_actions": [
                    {"character": "host_baltiboy", "pose": "talk", "facing": "left", "x": 0.74, "y": 0.79, "scale": 0.92, "action": "ask_why", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "talk", "facing": "right", "x": 0.48, "y": 0.77, "scale": 0.92, "action": "listen", "mouth": "closed", "brow": "neutral"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "nod", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b03_trish_setup",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "wise_clarifier",
                "emotion": "warm_serious",
                "voice_direction": "Poised Sutradhar anchor introducing the scene.",
                "hindi_text": "सुनो बाल्टी, यही परशुराम जी की कुटिया में हुआ।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "bansuri_intro",
                "camera_cue": {"pan_x0": 0.10, "pan_x1": 0.18, "zoom0": 1.0, "zoom1": 1.03},
                "puppet_actions": [
                    {"character": "host_trish", "pose": "point", "facing": "right", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "frame_scroll", "mouth": "open", "brow": "neutral"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "watch", "mouth": "closed", "brow": "neutral"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "lean_in", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b04_gurukul_rest",
                "scene_id": "gurukul_rejection",
                "speaker": "karna",
                "role": "quiet_devotion",
                "emotion": "calm_devoted",
                "voice_direction": "Calm, respectful inner vow by Karna.",
                "hindi_text": "गुरुदेव मेरी जंघा पर सिर रखकर सो गए हैं।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_warm",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.08, "zoom0": 1.0, "zoom1": 1.05},
                "puppet_actions": [
                    {"character": "karna", "pose": "kneel", "facing": "right", "x": 0.42, "y": 0.79, "scale": 0.98, "action": "steady_guard", "kavach_on": True, "mouth": "half", "brow": "neutral"},
                    {"character": "drona", "pose": "idle", "facing": "left", "x": 0.68, "y": 0.79, "scale": 0.95, "action": "guru_resting", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b05_insect_bite",
                "scene_id": "gurukul_rejection",
                "speaker": "karna",
                "role": "silent_pain",
                "emotion": "intense_restraint",
                "voice_direction": "Whispered intense pain held back by Karna.",
                "hindi_text": "कीड़ा मांस चीर रहा है, पर मैं हिलूंगा नहीं।",
                "target_pause_s": 0.28,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "sarangi_tension",
                "camera_cue": {"pan_x0": 0.08, "pan_x1": 0.14, "zoom0": 1.05, "zoom1": 1.12},
                "puppet_actions": [
                    {"character": "karna", "pose": "kneel", "facing": "right", "x": 0.46, "y": 0.80, "scale": 1.02, "action": "endure_pain", "kavach_on": True, "mouth": "closed", "brow": "furrowed"},
                ],
            },
            {
                "beat_id": "b06_krish_aside",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "empathy_mirror",
                "emotion": "moved",
                "voice_direction": "Urgent empathetic aside by Krish.",
                "hindi_text": "लहू बहता रहा, पर कर्ण ने आह तक न भरी।",
                "target_pause_s": 0.18,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_soft",
                "camera_cue": {"pan_x0": 0.14, "pan_x1": 0.18, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "talk", "facing": "right", "x": 0.28, "y": 0.78, "scale": 0.92, "action": "explain_empathy", "mouth": "open", "brow": "sad"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.52, "y": 0.77, "scale": 0.92, "action": "sad_nod", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "awed_quiet", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b07_guru_awakens",
                "scene_id": "gurukul_rejection",
                "speaker": "drona",
                "role": "wrathful_judgment",
                "emotion": "furious",
                "voice_direction": "Thunderous angry condemnation by the guru.",
                "hindi_text": "केवल क्षत्रिय इतना सह सकता है, तूने झूठ बोला!",
                "target_pause_s": 0.25,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "dholak_impact",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.10, "zoom0": 1.04, "zoom1": 1.12},
                "puppet_actions": [
                    {"character": "drona", "pose": "point", "facing": "left", "x": 0.68, "y": 0.78, "scale": 1.02, "action": "guru_wrath", "mouth": "fierce", "brow": "furrowed"},
                    {"character": "karna", "pose": "kneel", "facing": "right", "x": 0.34, "y": 0.80, "scale": 0.96, "action": "shocked_plea", "kavach_on": True, "mouth": "sad", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b08_curse_tragic_peak",
                "scene_id": "gurukul_rejection",
                "speaker": "drona",
                "role": "tragic_curse_1",
                "emotion": "cold_tragic",
                "voice_direction": "Heavy, echoing final curse.",
                "hindi_text": "जाओ, सबसे बड़े युद्ध में मेरी विद्या भूल जाओगे।",
                "target_pause_s": 0.75,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_tragic",
                "camera_cue": {"pan_x0": 0.10, "pan_x1": 0.14, "zoom0": 1.08, "zoom1": 1.15},
                "puppet_actions": [
                    {"character": "drona", "pose": "bless", "facing": "left", "x": 0.68, "y": 0.78, "scale": 1.0, "action": "curse_pronounce", "mouth": "fierce", "brow": "furrowed"},
                    {"character": "karna", "pose": "kneel", "facing": "right", "x": 0.34, "y": 0.81, "scale": 0.96, "action": "head_bowed", "kavach_on": True, "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b09_karna_silence",
                "scene_id": "sabha_crown",
                "speaker": "karna",
                "role": "dignified_acceptance",
                "emotion": "sorrow_dignity",
                "voice_direction": "Quiet dignified sadness as Karna speaks.",
                "hindi_text": "गुरुदेव, मैंने सिर्फ आपकी नींद बचाई थी।",
                "target_pause_s": 0.70,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "bansuri_lament",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.04, "zoom1": 1.10},
                "puppet_actions": [
                    {"character": "karna", "pose": "salute", "facing": "right", "x": 0.50, "y": 0.79, "scale": 1.02, "action": "respectful_bow", "kavach_on": True, "mouth": "sad", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b10_duryodhana_trust",
                "scene_id": "sabha_crown",
                "speaker": "duryodhana",
                "role": "loyalty_pillar",
                "emotion": "fierce_loyalty",
                "voice_direction": "Resolute proud support as Duryodhana.",
                "hindi_text": "संसार ठुकराए तो क्या, कर्ण मेरा मित्र रहेगा।",
                "target_pause_s": 0.22,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_resolve",
                "camera_cue": {"pan_x0": 0.06, "pan_x1": 0.14, "zoom0": 1.0, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "duryodhana", "pose": "proud", "facing": "left", "x": 0.64, "y": 0.78, "scale": 0.98, "action": "stand_beside_friend", "mouth": "open", "brow": "raised"},
                    {"character": "karna", "pose": "proud", "facing": "right", "x": 0.36, "y": 0.79, "scale": 0.98, "action": "grateful_glance", "kavach_on": True, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b11_krishna_witness",
                "scene_id": "kurukshetra_wheel",
                "speaker": "krishna",
                "role": "cosmic_truth",
                "emotion": "reverent_compassion",
                "voice_direction": "Deep reverent reflection as Krishna.",
                "hindi_text": "नियम ने हराया, पर कर्ण की निष्ठा अमर रही।",
                "target_pause_s": 0.28,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_bansuri",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.02, "zoom1": 1.08},
                "puppet_actions": [
                    {"character": "krishna", "pose": "bless", "facing": "right", "x": 0.34, "y": 0.78, "scale": 1.0, "action": "compassionate_witness", "mouth": "half", "brow": "sad"},
                    {"character": "karna", "pose": "wheel_lift", "facing": "left", "x": 0.66, "y": 0.80, "scale": 0.96, "action": "burden_of_fate", "kavach_on": False, "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b12_trio_loop_outro",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "sutradhar_reverent_loop",
                "emotion": "reflective_reverent",
                "voice_direction": "Warm reflective closing question looping to start.",
                "hindi_text": "बताइए, क्या उस दिन कर्ण गलत था?",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_reverent_loop",
                "camera_cue": {"pan_x0": 0.04, "pan_x1": -0.04, "zoom0": 1.02, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "ponder", "mouth": "closed", "brow": "sad"},
                    {"character": "host_trish", "pose": "talk", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "closing_question", "mouth": "open", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "silent_respect", "mouth": "closed", "brow": "sad"},
                ],
            },
        ],
    },
    {
        "episode_id": "ep_003_krishna_midnight_offer",
        "pillar": "loyalty",
        "title": "कृष्ण का आधी रात का प्रस्ताव — जब कर्ण ने राज्य ठुकराकर दोस्ती चुनी",
        "thesis": (
            "True loyalty over power: Krishna offered Karna the entire throne and Pandava "
            "brotherhood, yet Karna refused to betray his only loyal friend Duryodhana."
        ),
        "yt_title": "Krishna Ne Poora Rajya Diya, Phir Bhi Karna Ne Mana Kyun Kiya? 🤯🔥 #shorts #karna",
        "yt_desc": (
            "Bhai, agar tere saamne ek taraf poori duniya ki power ho aur doosri taraf tera ek dost "
            "jisne tere bure waqt mein saath diya — tu kya chunega? 🤔💔\n\n"
            "Kurukshetra yuddh se pehle Bhagwan Krishna khud Karna ke paas gaye:\n"
            "1️⃣ 'Tu Kunti ka bada beta hai — 5 Pandav tere charan chhuyenge, poora rajya tera hoga'\n"
            "2️⃣ Karna muskuraye aur bole: 'Jisne bhari sabha mein mujhe izzat di, use haar dekh kar kaise chhod du?'\n\n"
            "Aisi dosti aaj ke time mein milti hai kya? Apne best friend ke liye comment mein likh! 👇\n\n"
            "#Karna #Krishna #Mahabharat #Dosti #Loyalty #HinglishShorts #SuryaputraKarna #ViralShorts"
        ),
        "yt_tags": [
            "krishna karna samvad", "karna loyalty", "karna duryodhana friendship", "mahabharat shorts",
            "krishna offer to karna", "karna galat nahi tha", "hindi shorts", "shorts",
        ],
        "ig_caption": (
            "Jab Bhagwan Krishna ne khud aakar Karna ko poora singhasan diya... aur Karna ne sirf ek dost ke liye thukra diya! 👑💔\n\n"
            "Maa Kunti ka sach jaan kar bhi Karna ne Duryodhana ka saath nahi chhoda.\n"
            "Kyunki bure waqt mein jisne haath thama ho, acche waqt ke lalach mein use chhoda nahi jaata! 🔥\n\n"
            "\"Power aur rajya mil raha tha, phir bhi dosti chuni — aise dost aaj kahan milte hain?\" 👇\n\n"
            "Apne us ek sacche dost ko Tag karo ya ye Reel Save kar lo! ❤️‍🔥\n\n.\n.\n"
            "#Karna #Krishna #Duryodhana #Loyalty #Friendship #Mahabharat #SuryaputraKarna "
            "#HindiReels #HinglishReels #ReelsIndia #IndianFolklore #Sanatan #ExplorePage #ViralReels"
        ),
        "pinned_comment": "Power chahiye ya ek saccha dost? Karna ki jagah aap kya chunte? 👇",
        "beats": [
            {
                "beat_id": "b01_trio_hook",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "sutradhar_hook",
                "emotion": "curious_urgent",
                "voice_direction": "Fast urgent hook as Krish.",
                "hindi_text": "रुको! क्या दोस्ती के लिए सिंहासन ठुकराओगे?",
                "target_pause_s": 0.18,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_hook",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.0, "zoom1": 1.05},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "point", "facing": "right", "x": 0.25, "y": 0.78, "scale": 0.92, "action": "hook_point", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "raised_eyebrow", "mouth": "closed", "brow": "raised"},
                    {"character": "host_baltiboy", "pose": "shock", "facing": "left", "x": 0.75, "y": 0.79, "scale": 0.92, "action": "shocked_drop", "mouth": "open", "brow": "raised"},
                ],
            },
            {
                "beat_id": "b02_baltiboy_joke",
                "scene_id": "trio_stage",
                "speaker": "host_baltiboy",
                "role": "comic_foil_contrast",
                "emotion": "playful",
                "voice_direction": "Goofy humorous incredulity as Baltiboy.",
                "hindi_text": "मैं तो आधी बाल्टी चांदी में मान जाऊं!",
                "target_pause_s": 0.16,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "dholak_light",
                "camera_cue": {"pan_x0": 0.06, "pan_x1": 0.12, "zoom0": 1.05, "zoom1": 1.0},
                "puppet_actions": [
                    {"character": "host_baltiboy", "pose": "talk", "facing": "left", "x": 0.74, "y": 0.79, "scale": 0.92, "action": "comic_gesture", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "right", "x": 0.48, "y": 0.77, "scale": 0.92, "action": "smile_shake", "mouth": "closed", "brow": "neutral"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "chuckle", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b03_trish_pivot",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "story_pivot",
                "emotion": "warm_serious",
                "voice_direction": "Warm composed Sutradhar narration.",
                "hindi_text": "पर कर्ण अलग था, कुरुक्षेत्र से पहले देखो।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "bansuri_intro",
                "camera_cue": {"pan_x0": 0.12, "pan_x1": 0.20, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_trish", "pose": "point", "facing": "right", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "pivot_scroll", "mouth": "open", "brow": "neutral"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "listen", "mouth": "closed", "brow": "neutral"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "hush", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b04_krishna_reveal",
                "scene_id": "kavach_sacrifice",
                "speaker": "krishna",
                "role": "truth_reveal",
                "emotion": "serene_persuasive",
                "voice_direction": "Deep calm persuasive revelation by Krishna.",
                "hindi_text": "कर्ण, तुम कुंती के सबसे बड़े पुत्र हो।",
                "target_pause_s": 0.24,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_dawn",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.08, "zoom0": 1.0, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "krishna", "pose": "talk", "facing": "right", "x": 0.34, "y": 0.78, "scale": 1.0, "action": "reveal_secret", "mouth": "open", "brow": "neutral"},
                    {"character": "karna", "pose": "shock", "facing": "left", "x": 0.66, "y": 0.79, "scale": 0.98, "action": "stunned_pause", "kavach_on": False, "mouth": "half", "brow": "raised"},
                ],
            },
            {
                "beat_id": "b05_krishna_crown_offer",
                "scene_id": "sabha_crown",
                "speaker": "krishna",
                "role": "royal_offer",
                "emotion": "grand_calm",
                "voice_direction": "Calm dignified royal offer by Krishna.",
                "hindi_text": "पांडवों के संग आओ, सम्राट तुम ही बनोगे।",
                "target_pause_s": 0.24,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "sarangi_royal",
                "camera_cue": {"pan_x0": 0.08, "pan_x1": 0.16, "zoom0": 1.04, "zoom1": 1.10},
                "puppet_actions": [
                    {"character": "krishna", "pose": "bless", "facing": "right", "x": 0.34, "y": 0.78, "scale": 1.0, "action": "offer_throne", "mouth": "open", "brow": "neutral"},
                    {"character": "karna", "pose": "idle", "facing": "left", "x": 0.66, "y": 0.79, "scale": 0.98, "action": "deep_thought", "kavach_on": False, "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b06_karna_memory",
                "scene_id": "sabha_crown",
                "speaker": "karna",
                "role": "gratitude_memory",
                "emotion": "quiet_resolve",
                "voice_direction": "Emotional yet steady recollection by Karna.",
                "hindi_text": "माधव, अपमान के समय केवल दुर्योधन खड़ा था।",
                "target_pause_s": 0.26,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "bansuri_soft",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.08, "zoom0": 1.02, "zoom1": 1.08},
                "puppet_actions": [
                    {"character": "karna", "pose": "talk", "facing": "left", "x": 0.60, "y": 0.79, "scale": 1.0, "action": "recall_friendship", "kavach_on": False, "mouth": "open", "brow": "sad"},
                    {"character": "duryodhana", "pose": "proud", "facing": "right", "x": 0.32, "y": 0.78, "scale": 0.94, "action": "memory_shadow", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b07_karna_refusal_peak",
                "scene_id": "kurukshetra_wheel",
                "speaker": "karna",
                "role": "tragic_loyalty_peak_1",
                "emotion": "heartbroken_nobility",
                "voice_direction": "Firm, heartbreaking loyalty spoken quietly to Krishna.",
                "hindi_text": "हार जानकर भी मैं मित्र को धोखा नहीं दूंगा।",
                "target_pause_s": 0.75,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_tragic",
                "camera_cue": {"pan_x0": 0.06, "pan_x1": 0.12, "zoom0": 1.06, "zoom1": 1.14},
                "puppet_actions": [
                    {"character": "karna", "pose": "salute", "facing": "left", "x": 0.64, "y": 0.79, "scale": 1.02, "action": "refuse_kingdom", "kavach_on": False, "mouth": "sad", "brow": "sad"},
                    {"character": "krishna", "pose": "idle", "facing": "right", "x": 0.32, "y": 0.78, "scale": 0.98, "action": "quiet_respect", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b08_karna_mother_vow",
                "scene_id": "kavach_sacrifice",
                "speaker": "karna",
                "role": "tragic_vow_peak_2",
                "emotion": "tragic_dignity",
                "voice_direction": "Heavy sorrowful devotion toward Kunti and fate.",
                "hindi_text": "माँ से कहना, उनके पांच पुत्र हमेशा जीवित रहेंगे।",
                "target_pause_s": 0.70,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_lament",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.08, "zoom1": 1.15},
                "puppet_actions": [
                    {"character": "karna", "pose": "kneel", "facing": "right", "x": 0.50, "y": 0.80, "scale": 1.02, "action": "noble_promise", "kavach_on": False, "mouth": "sad", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b09_krish_stunned",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "emotional_anchor",
                "emotion": "moved",
                "voice_direction": "Quiet humbled awe as Krish.",
                "hindi_text": "राजपाट सामने था, फिर भी दोस्ती चुनी।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_soft",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.05, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "talk", "facing": "right", "x": 0.26, "y": 0.78, "scale": 0.92, "action": "humbled_comment", "mouth": "open", "brow": "sad"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "solemn_nod", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.74, "y": 0.79, "scale": 0.92, "action": "quiet_respect", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b10_duryodhana_bond",
                "scene_id": "sabha_crown",
                "speaker": "duryodhana",
                "role": "friend_testimony",
                "emotion": "fierce_gratitude",
                "voice_direction": "Proud unwavering brotherhood as Duryodhana.",
                "hindi_text": "ऐसे मित्र पर सौ सिंहासन न्योछावर हैं।",
                "target_pause_s": 0.22,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_dholak",
                "camera_cue": {"pan_x0": 0.04, "pan_x1": 0.12, "zoom0": 1.0, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "duryodhana", "pose": "salute", "facing": "left", "x": 0.64, "y": 0.78, "scale": 0.98, "action": "honor_friend", "mouth": "open", "brow": "raised"},
                    {"character": "karna", "pose": "proud", "facing": "right", "x": 0.36, "y": 0.79, "scale": 0.98, "action": "steadfast_ally", "kavach_on": False, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b11_krishna_tribute",
                "scene_id": "kurukshetra_wheel",
                "speaker": "krishna",
                "role": "cosmic_witness",
                "emotion": "reverent_compassion",
                "voice_direction": "Deep reverent tribute by Krishna.",
                "hindi_text": "मित्रता का धर्म केवल कर्ण ने ही निभाया।",
                "target_pause_s": 0.26,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_bansuri",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.02, "zoom1": 1.08},
                "puppet_actions": [
                    {"character": "krishna", "pose": "bless", "facing": "right", "x": 0.34, "y": 0.78, "scale": 1.0, "action": "cosmic_salute", "mouth": "half", "brow": "sad"},
                    {"character": "karna", "pose": "wheel_lift", "facing": "left", "x": 0.66, "y": 0.80, "scale": 0.96, "action": "eternal_dharma", "kavach_on": False, "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b12_trio_loop_outro",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "sutradhar_reverent_loop",
                "emotion": "reflective_reverent",
                "voice_direction": "Reflective loop question by Krish.",
                "hindi_text": "सत्ता बड़ी है या सच्चे दोस्त का साथ?",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_reverent_loop",
                "camera_cue": {"pan_x0": 0.04, "pan_x1": -0.04, "zoom0": 1.02, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "talk", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "loop_question", "mouth": "open", "brow": "sad"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "hand_on_heart", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "silent_nod", "mouth": "closed", "brow": "sad"},
                ],
            },
        ],
    },
    {
        "episode_id": "ep_004_indra_regret",
        "pillar": "sacrifice",
        "title": "इंद्र का पश्चाताप — कवच-कुण्डल लेने के बाद देवराज क्यों रो पड़े?",
        "thesis": (
            "Selfless charity destroys ego: Karna knowingly tore off his born armor for "
            "a disguised Indra, forcing the King of Heaven himself to bow in shame."
        ),
        "yt_title": "Kavach-Kundal Daan Lene Ke Baad Khud Devraj Indra Ro Pade The! 😭🏹 #shorts #karna",
        "yt_desc": (
            "Bhai sabko lagta hai Karna bewakoof tha jo usne jaante hue bhi Indra ko Kavach-Kundal de diye...\n"
            "Par sach sunoge toh aankhein bhar aayengi! 🥺\n\n"
            "Jab Surya Dev ne raat ko warn kiya: 'Indra dhokhe se aayega, mat dena!'\n"
            "Karna bole: 'Agar mere darwaze se koi khali haath gaya toh meri zindagi bekaar hai.'\n"
            "Aur jab Karna ne khud apna sharir cheer kar Kavach-Kundal diya — khud Devraj Indra ki aankhon mein aansu aa gaye!\n\n"
            "Comment mein batao: Daanveer Karna jaisa koi doosra hua? 👇\n\n"
            "#Karna #DaanveerKarna #Indra #KavachKundal #Mahabharat #HindiShorts #SuryaputraKarna"
        ),
        "yt_tags": [
            "kavach kundal daan", "indra and karna", "daanveer karna", "karna sacrifice",
            "mahabharat hindi", "karna galat nahi tha", "shorts", "viral shorts",
        ],
        "ig_caption": (
            "Chhal se Kavach-Kundal lene aaye the Devraj Indra... par daan lene ke baad khud Indra ki aankhein bhar aayin! 😭🏹\n\n"
            "Suryaputra Karna ko pehle se pata tha ki sadhu ke bhes mein Indra hain aur unki jaan jaane wali hai.\n"
            "Phir bhi vachan na toote, isliye khanjar se apna hi kavach sharir se alag kar diya! 💔\n\n"
            "\"Chhal jeet gaya, par Daanveer Karna ke saamne swarg ka raja bhi jhuk gaya!\" 👇\n\n"
            "Comment mein likho 🙏 Jai Daanveer Karna, aur is story ko Share zaroor karo! ❤️‍🩹\n\n.\n.\n"
            "#Karna #DaanveerKarna #KavachKundal #Indra #Mahabharat #SuryaputraKarna "
            "#HindiReels #HinglishReels #ReelsIndia #IndianFolklore #Mythology #Sanatan #ExplorePage"
        ),
        "pinned_comment": "Agar aap ko pata ho ki koi dhokhe se aapki sabse badi taqat maang raha hai, toh kya aap dete? 👇",
        "beats": [
            {
                "beat_id": "b01_trio_hook",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "sutradhar_hook",
                "emotion": "curious_urgent",
                "voice_direction": "Fast arresting hook as Krish.",
                "hindi_text": "रुको! क्या दान लेकर कोई रो पड़ा है?",
                "target_pause_s": 0.18,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_hook",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.0, "zoom1": 1.05},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "point", "facing": "right", "x": 0.25, "y": 0.78, "scale": 0.92, "action": "hook_point", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "intrigued", "mouth": "closed", "brow": "raised"},
                    {"character": "host_baltiboy", "pose": "shock", "facing": "left", "x": 0.75, "y": 0.79, "scale": 0.92, "action": "wide_eyes", "mouth": "half", "brow": "raised"},
                ],
            },
            {
                "beat_id": "b02_baltiboy_ask",
                "scene_id": "trio_stage",
                "speaker": "host_baltiboy",
                "role": "comic_foil_question",
                "emotion": "puzzled",
                "voice_direction": "Goofy confused tone as Baltiboy.",
                "hindi_text": "भैया, लेने वाला तो खुश होता है न?",
                "target_pause_s": 0.16,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "dholak_light",
                "camera_cue": {"pan_x0": 0.06, "pan_x1": 0.12, "zoom0": 1.05, "zoom1": 1.0},
                "puppet_actions": [
                    {"character": "host_baltiboy", "pose": "talk", "facing": "left", "x": 0.74, "y": 0.79, "scale": 0.92, "action": "scratch_head", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "right", "x": 0.48, "y": 0.77, "scale": 0.92, "action": "gentle_sigh", "mouth": "closed", "brow": "sad"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "point_dawn", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b03_trish_intro",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "wise_clarifier",
                "emotion": "warm_serious",
                "voice_direction": "Poised Sutradhar transition into sunrise river scene.",
                "hindi_text": "जब दानी प्राण दे दे, देवराज झुक जाते हैं।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "bansuri_intro",
                "camera_cue": {"pan_x0": 0.12, "pan_x1": 0.20, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_trish", "pose": "point", "facing": "right", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "gesture_dawn", "mouth": "open", "brow": "neutral"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "watch", "mouth": "closed", "brow": "neutral"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "hush", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b04_indra_disguise",
                "scene_id": "kavach_sacrifice",
                "speaker": "indra",
                "role": "cunning_plea",
                "emotion": "humble_guise",
                "voice_direction": "Humble trembling mendicant disguise voice as Indra.",
                "hindi_text": "भिक्षा में मुझे तुम्हारे कवच और कुण्डल चाहिए।",
                "target_pause_s": 0.24,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_dawn",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.08, "zoom0": 1.0, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "indra", "pose": "plead", "facing": "right", "x": 0.34, "y": 0.79, "scale": 0.98, "action": "disguised_beg", "mouth": "open", "brow": "raised"},
                    {"character": "karna", "pose": "idle", "facing": "left", "x": 0.66, "y": 0.79, "scale": 1.0, "action": "calm_smile", "kavach_on": True, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b05_karna_sees_truth",
                "scene_id": "kavach_sacrifice",
                "speaker": "karna",
                "role": "quiet_insight",
                "emotion": "serene_knowing",
                "voice_direction": "Calm knowing smile as Karna recognizes Indra.",
                "hindi_text": "जानता हूं आप इंद्र हैं, फिर भी दूंगा।",
                "target_pause_s": 0.25,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "sarangi_dawn",
                "camera_cue": {"pan_x0": 0.08, "pan_x1": 0.14, "zoom0": 1.05, "zoom1": 1.12},
                "puppet_actions": [
                    {"character": "karna", "pose": "talk", "facing": "left", "x": 0.64, "y": 0.79, "scale": 1.02, "action": "unflinching_vow", "kavach_on": True, "mouth": "open", "brow": "neutral"},
                    {"character": "indra", "pose": "shock", "facing": "right", "x": 0.34, "y": 0.79, "scale": 0.98, "action": "shaken_guise", "mouth": "closed", "brow": "raised"},
                ],
            },
            {
                "beat_id": "b06_kavach_cut_peak",
                "scene_id": "kavach_sacrifice",
                "speaker": "karna",
                "role": "tragic_sacrifice_peak_1",
                "emotion": "pain_nobility",
                "voice_direction": "Stoic breathless sacrifice as Karna tears his armor.",
                "hindi_text": "मेरा वचन जान से बड़ा है, यह लीजिए कवच।",
                "target_pause_s": 0.75,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_tragic",
                "camera_cue": {"pan_x0": 0.14, "pan_x1": 0.18, "zoom0": 1.08, "zoom1": 1.16},
                "puppet_actions": [
                    {"character": "karna", "pose": "kneel", "facing": "left", "x": 0.62, "y": 0.80, "scale": 1.02, "action": "carve_kavach", "kavach_on": False, "mouth": "sad", "brow": "furrowed"},
                    {"character": "indra", "pose": "shock", "facing": "right", "x": 0.34, "y": 0.79, "scale": 0.98, "action": "recoil_in_awe", "mouth": "open", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b07_indra_ashamed_peak",
                "scene_id": "kavach_sacrifice",
                "speaker": "indra",
                "role": "tragic_shame_peak_2",
                "emotion": "ashamed_tears",
                "voice_direction": "Broken remorseful voice as Indra regrets his trick.",
                "hindi_text": "कर्ण, तुम्हारे त्याग ने स्वर्ग को लज्जित कर दिया।",
                "target_pause_s": 0.75,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_lament",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.08, "zoom1": 1.14},
                "puppet_actions": [
                    {"character": "indra", "pose": "salute", "facing": "right", "x": 0.36, "y": 0.79, "scale": 1.0, "action": "bow_in_shame", "mouth": "sad", "brow": "sad"},
                    {"character": "karna", "pose": "proud", "facing": "left", "x": 0.64, "y": 0.79, "scale": 0.98, "action": "bleeding_serene", "kavach_on": False, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b08_trish_echo",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "moral_weight",
                "emotion": "deeply_moved",
                "voice_direction": "Quiet heartfelt reflection by Trish.",
                "hindi_text": "मजबूर होकर इंद्र ने कर्ण को शक्ति दी।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_soft",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.05, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_trish", "pose": "talk", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "explain_vasavi", "mouth": "open", "brow": "sad"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "bow_head", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "tears_wipe", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b09_drona_contrast",
                "scene_id": "gurukul_rejection",
                "speaker": "drona",
                "role": "system_contrast",
                "emotion": "solemn_admission",
                "voice_direction": "Grudging solemn respect from Drona.",
                "hindi_text": "जिन हाथों को रोका, उन्हीं ने इतिहास रचा।",
                "target_pause_s": 0.22,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_drone",
                "camera_cue": {"pan_x0": 0.02, "pan_x1": 0.08, "zoom0": 1.0, "zoom1": 1.05},
                "puppet_actions": [
                    {"character": "drona", "pose": "talk", "facing": "right", "x": 0.36, "y": 0.78, "scale": 0.98, "action": "solemn_ack", "mouth": "open", "brow": "sad"},
                    {"character": "karna", "pose": "proud", "facing": "left", "x": 0.66, "y": 0.79, "scale": 0.98, "action": "dignified_stance", "kavach_on": False, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b10_duryodhana_honor",
                "scene_id": "sabha_crown",
                "speaker": "duryodhana",
                "role": "loyalty_tribute",
                "emotion": "fierce_pride",
                "voice_direction": "Proud royal salute as Duryodhana.",
                "hindi_text": "मेरा अंगराज संसार का सबसे बड़ा दानी रहेगा।",
                "target_pause_s": 0.22,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "dholak_resolve",
                "camera_cue": {"pan_x0": 0.08, "pan_x1": 0.14, "zoom0": 1.02, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "duryodhana", "pose": "proud", "facing": "left", "x": 0.64, "y": 0.78, "scale": 0.98, "action": "hail_karna", "mouth": "open", "brow": "raised"},
                    {"character": "karna", "pose": "salute", "facing": "right", "x": 0.36, "y": 0.79, "scale": 0.98, "action": "steady_nod", "kavach_on": False, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b11_krishna_witness",
                "scene_id": "kurukshetra_wheel",
                "speaker": "krishna",
                "role": "cosmic_witness",
                "emotion": "reverent_compassion",
                "voice_direction": "Deep reverent closing witness by Krishna.",
                "hindi_text": "कवच बिना भी कर्ण का यश अमर रहा।",
                "target_pause_s": 0.26,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_bansuri",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.02, "zoom1": 1.08},
                "puppet_actions": [
                    {"character": "krishna", "pose": "bless", "facing": "right", "x": 0.34, "y": 0.78, "scale": 1.0, "action": "reverent_bless", "mouth": "half", "brow": "sad"},
                    {"character": "karna", "pose": "wheel_lift", "facing": "left", "x": 0.66, "y": 0.80, "scale": 0.96, "action": "heroic_fall", "kavach_on": False, "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b12_trio_loop_outro",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "sutradhar_reverent_loop",
                "emotion": "reflective_reverent",
                "voice_direction": "Soft poignant closing question.",
                "hindi_text": "क्या आज ऐसा दानवीर कोई हो सकता है?",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_reverent_loop",
                "camera_cue": {"pan_x0": 0.04, "pan_x1": -0.04, "zoom0": 1.02, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "talk", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "loop_question", "mouth": "open", "brow": "sad"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "respectful_pause", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "humbled_nod", "mouth": "closed", "brow": "sad"},
                ],
            },
        ],
    },
    {
        "episode_id": "ep_005_kurukshetra_final_bow",
        "pillar": "noble_end",
        "title": "कुरुक्षेत्र में निहत्थे कर्ण की पुकार — नियमों के छल की अनसुनी कहानी",
        "thesis": (
            "Unfair system vs undefeated spirit: Karna could only be defeated when unarmed, "
            "cursed, and trapped by his chariot wheel — proving destiny felled him, not skill."
        ),
        "yt_title": "Nishastra Karna Par Teer Kyun Chalaya Gaya? 😢🏹 | Kurukshetra Ka Asli Sach #shorts #karna",
        "yt_desc": (
            "Jab Kurukshetra ke 17th din Karna ka rath zameen mein dhasa, woh bina hathiyaar ke the...\n"
            "Aur sabhi yoddha dekhte reh gaye!\n\n"
            "1️⃣ Parashurama ka shraap kaam kar gaya — divyastra yaad nahi aaye\n"
            "2️⃣ Dharti Maa ne rath ka pahiya pakad liya\n"
            "3️⃣ Nishastra hokar Karna ne kaha: 'Kshatriya dharm nibhao, pahiya nikalne do!'\n\n"
            "Phir Krishna ne Arjun se teer chalwane ka aadesh kyun diya?\n"
            "Comment mein apna opinion likho! 👇\n\n"
            "#Karna #Kurukshetra #ArjunVsKarna #Mahabharat #HindiShorts #KarnaGalatNahiTha"
        ),
        "yt_tags": [
            "karna death kurukshetra", "nishastra karna", "karna vs arjun truth", "mahabharat shorts",
            "karna galat nahi tha", "krishna karna final", "hindi shorts", "viral shorts",
        ],
        "ig_caption": (
            "Na kavach tha, na kundal, na haath mein dhanush... rath ka pahiya bhi dharti mein dhasa tha! 🛞💔\n\n"
            "Phir bhi Arjun ka Gandiva kaanp raha tha — kyunki saamne woh yoddha tha jise koi barabari se hara nahi saka!\n"
            "Jab niyam toot gaye, tab jaakar Suryaputra Karna ko dharti chhodni padi.\n\n"
            "\"Niyati ne Karna ko haraya tha, kisi yoddha ki talwar ne nahi!\" 👇\n\n"
            "Agar aap bhi Karna ko Mahabharat ka asli hero maante ho, toh ye Reel Share aur Save zaroor karo! ❤️‍🩹\n\n.\n.\n"
            "#Karna #Kurukshetra #Mahabharat #Krishna #SuryaputraKarna #KarnaGalatNahiTha "
            "#HindiReels #HinglishReels #ReelsIndia #IndianFolklore #Mythology #Sanatan #ExplorePage"
        ),
        "pinned_comment": "Kya barabari ke yuddh mein koi Karna ko hara sakta tha? Haan ya Nahi? 👇",
        "beats": [
            {
                "beat_id": "b01_trio_hook",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "sutradhar_hook",
                "emotion": "curious_urgent",
                "voice_direction": "Fast urgent hook as Krish.",
                "hindi_text": "रुको! क्या सच में कर्ण कौशल से हारा था?",
                "target_pause_s": 0.18,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_hook",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.0, "zoom1": 1.05},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "point", "facing": "right", "x": 0.25, "y": 0.78, "scale": 0.92, "action": "hook_point", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "solemn_shake", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "shock", "facing": "left", "x": 0.75, "y": 0.79, "scale": 0.92, "action": "curious", "mouth": "half", "brow": "raised"},
                ],
            },
            {
                "beat_id": "b02_baltiboy_ask",
                "scene_id": "trio_stage",
                "speaker": "host_baltiboy",
                "role": "comic_foil_question",
                "emotion": "confused",
                "voice_direction": "Earnest curious tone as Baltiboy.",
                "hindi_text": "इतिहास में तो लिखा है कि अर्जुन जीते?",
                "target_pause_s": 0.16,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "dholak_light",
                "camera_cue": {"pan_x0": 0.06, "pan_x1": 0.12, "zoom0": 1.05, "zoom1": 1.0},
                "puppet_actions": [
                    {"character": "host_baltiboy", "pose": "talk", "facing": "left", "x": 0.74, "y": 0.79, "scale": 0.92, "action": "ask_history", "mouth": "open", "brow": "raised"},
                    {"character": "host_trish", "pose": "idle", "facing": "right", "x": 0.48, "y": 0.77, "scale": 0.92, "action": "listen", "mouth": "closed", "brow": "neutral"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "point_scroll", "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b03_trish_context",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "wise_clarifier",
                "emotion": "warm_serious",
                "voice_direction": "Serious composed Sutradhar framing.",
                "hindi_text": "उस आखिरी घड़ी में कर्ण के पास क्या बचा?",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "bansuri_intro",
                "camera_cue": {"pan_x0": 0.12, "pan_x1": 0.20, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_trish", "pose": "point", "facing": "right", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "reveal_war", "mouth": "open", "brow": "sad"},
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "watch", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "quiet", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b04_wheel_trapped",
                "scene_id": "kurukshetra_wheel",
                "speaker": "karna",
                "role": "fate_trap",
                "emotion": "struggling_noble",
                "voice_direction": "Strained noble plea while pulling chariot wheel.",
                "hindi_text": "पहिया धरती में धँसा है, कवच भी नहीं।",
                "target_pause_s": 0.24,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "sarangi_tension",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.08, "zoom0": 1.0, "zoom1": 1.08},
                "puppet_actions": [
                    {"character": "karna", "pose": "wheel_lift", "facing": "left", "x": 0.58, "y": 0.80, "scale": 1.02, "action": "lift_wheel", "kavach_on": False, "mouth": "fierce", "brow": "furrowed"},
                ],
            },
            {
                "beat_id": "b05_unarmed_plea",
                "scene_id": "kurukshetra_wheel",
                "speaker": "karna",
                "role": "tragic_plea_peak_1",
                "emotion": "sorrow_dignity",
                "voice_direction": "Clear honorable plea as unarmed Karna.",
                "hindi_text": "धर्म कहता है निहत्थे पर बाण नहीं चलाते।",
                "target_pause_s": 0.75,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_tragic",
                "camera_cue": {"pan_x0": 0.08, "pan_x1": 0.14, "zoom0": 1.08, "zoom1": 1.15},
                "puppet_actions": [
                    {"character": "karna", "pose": "plead", "facing": "left", "x": 0.64, "y": 0.80, "scale": 1.02, "action": "dharma_call", "kavach_on": False, "mouth": "sad", "brow": "sad"},
                    {"character": "krishna", "pose": "idle", "facing": "right", "x": 0.32, "y": 0.78, "scale": 0.98, "action": "heavy_silence", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b06_krishna_reminder",
                "scene_id": "sabha_crown",
                "speaker": "krishna",
                "role": "karma_mirror",
                "emotion": "calm_heavy",
                "voice_direction": "Steady heavy truth from Krishna.",
                "hindi_text": "जब अभिमन्यु और द्रोपदी पुकारे, तब धर्म कहाँ था?",
                "target_pause_s": 0.28,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_drone",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.08, "zoom0": 1.04, "zoom1": 1.10},
                "puppet_actions": [
                    {"character": "krishna", "pose": "point", "facing": "right", "x": 0.36, "y": 0.78, "scale": 1.0, "action": "remind_past", "mouth": "open", "brow": "sad"},
                    {"character": "duryodhana", "pose": "shock", "facing": "left", "x": 0.68, "y": 0.78, "scale": 0.96, "action": "sabha_echo", "mouth": "closed", "brow": "furrowed"},
                ],
            },
            {
                "beat_id": "b07_karna_bow_silence",
                "scene_id": "kurukshetra_wheel",
                "speaker": "karna",
                "role": "tragic_acceptance_peak_2",
                "emotion": "tragic_peace",
                "voice_direction": "Quiet tearful peace as Karna lowers his head.",
                "hindi_text": "नियति के सामने मैं मौन हूं केशव।",
                "target_pause_s": 0.75,
                "is_tragic_peak": True,
                "trio_active": False,
                "music_cue": "sarangi_lament",
                "camera_cue": {"pan_x0": 0.08, "pan_x1": 0.14, "zoom0": 1.08, "zoom1": 1.15},
                "puppet_actions": [
                    {"character": "karna", "pose": "kneel", "facing": "left", "x": 0.62, "y": 0.81, "scale": 1.0, "action": "serene_surrender", "kavach_on": False, "mouth": "sad", "brow": "sad"},
                    {"character": "krishna", "pose": "bless", "facing": "right", "x": 0.32, "y": 0.78, "scale": 0.98, "action": "silent_witness", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b08_trio_witness",
                "scene_id": "trio_stage",
                "speaker": "host_krish",
                "role": "tragic_debrief",
                "emotion": "humbled",
                "voice_direction": "Soft humbled comment as Krish.",
                "hindi_text": "तीर लगने पर भी कर्ण के चेहरे पर तेज था।",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_soft",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.05, "zoom0": 1.0, "zoom1": 1.04},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "talk", "facing": "right", "x": 0.26, "y": 0.78, "scale": 0.92, "action": "reflect", "mouth": "open", "brow": "sad"},
                    {"character": "host_trish", "pose": "idle", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "bow_head", "mouth": "closed", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.74, "y": 0.79, "scale": 0.92, "action": "solemn_quiet", "mouth": "closed", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b09_drona_salute",
                "scene_id": "gurukul_rejection",
                "speaker": "drona",
                "role": "teacher_regret",
                "emotion": "remorse",
                "voice_direction": "Quiet regretful tribute by Drona.",
                "hindi_text": "जिसे द्वार से लौटाया, वही युद्ध का सूर्य निकला।",
                "target_pause_s": 0.22,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "bansuri_soft",
                "camera_cue": {"pan_x0": 0.02, "pan_x1": 0.08, "zoom0": 1.0, "zoom1": 1.05},
                "puppet_actions": [
                    {"character": "drona", "pose": "salute", "facing": "right", "x": 0.36, "y": 0.78, "scale": 0.98, "action": "late_respect", "mouth": "open", "brow": "sad"},
                    {"character": "karna", "pose": "proud", "facing": "left", "x": 0.66, "y": 0.79, "scale": 0.98, "action": "radiant_memory", "kavach_on": True, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b10_duryodhana_grief",
                "scene_id": "sabha_crown",
                "speaker": "duryodhana",
                "role": "friend_grief",
                "emotion": "shattered_loyalty",
                "voice_direction": "Broken emotional grief from Duryodhana.",
                "hindi_text": "तुम्हारे बिना अब मुझे यह राज्य नहीं चाहिए।",
                "target_pause_s": 0.22,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "sarangi_grief",
                "camera_cue": {"pan_x0": 0.06, "pan_x1": 0.12, "zoom0": 1.02, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "duryodhana", "pose": "kneel", "facing": "left", "x": 0.50, "y": 0.80, "scale": 0.98, "action": "mourn_friend", "mouth": "sad", "brow": "sad"},
                ],
            },
            {
                "beat_id": "b11_krishna_verdict",
                "scene_id": "kurukshetra_wheel",
                "speaker": "krishna",
                "role": "cosmic_witness",
                "emotion": "reverent_compassion",
                "voice_direction": "Deep eternal verdict spoken by Krishna.",
                "hindi_text": "संसार जब वीरता गिनेगा, पहला नाम कर्ण होगा।",
                "target_pause_s": 0.26,
                "is_tragic_peak": False,
                "trio_active": False,
                "music_cue": "tanpura_bansuri",
                "camera_cue": {"pan_x0": 0.0, "pan_x1": 0.06, "zoom0": 1.02, "zoom1": 1.08},
                "puppet_actions": [
                    {"character": "krishna", "pose": "bless", "facing": "right", "x": 0.34, "y": 0.78, "scale": 1.0, "action": "final_blessing", "mouth": "half", "brow": "sad"},
                    {"character": "karna", "pose": "salute", "facing": "left", "x": 0.66, "y": 0.79, "scale": 0.98, "action": "immortal_honor", "kavach_on": False, "mouth": "closed", "brow": "neutral"},
                ],
            },
            {
                "beat_id": "b12_trio_loop_outro",
                "scene_id": "trio_stage",
                "speaker": "host_trish",
                "role": "sutradhar_reverent_loop",
                "emotion": "reflective_reverent",
                "voice_direction": "Reflective question looping cleanly to Beat 1.",
                "hindi_text": "नियति जीती — पर क्या कर्ण बराबरी पर हारता?",
                "target_pause_s": 0.20,
                "is_tragic_peak": False,
                "trio_active": True,
                "music_cue": "ektara_reverent_loop",
                "camera_cue": {"pan_x0": 0.04, "pan_x1": -0.04, "zoom0": 1.02, "zoom1": 1.06},
                "puppet_actions": [
                    {"character": "host_krish", "pose": "idle", "facing": "right", "x": 0.24, "y": 0.78, "scale": 0.92, "action": "quiet_ponder", "mouth": "closed", "brow": "sad"},
                    {"character": "host_trish", "pose": "talk", "facing": "left", "x": 0.50, "y": 0.77, "scale": 0.92, "action": "loop_prompt", "mouth": "open", "brow": "sad"},
                    {"character": "host_baltiboy", "pose": "idle", "facing": "left", "x": 0.76, "y": 0.79, "scale": 0.92, "action": "silent_respect", "mouth": "closed", "brow": "sad"},
                ],
            },
        ],
    },
]


def _extract_json_object(text: str) -> Dict[str, Any]:
    raw = text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.S)
    if fence:
        raw = fence.group(1)
    else:
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end > start:
            raw = raw[start : end + 1]
    return json.loads(raw)


DYNAMIC_STORY_SEEDS: List[Dict[str, Any]] = [
    {
        "episode_id": "ep_006_gold_tooth_daan",
        "pillar": "sacrifice",
        "title": "मृत्युशैया पर कर्ण का आखिरी दान — सोने का दांत तोड़कर देने की कथा",
        "thesis": "Even dying on the battlefield, Karna broke his own gold tooth to satisfy a poor seeker.",
    },
    {
        "episode_id": "ep_007_bhanumati_dice_trust",
        "pillar": "loyalty",
        "title": "भानुमती और कर्ण की चौसर — जब दुर्योधन ने बिना सोचे भरोसा चुना",
        "thesis": "Pure trust in friendship: Duryodhana walked into a tense moment and trusted Karna blindly.",
    },
    {
        "episode_id": "ep_008_ghatotkacha_vasavi_shakti",
        "pillar": "sacrifice",
        "title": "घटोत्कच पर वासवी शक्ति — अपने दोस्त को बचाने के लिए कर्ण ने अपना आखिरी अस्त्र छोड़ा",
        "thesis": "Saving Duryodhana's army cost Karna the one infallible weapon he saved for Arjun.",
    },
    {
        "episode_id": "ep_009_eklavya_guru_bias",
        "pillar": "injustice",
        "title": "एकलव्य का अंगूठा और कर्ण का अपमान — जब नियम सिर्फ खास लोगों के लिए थे",
        "thesis": "Systemic gatekeeping: talent outside royal bloodlines was silenced by unfair rules.",
    },
    {
        "episode_id": "ep_010_kunti_secret_vow",
        "pillar": "sacrifice",
        "title": "कुंती का गुप्त वचन — एक माँ ने पांच बेटों के लिए पहले बेटे का बलिदान मांगा",
        "thesis": "A mother came late seeking protection for five sons, and Karna gave her his vow without bitterness.",
    },
    {
        "episode_id": "ep_011_shalya_mind_games",
        "pillar": "injustice",
        "title": "सारथी शल्य के ताने — युद्ध के बीच अपनों ने ही कर्ण का मनोबल तोड़ा",
        "thesis": "Fighting external enemies is easy, fighting toxic discouragement beside you is harder.",
    },
    {
        "episode_id": "ep_012_swayamvar_rejection",
        "pillar": "injustice",
        "title": "द्रौपदी स्वयंवर का अपमान — जब भरी सभा में योग्यता से पहले जाति पूछी गई",
        "thesis": "Public humiliation for humble birth forged Karna's lifelong pain and dignity.",
    },
    {
        "episode_id": "ep_013_arjun_chariot_weight",
        "pillar": "noble_end",
        "title": "कर्ण के बाण से अर्जुन का रथ — जब खुद श्रीकृष्ण ने कर्ण की शक्ति मानी",
        "thesis": "Even with Krishna and Hanuman on Arjun's chariot, Karna's arrow pushed it back.",
    },
]


def _try_gemini_episode(
    topic_seed: Dict[str, Any],
    viral_learnings: Dict[str, Any],
    gemini_api_key: str,
    beat_skeleton: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any] | None:
    """Polish viral metadata and (when requested) generate fresh 12-beat Hindi dialogue."""
    if not gemini_api_key:
        return None

    top_pillar = viral_learnings.get("top_pillar", topic_seed.get("pillar", "loyalty"))
    best_hook_note = viral_learnings.get("note", "Strong 0-3s relatable moral dilemma hooks perform best.")

    beats_section = ""
    if beat_skeleton:
        slots = [
            f"{i+1}. speaker={b['speaker']} role={b['role']} emotion={b['emotion']} (6-10 Hindi words)"
            for i, b in enumerate(beat_skeleton)
        ]
        beats_section = (
            "\nAlso generate key `beats_hindi`: a JSON array of EXACTLY 12 concise Hindi Devanagari strings "
            "(total across all 12 lines MUST be 92-108 words for a 47s video) matching these 12 speakers/roles:\n"
            + "\n".join(slots)
        )

    prompt = f"""You are writing a viral 47-second Hindi KTB (Krish, Trish, Baltiboy) folk-art Reels/Shorts episode.
Topic ID: {topic_seed['episode_id']}
Title: {topic_seed['title']}
Core Emotional Thesis: {topic_seed['thesis']}
Recent Channel Viral Learning: top winning pillar is '{top_pillar}'. {best_hook_note}

Return STRICT JSON only with keys:
- yt_title: Viral Hinglish Shorts title under 92 chars with curiosity hook + emoji (must include #shorts)
- yt_desc: High-retention Hinglish YouTube Shorts description (4-6 punchy relatable lines in Roman Hinglish + 1 debate A/B question + hashtags)
- yt_tags: list of 10-12 lowercase search tags
- ig_caption: Viral Hinglish (Roman script Hindi-English mix, NOT Devanagari!) Instagram Reel caption with relatable middle-class/friendship/unfair-system hook + debate question + Save/Share CTA + 10 hashtags
- pinned_comment: 1 sharp debate comment in Hinglish{beats_section}

Keep everything authentic, respectful, emotionally relatable, and free of cringe clickbait."""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={gemini_api_key}"
    )
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = _extract_json_object(text)
        if all(k in parsed for k in ("yt_title", "yt_desc", "yt_tags", "ig_caption")):
            return parsed
    except Exception as exc:
        print(f"[EpisodeBank] Gemini metadata refresh skipped ({exc}); using curated metadata.")
    return None


def build_episode_package(
    episode_spec: Dict[str, Any],
    viral_learnings: Dict[str, Any] | None = None,
    gemini_api_key: str = "",
) -> Dict[str, Any]:
    """Build a strictly validated ScriptBible + platform metadata package."""
    key = gemini_api_key or os.environ.get("GEMINI_API_KEY", "")
    ai_meta = _try_gemini_episode(
        episode_spec,
        viral_learnings or {},
        key,
        beat_skeleton=episode_spec["beats"] if episode_spec.get("dynamic_beats") else None,
    )

    raw_beats: List[Dict[str, Any]] = []
    ai_lines = (ai_meta or {}).get("beats_hindi")
    use_ai_lines = (
        isinstance(ai_lines, list)
        and len(ai_lines) == len(episode_spec["beats"])
        and all(isinstance(s, str) and s.strip() for s in ai_lines)
        and 80 <= sum(_word_count(s) for s in ai_lines) <= 116
    )

    for idx, b in enumerate(episode_spec["beats"], start=1):
        nb = dict(b)
        nb["order"] = idx
        if use_ai_lines:
            nb["hindi_text"] = ai_lines[idx - 1].strip()
        raw_beats.append(nb)

    bible = ScriptBible(
        title=episode_spec["title"],
        thesis=episode_spec["thesis"],
        target_duration_s=TARGET_DURATION_RANGE,
        fps=TARGET_FPS,
        resolution=TARGET_RESOLUTION,
        captions_enabled=False,
        hosts=[dict(h) for h in KTB_HOSTS],
        beats=raw_beats,
    )
    validate_script_bible(bible)

    total_words = sum(_word_count(b["hindi_text"]) for b in bible.beats)
    meta = {
        "episode_id": episode_spec["episode_id"],
        "pillar": episode_spec["pillar"],
        "yt_title": (ai_meta or {}).get("yt_title") or episode_spec["yt_title"],
        "yt_desc": (ai_meta or {}).get("yt_desc") or episode_spec["yt_desc"],
        "yt_tags": (ai_meta or {}).get("yt_tags") or episode_spec["yt_tags"],
        "ig_caption": (ai_meta or {}).get("ig_caption") or episode_spec["ig_caption"],
        "pinned_comment": (ai_meta or {}).get("pinned_comment") or episode_spec["pinned_comment"],
        "total_words": total_words,
        "used_ai_dialogue": use_ai_lines,
    }
    return {"script_bible": bible, "metadata": meta}


def select_next_episode(posted_ids: set[str]) -> Dict[str, Any]:
    """Pick next unposted curated episode, then expand via DYNAMIC_STORY_SEEDS."""
    for ep in EPISODE_CATALOG:
        if ep["episode_id"] not in posted_ids:
            return ep

    for idx, seed in enumerate(DYNAMIC_STORY_SEEDS):
        if seed["episode_id"] not in posted_ids:
            tmpl = dict(EPISODE_CATALOG[idx % len(EPISODE_CATALOG)])
            tmpl["episode_id"] = seed["episode_id"]
            tmpl["pillar"] = seed["pillar"]
            tmpl["title"] = seed["title"]
            tmpl["thesis"] = seed["thesis"]
            tmpl["dynamic_beats"] = True
            return tmpl

    round_idx = len(posted_ids)
    chosen = dict(EPISODE_CATALOG[round_idx % len(EPISODE_CATALOG)])
    chosen["episode_id"] = f"{chosen['episode_id']}_r{round_idx}"
    chosen["dynamic_beats"] = True
    return chosen
