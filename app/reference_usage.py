"""Reference duration from Akool profiles or the same bytes used for upload."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import tempfile
import threading
from typing import Any

_PROBES = threading.BoundedSemaphore(2)


def duration_ms(value: Any) -> int:
    if isinstance(value, bool):
        return 0
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return 0
    return round(number) if 0 < number <= 3_600_000 else 0


def probe_video_ms(data: bytes) -> int:
    """Use a seekable file for tail-moov MP4. Never re-fetch a reference."""
    if not _PROBES.acquire(timeout=5):
        return 0
    try:
        with tempfile.TemporaryDirectory(prefix="ak-reference-") as root:
            path = Path(root) / "input"
            path.write_bytes(data)
            result = subprocess.run([
                "ffprobe", "-v", "error", "-protocol_whitelist", "file",
                "-select_streams", "V:0", "-show_entries", "stream=codec_type:format=duration",
                "-of", "json", str(path),
            ], capture_output=True, timeout=20, check=True)
            info = json.loads(result.stdout)
            if any(row.get("codec_type") == "video" for row in info.get("streams", [])):
                return duration_ms(float(info["format"]["duration"]) * 1000)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        pass
    finally:
        _PROBES.release()
    return 0


def public_usage(task: dict[str, Any]) -> dict[str, Any] | None:
    """The persisted upload audit and submit body belong to the winning attempt."""
    if task.get("status") != "succeeded":
        return None
    audit = task.get("upstream_request") or {}
    uploads = audit.get("uploads")
    expected = (task.get("request") or {}).get("_videos")
    body = (audit.get("submit") or {}).get("body")
    if not isinstance(uploads, list) or not isinstance(expected, list) or not isinstance(body, dict):
        return None
    if not all(isinstance(row, dict) and row.get("kind") in ("image", "video", "audio") for row in uploads):
        return None
    videos = [row for row in uploads if row["kind"] == "video"]
    urls = body.get("videoUrl", [])
    if isinstance(urls, str):
        urls = [urls]
    if len(videos) != len(expected) or urls != [row.get("url") for row in videos]:
        return None
    total_ms = 0
    for video in videos:
        ms = video.get("duration_ms")
        if not video.get("profile_id") or not video.get("url") or type(ms) is not int or ms <= 0:
            return None
        total_ms += ms
    if total_ms > 3_600_000:
        return None
    return {"version": 1, "input_video_seconds": total_ms / 1000,
            "input_video_seconds_source": "verified" if videos else "none"}
