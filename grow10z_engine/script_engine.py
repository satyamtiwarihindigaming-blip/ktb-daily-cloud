"""High-Consumption Dual-Pillar Script & 2026 SMO/SEO Engine for Grow10z.

Alternates cleanly between two complementary high-intent youth growth pillars:
  - Slot 1 (10:00 AM IST) `ai_hacks`: Free AI Tools, Secret Websites & Smart Hacks (Save + Comment Engine)
  - Slot 2 (07:00 PM IST) `dark_psychology`: Dark Psychology, Respect & Harsh Life Truths (DM Share + Loop Engine)

All scripts target 22-30s runtime (~62-78 words), 0-2.5s scroll-stopper hooks,
3 rapid numbered points, crisp Roman Hinglish kinetic captions + clean Devanagari/Hindi
spoken prompts for natural Indian delivery, and an engineered seamless loop.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List
import urllib.request


# Strictly mapped to our verified packed cinema assets in assets/backdrops/
AVAILABLE_BACKDROPS: List[str] = [
    "psych_01_neon_rain",
    "psych_02_chess_king",
    "psych_04_midnight_desk",
    "psych_05_hourglass",
    "tech_01_ai_brain",
    "cyber_grid_dark",
    "cyber_pulse_gold",
]


CURATED_EPISODES: List[Dict[str, Any]] = [
    # ---------- SLOT 1 (V4 HORROR): DAY 01 / 30 — 3 AM LIFT MYSTERY ----------
    {
        "episode_id": "v4_horror_day01_3am_lift",
        "slot": "horror_mystery",
        "hook_badge": "DAY 01 / 30 • 3:00 AM 👁️",
        "cover_headline": "3 AM LIFT",
        "cover_sub": "KHUD KYUN RUKI? 😰",
        "cover_backdrop": "psych_01_neon_rain",
        "yt_title": "Day 01/30: Raat 3 Baje Lift 13th Floor Par Kyun Ruki? 👁️ #shorts #horror",
        "yt_desc": (
            "30 Days 10K Challenge — Day 01/30.\n"
            "Raat 3 baje akela lift me phans jao aur 13th floor ka button khud dab jaye toh kya karoge?\n\n"
            "#shorts #horrorstory #mystery #grow10z"
        ),
        "yt_tags": ["hindi horror story", "3am lift horror", "creepy mystery shorts", "grow10z", "shorts"],
        "ig_caption": (
            "DAY 01 / 30 — Raat 3 baje lift khud 13th floor par kyun ruki? 👁️😨\n\n"
            "End tak dekhna... Day 02 miss mat karna, abhi Follow kar lo! 👇\n\n"
            "#horrorstories #scaryreels #mysteryindia #30daychallenge #grow10z"
        ),
        "pinned_comment": "DAY 01 / 30 — Agar aapke saath raat 3 baje aisa ho toh aap kya karoge? 👇😨",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "DAY 01 / 30 • 3:00 AM",
                "visual_prompt": "9:16 vertical photorealistic horror scene inside a dark dimly lit elevator at 3am, flickering cold fluorescent light, eerie shadows, CCTV grain aesthetic, NO text or words",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "रात के तीन बजे अगर लिफ्ट अचानक तेरहवें फ्लोर पर रुक जाए, तो बाहर मत झांकना।",
                "caption_text": "RAAT 3 BAJE LIFT 13TH FLOOR PAR RUKE, TOH BAHAR MAT JHANKNA",
                "highlight_words": ["3", "BAJE", "13TH", "MAT", "JHANKNA"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • EMPTY CORRIDOR",
                "visual_prompt": "9:16 vertical moody horror shot of a glowing red elevator button number 13 pressed by itself in a dark metal elevator panel, dramatic shadows, photorealistic, NO text",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "अमन नाइट शिफ्ट से लौट रहा था। लिफ्ट खाली थी, पर अचानक तेरह नंबर का बटन खुद जल उठा।",
                "caption_text": "LIFT KHALI THI, PAR 13 NUMBER KA BUTTON KHUD JAL UTHA",
                "highlight_words": ["13", "BUTTON", "KHUD"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • THE DOOR OPENS",
                "visual_prompt": "9:16 vertical creepy horror scene of elevator doors slowly opening into a pitch black foggy apartment hallway, single flickering bulb far away, cinematic suspense, NO text",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "दरवाज़ा खुला तो सामने सिर्फ घना अंधेरा था। और कोने से किसी के धीरे-धीरे चलने की आवाज़ आई।",
                "caption_text": "DARWAZA KHULA TOH ANDHERE SE KADMON KI AAWAZ AAYI",
                "highlight_words": ["ANDHERE", "KADMON", "AAWAZ"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • BEHIND THE GLASS",
                "visual_prompt": "9:16 vertical terrifying horror close-up of a shadowy silhouette with faint glowing eyes standing in the mist just outside an elevator, dramatic rim lighting, photorealistic, NO text",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "अमन ने कांपते हाथ से क्लोज़ बटन दबाया, तभी शीशे में उसे अपने ठीक पीछे कोई खड़ा दिखा।",
                "caption_text": "CLOSE BUTTON DABATE HI SHEESHE MEIN PEECHE KOI KHADA DIKHA",
                "highlight_words": ["SHEESHE", "PEECHE", "KHADA"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "DAY 02 KAL • FOLLOW 👁️",
                "visual_prompt": "9:16 vertical eerie horror shot of an empty elevator closing its doors while a dark handprint slowly fades on the inside glass, moody blue-red lighting, NO text",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "सिक्योरिटी गार्ड ने कहा तेरहवां फ्लोर सालों से सील है। डे टू के लिए अभी फॉलो कर लो।",
                "caption_text": "GUARD BOLA 13TH FLOOR SAALON SE SEAL HAI — DAY 02 KE LIYE FOLLOW KARO",
                "highlight_words": ["13TH", "SEAL", "DAY", "02", "FOLLOW"],
                "sfx": "ui_pop",
            },
        ],
    },
    # ---------- SLOT 1 (V3.3): AI HACKS — CHATGPT 10X PROMPT FORMULA ----------
    {
        "episode_id": "v3_ai_003_chatgpt_10x_prompt",
        "slot": "ai_hacks",
        "hook_badge": "99% GALAT PROMPT 🚨",
        "cover_headline": "BORING CHATGPT?",
        "cover_sub": "3-LINE 10X HACK ⚡",
        "cover_visual": "chatgpt_boring_hook",
        "cover_backdrop": "cyber_pulse_gold",
        "yt_title": "99% Log ChatGPT Galat Use Karte Hain 🤯 3-Line Hack #shorts",
        "yt_desc": (
            "ChatGPT se robot jaisa nahi, top 1% expert jaisa jawab lene ka 3-line formula.\n"
            "Tools & Copy-Paste Prompts: https://satyamtiwarihindigaming-blip.github.io/ktb-daily-cloud/\n\n"
            "#shorts #chatgpt #aitools #grow10z"
        ),
        "yt_tags": ["chatgpt prompt hack", "ai prompts hindi", "grow10z", "shorts", "perplexity ai"],
        "ig_caption": (
            "99% log ChatGPT se boring jawab paate hain kyunki unko ye 3-Line Expert Formula nahi pata! 🤖⚡\n\n"
            "Tools: ChatGPT + Perplexity AI 🔗\n"
            "Mera Copy-Paste 10x Prompt DM chahiye? Pehle @grow10z ko FOLLOW karo aur neeche 'PROMPT' comment karo — bina Follow kiye DM nahi aayega! 👇\n\n"
            "#chatgpt #aitools #techindia #grow10z"
        ),
        "pinned_comment": "ChatGPT + Perplexity AI 10x Copy-Paste Prompt chahiye? Pehle @grow10z ko FOLLOW karo aur 'PROMPT' comment karo — bina Follow kiye DM nahi aayega! 👇🔥",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "CHATGPT BORING REPLY? 🚨",
                "scene_type": "chatgpt_boring_hook",
                "backdrop": "cyber_grid_dark",
                "crop_mode": "macro_center",
                "spoken_text": "चैटजीपीटी से रोबोट जैसा बोरिंग जवाब मिल रहा है? निन्यानवे प्रतिशत लोग ये तीन लाइन्स नहीं लिखते!",
                "caption_text": "CHATGPT SE BORING JAWAB? 99% LOG YE 3 LINES NAHI LIKHTE!",
                "highlight_words": ["BORING", "99%", "3", "LINES"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • ROLE + 3 SAWAL 🧠",
                "scene_type": "chatgpt_role_prompt",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "पहला स्टेप, रोल और सवाल। लिखो तुम बीस साल के एक्सपर्ट हो, और जवाब से पहले मुझसे तीन सवाल पूछो।",
                "caption_text": "01 LIKHO: '20-YR EXPERT BAN JAO AUR JAWAB SE PEHLE 3 SAWAL PUCHHO'",
                "highlight_words": ["01", "EXPERT", "3", "SAWAL"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • PERPLEXITY FACT CHECK ⚡",
                "scene_type": "app_screen_demo",
                "app_key": "perplexity",
                "app_label": "PERPLEXITY AI",
                "app_sub": "REAL DATA + SOURCES",
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "center",
                "spoken_text": "दूसरा स्टेप, असली डेटा और रियल रिसर्च के लिए परप्लेक्सिटी एआई से सोर्स के साथ फैक्ट चेक करो।",
                "caption_text": "02 PERPLEXITY AI SE REAL DATA AUR SOURCES FACT-CHECK KARO",
                "highlight_words": ["02", "PERPLEXITY", "REAL", "SOURCES"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • NO FLUFF RULE 🔥",
                "scene_type": "chatgpt_10x_output",
                "backdrop": "cyber_pulse_gold",
                "crop_mode": "macro_center",
                "spoken_text": "तीसरा स्टेप, बोलो कोई किताबी ज्ञान नहीं, सिर्फ रियल एक्शन स्टेप्स दो। रिजल्ट दस गुना बेहतर होगा।",
                "caption_text": "03 NO FLUFF RULE: SIRF REAL ACTION STEPS MANGO — RESULT 10X BETTER",
                "highlight_words": ["03", "ACTION", "10X", "BETTER"],
                "sfx": "ui_pop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "FOLLOW + COMMENT -> DM",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "PROMPT",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "ये रील कल डिलीट हो सकती है! मेरा कॉपी पेस्ट प्रॉम्प्ट चाहिए? पहले फॉलो और कमेंट करो प्रॉम्प्ट, बिना फॉलो किए डीएम नहीं आएगा!",
                "caption_text": "KAL DELETE! PEHLE FOLLOW + COMMENT 'PROMPT' WARNA DM NAHI AAYEGA 📩",
                "highlight_words": ["FOLLOW", "COMMENT", "'PROMPT'", "DM"],
                "sfx": "slam_drop",
            },
        ],
    },
    # ---------- SLOT 1 (V3.2): AI HACKS — 3 REAL AI APPS WITH LIVE LOGOS & SCREENS ----------
    {
        "episode_id": "v3_ai_002_stop_using_chatgpt",
        "slot": "ai_hacks",
        "hook_badge": "CHATGPT CHHODO ⚡",
        "cover_headline": "STOP CHATGPT?",
        "cover_sub": "3 REAL AI APPS 🔥",
        "cover_visual": "app_screen_demo",
        "cover_backdrop": "tech_01_ai_brain",
        "yt_title": "Stop Using Only ChatGPT! Try These 3 Free AI Apps 🤯 #shorts",
        "yt_desc": (
            "Sirf ChatGPT par time waste mat karo — ye 3 bilkul free AI apps live kaam 10x fast karti hain:\n"
            "1. Perplexity.ai  2. Excalidraw  3. Google NotebookLM\n"
            "Direct links chahiye toh comment mein APPS likho (Pinned Comment & DM check karo)! 👇\n\n"
            "#shorts #aitools #perplexity #notebooklm #grow10z"
        ),
        "yt_tags": ["free ai apps", "perplexity ai", "notebooklm", "excalidraw", "grow10z", "shorts"],
        "ig_caption": (
            "Sirf ChatGPT par depend mat raho — yeh 3 FREE AI Apps aapka 3 ghante ka kaam 30 second mein karti hain! ⚡🤯\n\n"
            "Ye reel shayad kal delete ho jaye, kisi ko batana mat 🤫 Teeno ke direct links chahiye toh\n"
            "comment mein 'APPS' likh do — Pinned Comment & aapke DM dono mein bhejunga! 📩🔥\n\n"
            "#aitools #techindia #studentsindia #grow10z"
        ),
        "pinned_comment": "1. perplexity.ai  2. excalidraw.com  3. notebooklm.google.com — Comment 'APPS' for full PDF Guide! 📩🔥",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "STOP USING ONLY CHATGPT ❌",
                "scene_type": "stop_chatgpt_hook",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "सिर्फ चैटजीपीटी यूज़ करना बंद करो! ये तीन फ्री एआई ऐप्स तुम्हें दस गुना तेज़ बना देंगी।",
                "caption_text": "CHATGPT CHHODO! YE 3 FREE AI APPS 10X FAST HAIN",
                "highlight_words": ["CHATGPT", "3", "FREE", "AI", "10X"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • PERPLEXITY.AI ⚡",
                "scene_type": "app_screen_demo",
                "app_key": "perplexity",
                "app_label": "Perplexity.ai",
                "app_sub": "CITED RESEARCH",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "नंबर एक: परप्लेक्सिटी। गूगल की तरह दस लिंक मत खोलो — ये रियल सोर्स के साथ सीधा जवाब देती है।",
                "caption_text": "01 PERPLEXITY.AI: REAL SOURCE KE SAATH EXACT ANSWER",
                "highlight_words": ["01", "PERPLEXITY.AI:", "REAL", "EXACT"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • EXCALIDRAW AI 🧠",
                "scene_type": "app_screen_demo",
                "app_key": "excalidraw",
                "app_label": "Excalidraw.com",
                "app_sub": "INSTANT DIAGRAMS",
                "backdrop": "cyber_grid_dark",
                "crop_mode": "center",
                "spoken_text": "नंबर दो: एक्सकैलिड्रॉ। सिर्फ एक लाइन लिखो और पूरा प्रोजेक्ट फ्लोचार्ट सेकंडों में तैयार।",
                "caption_text": "02 EXCALIDRAW: 1 LINE SE PRO FLOWCHART READY",
                "highlight_words": ["02", "EXCALIDRAW:", "PRO", "FLOWCHART"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • GOOGLE NOTEBOOK LM 📄",
                "scene_type": "app_screen_demo",
                "app_key": "notebooklm",
                "app_label": "NotebookLM",
                "app_sub": "FREE GOOGLE AI",
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "center",
                "spoken_text": "नंबर तीन: नोटबुक एलएम। सौ पेज की पीडीएफ डालो — और पूरा माइंडमैप व ऑडियो समरी पाओ।",
                "caption_text": "03 NOTEBOOK LM: 100 PAGE PDF SE MINDMAP & AUDIO",
                "highlight_words": ["03", "NOTEBOOK", "100", "MINDMAP"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "KAL DELETE KAR DUNGA ⚠️",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "APPS",
                "backdrop": "cyber_pulse_gold",
                "crop_mode": "center",
                "spoken_text": "ये रील कल डिलीट हो सकती है, किसी को बताना मत। लिंक चाहिए? कमेंट करो ऐप्स — पिन कमेंट और डीएम दोनों में मिलेगा!",
                "caption_text": "KAL DELETE! COMMENT 'APPS' — LINK PINNED & DM MEIN HAI 📩",
                "highlight_words": ["DELETE!", "COMMENT", "'APPS'", "PINNED", "DM"],
                "sfx": "ui_pop",
            },
        ],
    },
    # ---------- SLOT 1 (V3): AI HACKS — KAL EXAM & 100 PAGE PDF ----------
    {
        "episode_id": "v3_ai_001_kal_exam_100page_pdf",
        "slot": "ai_hacks",
        "hook_badge": "KAL EXAM HAI?! 😰",
        "cover_headline": "100 PAGE PDF?",
        "cover_sub": "2 MIN MEIN PASS ⚡",
        "cover_visual": "exam_pdf_panic",
        "cover_backdrop": "tech_01_ai_brain",
        "yt_title": "Kal Exam Hai & 100 Page PDF Baaki? Yeh AI Trick Try Karo 🤯 #shorts",
        "yt_desc": (
            "Kal exam hai aur abhi tak 100 page ki PDF kholi tak nahi? Ye free AI workflow 2 minute mein\n"
            "Mindmap + Short Notes + Important Questions nikaal deta hai! Direct link chahiye toh comment mein EXAM likho 👇\n\n"
            "#shorts #examhacks #aitools #grow10z"
        ),
        "yt_tags": ["exam hacks ai", "100 page pdf summary ai", "study ai tools hindi", "grow10z", "shorts"],
        "ig_caption": (
            "Kal exam hai aur 100 page ki PDF dekh ke dimaag ghoom raha hai? 😰📄\n\n"
            "Ye reel shayad kal delete ho jaye — kisi ko batana mat 🤫 Direct link aur exact prompt chahiye toh\n"
            "comment mein 'EXAM' likh do — seedha aapke DM mein aayega! 📩🔥\n\n"
            "#aitools #examhacks #studentsindia #grow10z"
        ),
        "pinned_comment": "Comment mein 'EXAM' likho — direct website link + prompt abhi DM check karo! 📩🤫",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "KAL EXAM HAI?! 😰",
                "scene_type": "exam_pdf_panic",
                "backdrop": "cyber_grid_dark",
                "crop_mode": "center",
                "spoken_text": "कल एग्जाम है... सौ पेज की पीडीएफ सामने पड़ी है और कुछ नहीं आता?",
                "caption_text": "KAL EXAM HAI? 100 PAGE KI PDF HAI AUR KUCH NAHI AATA?",
                "highlight_words": ["KAL", "EXAM", "100", "PAGE", "KUCH"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • DROP 100 PAGE PDF 📄",
                "scene_type": "pdf_drop_scan",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "घबराओ मत। इस फ्री एआई टूल में पूरी पीडीएफ डालते ही दो मिनट में सब क्लियर हो जाएगा।",
                "caption_text": "FREE AI TOOL MEIN PDF DAALTE HI 2 MIN MEIN SAB CLEAR!",
                "highlight_words": ["FREE", "AI", "PDF", "2", "MIN"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • INSTANT MINDMAP 🧠",
                "scene_type": "mindmap_notes_pop",
                "backdrop": "cyber_grid_dark",
                "crop_mode": "center",
                "spoken_text": "पहले पूरे चैप्टर का फ्लोचार्ट माइंडमैप बनेगा, फिर हर टॉपिक के क्रिस्प शॉर्ट नोट्स तैयार।",
                "caption_text": "INSTANT FLOWCHART MINDMAP AUR CRISP SHORT NOTES READY!",
                "highlight_words": ["MINDMAP", "SHORT", "NOTES", "READY"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • MOST EXPECTED Qs ⚡",
                "scene_type": "expected_qs_highlight",
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "center",
                "spoken_text": "और लास्ट में सीधे एग्जाम में आने वाले टॉप दस प्रश्न खुद बाहर निकल आएंगे।",
                "caption_text": "EXAM MEIN AANE WALE TOP 10 QUESTIONS KHUD NIKAL AAYENGE!",
                "highlight_words": ["TOP", "10", "QUESTIONS"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "KAL DELETE KAR DUNGA ⚠️",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "EXAM",
                "backdrop": "cyber_pulse_gold",
                "crop_mode": "center",
                "spoken_text": "ये रील कल डिलीट कर दूंगा, किसी को बताना मत। लिंक चाहिए? कमेंट करो एग्जाम — पिन कमेंट और डीएम दोनों में मिलेगा!",
                "caption_text": "KAL DELETE! COMMENT 'EXAM' — LINK PINNED & DM MEIN HAI 📩",
                "highlight_words": ["DELETE", "COMMENT", "'EXAM'", "DM"],
                "sfx": "ui_pop",
            },
        ],
    },
    # ---------- SLOT 2 (V3.2): DARK PSYCHOLOGY — FAKE BUSY / LATE REPLY EXPOSED ----------
    {
        "episode_id": "v3_psych_002_fake_busy_late_reply",
        "slot": "dark_psychology",
        "hook_badge": "ONLINE HOKAR BHI LATE REPLY? 👁️",
        "cover_headline": "LATE REPLY TRAP?",
        "cover_sub": "EGO GAME EXPOSED ⚡",
        "cover_visual": "chat_ignored",
        "cover_backdrop": "psych_01_neon_rain",
        "yt_title": "Online Hokar Bhi Late Reply? Yeh Dark Trap Samjho 👁️ #shorts",
        "yt_desc": (
            "Koi online dikh kar bhi 4 ghante baad reply kare toh samajh jao woh kya game khel raha hai.\n"
            "Follow @grow10z + Comment 'REPLY' — full counter script DM mein milega! 👇\n\n"
            "#shorts #darkpsychology #respect #grow10z"
        ),
        "yt_tags": ["late reply psychology", "dark psychology hindi", "fake busy trap", "respect", "grow10z", "shorts"],
        "ig_caption": (
            "Online hokar bhi koi 4 ghante baad reply de? Samajh jao yeh 'False Scarcity Trap' hai! 👁️⚡\n\n"
            "Exact Hinglish counter reply chahiye? Pehle FOLLOW karo aur comment mein 'REPLY' likho —\n"
            "bina Follow kiye DM nahi aayega! 📩🤫\n\n"
            "#darkpsychology #respect #mindsetindia #grow10z"
        ),
        "pinned_comment": "1. Follow @grow10z  2. Comment 'REPLY' — Exact counter message seedha DM mein aayega! 📩👁️",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "ONLINE HOKAR BHI IGNORE? 👁️",
                "scene_type": "chat_ignored",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "कोई ऑनलाइन होकर भी तुम्हें चार घंटे बाद रिप्लाई दे... तो वो बिज़ी नहीं, तुम्हारी वैल्यू टेस्ट कर रहा है।",
                "caption_text": "ONLINE HOKAR 4 GHANTE LATE REPLY? YEH EGO TEST HAI!",
                "highlight_words": ["ONLINE", "LATE", "REPLY?", "EGO", "TEST"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • FALSE SCARCITY TRAP 🧠",
                "scene_type": "brain_open_loop",
                "backdrop": "psych_05_hourglass",
                "crop_mode": "center",
                "spoken_text": "इसे फॉल्स स्केयरसिटी कहते हैं — जानबूझकर देर से रिप्लाई ताकि तुम बार-बार फोन चेक करो।",
                "caption_text": "01 FALSE SCARCITY: JAAN-BOOJH KAR DELAY TAAKI TUM CHASE KARO",
                "highlight_words": ["01", "FALSE", "SCARCITY:", "CHASE"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • MIRROR SILENCE 👁️",
                "scene_type": "eye_stare_3s",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "जवाब में शिकायत मत करो। तीन सेकंड सांस लो, और जब वो मैसेज करें... बिल्कुल उतना ही लेट और छोटा रिप्लाई दो।",
                "caption_text": "02 SHIKAYAT MAT KARO — UTNA HI LATE AUR SHORT REPLY DO",
                "highlight_words": ["02", "SHIKAYAT", "SHORT", "REPLY"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • INSTANT POWER FLIP 👑",
                "scene_type": "ego_power_scale",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "center",
                "spoken_text": "जब तुम चेज़ करना बंद कर देते हो, उनका ईगो टूटता है और पावर तुम्हारे हाथ आती है।",
                "caption_text": "03 CHASE BAND = UNKA EGO DOWN, YOUR VALUE 100%",
                "highlight_words": ["03", "CHASE", "BAND", "VALUE", "100%"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "FOLLOW + COMMENT FOR DM ⚠️",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "REPLY",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "center",
                "spoken_text": "ये रील कल डिलीट कर दूंगा! पूरा काउंटर रिप्लाई चाहिए? पहले फॉलो और कमेंट करो रिप्लाई — बिना फॉलो किए डीएम नहीं आएगा!",
                "caption_text": "KAL DELETE! PEHLE FOLLOW + COMMENT 'REPLY' WARNA DM NAHI AAYEGA 📩",
                "highlight_words": ["FOLLOW", "COMMENT", "'REPLY'", "DM"],
                "sfx": "ui_pop",
            },
        ],
    },
    # ---------- SLOT 2 (V3): DARK PSYCHOLOGY — 3s IGNORE TRAP ----------
    {
        "episode_id": "v3_psych_001_ignore_3sec_trap",
        "slot": "dark_psychology",
        "hook_badge": "KOI IGNORE KARE TOH? 👁️",
        "cover_headline": "IGNORE KARE TOH?",
        "cover_sub": "3s EGO TRAP ⚡",
        "cover_visual": "eye_stare_3s",
        "cover_backdrop": "psych_01_neon_rain",
        "yt_title": "Koi Ignore Kare Toh Yeh 3-Second Trap Use Karo 👁️🤫 #shorts",
        "yt_desc": (
            "Jab koi aapko jaan-boojhkar ignore kare toh safai mat do — Dark Psychology ka ye 3-Second Rule use karo.\n"
            "Poora secret guide chahiye toh comment mein MIND likho! 👇\n\n"
            "#shorts #darkpsychology #respect #grow10z"
        ),
        "yt_tags": ["dark psychology hindi", "ignore psychology", "3 second rule", "respect hacks", "grow10z", "shorts"],
        "ig_caption": (
            "Koi jaan-boojhkar ignore kare toh bheekh mat maango — yeh 3-Second Dark Trap use karo! 👁️⚡\n\n"
            "Ye reel shayad kal delete kar du, kisi ko batana mat 🤫 Poora Dark Mindset breakdown chahiye toh\n"
            "comment mein 'MIND' likho — seedha aapke DM mein bhejunga! 📩🔥\n\n"
            "#darkpsychology #respect #mindsetindia #grow10z"
        ),
        "pinned_comment": "Kya kisi ne aapko ignore kiya hai? Comment mein 'MIND' likho — seedha DM check karo! 📩👁️",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "KOI IGNORE KARE TOH? 👁️",
                "scene_type": "chat_ignored",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "कोई तुम्हें जानबूझकर इग्नोर करे... तो भीख मत मांगो। ये तीन सेकंड डार्क ट्रैप आज़माओ।",
                "caption_text": "KOI IGNORE KARE TOH BHEEKH MAT MAANGO! YE 3s DARK TRAP USE KARO",
                "highlight_words": ["IGNORE", "BHEEKH", "3S", "DARK", "TRAP"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • 3 SECOND STARE 👁️",
                "scene_type": "eye_stare_3s",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "नंबर एक: तुरंत जवाब मत दो। पूरे तीन सेकंड चुप रहकर उनकी आंखों में देखो।",
                "caption_text": "01 TURANT JAWAB MAT DO: 3 SECOND CHUP AUR AANKHON MEIN DEKHO",
                "highlight_words": ["01", "3", "SECOND", "CHUP", "AANKHON"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • OPEN-LOOP TRAP 🧠",
                "scene_type": "brain_open_loop",
                "backdrop": "psych_05_hourglass",
                "crop_mode": "center",
                "spoken_text": "नंबर दो: छोटा सवाल पूछकर रुक जाओ। अधूरा लूप दिमाग को अंदर से तोड़ देता है।",
                "caption_text": "02 ADHOORA SAWAAL POOCH KAR RUK JAO — DIMAAG TOOT JAATA HAI",
                "highlight_words": ["02", "ADHOORA", "DIMAAG", "TOOT"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • POWER SHIFT 👑",
                "scene_type": "ego_power_scale",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "center",
                "spoken_text": "नंबर तीन: हल्की मुस्कान के साथ तुरंत निकल जाओ। अब सारा कंट्रोल तुम्हारा है।",
                "caption_text": "03 HALKI MUSKAAN + WALK AWAY — AB SAARA CONTROL TUMHARA HAI",
                "highlight_words": ["03", "WALK", "AWAY", "CONTROL"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "KAL DELETE KAR DUNGA ⚠️",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "MIND",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "center",
                "spoken_text": "ये रील कल डिलीट कर दूंगा, किसी को बताना मत। पूरा रूल डीएम में चाहिए? कमेंट करो... माइंड!",
                "caption_text": "KAL DELETE! KISI KO BATANA MAT — COMMENT 'MIND' FOR DM 📩",
                "highlight_words": ["DELETE", "COMMENT", "'MIND'", "DM"],
                "sfx": "ui_pop",
            },
        ],
    },
    # ---------- SLOT 1: AI HACKS (SAVE & FOLLOW ENGINE) ----------
    {
        "episode_id": "v2_ai_001_3_free_ai_websites",
        "slot": "ai_hacks",
        "hook_badge": "3 FREE AI WEBSITES 🔥",
        "cover_headline": "3 FREE AI TOOLS",
        "cover_sub": "KAAM 10X FAST ⚡",
        "cover_backdrop": "tech_01_ai_brain",
        "yt_title": "3 Free AI Websites Jo Kaam 10x Fast Karengi 🤯 #shorts #aitools",
        "yt_desc": (
            "Students aur creators ke liye 3 bilkul free AI tools jo time bacha dengi.\n"
            "Kaunsi website pehle try karoge — 1, 2 ya 3? Comment mein batao! 👇\n\n"
            "#shorts #aitools #grow10z"
        ),
        "yt_tags": ["free ai tools", "ai websites hindi", "productivity hacks", "grow10z", "shorts", "tech hinglish"],
        "ig_caption": (
            "Ye 3 FREE AI websites tumhare 4 ghante ka kaam 10 minute mein khatam kar dengi! ⚡🤯\n\n"
            "Naam bhool jao usse pehle Save kar lo, aur apne us dost ko DM bhejo jo abhi tak sab manually karta hai! 👇\n\n"
            "#aitools #techindia #productivity #grow10z"
        ),
        "pinned_comment": "Inme se kaunsa tool pehle try karoge — Gamma, NotebookLM ya Perplexity? 👇",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "रुको! ये तीन फ्री एआई वेबसाइट्स तुम्हारा चार घंटे का काम दस मिनट में कर देंगी।",
                "caption_text": "RUKO! YE 3 FREE AI WEBSITES 4 GHANTE KA KAAM 10 MIN MEIN KARENGI",
                "highlight_words": ["3", "FREE", "AI", "10", "MIN"],
                "sfx": "boom_riser",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • PERPLEXITY",
                "backdrop": "cyber_grid_dark",
                "crop_mode": "macro_center",
                "spoken_text": "पहली, परप्लेक्सिटी एआई। गूगल पर दस लिंक खोलना बंद करो, यहाँ सीधा सोर्स के साथ असली जवाब मिलता है।",
                "caption_text": "01 PERPLEXITY AI: GOOGLE CHHODO, SEEDHA SOURCE KE SAATH EXACT ANSWER PAO",
                "highlight_words": ["01", "PERPLEXITY", "EXACT"],
                "sfx": "pop",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • GAMMA APP",
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "macro_top",
                "spoken_text": "दूसरी, गामा डॉट ऐप। सिर्फ एक टॉपिक लिखो और तीस सेकंड में पूरी प्रोफेशनल पीपीटी तैयार।",
                "caption_text": "02 GAMMA.APP: SIRF TOPIC LIKHO AUR 30 SECOND MEIN PRO PPT READY",
                "highlight_words": ["02", "GAMMA.APP", "30", "SECOND", "PPT"],
                "sfx": "whoosh_pop",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • NOTEBOOK LM",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "macro_center",
                "spoken_text": "तीसरी, नोटबुक एलएम। सौ पेज की पीडीएफ डालो और ये तुरंत उसका आसान समरी पॉडकास्ट बना देगी।",
                "caption_text": "03 NOTEBOOK LM: 100 PAGE PDF DAALO AUR INSTANT SUMMARY AUDIO PAO",
                "highlight_words": ["03", "NOTEBOOK", "100", "PAGE", "SUMMARY"],
                "sfx": "impact_pop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "SAVE BEFORE GONE 👇",
                "backdrop": "cyber_pulse_gold",
                "crop_mode": "center",
                "spoken_text": "नाम भूलने से पहले अभी सेव कर लो, वरना फिर कहोगे...",
                "caption_text": "ABHI SAVE KAR LO WARNA PHIR KAHOGE...",
                "highlight_words": ["SAVE", "KAR", "LO"],
                "sfx": "whoosh",
            },
        ],
    },
    # ---------- SLOT 2: DARK PSYCHOLOGY (DM SHARE & LOOP ENGINE) ----------
    {
        "episode_id": "v2_psych_001_silence_power",
        "slot": "dark_psychology",
        "hook_badge": "DARK PSYCHOLOGY 🧠",
        "cover_headline": "CHUP REHNE",
        "cover_sub": "KI ASLI POWER ⚡",
        "cover_backdrop": "psych_02_chess_king",
        "yt_title": "Chup Rehne Walon Se Log Darte Kyun Hain? 🧠 #shorts #psychology",
        "yt_desc": (
            "Har jagah safai dena band karo — jab aap chup rehna seekh lete ho, poora game palat jaata hai.\n"
            "Tum zyadatar chup rehte ho ya turant react karte ho? 👇\n\n"
            "#shorts #darkpsychology #mindset"
        ),
        "yt_tags": ["dark psychology hindi", "power of silence", "respect psychology", "mindset hinglish", "grow10z", "shorts"],
        "ig_caption": (
            "Har baat par safai dena band karo — chup rehne ki power jis din samajh gaye, log khud izzat denge! 🧠♟️\n\n"
            "Full Dark Psychology Guide DM chahiye? Pehle @grow10z ko FOLLOW karo aur neeche 'SILENCE' comment karo (bina Follow ke DM nahi aayega)! 👇\n\n"
            "#darkpsychology #mindsetindia #hinglishreels #grow10z"
        ),
        "pinned_comment": "Power of Silence Cheat Sheet chahiye? Pehle @grow10z ko FOLLOW karo aur 'SILENCE' comment karo — bina Follow kiye DM nahi aayega! 👇🔥",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "STOP EXPLAINING 🚨",
                "scene_type": "eye_stare_3s",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "macro_top",
                "spoken_text": "जो हर किसी को हर बात पर सफाई देते हैं, लोग उनकी इज्जत करना बंद कर देते हैं।",
                "caption_text": "JO HAR BAAT PAR SAFAI DETE HAIN, LOG UNKI IZZAT BAND KAR DETE HAIN",
                "highlight_words": ["SAFAI", "IZZAT", "BAND"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • SCARCITY RULE",
                "scene_type": "ego_power_scale",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "center",
                "spoken_text": "पहला नियम, कम बोलो। जब तुम्हारे शब्द कीमती होंगे, तो लोग तुम्हारी खामोशी से भी डरेंगे।",
                "caption_text": "01 KAM BOLO: JAB SHABD KEEMTI HONGE, LOG KHAMOSHI SE BHI DARENGE",
                "highlight_words": ["01", "KAM", "BOLO", "KHAMOSHI"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • ZERO REACTION",
                "scene_type": "brain_open_loop",
                "backdrop": "psych_05_hourglass",
                "crop_mode": "macro_center",
                "spoken_text": "दूसरा नियम, उकसाने पर रिएक्ट मत करो। जो तुम्हें कंट्रोल नहीं कर सकता, वो खुद हार जाता है।",
                "caption_text": "02 ZERO REACTION: JO TUMHEIN CONTROL NA KAR SAKE, WOH KHUD HAAR JAATA HAI",
                "highlight_words": ["02", "ZERO", "REACTION", "CONTROL"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • SILENT WORK",
                "scene_type": "dynamic_card",
                "visual_title": "SILENT POWER ♟️",
                "visual_sub": "3 GOLDEN RULES",
                "visual_points": ["1. Zero Over-Explaining 🤐", "2. Calm 3-Sec Pause ⏳", "3. Results Speak Louder ⚡"],
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "center",
                "spoken_text": "तीसरा नियम, अपने अगले कदम किसी को मत बताओ। रिजल्ट का शोर हमेशा बातों से बड़ा होता है।",
                "caption_text": "03 NEXT MOVE HIDE RAKHO: RESULT KA SHOR HAMESHA BAATON SE BADA HOTA HAI",
                "highlight_words": ["03", "RESULT", "SHOR", "BADA"],
                "sfx": "ui_pop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "FOLLOW + COMMENT -> DM",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "SILENCE",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "macro_top",
                "spoken_text": "ये रील कल डिलीट हो सकती है। पूरी गाइड के लिए अभी फॉलो और कमेंट करो साइलेंस, बिना फॉलो किए डीएम नहीं आएगा।",
                "caption_text": "REEL DELETE SE PEHLE FOLLOW + COMMENT 'SILENCE' — BINA FOLLOW DM NAHI AAYEGA!",
                "highlight_words": ["FOLLOW", "COMMENT", "SILENCE", "DM"],
                "sfx": "slam_drop",
            },
        ],
    },
    # ---------- SLOT 1: AI HACKS #2 ----------
    {
        "episode_id": "v2_ai_002_chatgpt_prompt_hack",
        "slot": "ai_hacks",
        "hook_badge": "CHATGPT SECRET ⚡",
        "cover_headline": "99% GALAT PROMPT",
        "cover_sub": "YE 1 TRICK DEKHO 🧠",
        "cover_backdrop": "cyber_pulse_gold",
        "yt_title": "99% Log ChatGPT Galat Use Karte Hain 🤯 #shorts #chatgpt",
        "yt_desc": (
            "ChatGPT se robot jaisa nahi, top 1% expert jaisa jawab lene ka 1 simple formula.\n"
            "Try karke dekhna — farq turant dikhega! 👇\n\n"
            "#shorts #chatgpt #aitools"
        ),
        "yt_tags": ["chatgpt prompt hack", "ai prompts hindi", "grow10z", "shorts", "chatgpt tricks"],
        "ig_caption": (
            "99% log ChatGPT se boring jawab paate hain kyunki unko ye 1 Role-Context formula nahi pata! 🤖⚡\n\n"
            "Is Reel ko Save kar lo aur apne dost ko DM karo jo har kaam AI se karwata hai! 👇\n\n"
            "#chatgpt #aiprompts #techindia #grow10z"
        ),
        "pinned_comment": "Aap ChatGPT kis kaam ke liye sabse zyada use karte ho — Study, Coding ya Content? 👇",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "macro_center",
                "spoken_text": "निन्यानवे प्रतिशत लोग चैटजीपीटी गलत तरीके से इस्तेमाल करते हैं, इसलिए बोरिंग जवाब मिलता है।",
                "caption_text": "99% LOG CHATGPT GALAT USE KARTE HAIN, ISLIYE BORING ANSWER MILTA HAI",
                "highlight_words": ["99%", "CHATGPT", "GALAT", "BORING"],
                "sfx": "boom_riser",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • ROLE + EXPERIENCE",
                "backdrop": "cyber_grid_dark",
                "crop_mode": "center",
                "spoken_text": "पहला स्टेप, हमेशा रोल दो। लिखो कि तुम बीस साल के एक्सपर्ट हो और मेरी प्रॉब्लम सॉल्व करो।",
                "caption_text": "01 ROLE DO: LIKHO 'TUM 20 SAAL KE EXPERT HO' TAB ASLI DIMAAG CHALEGA",
                "highlight_words": ["01", "ROLE", "20", "EXPERT"],
                "sfx": "pop",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • ASK QUESTIONS BACK",
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "center",
                "spoken_text": "दूसरा स्टेप, आखिर में ये लाइन जोड़ो कि जवाब देने से पहले मुझसे तीन जरूरी सवाल पूछो।",
                "caption_text": "02 YE LINE JODO: 'JAWAB SE PEHLE MUJHSE 3 CLEAR SAWAL PUCHHO'",
                "highlight_words": ["02", "3", "CLEAR", "SAWAL"],
                "sfx": "whoosh_pop",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • NO FLUFF RULE",
                "backdrop": "cyber_pulse_gold",
                "crop_mode": "macro_center",
                "spoken_text": "तीसरा स्टेप, बोलो कोई किताबी ज्ञान नहीं, सिर्फ रियल एक्शन स्टेप्स दो। रिजल्ट दस गुना बेहतर होगा।",
                "caption_text": "03 NO FLUFF RULE: SIRF REAL ACTION STEPS MANGO — RESULT 10X BETTER HOGA",
                "highlight_words": ["03", "ACTION", "10X", "BETTER"],
                "sfx": "impact_pop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "SAVE THIS PROMPT 🔥",
                "backdrop": "tech_01_ai_brain",
                "crop_mode": "center",
                "spoken_text": "अभी सेव कर लो, वरना फिर कहोगे कि...",
                "caption_text": "ABHI SAVE KAR LO, WARNA PHIR KAHOGE...",
                "highlight_words": ["SAVE", "KAR", "LO"],
                "sfx": "whoosh",
            },
        ],
    },
    # ---------- SLOT 2: DARK PSYCHOLOGY #2 ----------
    {
        "episode_id": "v2_psych_002_fake_friends_test",
        "slot": "dark_psychology",
        "hook_badge": "REALITY CHECK 💔",
        "cover_headline": "NAQLI DOST",
        "cover_sub": "AISE PEHCHANO 👀",
        "cover_backdrop": "psych_01_neon_rain",
        "yt_title": "Bure Waqt Mein Naqli Dost Kaise Pehchane? 👀 #shorts #psychology",
        "yt_desc": (
            "Zindagi sab kuch sikha deti hai jab waqt kharab ho — ye 3 signs kabhi jhooth nahi bolte.\n"
            "Kya aapke saath bhi aisa hua hai? Comment mein likho 👇\n\n"
            "#shorts #psychology #realitycheck"
        ),
        "yt_tags": ["fake friends psychology", "bura waqt status", "hinglish mindset", "grow10z", "shorts"],
        "ig_caption": (
            "Accha waqt bheed laata hai, par bura waqt asli chehre dikha deta hai! 💔⚡\n\n"
            "Real Circle Checklist DM chahiye? Pehle @grow10z ko FOLLOW karo aur 'REAL' comment karo — bina Follow DM nahi aayega! 👇\n\n"
            "#darkpsychology #realitycheck #hinglishreels #grow10z"
        ),
        "pinned_comment": "Fake Friends Detector Checklist chahiye? Pehle @grow10z ko FOLLOW karo aur 'REAL' comment karo — bina Follow DM nahi aayega! 👇🔥",
        "beats": [
            {
                "beat_id": "b1_hook",
                "badge": "REALITY CHECK 💔",
                "scene_type": "hook_alert",
                "visual_title": "FAKE FRIENDS TEST",
                "visual_sub": "BURA WAQT ALERT",
                "visual_points": ["Accha Waqt = Bheed 👥", "Bura Waqt = Asli Chehre 🔍", "3 Signs Mat Bhoolna ⚠️"],
                "backdrop": "psych_05_hourglass",
                "crop_mode": "center",
                "spoken_text": "अच्छा वक्त भीड़ लाता है, लेकिन बुरा वक्त सिर्फ एक मिनट में असली चेहरे दिखा देता है।",
                "caption_text": "ACCHA WAQT BHEED LAATA HAI, PAR BURA WAQT ASLI CHEHRE DIKHA DETA HAI",
                "highlight_words": ["BHEED", "BURA", "WAQT", "CHEHRE"],
                "sfx": "slam_drop",
            },
            {
                "beat_id": "b2_pt1",
                "badge": "01 • ENERGY SHIFT",
                "scene_type": "chat_ignored",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "center",
                "spoken_text": "पहला साइन, जब तुम्हारी जेब खाली हो और अचानक उनके फोन व्यस्त आने लगें, समझ जाओ।",
                "caption_text": "01 JEB KHALI HOTE HI JINKE CALL BUSY AANE LAGEIN, UNSE DOOR HO JAO",
                "highlight_words": ["01", "JEB", "KHALI", "BUSY"],
                "sfx": "radar_lock",
            },
            {
                "beat_id": "b3_pt2",
                "badge": "02 • SILENT JEALOUSY",
                "scene_type": "brain_open_loop",
                "backdrop": "psych_02_chess_king",
                "crop_mode": "macro_center",
                "spoken_text": "दूसरा साइन, जो तुम्हारे दुख में तो साथ दिखे पर तुम्हारी छोटी जीत पर मुस्कान खो दे।",
                "caption_text": "02 JO TUMHARI CHHOTI JEET PAR KHUSH NA HO, WOH KABHI APNA NAHI THA",
                "highlight_words": ["02", "JEET", "KHUSH", "APNA"],
                "sfx": "glitch_riser",
            },
            {
                "beat_id": "b4_pt3",
                "badge": "03 • PROTECT YOUR CIRCLE",
                "scene_type": "ego_power_scale",
                "backdrop": "psych_04_midnight_desk",
                "crop_mode": "macro_top",
                "spoken_text": "तीसरा नियम, सौ नकली लोगों से बेहतर है सिर्फ दो लोग जो पीठ पीछे भी तुम्हारे साथ हों।",
                "caption_text": "03 100 NAQLI LOGON SE BEHTAR HAIN 2 LOG JO PEETH PEECHE BHI SAATH HON",
                "highlight_words": ["03", "100", "2", "SAATH"],
                "sfx": "ui_pop",
            },
            {
                "beat_id": "b5_loop",
                "badge": "FOLLOW + COMMENT -> DM",
                "scene_type": "dm_delete_loop",
                "dm_keyword": "REAL",
                "backdrop": "psych_01_neon_rain",
                "crop_mode": "macro_top",
                "spoken_text": "ये रील कल डिलीट हो सकती है। पूरी चेकलिस्ट के लिए अभी फॉलो और कमेंट करो रियल, बिना फॉलो किए डीएम नहीं आएगा।",
                "caption_text": "REEL DELETE SE PEHLE FOLLOW + COMMENT 'REAL' — BINA FOLLOW DM NAHI AAYEGA!",
                "highlight_words": ["FOLLOW", "COMMENT", "REAL", "DM"],
                "sfx": "slam_drop",
            },
        ],
    },
]


DYNAMIC_TOPIC_SEEDS: List[Dict[str, str]] = [
    {"slot": "horror_mystery", "topic": "Raat 2:47 AM par ek unknown number se missed call aur bahar kadmon ki aawaz"},
    {"slot": "dark_psychology", "topic": "Overthinking band karne ka 1 psychological switch jab raat ko neend na aaye"},
    {"slot": "horror_mystery", "topic": "Foggy highway par akeli white car aur rear-view mirror me dikhta saya"},
    {"slot": "dark_psychology", "topic": "Log tumhari ijjat tabhi karte hain jab tum 'No' bolna seekh lete ho — 3 rules"},
    {"slot": "horror_mystery", "topic": "Purani haveli ke band kamre ka rusted lock aur sheeshe me khud hilti parchhai"},
    {"slot": "dark_psychology", "topic": "3-Second Eye Contact rule: baat karte waqt nazar churane wale ka dimaag kaise pakde"},
    {"slot": "horror_mystery", "topic": "Raat ki aakhri local train ka khali dabba aur flickering light me window reflection"},
    {"slot": "dark_psychology", "topic": "6 mahine gayab ho jao bina kisi ko bataye — The Quiet Comeback psychology"},
]


def _extract_json(text: str) -> Dict[str, Any]:
    raw = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.S)
    if m:
        raw = m.group(1)
    else:
        a, b = raw.find("{"), raw.rfind("}")
        if a != -1 and b > a:
            raw = raw[a : b + 1]
    return json.loads(raw)


def _generate_gemini_episode(
    slot: str,
    topic_hint: str,
    viral_learnings: Dict[str, Any],
    episode_id: str,
    gemini_api_key: str,
) -> Dict[str, Any] | None:
    """Use Gemini 2.5 Flash to create a complete 22-30s high-retention Hinglish script."""
    if not gemini_api_key:
        return None

    win_note = viral_learnings.get("note", "Keep 0-2.5s relatable crisis hook personal + Comment-DM CTA.")
    backdrop_list = ", ".join(AVAILABLE_BACKDROPS)
    scene_list = "hook_alert, dynamic_card, chat_ignored, eye_stare_3s, brain_open_loop, ego_power_scale, dm_delete_loop"

    prompt = f"""You are the Lead Viral Director for 'Grow10z' (India's sharpest 10x youth growth channel on IG Reels & YT Shorts).
Generate a 22-27 second viral Hinglish vertical motion-graphics script for:
Slot Pillar: {slot}
Topic Seed: {topic_hint}
Analytics Guidance: {win_note}

Rules for MAXIMUM consumption:
1. Write 6 to 10 fast-paced movie beats (`b1_hook`, `b2_...`, ..., `bN_loop`) — do NOT stick to 5; match the story's natural pacing (a new camera angle, location, or reaction every 2-3.5 seconds).
2. Total spoken words across all 5 beats MUST be 56-74 words (~22-27s punchy delivery).
3. `spoken_text`: Natural Hindi Devanagari so Gemini Audio TTS pronounces Hinglish smoothly without robotic pauses.
4. `caption_text`: Crisp UPPERCASE Roman Hinglish display text (exact same meaning, punchy & easy to scan on mute).
5. `highlight_words`: 2-4 uppercase words from `caption_text` to glow Gold/Cyan.
6. `b5_loop` MUST be a Secret FOMO + Follow-to-DM trigger ("Ye reel kal delete ho sakti hai — pehle Follow aur Comment karo '<KEYWORD>', bina Follow kiye DM nahi aayega! Link pinned comment mein bhi hai."). Set `scene_type` on `b5_loop` to `dm_delete_loop` and set `dm_keyword` (1 short word like MIND, PDF, RULE, HACK).
7. Choose `backdrop` strictly from: [{backdrop_list}]. Choose `scene_type` strictly from: [{scene_list}]. For beats `b1_hook`, `b2_pt1`, `b3_pt2`, `b4_pt3`, ALWAYS include `visual_prompt` (a vivid, literal 1-sentence English cinematic scene description matching what is spoken in that beat — e.g. empty wallet next to glowing phone showing busy call, moody neon rain, photorealistic, 9:16 vertical, NO text). On `hook_alert` or `dynamic_card` beats, also include `visual_title` (2-3 words), `visual_sub` (2-3 words), and `visual_points` (list of 3 short 3-4 word bullet strings). Choose `crop_mode` from: ["center", "macro_center", "macro_top"].
8. Choose `sfx` strictly from: ["slam_drop", "radar_lock", "glitch_riser", "ui_pop"].
9. SMO/SEO strict rules:
   - `yt_title`: under 49 chars, curiosity hook + `#shorts`
   - `ig_caption`: Line 1 scroll-stopper + exact App/Tool names + Follow+Comment DM trigger + strictly 3-5 hashtags.
   - `pinned_comment`: Exact App/Website names + "Follow @grow10z + Comment '<KEYWORD>' for DM!"

Return STRICT JSON only with keys:
episode_id, slot, hook_badge, character_bible (1 concise sentence: exact protagonist age, appearance, outfit), location_bible (1 concise sentence: exact consistent setting & lighting), cover_headline (2-3 bold words), cover_sub (2-3 words), cover_visual, cover_backdrop,
yt_title, yt_desc, yt_tags (list of 5 tags), ig_caption, pinned_comment, beats (list of 5 dicts with beat_id, badge, scene_type, dm_keyword, visual_prompt, visual_title, visual_sub, visual_points, backdrop, crop_mode, spoken_text, caption_text, highlight_words, sfx)."""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={gemini_api_key}"
    )
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.8, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = json.loads(r.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        ep = _extract_json(text)
        ep["episode_id"] = episode_id
        ep["slot"] = slot
        if _validate_episode(ep):
            return ep
    except Exception as exc:
        print(f"[ScriptEngine] Gemini generation fallback ({exc})")
    return None


def _validate_episode(ep: Dict[str, Any]) -> bool:
    beats = ep.get("beats")
    if not isinstance(beats, list) or not (5 <= len(beats) <= 12):
        return False
    total_words = 0
    for b in beats:
        if not isinstance(b, dict):
            return False
        if not str(b.get("spoken_text", "")).strip() or not str(b.get("caption_text", "")).strip():
            return False
        if b.get("backdrop") not in AVAILABLE_BACKDROPS:
            b["backdrop"] = "tech_01_ai_brain" if ep.get("slot") == "ai_hacks" else "psych_01_neon_rain"
        if b.get("crop_mode") not in ("center", "macro_center", "macro_top"):
            b["crop_mode"] = "center"
        if b.get("beat_id") == "b5_loop":
            b["scene_type"] = "dm_delete_loop"
            if not str(b.get("dm_keyword", "")).strip():
                b["dm_keyword"] = "HACK" if ep.get("slot") == "ai_hacks" else "MIND"
        elif not b.get("scene_type"):
            b["scene_type"] = "hook_alert" if b.get("beat_id") == "b1_hook" else "dynamic_card"
        total_words += len(str(b["spoken_text"]).split())
    return 40 <= total_words <= 95


def pick_next_episode(
    posted_ids: set[str],
    preferred_slot: str | None = None,
    viral_learnings: Dict[str, Any] | None = None,
    gemini_api_key: str = "",
) -> Dict[str, Any]:
    """Select next unposted curated episode or dynamically build a fresh Gemini episode."""
    # Alternate slots naturally based on count if not explicitly specified
    if not preferred_slot:
        preferred_slot = "horror_mystery" if len(posted_ids) % 2 == 0 else "dark_psychology"

    for ep in CURATED_EPISODES:
        if ep["episode_id"] not in posted_ids and ep["slot"] == preferred_slot:
            return ep
    for ep in CURATED_EPISODES:
        if ep["episode_id"] not in posted_ids:
            return ep

    # Dynamic expansion via Gemini 2.5 Flash (strictly matching preferred_slot)
    idx = len(posted_ids)
    slot_seeds = [s for s in DYNAMIC_TOPIC_SEEDS if s["slot"] == preferred_slot] or DYNAMIC_TOPIC_SEEDS
    seed = slot_seeds[idx % len(slot_seeds)]
    ep_id = f"v4_dyn_{idx + 1:03d}_{seed['slot'][:6]}"
    key = gemini_api_key or os.environ.get("GEMINI_API_KEY", "")
    ai_ep = _generate_gemini_episode(seed["slot"], seed["topic"], viral_learnings or {}, ep_id, key)
    if ai_ep:
        return ai_ep

    # Reliable curated wrap fallback
    fallback = dict(CURATED_EPISODES[idx % len(CURATED_EPISODES)])
    fallback["episode_id"] = f"{fallback['episode_id']}_r{idx + 1}"
    return fallback
