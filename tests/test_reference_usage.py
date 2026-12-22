"""Trusted billing receipts across the Akool, Leo and Lingya routes."""
from dataclasses import replace
from unittest.mock import Mock

from fastapi.testclient import TestClient
import pytest

from app import service
from app.akool_client import AkoolClient
from app.db import Database
from app.model_catalog import normalize_generation_request
from app.reference_usage import duration_ms, public_usage
from app.service import AKService
from test_akool_client import settings as client_settings, upload
from test_service import FakeAkoolClient, settings


class MeasuredClient(FakeAkoolClient):
    _prompt_info = staticmethod(AkoolClient._prompt_info)
    build_generation_request = AkoolClient.build_generation_request

    def upload_media(self, source, kind, name=""):
        return upload(kind, int(source[-1]), 2125 if source.endswith("1") else 3500)


@pytest.mark.parametrize("sources,total,source", [
    ([], 0, "none"), (["v1"], 2.125, "verified"), (["v1", "v2", "v1"], 5.625, "verified"),
])
def test_persisted_usage_after_restart_across_routes(tmp_path, monkeypatch, sources, total, source):
    import app.config as config

    path = str(tmp_path / "receipt.db")
    db = Database(path, default_concurrency=8)
    db.upsert_account({"name": "ready", "status": "active", "last_balance": 100})
    monkeypatch.setattr(service, "AkoolClient", MeasuredClient)
    gateway = AKService(db, settings(tmp_path))
    normalized = normalize_generation_request({
        "prompt": "test", "model": "happywan", "duration": 10, "image_urls": ["i1"],
        "video_urls": [{"url": url, "duration": 9000} for url in sources],
        "input_video_seconds": 123, "billing_usage": {"input_video_seconds": 123},
        "upstream_request": {"uploads": []}, "_videos": [{"value": "spoof"}],
    })
    db.create_task("gen_test", normalized)
    try:
        gateway._run_task("gen_test")
    finally:
        gateway.stop()

    monkeypatch.setattr(config, "settings", replace(config.settings, database_path=path, api_key="test-key"))
    import app.main as main
    monkeypatch.setattr(main, "database", Database(path, default_concurrency=8))
    monkeypatch.setattr(main, "settings", config.settings)
    client = TestClient(main.app, headers={"X-API-Key": "test-key"})
    expected = {"version": 1, "input_video_seconds": total, "input_video_seconds_source": source}
    for route in ("/v1/videos", "/api/videos", "/api/v3/contents/generations/tasks", "/v1/responses"):
        response = client.get(route + "/gen_test")
        assert response.status_code == 200
        receipt = response.json()
        assert receipt["status"] in ("succeeded", "completed"), receipt
        assert receipt["id"] == "gen_test" and receipt["billing_usage"] == expected
        if route.startswith("/api/v3"):
            assert receipt["code"] == 100 and receipt["data"]["billing_usage"] == expected
        assert "profile_id" not in response.text and "duration_ms" not in response.text


@pytest.mark.parametrize("ms", [True, False, -1, 0, None, "NaN", "inf", 3600001, "n/a"])
def test_invalid_durations_are_never_verified(ms):
    assert duration_ms(ms) == 0
    video = upload("video", 1, ms)
    task = {"status": "succeeded", "request": {"_videos": [{}]},
            "upstream_request": {"uploads": [video.audit_view()], "submit": {"body": {"videoUrl": video.url}}}}
    assert public_usage(task) is None


def test_incomplete_or_unrelated_upload_audits_are_not_receipts():
    video = upload("video", 1, 2500)
    audit = {"uploads": [video.audit_view()], "submit": {"body": {"videoUrl": video.url}}}
    task = {"request": {"_videos": [{}]}, "upstream_request": audit}
    for status in ["running", "queued", "expired", "failed"]:
        assert public_usage(dict(task, status=status)) is None
    task["status"] = "succeeded"
    assert public_usage(task)["input_video_seconds"] == 2.5
    assert public_usage(dict(task, upstream_request={})) is None
    assert public_usage(dict(task, request={"_videos": [{}, {}]})) is None
    assert public_usage(dict(task, request={"_videos": []})) is None
    audit["submit"]["body"]["videoUrl"] = "another-attempt"
    assert public_usage(task) is None


def test_missing_profile_duration_probes_already_downloaded_bytes(monkeypatch):
    client = AkoolClient({}, client_settings())
    client._download_source = Mock(return_value=(b"original", "video/mp4", "in.mp4"))
    client._put_signed = Mock()
    client._request = Mock(side_effect=[
        ({"code": 1000, "data": {"upload_url": "put", "url": "cdn"}}, None),
        ({"code": 1000, "data": {"_id": "v1"}}, None),
    ])
    probe = Mock(return_value=3750)
    monkeypatch.setattr("app.akool_client.probe_video_ms", probe)
    row = client.upload_media("https://fixture.invalid/in.mp4", "video")
    assert row.duration_ms == 3750
    probe.assert_called_once_with(b"original")
    client._download_source.assert_called_once()
