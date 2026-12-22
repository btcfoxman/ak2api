from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, replace
from typing import Any


ASPECT_RATIOS = ("adaptive", "16:9", "9:16", "1:1", "4:3", "3:4", "21:9")
RESOLUTION_ALIASES = {
    "standard": "480p",
    "480": "480p",
    "480p": "480p",
    "540": "540p",
    "540p": "540p",
    "hd": "720p",
    "720": "720p",
    "720p": "720p",
    "full_hd": "1080p",
    "fullhd": "1080p",
    "1080": "1080p",
    "1080p": "1080p",
    "2k": "2k",
    "768": "768P",
    "768p": "768P",
    "4k": "4k",
}


@dataclass(frozen=True, slots=True)
class ModelSpec:
    id: str
    label: str
    upstream_model: str
    provider: str
    durations: tuple[int, ...]
    resolutions: tuple[str, ...]
    aspect_ratios: tuple[str, ...]
    max_images: int
    max_videos: int
    max_audio: int
    max_audio_seconds: int
    max_video_seconds: int
    generate_audio: bool = True
    all_in_one_reference: bool = True
    web_search: bool = False
    prompt_max_length: int = 20_000
    audio_type: int = 1
    include_generate_audio: bool = True
    fee_generate_audio: bool | None = None
    supports_extend_prompt: bool = True
    include_all_in_one_reference: bool = True
    model_mode: str = ""
    include_audio_type: bool = True
    min_audio_seconds: int = 0
    min_video_seconds: int = 0
    max_reference_inputs: int = 0
    default_aspect_ratio: str = ""
    default_resolution: str = ""
    default_duration: int = 0
    audio_duration_per_item: bool = False
    audio_content_types: tuple[str, ...] = ()
    max_image_bytes: int = 0
    max_video_bytes: int = 0
    max_audio_bytes: int = 0
    requires_text_video_image: bool = True
    max_frames: int = 0
    frame_auto_ratio: bool = False
    max_images_with_video: int = 0
    default_generate_audio: bool = True


MODEL_SPECS: dict[str, ModelSpec] = {
    "doubao-seedance-2-0-mini-260615": ModelSpec(
        id="doubao-seedance-2-0-mini-260615",
        label="Seedance 2.0 Mini",
        upstream_model="doubao-seedance-2-0-mini-260615/image-to-video",
        provider="maas",
        durations=tuple(range(4, 16)),
        resolutions=("480p", "720p"),
        aspect_ratios=ASPECT_RATIOS,
        max_images=9,
        max_videos=3,
        max_audio=3,
        max_audio_seconds=15,
        max_video_seconds=15,
        web_search=True,
    ),
    "doubao-seedance-2-0-fast-260128": ModelSpec(
        id="doubao-seedance-2-0-fast-260128",
        label="Seedance 2.0 Fast",
        upstream_model="doubao-seedance-2-0-fast-260128/image-to-video",
        provider="maas",
        durations=tuple(range(4, 16)),
        resolutions=("480p", "720p"),
        aspect_ratios=ASPECT_RATIOS,
        max_images=9,
        max_videos=3,
        max_audio=3,
        max_audio_seconds=15,
        max_video_seconds=15,
        web_search=True,
    ),
    "doubao-seedance-2-0-260128": ModelSpec(
        id="doubao-seedance-2-0-260128",
        label="Seedance 2.0",
        upstream_model="doubao-seedance-2-0-260128/image-to-video",
        provider="maas",
        durations=tuple(range(4, 16)),
        resolutions=("480p", "720p", "1080p", "4k"),
        aspect_ratios=ASPECT_RATIOS,
        max_images=9,
        max_videos=3,
        max_audio=3,
        max_audio_seconds=15,
        max_video_seconds=15,
        web_search=True,
    ),
    "wan-3.0": ModelSpec(
        id="wan-3.0",
        label="Wan 3.0",
        upstream_model="alibaba/wan-3.0/image-to-video",
        provider="maas",
        durations=tuple(range(4, 31)),
        resolutions=("480P", "720P", "1080P"),
        aspect_ratios=ASPECT_RATIOS,
        max_images=9,
        max_videos=3,
        max_audio=3,
        max_audio_seconds=15,
        max_video_seconds=15,
    ),
    "minimax-h3": ModelSpec(
        id="minimax-h3",
        label="Minimax H3",
        upstream_model="minimax/h3/reference-to-video",
        provider="maas",
        durations=tuple(range(4, 16)),
        resolutions=("768P", "2k"),
        aspect_ratios=ASPECT_RATIOS,
        max_images=9,
        max_videos=3,
        max_audio=3,
        max_audio_seconds=15,
        max_video_seconds=15,
        generate_audio=False,
        all_in_one_reference=False,
        prompt_max_length=7000,
        audio_type=3,
        include_generate_audio=False,
        include_all_in_one_reference=False,
    ),
    "kling-4.0": ModelSpec(
        id="kling-4.0",
        label="Kling 4.0",
        upstream_model="kwaivgi/kling-v4.0/reference-to-video",
        provider="maas",
        durations=tuple(range(3, 31)),
        resolutions=("720p", "1080p"),
        aspect_ratios=("adaptive", "21:9", "16:9", "1:1", "9:16"),
        max_images=10,
        max_videos=5,
        max_audio=3,
        max_audio_seconds=30,
        max_video_seconds=30,
        generate_audio=True,
        prompt_max_length=8000,
        include_generate_audio=False,
        fee_generate_audio=False,
        supports_extend_prompt=False,
        model_mode="references",
        include_audio_type=False,
        min_audio_seconds=5,
        min_video_seconds=3,
        max_reference_inputs=15,
        default_aspect_ratio="adaptive",
        default_resolution="720p",
        default_duration=10,
        audio_duration_per_item=True,
        max_image_bytes=30_000_000,
        max_video_bytes=300_000_000,
        max_frames=2,
        requires_text_video_image=False,
        max_audio_bytes=50_000_000,
    ),
    "vidu-q4": ModelSpec(
        id="vidu-q4",
        label="Vidu Q4 Preview",
        upstream_model="vidu/q4-preview/reference-to-video",
        provider="maas",
        durations=tuple(range(3, 17)),
        resolutions=("540p", "720p", "1080p", "2k", "4k"),
        aspect_ratios=("16:9", "9:16", "1:1", "3:4", "4:3"),
        max_images=12,
        max_videos=0,
        max_audio=3,
        max_audio_seconds=12,
        max_video_seconds=0,
        prompt_max_length=5000,
        supports_extend_prompt=False,
        model_mode="references",
        include_audio_type=False,
        min_audio_seconds=3,
        max_reference_inputs=15,
        default_aspect_ratio="16:9",
        default_resolution="720p",
        default_duration=5,
        audio_duration_per_item=True,
        audio_content_types=("audio/mpeg",),
        max_audio_bytes=50_000_000,
        requires_text_video_image=False,
    ),
}

# Merged Akool catalogue, 2026-12-23. Modes share a provider prefix but use
# distinct billable model names for text, references and keyframes.
def _native(
    model_id: str, label: str, prefix: str, seconds: tuple[int, int],
    tiers: tuple[str, ...], limits: tuple[int, int, int], *,
    video_seconds: int = 0, audio_seconds: int = 0,
    ratios: tuple[str, ...] = ASPECT_RATIOS, frames: int = 2,
    frames_only: bool = False, **options: Any,
) -> ModelSpec:
    variant = "image-to-video" if frames_only else "reference-to-video"
    return ModelSpec(
        id=model_id, label=label, upstream_model=f"{prefix}/{variant}", provider="maas",
        durations=tuple(range(seconds[0], seconds[1] + 1)), resolutions=tiers,
        aspect_ratios=ratios, max_images=limits[0], max_videos=limits[1], max_audio=limits[2],
        max_video_seconds=video_seconds, max_audio_seconds=audio_seconds,
        model_mode="frames" if frames_only else "references", max_frames=frames,
        all_in_one_reference=not frames_only, include_all_in_one_reference=not frames_only,
        supports_extend_prompt=False, include_audio_type=False, requires_text_video_image=False,
        default_duration=options.pop("default_duration", 5),
        default_resolution=options.pop("default_resolution", "720p"),
        default_aspect_ratio=ratios[0], **options,
    )


_WIDE = ("16:9", "9:16", "1:1", "4:3", "3:4", "21:9")
_WAV_MP3 = ("audio/wav", "audio/mpeg")
_SD26 = _native(
    "doubao-seedance-2-6", "Seedance 2.6", "doubao/seedance-2-6", (4, 30),
    ("720p", "1080p", "4k"), (30, 10, 10), video_seconds=30, audio_seconds=30,
    min_video_seconds=2, min_audio_seconds=2, prompt_max_length=5000,
    max_image_bytes=30_000_000, max_video_bytes=100_000_000, max_audio_bytes=15_000_000,
    audio_content_types=_WAV_MP3,
)
_HAPPY = _native(
    "happywan", "HappyWan", "alibaba/happywan", (2, 45), ("480P", "720P", "1080P"),
    (50, 10, 10), video_seconds=45, audio_seconds=45, min_video_seconds=2, min_audio_seconds=2,
    default_resolution="720P", audio_content_types=_WAV_MP3, max_image_bytes=30_000_000,
    max_video_bytes=200_000_000, max_audio_bytes=15_000_000,
)
_NATIVE_MODELS = (
    _native("doubao-seedance-2-5", "Seedance 2.5", "doubao/seedance-2-5", (4, 30),
            ("480p", "720p", "1080p", "4k"), (30, 10, 10), video_seconds=30, audio_seconds=30,
            default_duration=4, default_resolution="480p", frame_auto_ratio=True),
    _native("doubao-seedance-2-5-draft", "Seedance 2.5 Draft", "doubao/seedance-2-5-draft",
            (4, 30), ("480p",), (30, 10, 10), video_seconds=30, audio_seconds=30, default_resolution="480p"),
    _native("doubao-seedance-2-5-flash", "Seedance 2.5 Flash", "doubao/seedance-2-5-flash",
            (4, 30), ("480p", "720p"), (10, 1, 5), video_seconds=15, audio_seconds=30,
            prompt_max_length=5000, frame_auto_ratio=True),
    _SD26,
    replace(_SD26, id="doubao-seedance-2-6-flash", label="Seedance 2.6 Flash",
            upstream_model="doubao/seedance-2-6-flash/reference-to-video",
            resolutions=("720p", "1080p"), max_images=10, max_videos=5, max_audio=5),
    _HAPPY,
    replace(_HAPPY, id="happywan-prime", label="HappyWan Prime",
            upstream_model="alibaba/happywan-prime/reference-to-video"),
    _native("muse-video-2", "Muse Video 2", "meta/muse-video-2", (4, 30), ("720p",),
            (20, 0, 5), ratios=_WIDE, frames=1, max_reference_inputs=25,
            prompt_max_length=32000, include_generate_audio=False),
    _native("magi-2", "Magi 2", "sand-ai/magi-2", (4, 30), ("1080p",), (10, 5, 5),
            ratios=_WIDE, video_seconds=30, audio_seconds=30, min_video_seconds=2,
            min_audio_seconds=2, prompt_max_length=15000, default_resolution="1080p"),
    _native("kling-4.0-flash", "Kling 4.0 Flash", "kwaivgi/kling-v4.0-flash",
            (3, 20), ("720p",), (10, 5, 0), frames=1, video_seconds=20, prompt_max_length=5000,
            ratios=MODEL_SPECS["kling-4.0"].aspect_ratios, include_generate_audio=False, fee_generate_audio=False),
    _native("kling-pre-4.5", "Kling 4.5 Preview", "kwaivgi/kling-v4.5-preview", (3, 45),
            ("480p", "1080p"), (2, 0, 0), ratios=_WIDE, frames_only=True, frame_auto_ratio=True,
            default_resolution="1080p", prompt_max_length=52000, max_image_bytes=20_000_000,
            include_generate_audio=False, fee_generate_audio=False),
    _native("pixverse-v7", "PixVerse V7", "pixverse/pixverse-v7", (3, 60),
            ("480p", "720p", "1080p", "2k"), (30, 5, 5), frames=1, frame_auto_ratio=True,
            ratios=ASPECT_RATIOS + ("2:3", "3:2"), video_seconds=30, audio_seconds=30,
            min_video_seconds=3, min_audio_seconds=3, max_image_bytes=20_000_000,
            max_video_bytes=50_000_000, max_audio_bytes=15_000_000,
            audio_content_types=_WAV_MP3 + ("audio/mp4", "audio/aac")),
    _native("flux-3-video", "FLUX 3 Video", "black-forest-labs/flux-3", (5, 20),
            ("720p", "1080p"), (2, 0, 0), ratios=ASPECT_RATIOS + ("2:1",),
            frames_only=True, prompt_max_length=5000),
    _native("akool-orion-1.5", "Akool Orion 1.5", "akool/orion-1.5", (4, 15),
            ("480p", "720p", "1080p"), (10, 1, 0), ratios=_WIDE[:-1], frame_auto_ratio=True,
            max_images_with_video=4, prompt_max_length=2000, default_generate_audio=False),
)
MODEL_SPECS.update({spec.id: spec for spec in _NATIVE_MODELS})

DEFAULT_MODEL_MAP = {
    "doubao-seedance-2-0-mini-260615": "doubao-seedance-2-0-mini-260615",
    "seedance-2.0-mini": "doubao-seedance-2-0-mini-260615",
    "doubao-seedance-2-0-fast-260128": "doubao-seedance-2-0-fast-260128",
    "seedance-2.0-fast": "doubao-seedance-2-0-fast-260128",
    "sd-2-0-fast": "doubao-seedance-2-0-fast-260128",
    "doubao-seedance-2-0-260128": "doubao-seedance-2-0-260128",
    "seedance-2.0": "doubao-seedance-2-0-260128",
    "sd-2-0": "doubao-seedance-2-0-260128",
    "doubao-seedance-2-5": "doubao-seedance-2-5",
    "seedance-2.5": "doubao-seedance-2-5",
    "wan-3.0": "wan-3.0",
    "wan3.0": "wan-3.0",
    "alibaba/wan-3.0": "wan-3.0",
    "alibaba/wan-3.0/image-to-video": "wan-3.0",
    "minimax-h3": "minimax-h3",
    "minimax/h3": "minimax-h3",
    "minimax/h3/reference-to-video": "minimax-h3",
    "kling-4.0": "kling-4.0",
    "kwaivgi/kling-v4.0/reference-to-video": "kling-4.0",
    "vidu-q4": "vidu-q4",
    "vidu/q4-preview/reference-to-video": "vidu-q4",
}

# Public resolution suffixes pin a tier. Unqualified provider IDs remain
# configurable, including when a hub passes a separate resolution.
PRESET_RESOLUTIONS: dict[str, str] = {}
for _spec in MODEL_SPECS.values():
    if not _spec.max_frames:
        continue
    _names = [_spec.id]
    if _spec.id.startswith("doubao-seedance-"):
        _version = _spec.id.removeprefix("doubao-seedance-")
        _short = "sd-" + _version
        _names.extend([_short, "seedance-" + _version.replace("-", ".", 1)])
        if _short in {"sd-2-5", "sd-2-5-flash", "sd-2-6", "sd-2-6-flash"}:
            PRESET_RESOLUTIONS[_short] = "720p"
    DEFAULT_MODEL_MAP[_spec.upstream_model] = _spec.id
    for _name in _names:
        DEFAULT_MODEL_MAP[_name] = _spec.id
        for _tier in _spec.resolutions:
            _alias = f"{_name}-{_tier.lower()}"
            DEFAULT_MODEL_MAP[_alias] = _spec.id
            PRESET_RESOLUTIONS[_alias] = _tier

DEFAULT_MODEL_MAP.update({
    "sd-2-5-480p-draft": "doubao-seedance-2-5-draft",
    "sd-2-5-480p-preview": "doubao-seedance-2-5-draft",
    "kling-4.5-preview": "kling-pre-4.5",
    "muse-video-2.0": "muse-video-2",
    "orion-1.5": "akool-orion-1.5",
})

MEDIA_LIMITS = {
    "images": max(spec.max_images for spec in MODEL_SPECS.values()),
    "videos": max(spec.max_videos for spec in MODEL_SPECS.values()),
    "audio": max(spec.max_audio for spec in MODEL_SPECS.values()),
}

# Kept for database cost normalization compatibility. Akool uses named tiers.
VIDEO_DIMENSIONS: dict[str, dict[str, tuple[int, int]]] = {}


def parse_model_map(value: Any) -> dict[str, str]:
    if isinstance(value, dict):
        source = value
    else:
        text = str(value or "").strip()
        if not text:
            return dict(DEFAULT_MODEL_MAP)
        try:
            source = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError("model_map must be a JSON object") from exc
    if not isinstance(source, dict):
        raise ValueError("model_map must be a JSON object")
    mapping = {
        str(key).strip(): str(target).strip()
        for key, target in source.items()
        if str(key).strip() and str(target).strip()
    }
    unsupported = sorted({target for target in mapping.values() if target not in MODEL_SPECS})
    if unsupported:
        raise ValueError(f"unsupported Akool model targets: {', '.join(unsupported)}")
    return {**DEFAULT_MODEL_MAP, **mapping}


def model_map_json(value: Any) -> str:
    return json.dumps(parse_model_map(value), ensure_ascii=False, separators=(",", ":"))


def mapped_model(model: Any, model_map: Any = None) -> str:
    requested = str(model or "doubao-seedance-2-0-mini-260615").strip()
    target = parse_model_map(model_map).get(requested, requested)
    if target not in MODEL_SPECS:
        raise ValueError(f"unsupported model: {requested}")
    return target


def model_spec(model: Any, model_map: Any = None) -> ModelSpec:
    return MODEL_SPECS[mapped_model(model, model_map)]


def _source_item(value: Any, kind: str, index: int) -> dict[str, str] | None:
    if isinstance(value, str):
        source = value.strip()
        name = ""
    elif isinstance(value, dict):
        raw = value.get("value") or value.get("url") or value.get(f"{kind}_url") or value.get("data")
        if isinstance(raw, dict):
            raw = raw.get("url")
        source = str(raw or "").strip()
        name = str(value.get("name") or value.get("filename") or "").strip()
    else:
        return None
    if not source:
        return None
    item = {"value": source, "name": name or f"{kind}-{index + 1}"}
    if isinstance(value, dict) and value.get("role"):
        item["role"] = str(value["role"])
    return item


def _direct_media(payload: dict[str, Any], kind: str) -> list[dict[str, str]]:
    keys = {
        "image": ("image_urls", "images", "reference_images"),
        "video": ("video_urls", "videos", "reference_videos"),
        "audio": ("audio_urls", "audios", "reference_audios"),
    }[kind]
    items: list[Any] = []
    for key in keys:
        value = payload.get(key)
        if value is not None:
            items.extend(value if isinstance(value, list) else [value])
    singular = payload.get(f"{kind}_url")
    if singular:
        items.append(singular)
    if kind == "image":
        if payload.get("image"):
            items.append(payload["image"])
        for key, role in (("first_frame", "first_frame"), ("first_frame_url", "first_frame"),
                          ("last_frame", "last_frame"), ("last_frame_url", "last_frame"),
                          ("tail_image", "last_frame")):
            if payload.get(key):
                frame = _source_item(payload[key], kind, len(items))
                if frame:
                    items.append({**frame, "role": role})
    return [
        item
        for index, value in enumerate(items)
        if (item := _source_item(value, kind, index)) is not None
    ]


def _content_media(payload: dict[str, Any], kind: str) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for entry in payload.get("content") or []:
        if not isinstance(entry, dict):
            continue
        entry_type = str(entry.get("type") or "").lower()
        if kind not in entry_type and not (kind == "audio" and "voice" in entry_type):
            continue
        if item := _source_item(entry, kind, len(result)):
            result.append(item)
    return result


def _deduplicate(items: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[str] = set()
    result: list[dict[str, str]] = []
    for item in items:
        if item["value"] in seen:
            continue
        seen.add(item["value"])
        result.append(item)
    return result


def _normalize_resolution(value: Any, spec: ModelSpec) -> str:
    raw = str(value or spec.default_resolution or spec.resolutions[0]).strip()
    key = raw.lower().replace("-", "_").replace(" ", "_")
    normalized = RESOLUTION_ALIASES.get(key, raw)
    for supported in spec.resolutions:
        if supported.lower() == normalized.lower():
            return supported
    raise ValueError(
        f"{spec.id} resolution must be one of {', '.join(spec.resolutions)}"
    )


def _apply_media_limit(
    values: list[dict[str, str]],
    *,
    limit: int,
    kind: str,
    spec: ModelSpec,
    policy: str,
) -> list[dict[str, str]]:
    if policy == "strict" and len(values) > limit:
        raise ValueError(f"{spec.id} supports at most {limit} {kind}")
    return values[:limit]


_REFERENCE_PATTERN = re.compile(r"(?i)@(?:图(?:片)?|image|视频|video|音频|声音|audio)\s*\d*")


def _native_mode(
    payload: dict[str, Any], spec: ModelSpec, images: list[dict[str, str]],
    videos: list[dict[str, str]], audio: list[dict[str, str]],
) -> str:
    mode = str(payload.get("mode") or payload.get("function_mode") or payload.get("model_mode") or "").lower()
    first = [i for i in images if i.get("role") in {"first_frame", "start_image", "start_frame"}]
    last = [i for i in images if i.get("role") in {"last_frame", "end_image", "end_frame"}]
    if first or last:
        if len(first) != 1 or len(last) > 1 or len(images) != len(first) + len(last):
            raise ValueError("Use one first frame and an optional last frame without other images")
        images[:] = first + last
    reference_modes = {"references", "reference", "reference_material", "reference_images", "r2v",
                       "m2v", "omni", "all_reference", "omni_reference", "multimodal2video"}
    single = {"i2v", "first_frame", "i2v_first", "image2video", "image_to_video"}
    pair = {"i2v_first_last", "first_last_frame", "first_last", "frames2video"}
    frames = single | pair | {"frames", "keyframes"}
    text = {"t2v", "text2video", "text_to_video"}
    if mode not in reference_modes | frames | text | {"", "std", "auto", "generate"}:
        raise ValueError(f"Unsupported generation mode for {spec.id}")
    if mode in text and (images or videos or audio):
        raise ValueError("Text mode does not accept media")
    if mode in reference_modes and (spec.model_mode == "frames" or first or last):
        raise ValueError(f"{spec.id} cannot combine reference mode with frames")
    if (mode in single and len(images) != 1) or (mode in pair and len(images) != 2):
        raise ValueError("Image count does not match the selected frame mode")
    if mode in frames and not images:
        raise ValueError("Frame mode requires a first frame")
    if mode in reference_modes and not (images or videos or audio):
        raise ValueError("Reference mode requires media")
    if spec.model_mode == "frames" and payload.get("all_in_one_reference"):
        raise ValueError(f"{spec.id} does not support all-in-one references")
    if spec.model_mode == "frames" or first or mode in frames:
        if videos or audio or len(images) > spec.max_frames:
            raise ValueError(f"{spec.id} accepts at most {spec.max_frames} frames and no video or audio in frame mode")
        return "frames"
    if spec.max_images_with_video and videos and len(images) > spec.max_images_with_video:
        raise ValueError(f"{spec.id} accepts at most {spec.max_images_with_video} images with video")
    if audio and not (images or videos) and spec.id in {"doubao-seedance-2-5-flash", "pixverse-v7"}:
        raise ValueError(f"{spec.id} audio requires an image or video")
    return "references"


def normalize_generation_request(
    payload: dict[str, Any],
    model_map: Any = None,
    excess_media_policy: str = "ignore",
    cleanup_prompt_references: bool = True,
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("request body must be an object")
    policy = str(excess_media_policy or "ignore").lower()
    if policy not in {"ignore", "strict"}:
        raise ValueError("excess_media_policy must be ignore or strict")
    spec = model_spec(payload.get("model"), model_map)
    try:
        raw_duration = payload.get("duration", payload.get("seconds"))
        if raw_duration is None:
            raw_duration = spec.default_duration or spec.durations[0]
        duration = int(raw_duration)
        if isinstance(raw_duration, bool) or duration != float(raw_duration):
            raise ValueError
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("duration must be an integer number of seconds") from exc
    if duration not in spec.durations:
        raise ValueError(
            f"{spec.id} duration must be one of {', '.join(map(str, spec.durations))} seconds"
        )
    ratio = str(
        payload.get("aspect_ratio")
        or payload.get("aspectRatio")
        or payload.get("ratio")
        or spec.default_aspect_ratio
        or "adaptive"
    ).strip()
    if ratio in {"auto", "adaptive"} and spec.max_frames:
        ratio = spec.default_aspect_ratio
    elif ratio == "auto" and "adaptive" in spec.aspect_ratios:
        ratio = "adaptive"
    if ratio not in spec.aspect_ratios:
        raise ValueError(
            f"{spec.id} aspect_ratio must be one of {', '.join(spec.aspect_ratios)}"
        )
    prompt = str(payload.get("prompt") or payload.get("input") or "").strip()
    if not prompt:
        prompt = " ".join(str(entry.get("text") or "") for entry in payload.get("content") or []
                          if isinstance(entry, dict) and entry.get("type") == "text").strip()
    if not prompt:
        raise ValueError("prompt is required")
    if len(prompt) > spec.prompt_max_length:
        raise ValueError(f"{spec.id} prompt exceeds {spec.prompt_max_length} characters")

    image_inputs = _direct_media(payload, "image") + _content_media(payload, "image")
    video_inputs = _deduplicate(_direct_media(payload, "video") + _content_media(payload, "video"))
    audio_inputs = _deduplicate(_direct_media(payload, "audio") + _content_media(payload, "audio"))
    if audio_inputs and not spec.max_audio:
        raise ValueError(f"{spec.id} does not support audio references")
    native_mode = spec.model_mode
    if spec.max_frames:
        native_mode = _native_mode(payload, spec, image_inputs, video_inputs, audio_inputs)
        if str(payload.get("dynamic_range") or "sdr").lower() != "sdr":
            raise ValueError(f"{spec.id} does not support HDR on Akool")
    if native_mode != "frames":
        image_inputs = _deduplicate(image_inputs)
    if video_inputs and spec.max_videos == 0:
        raise ValueError(f"{spec.id} does not support video references")
    if spec.max_reference_inputs and sum(map(len, (image_inputs, video_inputs, audio_inputs))) > spec.max_reference_inputs:
        raise ValueError(f"{spec.id} supports at most {spec.max_reference_inputs} reference inputs in total")
    images = _apply_media_limit(
        image_inputs,
        limit=spec.max_images,
        kind="images",
        spec=spec,
        policy=policy,
    )
    videos = _apply_media_limit(
        video_inputs,
        limit=spec.max_videos,
        kind="videos",
        spec=spec,
        policy=policy,
    )
    audio = _apply_media_limit(
        audio_inputs,
        limit=spec.max_audio,
        kind="audio files",
        spec=spec,
        policy=policy,
    )
    if cleanup_prompt_references:
        prompt = re.sub(r"[ \t]{2,}", " ", _REFERENCE_PATTERN.sub("", prompt)).strip()

    requested_generate_audio = payload.get("generate_audio") if spec.include_generate_audio else None
    generate_audio = spec.generate_audio and (
        spec.default_generate_audio if requested_generate_audio is None else bool(requested_generate_audio)
    )
    requested_web_search = payload.get("web_search")
    web_search = spec.web_search and (
        True if requested_web_search is None else bool(requested_web_search)
    )
    requested_all_in_one = payload.get("all_in_one_reference")
    all_in_one_reference = spec.all_in_one_reference and (
        True if requested_all_in_one is None else bool(requested_all_in_one)
    )
    requested = str(payload.get("model") or "").strip()
    preset = PRESET_RESOLUTIONS.get(requested) if DEFAULT_MODEL_MAP.get(requested) == spec.id else None
    resolution = _normalize_resolution(payload.get("resolution") or preset, spec)
    if preset and preset != resolution:
        raise ValueError(f"{requested} requires resolution {preset}")
    if spec.id.startswith("doubao-seedance-2-6") and videos:
        if payload.get("omni_reference_task_type", "auto") not in ("auto", "reference", "edit", "extend"):
            raise ValueError("Invalid omni_reference_task_type")
    normalized = dict(payload)
    normalized.update(
        {
            "kind": "video",
            "model": spec.id,
            "upstream_model": spec.upstream_model,
            "_model_mode": native_mode,
            "prompt": prompt,
            "duration": duration,
            "resolution": resolution,
            "aspect_ratio": ratio,
            "generate_audio": generate_audio,
            "web_search": web_search,
            "all_in_one_reference": all_in_one_reference,
            "negative_prompt": str(
                payload.get("negative_prompt") or payload.get("negativePrompt") or ""
            ).strip(),
            "_images": images,
            "_videos": videos,
            "_audio": audio,
        }
    )
    return normalized


def native_variant(spec: ModelSpec, mode: str, images: int, has_media: bool) -> str:
    prefix = spec.upstream_model.rsplit("/", 1)[0]
    if not has_media:
        return prefix + "/text-to-video"
    if mode == "frames":
        pair = spec.id == "flux-3-video" and images == 2
        return prefix + ("/start-end-to-video" if pair else "/image-to-video")
    return spec.upstream_model


def catalog_allows(groups: Any, payload: dict[str, Any]) -> bool:
    """Validate the exact variant, not just the family label, before any upload."""
    spec = model_spec(payload["model"])
    mode = payload.get("_model_mode", spec.model_mode)
    images = len(payload.get("_images") or [])
    expected = native_variant(spec, mode, images, bool(images or payload.get("_videos") or payload.get("_audio")))
    if not isinstance(groups, list):
        return False
    for group in groups:
        if not isinstance(group, dict) or group.get("disabled"):
            continue
        for model in group.get("modelsList") or []:
            if not isinstance(model, dict) or model.get("disabled"):
                continue
            for route in model.get("modes") or []:
                if not isinstance(route, dict) or route.get("key") != mode or route.get("disabled"):
                    continue
                for variant in route.get("variants") or []:
                    if not isinstance(variant, dict) or variant.get("model_name") != expected or variant.get("disabled"):
                        continue
                    details = variant.get("model") or {}
                    if details.get("unusable") or details.get("disabled") or details.get("value") != expected:
                        continue
                    # Some internal variants are hidden from the standalone picker.
                    if details.get("display") is False and not any(
                        rule.get("variant") == variant.get("key") and
                        (rule.get("when") or {}).get("end_frame") == "not_empty" and images == 2
                        for rule in route.get("routing") or []
                    ):
                        continue
                    params = details.get("params") or {}
                    if images == 2 and mode == "frames" and not {"last_image", "last_frame"}.intersection(params):
                        continue
                    if (payload.get("duration") in (params.get("duration") or {}).get("enum", [])
                            and payload.get("resolution") in (params.get("resolution") or {}).get("enum", [])):
                        return True
    return False


def public_models(model_map: Any = None) -> list[dict[str, Any]]:
    mapping = parse_model_map(model_map)
    aliases: dict[str, list[str]] = {key: [] for key in MODEL_SPECS}
    for alias, target in mapping.items():
        aliases[target].append(alias)
    result: list[dict[str, Any]] = []
    for spec in MODEL_SPECS.values():
        result.append(
            {
                "id": spec.id,
                "object": "model",
                "type": "video",
                "owned_by": "akool",
                "aliases": sorted(set(aliases[spec.id])),
                "meta": {
                    "label": spec.label,
                    "provider": "Akool",
                    "catalog_checked_before_upload": bool(spec.max_frames),
                    "combination_generation_verified": False,
                    "upstream_model": spec.upstream_model,
                },
                "capabilities": {
                    "durations": list(spec.durations),
                    "aspect_ratios": list(spec.aspect_ratios),
                    "resolutions": list(spec.resolutions),
                    "generate_audio": spec.generate_audio,
                    "media_limits": {
                        "images": spec.max_images,
                        "videos": spec.max_videos,
                        "audio": spec.max_audio,
                    },
                    "max_audio_seconds": spec.max_audio_seconds,
                    "max_video_seconds": spec.max_video_seconds,
                    "min_audio_seconds": spec.min_audio_seconds,
                    "min_video_seconds": spec.min_video_seconds,
                    "max_reference_inputs": spec.max_reference_inputs,
                    "max_frames": spec.max_frames,
                    "frames_only": spec.model_mode == "frames",
                    "max_images_with_video": spec.max_images_with_video,
                    "default_generate_audio": spec.default_generate_audio and spec.generate_audio,
                    "audio_duration_per_item": spec.audio_duration_per_item,
                    "audio_content_types": list(spec.audio_content_types),
                    "media_size_limits_bytes": {"image": spec.max_image_bytes,
                                                "video": spec.max_video_bytes,
                                                "audio": spec.max_audio_bytes},
                    "default_duration": spec.default_duration or spec.durations[0],
                    "default_resolution": spec.default_resolution or spec.resolutions[0],
                    "default_aspect_ratio": spec.default_aspect_ratio or "adaptive",
                },
            }
        )
    return result


def model_specs_json() -> list[dict[str, Any]]:
    return [asdict(spec) for spec in MODEL_SPECS.values()]
