#!/usr/bin/env python3
"""Parallel 70-reference uploader & safe async runner for Sand AI MAGI-2.5 on Brioi.

Features:
- Preflight validation before any network/billing call (rejects GIF/HEIC, >50 images,
  >10 videos, >10 audio, >70 total refs, duration outside 4-30s, invalid aspect ratios,
  video/audio clip duration outside 2-30s or combined >30s per modality).
- Concurrent uploads (8x) via free POST https://vip.brioi.com/v1/media/upload.
- Single-shot POST /v1/videos (zero blind retries to prevent duplicate billing) + safe polling.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import pathlib
from dataclasses import dataclass
from typing import Iterable, Sequence

ALLOWED_ASPECT_RATIOS = {"16:9", "9:16", "21:9", "4:3", "1:1", "3:4"}
ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_VIDEO_EXTS = {".mp4", ".mov"}
ALLOWED_AUDIO_EXTS = {".mp3", ".wav"}

MAX_IMAGES = 50
MAX_VIDEOS = 10
MAX_AUDIOS = 10
MAX_TOTAL_REFS = 70
MIN_DURATION = 4
MAX_DURATION = 30
MIN_MEDIA_SEC = 2.0
MAX_MEDIA_SEC = 30.0
MAX_COMBINED_MEDIA_SEC = 30.0


@dataclass(frozen=True)
class RefSpec:
    kind: str  # "image" | "video" | "audio"
    source: str  # local file path or https:// URL
    duration_sec: float | None = None  # optional known duration for preflight validation


def validate_request(
    prompt: str,
    refs: Sequence[RefSpec],
    duration: int = 5,
    aspect_ratio: str = "16:9",
) -> None:
    if not prompt or not prompt.strip():
        raise ValueError("prompt is required")
    if len(prompt) > 15000:
        raise ValueError("prompt exceeds 15,000 character limit")
    if not isinstance(duration, int) or duration < MIN_DURATION or duration > MAX_DURATION:
        raise ValueError(f"duration must be an integer between {MIN_DURATION} and {MAX_DURATION}")
    if aspect_ratio not in ALLOWED_ASPECT_RATIOS:
        raise ValueError(f"aspect_ratio must be one of {sorted(ALLOWED_ASPECT_RATIOS)}")
    if len(refs) > MAX_TOTAL_REFS:
        raise ValueError(f"MAGI-2.5 accepts at most {MAX_TOTAL_REFS} total references (got {len(refs)})")

    counts = {"image": 0, "video": 0, "audio": 0}
    totals = {"video": 0.0, "audio": 0.0}

    for item in refs:
        if item.kind not in counts:
            raise ValueError(f"unsupported reference kind: {item.kind}")
        counts[item.kind] += 1
        ext = pathlib.Path(item.source.split("?")[0]).suffix.lower()
        if item.kind == "image":
            if ext and ext not in ALLOWED_IMAGE_EXTS:
                raise ValueError(
                    f"MAGI-2.5 rejects image format '{ext}' ({item.source}); use JPEG, PNG, or WebP (no GIF)"
                )
        elif item.kind == "video":
            if ext and ext not in ALLOWED_VIDEO_EXTS:
                raise ValueError(f"unsupported video format '{ext}' ({item.source}); use MP4 or MOV")
            if item.duration_sec is not None:
                if item.duration_sec < MIN_MEDIA_SEC or item.duration_sec > MAX_MEDIA_SEC:
                    raise ValueError(f"reference video must be 2-30s (got {item.duration_sec}s)")
                totals["video"] += item.duration_sec
        elif item.kind == "audio":
            if ext and ext not in ALLOWED_AUDIO_EXTS:
                raise ValueError(f"unsupported audio format '{ext}' ({item.source}); use MP3 or WAV")
            if item.duration_sec is not None:
                if item.duration_sec < MIN_MEDIA_SEC or item.duration_sec > MAX_MEDIA_SEC:
                    raise ValueError(f"reference audio must be 2-30s (got {item.duration_sec}s)")
                totals["audio"] += item.duration_sec

    if counts["image"] > MAX_IMAGES:
        raise ValueError(f"max {MAX_IMAGES} images allowed (got {counts['image']})")
    if counts["video"] > MAX_VIDEOS:
        raise ValueError(f"max {MAX_VIDEOS} videos allowed (got {counts['video']})")
    if counts["audio"] > MAX_AUDIOS:
        raise ValueError(f"max {MAX_AUDIOS} audio clips allowed (got {counts['audio']})")
    if totals["video"] > MAX_COMBINED_MEDIA_SEC:
        raise ValueError(f"combined video reference duration exceeds 30s (got {totals['video']}s)")
    if totals["audio"] > MAX_COMBINED_MEDIA_SEC:
        raise ValueError(f"combined audio reference duration exceeds 30s (got {totals['audio']}s)")


def estimate_cost_usd(duration: int, has_video_ref: bool, base_usd_per_sec: float = 0.0735) -> float:
    mult = 1.6 if has_video_ref else 1.0
    return round(duration * base_usd_per_sec * mult, 6)


async def upload_or_passthrough(client, sem: asyncio.Semaphore, base_url: str, api_key: str, item: RefSpec) -> dict:
    if item.source.startswith(("http://", "https://")):
        return {"type": item.kind, "url": item.source}
    path = pathlib.Path(item.source)
    if not path.is_file():
        raise FileNotFoundError(f"reference file not found: {path}")
    async with sem:
        with path.open("rb") as f:
            resp = await client.post(
                f"{base_url.rstrip('/')}/v1/media/upload",
                headers={"Authorization": f"Bearer {api_key}"},
                files={"file": (path.name, f)},
                timeout=90,
            )
        resp.raise_for_status()
        data = resp.json()
        return {"type": item.kind, "url": data["url"]}


async def submit_and_poll(
    prompt: str,
    refs: Sequence[RefSpec],
    duration: int = 5,
    aspect_ratio: str = "16:9",
    base_url: str = "https://vip.brioi.com",
    api_key: str | None = None,
    poll_interval_sec: int = 20,
    max_wait_sec: int = 35 * 60,
    dry_run: bool = False,
) -> dict:
    validate_request(prompt, refs, duration=duration, aspect_ratio=aspect_ratio)
    has_video = any(r.kind == "video" for r in refs)
    est_usd = estimate_cost_usd(duration, has_video)

    if dry_run:
        return {
            "dry_run": True,
            "model": "magi-2.5",
            "duration": duration,
            "aspect_ratio": aspect_ratio,
            "ref_count": len(refs),
            "has_video_ref": has_video,
            "estimated_usd_magi_group": est_usd,
        }

    key = api_key or os.environ.get("BRIOI_API_KEY")
    if not key:
        raise RuntimeError("Set BRIOI_API_KEY or pass --api-key")

    import httpx  # lazy import so dry-run and unit tests need zero external deps

    sem = asyncio.Semaphore(8)
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    async with httpx.AsyncClient() as client:
        uploaded = await asyncio.gather(
            *(upload_or_passthrough(client, sem, base_url, key, item) for item in refs)
        )
        payload = {
            "model": "magi-2.5",
            "prompt": prompt,
            "duration": duration,
            "aspect_ratio": aspect_ratio,
            **({"ref": uploaded} if uploaded else {}),
        }
        # Single-shot POST (never auto-retry POST on timeout to avoid duplicate billing)
        res = await client.post(f"{base_url.rstrip('/')}/v1/videos", headers=headers, json=payload, timeout=30)
        res.raise_for_status()
        task_id = res.json()["id"]

        elapsed = 0
        while elapsed < max_wait_sec:
            await asyncio.sleep(poll_interval_sec)
            elapsed += poll_interval_sec
            st = (await client.get(f"{base_url.rstrip('/')}/v1/videos/{task_id}", headers=headers, timeout=20)).json()
            status = st.get("status")
            if status == "completed":
                return {"task_id": task_id, "status": "completed", "url": st["metadata"]["url"]}
            if status == "failed":
                raise RuntimeError(f"Task {task_id} failed (auto-refunded): {st}")
        raise TimeoutError(f"Task {task_id} still running after {max_wait_sec}s")


def _build_refs(images: Iterable[str], videos: Iterable[str], audios: Iterable[str]) -> list[RefSpec]:
    return [
        *(RefSpec("image", p) for p in images),
        *(RefSpec("video", p) for p in videos),
        *(RefSpec("audio", p) for p in audios),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Brioi Sand AI MAGI-2.5 parallel 70-ref runner")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--duration", type=int, default=5)
    parser.add_argument("--aspect-ratio", default="16:9")
    parser.add_argument("--image", action="append", default=[])
    parser.add_argument("--video", action="append", default=[])
    parser.add_argument("--audio", action="append", default=[])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    refs = _build_refs(args.image, args.video, args.audio)
    out = asyncio.run(
        submit_and_poll(
            prompt=args.prompt,
            refs=refs,
            duration=args.duration,
            aspect_ratio=args.aspect_ratio,
            dry_run=args.dry_run,
        )
    )
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
