"""Tests for the capability service API."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestHealthEndpoint:
    def test_health(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "text_summary" in data["capabilities"]
        assert "text_translate" in data["capabilities"]


class TestTextSummary:
    def test_success(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "text_summary",
            "input": {
                "text": "Artificial intelligence is transforming the world. "
                        "It enables machines to learn from data. "
                        "Many industries are adopting AI solutions.",
                "max_length": 100,
            },
        })
        assert resp.status_code == 200
        body = resp.json()
        assert body["ok"] is True
        assert "result" in body["data"]
        assert len(body["data"]["result"]) <= 100
        assert body["meta"]["capability"] == "text_summary"
        assert "elapsed_ms" in body["meta"]
        assert "request_id" in body["meta"]

    def test_missing_text(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "text_summary",
            "input": {"max_length": 100},
        })
        body = resp.json()
        assert body["ok"] is False
        assert body["error"]["code"] == "INVALID_INPUT"

    def test_auto_request_id(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "text_summary",
            "input": {"text": "Hello world."},
        })
        body = resp.json()
        assert body["ok"] is True
        assert len(body["meta"]["request_id"]) > 0

    def test_custom_request_id(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "text_summary",
            "input": {"text": "Hello world."},
            "request_id": "my-custom-id",
        })
        body = resp.json()
        assert body["meta"]["request_id"] == "my-custom-id"


class TestTextTranslate:
    def test_success(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "text_translate",
            "input": {"text": "Hello world", "target_lang": "zh"},
        })
        body = resp.json()
        assert body["ok"] is True
        assert "result" in body["data"]
        assert body["data"]["target_lang"] == "zh"

    def test_missing_text(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "text_translate",
            "input": {"target_lang": "en"},
        })
        body = resp.json()
        assert body["ok"] is False
        assert body["error"]["code"] == "INVALID_INPUT"


class TestUnknownCapability:
    def test_not_found(self):
        resp = client.post("/v1/capabilities/run", json={
            "capability": "nonexistent",
            "input": {},
        })
        body = resp.json()
        assert body["ok"] is False
        assert body["error"]["code"] == "CAPABILITY_NOT_FOUND"
        assert body["meta"]["capability"] == "nonexistent"
