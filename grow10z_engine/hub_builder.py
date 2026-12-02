"""Auto-updating Mobile Links Hub (`docs/index.html`) for Grow10z Auto-DM & Pinned Comments."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List

from .script_engine import CURATED_EPISODES

# Default tool/guide links keyed by episode_id prefix or exact ID
DEFAULT_LINKS_BY_ID: Dict[str, List[Dict[str, str]]] = {
    "v3_ai_002_stop_using_chatgpt": [
        {"label": "Perplexity AI (Real Cited Answers)", "url": "https://www.perplexity.ai/"},
        {"label": "Excalidraw (1-Line Project Flowcharts)", "url": "https://excalidraw.com/"},
        {"label": "Google NotebookLM (100-Page PDF Mindmaps)", "url": "https://notebooklm.google.com/"},
    ],
    "v3_ai_001_kal_exam_100page_pdf": [
        {"label": "Google NotebookLM (Free PDF -> Mindmap & Qs)", "url": "https://notebooklm.google.com/"},
        {"label": "Perplexity AI (Exam Concept Research)", "url": "https://www.perplexity.ai/"},
    ],
    "v3_psych_001_ignore_3sec_trap": [
        {"label": "Read: The 3-Second Silence + Open Loop Rule", "url": "#psych-manual"},
    ],
    "v2_ai_001_3_free_ai_websites": [
        {"label": "Perplexity AI", "url": "https://www.perplexity.ai/"},
        {"label": "Gamma App (30s Pro PPTs)", "url": "https://gamma.app/"},
        {"label": "Google NotebookLM", "url": "https://notebooklm.google.com/"},
    ],
}

EPISODE_TITLES: Dict[str, str] = {
    ep["episode_id"]: str(ep.get("yt_title", ep["episode_id"])).replace(" #shorts", "")
    for ep in CURATED_EPISODES
}


def rebuild_hub_html(history_data: Dict[str, Any], docs_dir: Path) -> Path:
    docs_dir.mkdir(parents=True, exist_ok=True)
    episodes = list(reversed(history_data.get("episodes", [])))

    cards_html: List[str] = []
    link_counter = 1
    for rec in episodes[:12]:
        ep_id = str(rec.get("episode_id", ""))
        slot = str(rec.get("slot", "ai_hacks"))
        title = html.escape(rec.get("title") or EPISODE_TITLES.get(ep_id, ep_id))
        links = rec.get("resource_links") or DEFAULT_LINKS_BY_ID.get(ep_id, [])
        if not links and slot == "ai_hacks":
            links = [{"label": "Google NotebookLM (Free AI)", "url": "https://notebooklm.google.com/"}]
        if not links:
            links = [{"label": "Dark Psychology 3s Rule Summary", "url": "#psych-manual"}]

        btn_cls = "btn-cyan" if slot == "ai_hacks" else "btn-gold"
        tag_lbl = "AI & TECH" if slot == "ai_hacks" else "DARK PSYCHOLOGY"
        tag_cls = "tag-cyan" if slot == "ai_hacks" else "tag-gold"

        btn_lines = []
        for l in links:
            num_lbl = f"{link_counter}. {l['label']}"
            link_counter += 1
            btn_lines.append(
                f'<a class="btn {btn_cls}" href="{html.escape(l["url"])}" target="_blank" rel="noopener">{html.escape(num_lbl)} ➔</a>'
            )
        btns = "\n".join(btn_lines)
        cards_html.append(
            f"""<div class="card">
  <span class="tag {tag_cls}">{tag_lbl}</span>
  <h3>{title}</h3>
  {btns}
</div>"""
        )

    all_cards = "\n".join(cards_html) or '<div class="card"><h3>New Drops Coming Daily 10 AM & 7 PM IST</h3></div>'

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Grow10z • Official Links &amp; AI Tools Hub</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: radial-gradient(circle at top, #17141f 0%, #07090f 70%); color: #f4f7fb; min-height: 100vh; padding: 28px 16px 60px; }}
  .wrap {{ max-width: 480px; margin: 0 auto; }}
  .hdr {{ text-align: center; margin-bottom: 24px; }}
  .dp {{ width: 84px; height: 84px; border-radius: 50%; border: 2.5px solid #ffd43b; object-fit: cover; margin-bottom: 12px; }}
  h1 {{ font-size: 22px; font-weight: 800; letter-spacing: -0.3px; }}
  .sub {{ font-size: 13.5px; color: #9aa7bd; margin-top: 6px; }}
  .card {{ background: rgba(18, 22, 34, 0.92); border: 1px solid #242d42; border-radius: 16px; padding: 16px; margin-bottom: 14px; }}
  .tag {{ display: inline-block; font-size: 10px; font-weight: 800; letter-spacing: 1px; padding: 3px 9px; border-radius: 999px; margin-bottom: 8px; }}
  .tag-cyan {{ background: rgba(0,229,255,0.14); color: #00e5ff; }}
  .tag-gold {{ background: rgba(255,212,59,0.14); color: #ffd43b; }}
  h3 {{ font-size: 15px; line-height: 1.4; margin-bottom: 12px; color: #ffffff; }}
  .btn {{ display: block; text-decoration: none; font-size: 13.5px; font-weight: 700; padding: 11px 14px; border-radius: 10px; margin-top: 8px; text-align: center; transition: transform .15s; }}
  .btn:active {{ transform: scale(0.98); }}
  .btn-cyan {{ background: rgba(0,229,255,0.12); color: #00e5ff; border: 1px solid rgba(0,229,255,0.4); }}
  .btn-gold {{ background: rgba(255,212,59,0.12); color: #ffd43b; border: 1px solid rgba(255,212,59,0.4); }}
  .bundle {{ border: 1.5px solid #ffd43b; background: linear-gradient(180deg, rgba(255,212,59,0.08), rgba(16,20,32,0.96)); }}
  .foot {{ text-align: center; font-size: 11.5px; color: #64748b; margin-top: 26px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hdr">
    <img class="dp" src="dp.png" alt="Grow10z" onerror="this.style.display='none'" />
    <h1>Grow10z • Mind &amp; AI ⚡</h1>
    <p class="sub">Direct Free AI Tools &amp; Dark Psychology Guides from our Reels</p>
  </div>

  {all_cards}

  <div id="psych-manual" class="card bundle">
    <span class="tag tag-gold">PREMIUM GUIDES • ₹99</span>
    <h3>Grow10z Dark Psychology Manual &amp; 10x AI Survival Kit</h3>
    <p style="font-size:12.5px;color:#cbd5e1;line-height:1.5;">12 Manipulation Traps + Word-for-Word Hinglish Counter Scripts + 100-Page PDF Exam Blueprint.</p>
    <a class="btn btn-gold" href="https://www.instagram.com/grow10z/" target="_blank">DM "BUNDLE" on @grow10z for ₹99 Access 📩</a>
  </div>

  <div class="foot">Daily Drops @ 10 AM &amp; 7 PM IST • <a href="https://www.instagram.com/grow10z/" style="color:#ffd43b;text-decoration:none;">@grow10z</a></div>
</div>
</body>
</html>
"""
    out = docs_dir / "index.html"
    out.write_text(page, encoding="utf-8")
    return out
