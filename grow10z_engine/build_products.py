"""Generate Grow10z ₹99 Flagship Digital PDF Products via HTML5/CSS3/SVG + Headless Chrome."""

from __future__ import annotations

import base64
from pathlib import Path
import subprocess

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_DIR = BASE_DIR / "products"
DP_PNG = BASE_DIR / "assets" / "dp" / "grow10z_dp.png"
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def _find_browser() -> str:
    for p in CHROME_CANDIDATES:
        if Path(p).is_file():
            return p
    raise FileNotFoundError("Chrome/Edge browser not found for PDF export")


def _dp_data_uri() -> str:
    if DP_PNG.is_file():
        b64 = base64.b64encode(DP_PNG.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    return ""


COMMON_CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', Arial, sans-serif; background: #0a0c12; color: #eef2f8; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; min-height: 297mm; padding: 18mm 16mm; page-break-after: always; position: relative; background: #0a0c12; overflow: hidden; }
.page:last-child { page-break-after: auto; }
.cover { background: radial-gradient(circle at 50% 25%, #1c1510 0%, #07090f 75%); display: flex; flex-direction: column; justify-content: space-between; text-align: center; }
.cover-tech { background: radial-gradient(circle at 50% 25%, #0c1d28 0%, #07090f 75%); }
.dp-seal { width: 92px; height: 92px; border-radius: 50%; border: 3px solid #ffd43b; margin: 0 auto 18px; display: block; object-fit: cover; }
.dp-seal-tech { border-color: #00e5ff; }
.pill { display: inline-block; padding: 6px 18px; border-radius: 999px; font-size: 11px; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; border: 1.5px solid #ffd43b; color: #ffd43b; background: rgba(255,212,59,0.09); margin-bottom: 16px; }
.pill-tech { border-color: #00e5ff; color: #00e5ff; background: rgba(0,229,255,0.09); }
h1.hero { font-size: 42px; line-height: 1.1; font-weight: 900; letter-spacing: -0.5px; margin-bottom: 14px; color: #ffffff; }
.subhero { font-size: 16px; color: #b7c2d6; max-width: 520px; margin: 0 auto 24px; line-height: 1.5; }
.cover-box { background: rgba(20, 24, 36, 0.92); border: 1.5px solid rgba(255,212,59,0.45); border-radius: 16px; padding: 18px 22px; text-align: left; margin: 0 auto; max-width: 540px; }
.cover-box-tech { border-color: rgba(0,229,255,0.45); }
.cover-box h3 { font-size: 13px; color: #ffd43b; letter-spacing: 1px; margin-bottom: 8px; text-transform: uppercase; }
.cover-box-tech h3 { color: #00e5ff; }
.cover-box ul { list-style: none; font-size: 13px; color: #d6deeb; line-height: 1.75; }
.footer-bar { display: flex; justify-content: space-between; font-size: 11px; color: #6e7b94; border-top: 1px solid #1c2233; padding-top: 10px; margin-top: 16px; }
.hdr-tag { font-size: 11px; font-weight: 800; letter-spacing: 1.5px; color: #ffd43b; text-transform: uppercase; margin-bottom: 6px; }
.hdr-tag-tech { color: #00e5ff; }
h2.sec-title { font-size: 25px; font-weight: 900; color: #ffffff; margin-bottom: 12px; border-left: 4px solid #ffd43b; padding-left: 12px; }
h2.sec-title-tech { border-left-color: #00e5ff; }
p.lead { font-size: 13.5px; color: #c4cee0; line-height: 1.6; margin-bottom: 14px; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.card { background: #121622; border: 1px solid #232a3e; border-radius: 12px; padding: 14px; }
.card-gold { border-color: rgba(255,212,59,0.4); }
.card-red { border-color: rgba(255,59,88,0.45); background: #181118; }
.card-cyan { border-color: rgba(0,229,255,0.4); }
.card h4 { font-size: 14px; font-weight: 800; margin-bottom: 6px; color: #ffd43b; }
.card-red h4 { color: #ff4766; }
.card-cyan h4 { color: #00e5ff; }
.card p, .card li { font-size: 12.2px; color: #cfd8e8; line-height: 1.55; }
.script-box { background: #0e1320; border-left: 3.5px solid #ffd43b; border-radius: 0 10px 10px 0; padding: 11px 14px; margin: 8px 0; font-size: 12.5px; color: #eef3fc; }
.script-box-tech { border-left-color: #00e5ff; font-family: Consolas, monospace; font-size: 11.5px; }
.badge-sm { display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 10px; font-weight: 800; background: rgba(255,212,59,0.16); color: #ffd43b; margin-right: 6px; }
.badge-red { background: rgba(255,59,88,0.18); color: #ff4766; }
.badge-cyan { background: rgba(0,229,255,0.16); color: #00e5ff; }
table.tbl { width: 100%; border-collapse: collapse; margin: 10px 0 14px; font-size: 12px; }
table.tbl th { background: #181e2e; color: #ffd43b; text-align: left; padding: 8px 10px; border-bottom: 1.5px solid #2b3550; }
table.tbl-tech th { color: #00e5ff; }
table.tbl td { padding: 8px 10px; border-bottom: 1px solid #1c2336; color: #d7dfed; vertical-align: top; line-height: 1.45; }
.svg-wrap { background: #101420; border: 1px solid #232a3e; border-radius: 12px; padding: 12px; margin: 10px 0 14px; text-align: center; }
"""


def _build_dark_psych_html(dp_uri: str) -> str:
    seal = f'<img class="dp-seal" src="{dp_uri}" />' if dp_uri else ""
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head><body>

<!-- PAGE 1: COVER -->
<div class="page cover">
  <div style="margin-top:20px;">
    {seal}
    <div class="pill">GROW10Z EDITION • FIELD MANUAL ₹99</div>
    <h1 class="hero">DARK PSYCHOLOGY<br/>&amp; RESPECT MANUAL</h1>
    <p class="subhero">Logon ka mind padho, manipulation traps pehchano, aur har jagah bina cheekhe apni value &amp; instant respect set karo.</p>
  </div>

  <div class="cover-box">
    <h3>Is Manual Ke Andar Kya Milega:</h3>
    <ul>
      <li>✔ <b>12 Real-Life Manipulation Traps</b> (visual breakdown + counter move)</li>
      <li>✔ <b>Word-for-Word Hinglish Counter Scripts</b> (Ignore, Guilt-Trip, Mockery, Fake Busy)</li>
      <li>✔ <b>The 3-Second Stare &amp; Zeigarnik Open-Loop Blueprint</b></li>
      <li>✔ <b>Body Language &amp; Vocal Authority Matrix</b> (Respect Reset Guide)</li>
      <li>✔ <b>7-Day Practical Respect Reset Challenge</b> (Daily Action Tracker)</li>
    </ul>
  </div>

  <div class="footer-bar">
    <span>@GROW10Z • MIND &amp; AI</span>
    <span>PERSONAL EDITION • DO NOT PIRATE</span>
    <span>PAGE 1 / 6</span>
  </div>
</div>

<!-- PAGE 2: CORE PSYCHOLOGY DIAGRAMS -->
<div class="page">
  <div class="hdr-tag">CHAPTER 01 • THE POWER EQUATION</div>
  <h2 class="sec-title">Log Izzat Kyun Kam Karte Hain? (Scarcity Law)</h2>
  <p class="lead">Human psychology ka sabse kadwa sach: jo cheez bina effort ke har waqt available rehti hai, dimaag uski keemat <b>zero</b> maanta hai. Jab aap har baat par safai dete ho ya har kisi ke liye turant available rehte ho, aap apna power graph khud girate ho.</p>

  <div class="svg-wrap">
    <svg width="640" height="185" viewBox="0 0 640 185">
      <rect x="10" y="10" width="620" height="165" rx="12" fill="#0d111b" stroke="#262f47"/>
      <text x="320" y="34" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">THE AVAILABILITY vs RESPECT INVERSE CURVE</text>
      <line x1="65" y1="145" x2="590" y2="145" stroke="#475569" stroke-width="2"/>
      <line x1="65" y1="45" x2="65" y2="145" stroke="#475569" stroke-width="2"/>
      <path d="M 85 58 Q 250 75 560 136" fill="none" stroke="#ff4766" stroke-width="4"/>
      <circle cx="115" cy="62" r="7" fill="#ffd43b"/>
      <text x="130" y="65" fill="#eef2f8" font-size="11" font-weight="bold">High Scarcity = High Respect (100%)</text>
      <circle cx="515" cy="128" r="7" fill="#ff4766"/>
      <text x="360" y="122" fill="#ff8fa3" font-size="11" font-weight="bold">Always Available = Zero Value (14%)</text>
      <text x="325" y="166" fill="#94a3b8" font-size="11" text-anchor="middle">Availability &amp; Over-Explaining ➔</text>
    </svg>
  </div>

  <div class="grid2">
    <div class="card card-red">
      <h4>❌ Low-Value Mistakes (Band Karo)</h4>
      <ul style="padding-left:16px;">
        <li>Seen hone par double-text bhejna</li>
        <li>Har taane par turant gussa ya safai dena</li>
        <li>Apne agle career/paisa plans sabko batana</li>
        <li>Kisi ke mood ke hisaab se apna plan cancel karna</li>
      </ul>
    </div>
    <div class="card card-gold">
      <h4>✅ High-Status Habits (Adopt Karo)</h4>
      <ul style="padding-left:16px;">
        <li><b>3-Second Rule:</b> Sawaal ke baad 3s khamoshi</li>
        <li><b>Short Replies:</b> 4-6 shabdon mein crisp jawab</li>
        <li><b>Walk-Away Power:</b> Respect na mile toh bina drama exit</li>
        <li><b>Calm Tone:</b> Dheemi aur steady aawaz (zero panic)</li>
      </ul>
    </div>
  </div>

  <div class="hdr-tag" style="margin-top:8px;">THE 3-SECOND SILENCE STARE + ZEIGARNIK LOOP</div>
  <div class="card">
    <p><b>Kaise Kaam Karta Hai:</b> Jab koi aapse rude ya sarcastic baat kare, turant jawab mat do. Poori <b>3.00 second</b> tak shant chehre ke saath unki aankhon ke beech dekho. Is 3 second mein saamne wale ka dimaag uncomfortable ho jaata hai aur wo khud apni baat justify karne lagta hai. Uske baad sirf itna poochho: <i>"Tumhara matlab kya tha?"</i> — aur chup ho jao.</p>
  </div>

  <div class="footer-bar"><span>GROW10Z • DARK PSYCHOLOGY FIELD MANUAL</span><span>CHAPTER 01</span><span>PAGE 2 / 6</span></div>
</div>

<!-- PAGE 3: 6 MANIPULATION TRAPS EXPOSED -->
<div class="page">
  <div class="hdr-tag">CHAPTER 02 • TRAP DETECTION MATRIX</div>
  <h2 class="sec-title">12 Daily Manipulation Traps (Part 1: Traps 1–6)</h2>
  <p class="lead">Log aapko control karne ke liye roz in invisible psychological tactics ka use karte hain. Pehchano aur turant block karo:</p>

  <table class="tbl">
    <tr><th style="width:22%;">Trap Name</th><th style="width:38%;">Kaise Kiya Jaata Hai</th><th style="width:40%;">Grow10z Counter-Move</th></tr>
    <tr><td><b>1. Guilt Tripping</b></td><td>"Maine tumhare liye itna kiya, aur tum itna bhi nahi kar sakte?"</td><td>"Tumhari help ki kadar hai, par ye kaam mere liye abhi possible nahi." (Zero apology)</td></tr>
    <tr><td><b>2. Silent Treatment</b></td><td>Galti khud karke aapse baat band kar dena taaki aap pehle sorry bolo.</td><td>Apne kaam aur routine mein busy ho jao. Bilkul chase mat karo — 48h mein khud aayenge.</td></tr>
    <tr><td><b>3. Fake Urgency</b></td><td>"Abhi ke abhi haan bolo warna mauka gaya!" (Sochne ka time na dena)</td><td>"Main 24 ghante soch kar kal bataunga. Agar aaj hi chahiye toh meri taraf se No hai."</td></tr>
    <tr><td><b>4. Backhanded Compliment</b></td><td>"Wah yaar, tumhari level ke hisaab se toh kaafi accha kar liya!"</td><td>3 second stare + smile: "Thanks! Waise tumne ye kis intention se bola?"</td></tr>
    <tr><td><b>5. Gaslighting</b></td><td>"Aisa kabhi hua hi nahi, tumhara dimaag kharab hai, overthink kar rahe ho."</td><td>Sirf facts ya screenshots par raho: "Fact ye hai ki ye hua tha — baaki tumhari marzi."</td></tr>
    <tr><td><b>6. Breadcrumbing</b></td><td>Kabhi sweet text, phir 4 din ignore — taaki aap umeed mein latke raho.</td><td>Unki energy mirror karo. 4 din baad reply aaye toh 1-line neutral reply dekar move on.</td></tr>
  </table>

  <div class="hdr-tag" style="margin-top:8px;">TRAPS 7–12 (SOCIAL & WORKPLACE POLITICS)</div>
  <table class="tbl">
    <tr><th style="width:22%;">Trap Name</th><th style="width:38%;">Kaise Kiya Jaata Hai</th><th style="width:40%;">Grow10z Counter-Move</th></tr>
    <tr><td><b>7. Public Humiliation</b></td><td>Group ke saamne joke banakar aapko chhota dikhana.</td><td>Hanso mat. Shant hokar bolo: "Interesting joke, explain karna zara sabko?" (Mood flip!)</td></tr>
    <tr><td><b>8. Moving Goalposts</b></td><td>Jab aap target poora kar lo, wo rule badal kar aur maangein.</td><td>Pehle hi written boundary set karo: "Iske baad scope alag hoga."</td></tr>
    <tr><td><b>9. Love Bombing</b></td><td>Shuru mein over-tareef aur attention, phir achanak cold ho jaana.</td><td>Slow pace rakho; shuru ke 30 din words nahi, sirf consistency dekho.</td></tr>
    <tr><td><b>10. Victim Card</b></td><td>Har galti ke baad rona ya past trauma sunakar accountability se bachna.</td><td>Empathy dikhao par boundary mat todo: "Samajh raha hoon, par rule sabke liye same hai."</td></tr>
    <tr><td><b>11. Info Fishing</b></td><td>"Sab theek? Waise salary / next plan kya hai?" (Weakness dhoondhna)</td><td>Vague raho: "Bas chal raha hai badhiya, kuch finalize hoga toh bataunga."</td></tr>
    <tr><td><b>12. False Scarcity</b></td><td>Online dikh kar bhi 6 ghante ignore karna power dikhane ke liye.</td><td>Unhe priority list se hatao; aapke genuine kaam aur goals par focus shift karo.</td></tr>
  </table>

  <div class="footer-bar"><span>GROW10Z • DARK PSYCHOLOGY FIELD MANUAL</span><span>CHAPTER 02</span><span>PAGE 3 / 6</span></div>
</div>

<!-- PAGE 4: WORD-FOR-WORD HINGLISH SCRIPTS -->
<div class="page">
  <div class="hdr-tag">CHAPTER 03 • READY-TO-USE HINGLISH SCRIPTS</div>
  <h2 class="sec-title">Har Mushkil Situation Ke Exact Counter Replies</h2>
  <p class="lead">Jab emotions high hote hain tab dimaag blank ho jaata hai. In tested Hinglish replies ko save rakho — na gussa, na over-explaining, sirf pure control:</p>

  <div class="card card-gold" style="margin-bottom:12px;">
    <h4>Situation A: Koi Message "Seen" Karke Ignore Kare</h4>
    <p><b>Galti:</b> "Reply kyun nahi kar rahe? Naraz ho kya?" ❌</p>
    <div class="script-box"><b>Rule:</b> 0 messages bhejo. Jab wo 3 din baad "Hey sorry busy tha" bheje ➔ Reply: <b>"Koi nahi, sab sorted hai."</b> (Zero excitement, zero complain — power wapas aapke paas).</div>
  </div>

  <div class="card card-gold" style="margin-bottom:12px;">
    <h4>Situation B: Koi Dost Group Mein Aapka Mazaak Udaye</h4>
    <p><b>Galti:</b> Fake hasi hasna ya chidh kar ladai karna ❌</p>
    <div class="script-box"><b>Reply:</b> <b>"Bhai ye joke dobara bolna, shayad kisi ne suna nahi."</b> — Jab kisi insult ko repeat karne kaha jaata hai, uski saari hawa nikal jaati hai.</div>
  </div>

  <div class="card card-gold" style="margin-bottom:12px;">
    <h4>Situation C: Koi Bina Permission Kaam Thop De</h4>
    <p><b>Galti:</b> "Haan yaar try karta hoon..." (aur phir phas jaana) ❌</p>
    <div class="script-box"><b>Reply:</b> <b>"Abhi mera schedule packed hai, is week possible nahi hoga."</b> — Short, polite, zero jhootha bahana.</div>
  </div>

  <div class="card card-gold">
    <h4>Situation D: Kisi Ka Jhooth Pakadna Ho (Open-Loop Method)</h4>
    <p><b>Galti:</b> Seedha "Tum jhooth bol rahe ho!" chillana ❌</p>
    <div class="script-box"><b>Reply:</b> Bas unki story ka ek chhota detail pooch kar chup ho jao: <b>"Wait... par tumne toh kaha tha tum 4 baje wahan the?"</b> — Phir 4 second chup raho. Dimaag pressure mein khud galti kar dega.</div>
  </div>

  <div class="footer-bar"><span>GROW10Z • DARK PSYCHOLOGY FIELD MANUAL</span><span>CHAPTER 03</span><span>PAGE 4 / 6</span></div>
</div>

<!-- PAGE 5: BODY LANGUAGE & VOICE AUTHORITY -->
<div class="page">
  <div class="hdr-tag">CHAPTER 04 • NON-VERBAL DOMINANCE</div>
  <h2 class="sec-title">Bina Bole Respect Kaise Payein (Body &amp; Voice)</h2>
  <p class="lead">Communication ka 70%+ hissa aapke shabdon se nahi, balki aapki speed, posture aur pause se judge hota hai:</p>

  <div class="svg-wrap">
    <svg width="640" height="175" viewBox="0 0 640 175">
      <rect x="10" y="10" width="620" height="155" rx="12" fill="#0d111b" stroke="#262f47"/>
      <text x="320" y="34" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">THE 4 PILLARS OF SILENT AUTHORITY</text>
      <rect x="30" y="52" width="135" height="92" rx="10" fill="#151b2b" stroke="#ffd43b"/>
      <text x="97" y="82" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">1. SLOW HANDS</text>
      <text x="97" y="105" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Fidgeting band.</text>
      <text x="97" y="122" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Deliberate gestures.</text>

      <rect x="180" y="52" width="135" height="92" rx="10" fill="#151b2b" stroke="#ffd43b"/>
      <text x="247" y="82" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">2. DOWNWARD TONE</text>
      <text x="247" y="105" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Sentence ke end</text>
      <text x="247" y="122" fill="#cbd5e1" font-size="10.5" text-anchor="middle">par pitch neeche.</text>

      <rect x="330" y="52" width="135" height="92" rx="10" fill="#151b2b" stroke="#ffd43b"/>
      <text x="397" y="82" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">3. TRIANGLE GAZE</text>
      <text x="397" y="105" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Left eye ➔ Right eye</text>
      <text x="397" y="122" fill="#cbd5e1" font-size="10.5" text-anchor="middle">➔ Forehead bridge.</text>

      <rect x="480" y="52" width="135" height="92" rx="10" fill="#151b2b" stroke="#ffd43b"/>
      <text x="547" y="82" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">4. OWN SPACE</text>
      <text x="547" y="105" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Shoulders relaxed,</text>
      <text x="547" y="122" fill="#cbd5e1" font-size="10.5" text-anchor="middle">chin parallel.</text>
    </svg>
  </div>

  <div class="grid2">
    <div class="card">
      <h4>Downward Inflection Trick</h4>
      <p>Low-confidence log har line ke end mein pitch upar uthate hain (jaise sawaal pooch rahe hon). High-value log sentence ke aakhiri shabd par aawaz thodi heavy aur neeche le jaate hain — isse baat "order / fact" lagti hai.</p>
    </div>
    <div class="card">
      <h4>The Power of Micro-Pause</h4>
      <p>Apna naam batane ya koi important price/condition bolne ke baad <b>2 second ruk jao</b>. Jo pehle chup todta hai, negotiation mein aksar wahi weak padta hai.</p>
    </div>
  </div>

  <div class="footer-bar"><span>GROW10Z • DARK PSYCHOLOGY FIELD MANUAL</span><span>CHAPTER 04</span><span>PAGE 5 / 6</span></div>
</div>

<!-- PAGE 6: 7-DAY RESPECT RESET CHALLENGE -->
<div class="page">
  <div class="hdr-tag">CHAPTER 05 • 7-DAY EXECUTION TRACKER</div>
  <h2 class="sec-title">7-Day Respect Reset Challenge (Aaj Se Start)</h2>
  <p class="lead">Sirf padhne se kuch nahi badlega — agle 7 din roz sirf ek rule real life mein apply karo aur result note karo:</p>

  <table class="tbl">
    <tr><th style="width:14%;">Day</th><th style="width:36%;">Daily Challenge</th><th style="width:50%;">Real-World Test</th></tr>
    <tr><td><b>DAY 1</b></td><td>Zero Over-Explaining</td><td>Poore din kisi bhi chhoti baat par "kyunki..." bolkar safai mat do.</td></tr>
    <tr><td><b>DAY 2</b></td><td>The 3-Second Pause</td><td>Har sawaal ka jawab dene se pehle 3 second ruko aur eye contact rakho.</td></tr>
    <tr><td><b>DAY 3</b></td><td>Say One Clean "No"</td><td>Ek kaam ya favour mana karo bina koi jhootha bahana banaye.</td></tr>
    <tr><td><b>DAY 4</b></td><td>Mirror Energy</td><td>Jo log late ya dry reply dete hain, unhe aaj bilkul message mat karo.</td></tr>
    <tr><td><b>DAY 5</b></td><td>Slow Down Speech</td><td>Apni bolne ki speed 15% kam karo — calm aur deep tone rakho.</td></tr>
    <tr><td><b>DAY 6</b></td><td>Silence in Conflict</td><td>Agar koi provoke kare toh smile karke wahan se walk away kar jao.</td></tr>
    <tr><td><b>DAY 7</b></td><td>Audit Your Circle</td><td>3 log note karo jo energy chooste hain aur 3 log jo growth dete hain.</td></tr>
  </table>

  <div class="card card-gold" style="margin-top:16px; text-align:center;">
    <h4>UNLOCK NEXT LEVEL WITH @GROW10Z ⚡</h4>
    <p>Is manual ko apne paas save rakho. Daily 2 high-impact drops ke liye Instagram par <b>@grow10z</b> aur YouTube par <b>Grow10z Hindi</b> follow karo — aur next drop par comment mein apna result zaroor batana!</p>
  </div>

  <div class="footer-bar"><span>GROW10Z • DARK PSYCHOLOGY FIELD MANUAL</span><span>EDITION V1</span><span>PAGE 6 / 6</span></div>
</div>

</body></html>"""


def _build_ai_kit_html(dp_uri: str) -> str:
    seal = f'<img class="dp-seal dp-seal-tech" src="{dp_uri}" />' if dp_uri else ""
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head><body>

<!-- PAGE 1: COVER -->
<div class="page cover cover-tech">
  <div style="margin-top:20px;">
    {seal}
    <div class="pill pill-tech">GROW10Z EDITION • 10X AI SURVIVAL KIT ₹99</div>
    <h1 class="hero">THE 10X STUDENT<br/>&amp; AI HACKS KIT</h1>
    <p class="subhero">100-Page PDFs 10 minute mein khatam karo, Pro PPTs 30 second mein banao, aur ATS Resume &amp; Coding 10x fast crack karo.</p>
  </div>

  <div class="cover-box cover-box-tech">
    <h3>Is AI Kit Ke Andar Kya Milega:</h3>
    <ul>
      <li>✔ <b>15 Verified Free AI Tools Matrix</b> (Exams, Notes, PPT, Coding, Resume)</li>
      <li>✔ <b>"Kal Exam Hai" 100-Page PDF Blueprint</b> (NotebookLM + ChatGPT Flow)</li>
      <li>✔ <b>6 Copy-Paste Master Prompts</b> (Mindmap, Top 10 Qs, Feynman Explainer)</li>
      <li>✔ <b>ATS Resume 90+ Score Formula &amp; Cold-DM Scripts</b></li>
      <li>✔ <b>30-Day AI Productivity Checklist</b></li>
    </ul>
  </div>

  <div class="footer-bar"><span>@GROW10Z • MIND &amp; AI</span><span>PERSONAL EDITION</span><span>PAGE 1 / 5</span></div>
</div>

<!-- PAGE 2: 100-PAGE PDF WORKFLOW -->
<div class="page">
  <div class="hdr-tag hdr-tag-tech">WORKFLOW 01 • EXAM EMERGENCY PROTOCOL</div>
  <h2 class="sec-title sec-title-tech">Kal Exam Hai &amp; 100 Page PDF? (10-Min Method)</h2>
  <p class="lead">Poori book word-by-word padhna band karo. Yeh 3-step AI pipeline 100 pages ko <b>Mindmap + Cheat Notes + Most Expected Questions</b> mein convert karti hai:</p>

  <div class="svg-wrap">
    <svg width="640" height="150" viewBox="0 0 640 150">
      <rect x="10" y="10" width="620" height="130" rx="12" fill="#0d111b" stroke="#233044"/>
      <rect x="30" y="38" width="150" height="74" rx="10" fill="#131e2c" stroke="#00e5ff"/>
      <text x="105" y="68" fill="#00e5ff" font-size="12" font-weight="bold" text-anchor="middle">1. NOTEBOOK LM</text>
      <text x="105" y="88" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Upload 100-Page PDF</text>

      <text x="208" y="80" fill="#00e5ff" font-size="22" font-weight="bold">➔</text>

      <rect x="242" y="38" width="150" height="74" rx="10" fill="#131e2c" stroke="#00e5ff"/>
      <text x="317" y="68" fill="#00e5ff" font-size="12" font-weight="bold" text-anchor="middle">2. MINDMAP PROMPT</text>
      <text x="317" y="88" fill="#cbd5e1" font-size="10.5" text-anchor="middle">Summary + Audio Overview</text>

      <text x="420" y="80" fill="#00e5ff" font-size="22" font-weight="bold">➔</text>

      <rect x="454" y="38" width="156" height="74" rx="10" fill="#131e2c" stroke="#ffd43b"/>
      <text x="532" y="68" fill="#ffd43b" font-size="12" font-weight="bold" text-anchor="middle">3. TOP 10 EXAM Qs</text>
      <text x="532" y="88" fill="#cbd5e1" font-size="10.5" text-anchor="middle">2-Min Recall &amp; Pass</text>
    </svg>
  </div>

  <div class="card card-cyan" style="margin-bottom:10px;">
    <h4>Prompt 1 — Complete Chapter Bullet Summary (Copy-Paste)</h4>
    <div class="script-box script-box-tech">"Analyze this entire uploaded PDF strictly. Break every chapter into: (1) One-line core concept in simple Hinglish/English, (2) Important formulas/dates/definitions, (3) 5 high-probability exam questions with crisp 4-bullet model answers."</div>
  </div>
  <div class="card card-cyan">
    <h4>Prompt 2 — 12-Year-Old Feynman Explainer (Tough Topics)</h4>
    <div class="script-box script-box-tech">"Mujhe [TOPIC NAME] bilkul zero level se ek real-life Indian daily example lekar samjhao, phir exam mein likhne ke liye 5 exact technical keywords bullet points mein de do."</div>
  </div>

  <div class="footer-bar"><span>GROW10Z • 10X STUDENT &amp; AI SURVIVAL KIT</span><span>WORKFLOW 01</span><span>PAGE 2 / 5</span></div>
</div>

<!-- PAGE 3: 15 FREE AI TOOLS MATRIX -->
<div class="page">
  <div class="hdr-tag hdr-tag-tech">TOOLBOX • 15 VERIFIED FREE AI TOOLS</div>
  <h2 class="sec-title sec-title-tech">Har Kaam Ke Liye Best Free AI Tool</h2>
  <p class="lead">Sirf ChatGPT par depend mat raho — har task ke liye specialist tool use karne se speed 10x ho jaati hai:</p>

  <table class="tbl tbl-tech">
    <tr><th style="width:22%;">Tool Name</th><th style="width:24%;">Best Use Case</th><th style="width:54%;">Pro Tip (Free Plan Hack)</th></tr>
    <tr><td><b>Perplexity.ai</b></td><td>Research &amp; Facts</td><td>Google chhodo; Academic focus ON karke real cited sources nikaalo.</td></tr>
    <tr><td><b>NotebookLM</b></td><td>100-Page PDFs</td><td>50 PDFs ek saath daalo; Hindi/English Audio Podcast sun kar revise karo.</td></tr>
    <tr><td><b>Gamma.app</b></td><td>Instant PPTs</td><td>Sirf outline paste karo — 30 sec mein complete visual slide deck ready.</td></tr>
    <tr><td><b>Claude.ai</b></td><td>Coding &amp; Writing</td><td>Human-like natural essays, debugging, aur complex logic samajhne ke liye best.</td></tr>
    <tr><td><b>Goblin.tools</b></td><td>Task Breakdown</td><td>Bade assignment ko 10 chhote actionable steps mein todne ke liye.</td></tr>
    <tr><td><b>WolframAlpha</b></td><td>Math &amp; Physics</td><td>Step-by-step exact equation solving (ChatGPT ki math mistakes zero).</td></tr>
    <tr><td><b>QuillBot / DeepL</b></td><td>Clean Polishing</td><td>Assignment grammar aur tone academic professional banane ke liye.</td></tr>
    <tr><td><b>ResumeWorded</b></td><td>ATS Score Check</td><td>Job apply karne se pehle resume scan karke 85%+ keyword score check karo.</td></tr>
    <tr><td><b>Canva Magic</b></td><td>Thumbnails &amp; CVs</td><td>1-click resume templates, posters, aur college project graphics.</td></tr>
    <tr><td><b>Excalidraw AI</b></td><td>Flowcharts</td><td>Text likho aur instant system architecture / project diagram ban jaye.</td></tr>
  </table>

  <div class="footer-bar"><span>GROW10Z • 10X STUDENT &amp; AI SURVIVAL KIT</span><span>TOOLBOX</span><span>PAGE 3 / 5</span></div>
</div>

<!-- PAGE 4: ATS RESUME & COLD DM PACK -->
<div class="page">
  <div class="hdr-tag hdr-tag-tech">WORKFLOW 02 • JOB &amp; INTERNSHIP CRACK</div>
  <h2 class="sec-title sec-title-tech">ATS Resume Reject Hone Se Kaise Bachayein</h2>
  <p class="lead">75% resumes HR tak pahunchte hi nahi kyunki automated ATS software keywords match na hone par reject kar deta hai.</p>

  <div class="card card-cyan" style="margin-bottom:12px;">
    <h4>Prompt 3 — Instant ATS Keyword Optimizer</h4>
    <div class="script-box script-box-tech">"Here is the Job Description: [PASTE JD]. Here is my current Resume: [PASTE RESUME]. List top 10 missing hard skills/keywords, and rewrite my 3 project bullets using Action Verb + Tool + Measurable Result format."</div>
  </div>

  <div class="card card-gold" style="margin-bottom:12px;">
    <h4>Recruiter Cold-DM / Email Script (High Reply Rate)</h4>
    <div class="script-box">"Hi [Name], noticed your team is hiring for [Role]. Built a working [Project/Tool] solving [Exact Problem] — saved [X% time]. Would love to share a 60-sec demo or my 1-page resume if relevant. Thanks!"</div>
  </div>

  <div class="grid2">
    <div class="card card-red">
      <h4>❌ Resume Killers</h4>
      <ul style="padding-left:16px;">
        <li>2-column fancy Canva tables (ATS read nahi kar paata)</li>
        <li>Photo, DOB, ya "Objective" paragraph</li>
        <li>Generic lines: "Hardworking team player"</li>
      </ul>
    </div>
    <div class="card card-cyan">
      <h4>✅ 90+ ATS Format</h4>
      <ul style="padding-left:16px;">
        <li>Single-column clean PDF text layout</li>
        <li>Numbers everywhere ("Reduced load by 40%")</li>
        <li>GitHub / Live Demo clickable links</li>
      </ul>
    </div>
  </div>

  <div class="footer-bar"><span>GROW10Z • 10X STUDENT &amp; AI SURVIVAL KIT</span><span>CAREER</span><span>PAGE 4 / 5</span></div>
</div>

<!-- PAGE 5: 30-DAY AI HABIT TRACKER -->
<div class="page">
  <div class="hdr-tag hdr-tag-tech">EXECUTION • 4-WEEK 10X SPRINT</div>
  <h2 class="sec-title sec-title-tech">4-Week AI Mastery Roadmap</h2>
  <p class="lead">Roz sirf 20 minute laga kar aap apne batch ke top 5% smart users mein aa sakte ho:</p>

  <table class="tbl tbl-tech">
    <tr><th style="width:18%;">Week</th><th style="width:32%;">Core Skill</th><th style="width:50%;">Practical Outcome</th></tr>
    <tr><td><b>WEEK 1</b></td><td>Study &amp; Notes Automation</td><td>NotebookLM + Perplexity se apna poora current syllabus organize karo.</td></tr>
    <tr><td><b>WEEK 2</b></td><td>Presentations &amp; Reports</td><td>Gamma.app + Excalidraw se 1 killer project deck &amp; diagram banao.</td></tr>
    <tr><td><b>WEEK 3</b></td><td>Coding / Skill Acceleration</td><td>Claude ke saath Feynman prompt use karke 1 mini real project ship karo.</td></tr>
    <tr><td><b>WEEK 4</b></td><td>Resume + Outreach</td><td>ATS 85+ resume final karo &amp; 15 targeted recruiter Cold-DMs bhejo.</td></tr>
  </table>

  <div class="card card-cyan" style="margin-top:24px; text-align:center;">
    <h4>STAY AHEAD WITH @GROW10Z ⚡</h4>
    <p>Naye AI tools roz aate hain — daily verified tricks ke liye Instagram par <b>@grow10z</b> aur YouTube par <b>Grow10z Hindi</b> follow rakho!</p>
  </div>

  <div class="footer-bar"><span>GROW10Z • 10X STUDENT &amp; AI SURVIVAL KIT</span><span>EDITION V1</span><span>PAGE 5 / 5</span></div>
</div>

</body></html>"""


def build_all_pdfs() -> dict[str, str]:
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    browser = _find_browser()
    dp_uri = _dp_data_uri()

    specs = [
        ("dark_psych_pdf", PRODUCTS_DIR / "Grow10z_Dark_Psychology_Field_Manual_99.html", PRODUCTS_DIR / "Grow10z_Dark_Psychology_Field_Manual_99.pdf", _build_dark_psych_html(dp_uri)),
        ("ai_kit_pdf", PRODUCTS_DIR / "Grow10z_10x_Student_AI_Kit_99.html", PRODUCTS_DIR / "Grow10z_10x_Student_AI_Kit_99.pdf", _build_ai_kit_html(dp_uri)),
    ]
    out: dict[str, str] = {}
    for key, html_p, pdf_p, html_str in specs:
        html_p.write_text(html_str, encoding="utf-8")
        subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_p}",
                html_p.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
        out[key] = str(pdf_p)
        print(f"[PDF] Built {pdf_p.name} ({pdf_p.stat().st_size} bytes)")
    return out


if __name__ == "__main__":
    build_all_pdfs()
