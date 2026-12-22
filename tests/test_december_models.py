"""Offline checks against the Akool mergedList and create-video client."""
from unittest.mock import Mock

import pytest

from app.akool_client import AkoolClient, AkoolUpstreamError
from app.model_catalog import MODEL_SPECS, normalize_generation_request, public_models
from test_akool_client import settings, upload


def normalize(model, **args):
    return normalize_generation_request({"model": model, "prompt": "scene", **args})


def build(model, **args):
    payload = normalize(model, **args)
    rows = []
    for key, kind in [("_images", "image"), ("_videos", "video"), ("_audio", "audio")]:
        for index, _ in enumerate(payload[key]):
            row = upload(kind, index, 4000)
            if kind == "audio":
                row.content_type = "audio/mpeg"
            rows.append(row)
    client = AkoolClient({}, settings())
    body = client.build_generation_request(payload, rows)
    client._request = Mock(return_value=({"code": 1000, "data": {"fee": 7}}, None))
    quote = client.calculate_fee(payload, rows, body)["request"]
    assert (quote["model_name"], quote["resolution"]) == (body["model_name"], body["resolution"])
    assert quote["options"]["hasVideo"] == bool(payload["_videos"])
    return body


@pytest.mark.parametrize("name,prefix,tier,maximum", [
    ("sd-2-5-4k", "doubao/seedance-2-5", "4k", 30),
    ("sd-2-5-480p-draft", "doubao/seedance-2-5-draft", "480p", 30),
    ("sd-2-5-flash-480p", "doubao/seedance-2-5-flash", "480p", 30),
    ("sd-2-6", "doubao/seedance-2-6", "720p", 30),
    ("sd-2-6-4k", "doubao/seedance-2-6", "4k", 30),
    ("sd-2-6-flash-1080p", "doubao/seedance-2-6-flash", "1080p", 30),
    ("muse-video-2", "meta/muse-video-2", "720p", 30),
    ("magi-2-1080p", "sand-ai/magi-2", "1080p", 30),
    ("happywan-480p", "alibaba/happywan", "480P", 45),
    ("happywan-prime-1080p", "alibaba/happywan-prime", "1080P", 45),
    ("kling-4.0-1080p", "kwaivgi/kling-v4.0", "1080p", 30),
    ("kling-4.0-flash", "kwaivgi/kling-v4.0-flash", "720p", 20),
    ("kling-pre-4.5-480p", "kwaivgi/kling-v4.5-preview", "480p", 45),
    ("pixverse-v7-2k", "pixverse/pixverse-v7", "2k", 60),
    ("flux-3-video", "black-forest-labs/flux-3", "720p", 20),
    ("akool-orion-1.5", "akool/orion-1.5", "720p", 15),
])
def test_native_tiers_text_and_first_frame(name, prefix, tier, maximum):
    body = build(name, seconds=maximum, upstream_model="forged")
    assert body["model_name"] == prefix + "/text-to-video"
    assert body["resolution"] == tier and body["video_length"] == maximum
    assert "imageUrl" not in body and "all_in_one_reference" not in body
    assert not MODEL_SPECS[normalize(name)["model"]].requires_text_video_image
    frame = build(name, first_frame="first")
    assert frame["model_name"] == prefix + "/image-to-video"
    assert frame["imageUrl"].endswith("image-0") and frame["model_mode"] == "frames"
    assert "prompt_info" not in frame and "lastImage" not in frame
    with pytest.raises(ValueError):
        normalize(name, duration=maximum + 1)


@pytest.mark.parametrize("name,options", [
    ("sd-2-6-4k", {"resolution": "1080p"}),
    ("sd-2-6", {"resolution": "1080p"}),
    ("sd-2-6-flash", {"resolution": "4k"}),
    ("sd-2-5-flash", {"audio_urls": ["a"]}),
    ("happywan-prime", {"resolution": "4k"}),
    ("happywan", {"duration": 1}),
    ("happywan", {"duration": 2.5}),
    ("magi-2", {"resolution": "720p"}),
    ("muse-video-2", {"video_urls": ["v"]}),
    ("kling-4.0", {"resolution": "4k"}),
    ("kling-4.0-flash", {"audio_urls": ["a"]}),
    ("kling-4.0-flash", {"first_frame": "a", "last_frame": "b"}),
    ("kling-pre-4.5", {"mode": "references", "image_urls": ["i"]}),
    ("kling-pre-4.5", {"image_urls": ["1", "2", "3"]}),
    ("kling-pre-4.5", {"last_frame": "x"}),
    ("kling-pre-4.5", {"video_urls": ["v"]}),
    ("kling-pre-4.5", {"mode": "t2v", "image_urls": ["a"]}),
    ("sd-2-6", {"first_frame": "a", "video_urls": ["v"]}),
    ("sd-2-6", {"video_urls": ["v"], "omni_reference_task_type": "unknown"}),
    ("orion-1.5", {"video_urls": ["v"], "image_urls": list("abcde")}),
])
def test_invalid_modes_and_tiers_fail_before_upload(name, options):
    with pytest.raises(ValueError):
        normalize(name, **options)


def test_ordinary_references_and_frames_are_different_native_inputs():
    for name in ("sd-2-6", "happywan", "kling-4.0", "magi-2"):
        body = build(name, image_urls=["a", "b"])
        assert body["model_name"].endswith("/reference-to-video")
        assert body["model_mode"] == "references" and len(body["imageUrl"]) == 2
        assert body["all_in_one_reference"] and "lastImage" not in body
    for name in ("kling-pre-4.5-1080p", "flux-3-video"):
        body = build(name, image_urls=["a", "b"])
        assert body["imageUrl"].endswith("image-0") and body["lastImage"].endswith("image-1")
        assert "all_in_one_reference" not in body and body["prompt"] == "scene"
        if name.startswith("flux"):
            assert body["model_name"].endswith("/start-end-to-video")
    payload = normalize("sd-2-6", content=[
        {"type": "image_url", "role": role, "image_url": {"url": role}}
        for role in ("last_frame", "first_frame")
    ])
    assert [row["value"] for row in payload["_images"]] == ["first_frame", "last_frame"]
    assert build("sd-2-5-480p-preview")["draft"] is True


def test_sd26_video_and_audio_profiles_and_timing():
    body = build("sd-2-6", video_urls=["v1", "v2"], audio_urls=["a"], omni_reference_task_type="edit")
    assert body["omni_reference_task_type"] == "edit"
    assert body["media_profiles"]["videoUrl"] == ["profile-video-0", "profile-video-1"]
    assert len(body["videoUrl"]) == 2 and len(body["reference_audio_urls"]) == 1
    assert "audio_type" not in body
    client = AkoolClient({}, settings())
    for kind in ("video", "audio"):
        for lengths in ([1999], [15000, 15001]):
            rows = [upload(kind, i, value) for i, value in enumerate(lengths)]
            if kind == "audio":
                for row in rows:
                    row.content_type = "audio/mpeg"
            with pytest.raises(AkoolUpstreamError, match="duration"):
                client.build_generation_request(normalize("sd-2-6"), rows)


def test_catalog_matches_akool_limits_and_custom_mappings():
    catalog = {row["id"]: row for row in public_models({"custom": "doubao-seedance-2-6"})}
    assert "custom" in catalog["doubao-seedance-2-6"]["aliases"]
    assert catalog["happywan"]["capabilities"]["media_limits"] == {"images": 50, "videos": 10, "audio": 10}
    assert catalog["doubao-seedance-2-6-flash"]["capabilities"]["media_limits"] == {
        "images": 10, "videos": 5, "audio": 5}
    assert catalog["kling-pre-4.5"]["capabilities"]["frames_only"]
    for entry in catalog.values():
        normalize(entry["id"])


def test_runtime_catalog_checks_exact_account_variant_before_upload():
    from app.model_catalog import catalog_allows
    payload = normalize("sd-2-6-4k", video_urls=["v"])
    name = "doubao/seedance-2-6/reference-to-video"
    details = {"value": name, "params": {"resolution": {"enum": ["4k"]}, "duration": {"enum": [5]}}}
    variant = {"key": "r2v", "model_name": name, "model": details}
    route = {"key": "references", "variants": [variant]}
    catalog = [{"modelsList": [{"modes": [route]}]}]
    assert catalog_allows(catalog, payload)
    for obj, key, value in [(variant, "disabled", True), (details, "unusable", True),
                            (route, "key", "frames"), (variant, "model_name", "another"),
                            (payload, "duration", 30), (payload, "resolution", "720p")]:
        previous = obj.get(key)
        obj[key] = value
        assert not catalog_allows(catalog, payload)
        obj[key] = previous
    client = AkoolClient({}, settings())
    client._request = Mock(return_value=({"code": 1000, "data": []}, None))
    with pytest.raises(AkoolUpstreamError) as exc:
        client.check_video_variant(payload)
    assert exc.value.code == "ACCOUNT_MODEL_UNAVAILABLE"
    assert client._request.call_count == 1 and client._request.call_args.args[0] == "GET"
