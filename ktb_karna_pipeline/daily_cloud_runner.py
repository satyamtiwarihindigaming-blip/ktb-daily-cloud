"""Autonomous 24/7 Cloud Daily Runner & Self-Improving Viral Loop for ``ktb_karna_pipeline``.

Designed for zero-touch GitHub Actions execution (2x daily even when local PC is OFF):
1. Analyzes recent YouTube Shorts stats (`views`, `likes`, `comments`) to update
   `history/viral_learnings.json` (self-improvement feedback loop).
2. Selects the next unused episode from `episode_bank.py` and polishes viral
   Hinglish/Hindi hooks & debate triggers using Gemini 2.5 Flash (with deterministic fallback).
3. Executes full Hindi voice synthesis (`edge_tts`), folk music mixing (-14 LUFS),
   1080x1920 30fps Phad-art puppet render, and `pipeline_verifier` QA Gate.
4. Publishes to YouTube Shorts (`YOUTUBE_TOKEN_JSON`), posts debate trigger comment,
   uploads MP4 to GitHub Release CDN, and publishes Instagram Reel to `@grow10z` via Buffer API.
5. Sends optional Telegram confirmation and updates `history/episode_history.json`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Dict, List
import urllib.request

from .episode_bank import build_episode_package, select_next_episode
from .folk_audio_engine import synthesize_folk_audio
from .pipeline_verifier import verify_episode
from .scene_director import render_episode
from .schemas import save_script_bible
from .voice_actor import synthesize_dialogue

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_HISTORY_DIR = BASE_DIR / "history"
DEFAULT_WORK_DIR = BASE_DIR / "work"
DEFAULT_OUTPUT_DIR = BASE_DIR / "output"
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
    """Build an authenticated YouTube Data API v3 client from env JSON or local token file."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = None
    scopes = [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube",
        "https://www.googleapis.com/auth/youtube.force-ssl",
    ]
    if token_json_str:
        info = json.loads(token_json_str)
        # Preserve token's own granted scopes if present to avoid invalid_scope on refresh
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
    """Read recent YouTube performance metrics and update winning pillar guidance."""
    learnings = _load_json(
        learnings_path,
        {
            "top_pillar": "loyalty",
            "note": "Start with relatable 0-3s moral dilemma questions.",
            "stats_by_pillar": {},
            "updated_at": None,
        },
    )
    if yt_service is None:
        return learnings

    yt_to_pillar = {
        rec.get("youtube_id"): rec.get("pillar", "loyalty")
        for rec in history_data.get("episodes", [])
        if rec.get("youtube_id")
    }
    if not yt_to_pillar:
        return learnings

    try:
        ids = list(yt_to_pillar.keys())[-25:]
        resp = yt_service.videos().list(part="statistics,snippet", id=",".join(ids)).execute()
        pillar_scores: Dict[str, List[float]] = {}
        for item in resp.get("items", []):
            vid = item.get("id")
            st = item.get("statistics", {})
            views = int(st.get("viewCount", 0))
            likes = int(st.get("likeCount", 0))
            comments = int(st.get("commentCount", 0))
            score = float(views + likes * 12 + comments * 25)
            pil = yt_to_pillar.get(vid, "loyalty")
            pillar_scores.setdefault(pil, []).append(score)

        if pillar_scores:
            avg_by_pillar = {p: round(sum(vals) / len(vals), 1) for p, vals in pillar_scores.items()}
            top_pillar = max(avg_by_pillar, key=lambda k: avg_by_pillar[k])
            learnings["stats_by_pillar"] = avg_by_pillar
            learnings["top_pillar"] = top_pillar
            learnings["note"] = (
                f"Highest engagement pillar so far: '{top_pillar}' (avg score {avg_by_pillar[top_pillar]}). "
                "Mirror its emotional hook and debate-comment angle."
            )
            learnings["updated_at"] = datetime.now(timezone.utc).isoformat()
            _save_json(learnings_path, learnings)
            print(f"[Analytics] Updated viral learnings -> top_pillar={top_pillar} | {avg_by_pillar}")
    except Exception as exc:
        print(f"[Analytics] Skipped YouTube metrics update: {exc}")

    return learnings


def upload_to_youtube(
    yt_service: Any,
    mp4_path: Path,
    meta: Dict[str, Any],
) -> str | None:
    """Upload rendered MP4 as a public YouTube Short + post pinned-style debate comment."""
    from googleapiclient.http import MediaFileUpload

    if yt_service is None:
        print("[YouTube] No authenticated YouTube service; skipping upload.")
        return None

    title = str(meta["yt_title"])[:99]
    if "#shorts" not in title.lower():
        title = (title[:90] + " #shorts").strip()

    body = {
        "snippet": {
            "title": title,
            "description": meta["yt_desc"],
            "tags": list(meta.get("yt_tags", []))[:25],
            "categoryId": "24",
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
    response = None
    while response is None:
        _, response = req.next_chunk()

    vid = response.get("id")
    print(f"[YouTube] Published Short: https://youtu.be/{vid}")

    # Post engagement debate comment if possible
    debate_comment = meta.get("pinned_comment")
    if vid and debate_comment:
        try:
            yt_service.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": vid,
                        "topLevelComment": {"snippet": {"textOriginal": debate_comment}},
                    }
                },
            ).execute()
            print("[YouTube] Posted debate-trigger comment.")
        except Exception as c_exc:
            print(f"[YouTube] Comment insert skipped: {c_exc}")

    return vid


def upload_github_cdn_asset(mp4_path: Path, repo: str, tag: str = "ktb-cdn-v1") -> str:
    """Upload MP4 asset to a GitHub Release so Buffer can ingest a public HTTPS URL."""
    filename = mp4_path.name
    create_cmd = [
        "gh", "release", "create", tag, str(mp4_path),
        "-R", repo, "--title", "KTB Daily Reels CDN", "--notes", "Public CDN assets for Buffer IG Reels",
    ]
    res = subprocess.run(create_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        upload_cmd = ["gh", "release", "upload", tag, str(mp4_path), "-R", repo, "--clobber"]
        res2 = subprocess.run(upload_cmd, capture_output=True, text=True)
        if res2.returncode != 0:
            raise RuntimeError(f"GitHub Release CDN upload failed: {res2.stderr or res.stderr}")

    public_url = f"https://github.com/{repo}/releases/download/{tag}/{filename}"
    print(f"[CDN] Uploaded asset -> {public_url}")
    return public_url


def _buffer_graphql(query: str, variables: Dict[str, Any], buffer_token: str, timeout: int = 30) -> Dict[str, Any]:
    req = urllib.request.Request(
        BUFFER_GRAPHQL_URL,
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={"Authorization": f"Bearer {buffer_token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def publish_buffer_reel(video_url: str, caption: str, buffer_token: str, channel_id: str = BUFFER_CHANNEL_ID) -> Dict[str, Any]:
    """Queue and immediately publish Reel to @grow10z via Buffer (`addToQueue` -> `publishPostNow` -> poll)."""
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
      post(input: $input) {
        id
        status
        externalLink
        error { message rawError }
      }
    }
    """
    try:
        variables = {
            "input": {
                "channelId": channel_id,
                "schedulingType": "automatic",
                "mode": "addToQueue",
                "text": caption,
                "assets": [{"video": {"url": video_url}}],
                "metadata": {"instagram": {"type": "reel", "shouldShareToFeed": True}},
            }
        }
        resp = _buffer_graphql(create_mut, variables, buffer_token)
        cp = resp.get("data", {}).get("createPost", {})
        post = cp.get("post")
        if not post:
            err = cp.get("message") or resp.get("errors")
            print(f"[Buffer] CreatePost error: {err}")
            return {"ok": False, "error": err}

        post_id = post["id"]
        print(f"[Buffer] Queued post {post_id}, triggering publishPostNow...")
        pub_resp = _buffer_graphql(pub_mut, {"input": {"id": post_id}}, buffer_token)
        pub_post = pub_resp.get("data", {}).get("publishPostNow", {}).get("post")
        if not pub_post:
            err = pub_resp.get("data", {}).get("publishPostNow", {}).get("message") or pub_resp.get("errors")
            print(f"[Buffer] publishPostNow error: {err}")

        # Poll up to 90s for Buffer -> Instagram ingestion result
        for attempt in range(18):
            time.sleep(5)
            st_resp = _buffer_graphql(poll_q, {"input": {"id": post_id}}, buffer_token)
            pdata = st_resp.get("data", {}).get("post") or {}
            status = pdata.get("status")
            print(f"[Buffer] Poll {attempt+1}/18: status={status}")
            if status == "sent":
                print(f"[Buffer] LIVE on Instagram! Link: {pdata.get('externalLink')}")
                return {"ok": True, "mode": "publishPostNow", "post": pdata}
            if status == "error":
                perr = pdata.get("error")
                print(f"[Buffer] Instagram publish failed: {perr}")
                return {"ok": False, "post": pdata, "error": perr}

        return {"ok": True, "mode": "sending_timeout", "post": {"id": post_id, "status": "sending"}}
    except Exception as exc:
        print(f"[Buffer] Publish exception ({exc})")
        return {"ok": False, "error": str(exc)}


def send_telegram_alert(text: str) -> None:
    bot = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not bot or not chat_id:
        return
    try:
        url = f"https://api.telegram.org/bot{bot}/sendMessage"
        req = urllib.request.Request(
            url,
            data=json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req, timeout=15).read()
    except Exception as exc:
        print(f"[Telegram] Alert skipped: {exc}")


def run_daily_cycle(
    publish: bool = False,
    offline: bool = False,
    work_dir: Path = DEFAULT_WORK_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    history_dir: Path = DEFAULT_HISTORY_DIR,
) -> Dict[str, Any]:
    """Run one complete autonomous KTB daily episode cycle."""
    work_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    history_dir.mkdir(parents=True, exist_ok=True)

    history_path = history_dir / "episode_history.json"
    learnings_path = history_dir / "viral_learnings.json"
    history_data = _load_json(history_path, {"episodes": []})
    posted_ids = {rec.get("episode_id", "") for rec in history_data.get("episodes", [])}

    # Resolve YouTube service if credentials exist
    yt_token_env = os.environ.get("YOUTUBE_TOKEN_JSON", "").strip()
    local_token = str(BASE_DIR.parent / "token_satyam.json")
    yt_service = None
    try:
        yt_service = _get_youtube_service(
            token_json_str=yt_token_env or None,
            token_file=local_token if not yt_token_env else None,
        )
    except Exception as exc:
        print(f"[YouTube] Auth init warning: {exc}")

    # 1. Self-improving analytics feedback loop
    learnings = update_viral_learnings(yt_service, history_data, learnings_path)

    # 2. Pick next episode & generate ScriptBible + metadata
    ep_spec = select_next_episode(posted_ids)
    ep_id = ep_spec["episode_id"]
    print(f"[DailyRunner] Selected episode: {ep_id} (pillar={ep_spec['pillar']})")
    pkg = build_episode_package(ep_spec, viral_learnings=learnings)

    script_path = work_dir / "script_beats.json"
    meta_path = work_dir / "metadata.json"
    save_script_bible(pkg["script_bible"], script_path)
    _save_json(meta_path, pkg["metadata"])

    # 3. Voice -> Folk Audio -> Puppet Render -> QA Gate
    va_res = synthesize_dialogue(script_path, work_dir=work_dir, offline=offline, allow_cloud_fallback=True)
    fa_res = synthesize_folk_audio(
        va_res["timeline_path"],
        dialogue_wav_path=va_res["dialogue_master_path"],
        work_dir=work_dir,
    )
    out_mp4 = output_dir / f"{ep_id}.mp4"
    render_episode(
        script_path=script_path,
        timeline_path=va_res["timeline_path"],
        master_audio_path=fa_res["master_audio_path"],
        output_mp4=out_mp4,
        work_dir=work_dir,
    )
    rep_path = output_dir / "verification_report.json"
    rep = verify_episode(
        mp4_path=out_mp4,
        timeline_path=va_res["timeline_path"],
        script_path=script_path,
        report_path=rep_path,
    )
    if not rep.get("overall_pass"):
        raise RuntimeError(f"QA Gate failed for {ep_id}: {rep.get('errors')}")

    yt_id: str | None = None
    ig_res: Dict[str, Any] = {"ok": False, "skipped": not publish}

    if publish:
        # 4A. YouTube Shorts upload
        yt_id = upload_to_youtube(yt_service, out_mp4, pkg["metadata"])

        # 4B. Buffer -> @grow10z Instagram Reel upload
        buffer_token = os.environ.get("BUFFER_TOKEN", "").strip()
        repo = os.environ.get("GITHUB_REPOSITORY", "satyamtiwarihindigaming-blip/ktb-daily-cloud").strip()
        if buffer_token:
            cdn_url = upload_github_cdn_asset(out_mp4, repo=repo)
            ig_res = publish_buffer_reel(cdn_url, pkg["metadata"]["ig_caption"], buffer_token=buffer_token)
        else:
            print("[Buffer] BUFFER_TOKEN env var not set; skipping Instagram upload.")

        # 5. Record history
        history_data.setdefault("episodes", []).append(
            {
                "episode_id": ep_id,
                "pillar": ep_spec["pillar"],
                "youtube_id": yt_id,
                "youtube_url": f"https://youtu.be/{yt_id}" if yt_id else None,
                "instagram_ok": ig_res.get("ok", False),
                "buffer_post": ig_res.get("post"),
                "published_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        _save_json(history_path, history_data)

        send_telegram_alert(
            f"KTB Daily Episode Published!\n"
            f"Episode: {ep_id}\n"
            f"YouTube: https://youtu.be/{yt_id if yt_id else 'skipped'}\n"
            f"IG (@grow10z) Buffer: {'OK' if ig_res.get('ok') else 'FAILED'}"
        )

    return {
        "episode_id": ep_id,
        "overall_pass": rep.get("overall_pass"),
        "mp4_path": str(out_mp4),
        "youtube_id": yt_id,
        "instagram": ig_res,
        "published": publish,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="24/7 Cloud Daily Runner for KTB Pipeline")
    parser.add_argument("--publish", action="store_true", help="Upload to YouTube Shorts + @grow10z Buffer IG")
    parser.add_argument("--offline", action="store_true", help="Use offline TTS (testing only)")
    parser.add_argument("--work-dir", default=str(DEFAULT_WORK_DIR))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--history-dir", default=str(DEFAULT_HISTORY_DIR))
    args = parser.parse_args()

    res = run_daily_cycle(
        publish=args.publish,
        offline=args.offline,
        work_dir=Path(args.work_dir),
        output_dir=Path(args.output_dir),
        history_dir=Path(args.history_dir),
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
