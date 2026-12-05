"""24/7 Autonomous Cloud Publisher & Viral Self-Optimization Loop for Grow10z V2."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time
from typing import Any, Dict, List
import urllib.request

from .cinema_renderer import render_v2_video
from .hub_builder import rebuild_hub_html
from .qa_gate import verify_v2_episode
from .script_engine import pick_next_episode
from .voice_sfx_engine import build_audio_and_timeline

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_WORK_DIR = BASE_DIR / "work"
DEFAULT_OUTPUT_DIR = BASE_DIR / "output"
DEFAULT_HISTORY_DIR = BASE_DIR / "history"
BUFFER_CHANNEL_ID = os.environ.get("BUFFER_IG_CHANNEL_ID", "6af8338e62b70b94b02aeee3")
BUFFER_GRAPHQL_URL = "https://api.buffer.com/graphql"


def _load_json(path: Path, default: Any) -> Any:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default
    return default


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _get_youtube_service(token_json_str: str | None = None, token_file: str | None = None):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    scopes = [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube",
    ]
    if token_json_str:
        info = json.loads(token_json_str)
        creds = Credentials.from_authorized_user_info(info, scopes=info.get("scopes") or scopes)
    elif token_file and Path(token_file).is_file():
        info = json.loads(Path(token_file).read_text(encoding="utf-8"))
        creds = Credentials.from_authorized_user_info(info, scopes=info.get("scopes") or scopes)
    else:
        return None

    if not creds.valid and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        if token_file and not token_json_str:
            Path(token_file).write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def update_viral_learnings(
    yt_service: Any,
    history_data: Dict[str, Any],
    learnings_path: Path,
) -> Dict[str, Any]:
    """Evaluate past Shorts metrics to steer future hooks and slots toward winners."""
    learnings = _load_json(
        learnings_path,
        {
            "winning_slot": "ai_hacks",
            "note": "Start with sharp 0-2.5s curiosity hooks + crisp Roman Hinglish captions.",
            "stats_by_slot": {},
            "updated_at": None,
        },
    )
    if yt_service is None:
        return learnings

    yt_to_slot = {
        rec.get("youtube_id"): rec.get("slot", "ai_hacks")
        for rec in history_data.get("episodes", [])
        if rec.get("youtube_id")
    }
    if not yt_to_slot:
        return learnings

    try:
        ids = list(yt_to_slot.keys())[-25:]
        resp = yt_service.videos().list(part="statistics", id=",".join(ids)).execute()
        scores: Dict[str, List[float]] = {}
        for item in resp.get("items", []):
            vid = item.get("id")
            st = item.get("statistics", {})
            score = (
                int(st.get("viewCount", 0))
                + int(st.get("likeCount", 0)) * 12
                + int(st.get("commentCount", 0)) * 25
            )
            scores.setdefault(yt_to_slot.get(vid, "ai_hacks"), []).append(float(score))

        if scores:
            avg_slot = {k: round(sum(v) / len(v), 1) for k, v in scores.items()}
            winner = max(avg_slot, key=lambda k: avg_slot[k])
            learnings["stats_by_slot"] = avg_slot
            learnings["winning_slot"] = winner
            learnings["note"] = (
                f"Top performing Grow10z pillar: '{winner}' (avg score {avg_slot[winner]}). "
                "Keep 0-2.5s hook aggressive and end with a tight seamless loop."
            )
            learnings["updated_at"] = datetime.now(timezone.utc).isoformat()
            _save_json(learnings_path, learnings)
            print(f"[Analytics] Viral learnings updated -> {avg_slot}")
    except Exception as exc:
        print(f"[Analytics] YouTube metrics skipped: {exc}")
    return learnings


def upload_to_youtube(yt_service: Any, mp4_path: Path, ep: Dict[str, Any]) -> str | None:
    from googleapiclient.http import MediaFileUpload

    if yt_service is None:
        print("[YouTube] No credentials; upload skipped.")
        return None

    title = str(ep["yt_title"])[:98]
    if "#shorts" not in title.lower():
        title = (title[:90] + " #shorts").strip()

    body = {
        "snippet": {
            "title": title,
            "description": ep["yt_desc"],
            "tags": list(ep.get("yt_tags", []))[:15],
            "categoryId": "28" if ep.get("slot") == "ai_hacks" else "22",
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(mp4_path), chunksize=4 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt_service.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp.get("id")
    print(f"[YouTube] Published Short -> https://youtu.be/{vid}")
    pinned = ep.get("pinned_comment")
    if vid and pinned:
        try:
            yt_service.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": vid,
                        "topLevelComment": {"snippet": {"textOriginal": str(pinned)}},
                    }
                },
            ).execute()
            print("[YouTube] Posted top resource comment.")
        except Exception as c_exc:
            print(f"[YouTube] Comment skipped (scope/perms): {c_exc}")
    return vid


def upload_github_cdn_asset(mp4_path: Path, repo: str, tag: str = "v2-cdn") -> str:
    res = subprocess.run(
        ["gh", "release", "create", tag, str(mp4_path), "-R", repo, "--title", "Grow10z V2 CDN", "--notes", "Public CDN assets"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        res2 = subprocess.run(
            ["gh", "release", "upload", tag, str(mp4_path), "-R", repo, "--clobber"],
            capture_output=True, text=True,
        )
        if res2.returncode != 0:
            raise RuntimeError(f"GitHub Release CDN upload failed: {res2.stderr or res.stderr}")
    url = f"https://github.com/{repo}/releases/download/{tag}/{mp4_path.name}"
    print(f"[CDN] Uploaded -> {url}")
    return url


def _buffer_graphql(query: str, variables: Dict[str, Any], token: str, timeout: int = 30) -> Dict[str, Any]:
    req = urllib.request.Request(
        BUFFER_GRAPHQL_URL,
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def publish_buffer_reel(video_url: str, caption: str, buffer_token: str, channel_id: str = BUFFER_CHANNEL_ID) -> Dict[str, Any]:
    create_mut = """
    mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess { post { id status dueAt channelService } }
        ... on InvalidInputError { message }
        ... on UnauthorizedError { message }
        ... on UnexpectedError { message }
        ... on RestProxyError { message }
        ... on LimitReachedError { message }
      }
    }
    """
    pub_mut = """
    mutation PublishNow($input: PublishPostNowInput!) {
      publishPostNow(input: $input) {
        ... on PostActionSuccess { post { id status } }
        ... on UnauthorizedError { message }
        ... on UnexpectedError { message }
        ... on RestProxyError { message }
      }
    }
    """
    poll_q = """
    query GetPost($input: PostInput!) {
      post(input: $input) { id status externalLink error { message rawError } }
    }
    """
    try:
        resp = _buffer_graphql(
            create_mut,
            {
                "input": {
                    "channelId": channel_id,
                    "schedulingType": "automatic",
                    "mode": "addToQueue",
                    "text": caption,
                    "assets": [{"video": {"url": video_url}}],
                    "metadata": {"instagram": {"type": "reel", "shouldShareToFeed": True}},
                }
            },
            buffer_token,
        )
        cp = resp.get("data", {}).get("createPost", {})
        post = cp.get("post")
        if not post:
            err = cp.get("message") or resp.get("errors")
            print(f"[Buffer] CreatePost error: {err}")
            return {"ok": False, "error": err}

        pid = post["id"]
        print(f"[Buffer] Queued {pid}, triggering publishPostNow...")
        _buffer_graphql(pub_mut, {"input": {"id": pid}}, buffer_token)

        for i in range(24):
            time.sleep(5)
            pdata = (_buffer_graphql(poll_q, {"input": {"id": pid}}, buffer_token).get("data") or {}).get("post") or {}
            st = pdata.get("status")
            print(f"[Buffer] Poll {i+1}/24: status={st}")
            if st == "sent":
                print(f"[Buffer] LIVE on @grow10z -> {pdata.get('externalLink')}")
                return {"ok": True, "post": pdata}
            if st == "error":
                print(f"[Buffer] Error: {pdata.get('error')}")
                return {"ok": False, "post": pdata, "error": pdata.get("error")}

        return {"ok": True, "post": {"id": pid, "status": "sending"}}
    except Exception as exc:
        print(f"[Buffer] Exception: {exc}")
        return {"ok": False, "error": str(exc)}


def send_telegram_alert(text: str) -> None:
    bot = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not bot or not chat_id:
        return
    try:
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{bot}/sendMessage",
            data=json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req, timeout=15).read()
    except Exception as exc:
        print(f"[Telegram] Skipped: {exc}")


def run_v2_pipeline(
    publish: bool = False,
    offline: bool = False,
    slot: str | None = None,
    audio_only: bool = False,
    reuse_audio: bool = False,
    work_dir: Path = DEFAULT_WORK_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    history_dir: Path = DEFAULT_HISTORY_DIR,
) -> Dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    history_dir.mkdir(parents=True, exist_ok=True)

    history_path = history_dir / "episode_history.json"
    learnings_path = history_dir / "viral_learnings.json"
    history_data = _load_json(history_path, {"episodes": []})
    posted_ids = {r.get("episode_id", "") for r in history_data.get("episodes", [])}

    yt_token_env = os.environ.get("YOUTUBE_TOKEN_JSON", "").strip()
    local_token = str(BASE_DIR.parent / "token_satyam.json")
    yt_service = None
    if publish:
        try:
            yt_service = _get_youtube_service(
                token_json_str=yt_token_env or None,
                token_file=local_token if not yt_token_env else None,
            )
        except Exception as exc:
            print(f"[YouTube] Auth note: {exc}")

    learnings = update_viral_learnings(yt_service, history_data, learnings_path)
    cur_ep_file = work_dir / "current_episode.json"
    tl_file = work_dir / "timeline_v2.json"
    master_wav = work_dir / "master_audio.wav"

    if reuse_audio and cur_ep_file.is_file() and tl_file.is_file() and master_wav.is_file():
        ep = _load_json(cur_ep_file, {})
        ep_id = ep["episode_id"]
        audio_res = {"timeline": _load_json(tl_file, {}), "master_audio_path": master_wav}
        print(f"[Grow10z V3] Reusing synthesized audio for {ep_id} (tts={audio_res['timeline'].get('tts_engine')})")
    else:
        ep = pick_next_episode(posted_ids, preferred_slot=slot, viral_learnings=learnings)
        ep_id = ep["episode_id"]
        print(f"[Grow10z V3] Producing {ep_id} (slot={ep['slot']})")
        _save_json(cur_ep_file, ep)
        audio_res = build_audio_and_timeline(ep, work_dir=work_dir, offline=offline)
        if audio_only:
            return {"episode_id": ep_id, "slot": ep["slot"], "tts_engine": audio_res["timeline"].get("tts_engine"), "duration_s": audio_res["timeline"].get("total_duration_s")}

    out_mp4 = output_dir / f"{ep_id}.mp4"
    out_cover = output_dir / f"{ep_id}_cover.jpg"
    render_res = render_v2_video(
        episode=ep,
        timeline=audio_res["timeline"],
        master_audio_path=audio_res["master_audio_path"],
        output_mp4=out_mp4,
        cover_path=out_cover,
    )
    qa_res = verify_v2_episode(out_mp4, out_cover, output_dir / "verification_report.json")
    if not qa_res["overall_pass"]:
        raise RuntimeError(f"QA Gate failed: {qa_res['errors']}")

    # Save 3 preview stills for quick visual verification
    prev_dir = output_dir / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)
    dur_s = float(qa_res["duration_s"])
    for lbl, ts in [("01_hook", 0.9), ("02_mid", dur_s * 0.48), ("03_end", max(0.5, dur_s - 1.2))]:
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", str(out_mp4), "-vframes", "1", "-q:v", "2", str(prev_dir / f"{lbl}.jpg")],
            capture_output=True,
        )

    yt_id = None
    ig_res: Dict[str, Any] = {"ok": False, "skipped": not publish}
    if publish:
        yt_id = upload_to_youtube(yt_service, out_mp4, ep)
        buffer_token = os.environ.get("BUFFER_TOKEN", "").strip()
        repo = os.environ.get("GITHUB_REPOSITORY", "satyamtiwarihindigaming-blip/ktb-daily-cloud").strip()
        if buffer_token:
            cdn_url = upload_github_cdn_asset(out_mp4, repo=repo)
            ig_res = publish_buffer_reel(cdn_url, ep["ig_caption"], buffer_token=buffer_token)

        history_data.setdefault("episodes", []).append(
            {
                "episode_id": ep_id,
                "slot": ep["slot"],
                "youtube_id": yt_id,
                "youtube_url": f"https://youtu.be/{yt_id}" if yt_id else None,
                "instagram_ok": ig_res.get("ok", False),
                "instagram_url": (ig_res.get("post") or {}).get("externalLink"),
                "published_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        _save_json(history_path, history_data)
        try:
            rebuild_hub_html(history_data, BASE_DIR.parent / "docs")
        except Exception as hub_exc:
            print(f"[Hub] Rebuild skipped: {hub_exc}")
        send_telegram_alert(
            f"Grow10z V2 Published!\n"
            f"ID: {ep_id} ({ep['slot']})\n"
            f"YT: https://youtu.be/{yt_id if yt_id else 'skipped'}\n"
            f"IG (@grow10z): {(ig_res.get('post') or {}).get('externalLink') or ig_res.get('ok')}"
        )

    return {
        "episode_id": ep_id,
        "slot": ep["slot"],
        "qa": qa_res,
        "render": render_res,
        "youtube_id": yt_id,
        "instagram": ig_res,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Grow10z V3 Viral Reels & Shorts Cloud Pipeline")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--reuse-audio", action="store_true")
    parser.add_argument("--slot", choices=["horror_mystery", "ai_hacks", "dark_psychology"], default=None)
    args = parser.parse_args()

    res = run_v2_pipeline(
        publish=args.publish,
        offline=args.offline,
        slot=args.slot,
        audio_only=args.audio_only,
        reuse_audio=args.reuse_audio,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
