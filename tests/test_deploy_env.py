"""
Deployment Environment Tests — Vercel & Render Compatibility
============================================================
Verifies cloud configuration manifests (`vercel.json`, `render.yaml`, `.vercelignore`),
writable runtime path fallbacks (`/tmp` & `MCP_RUNTIME_DIR`), `/api/health`,
CORS preflight, and malformed JSON error handling.
"""

import json
import os
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from api.index import get_deployment_info, handle_api_action, handler, SANDBOX
from server import resolve_runtime_dir
from tracer import _default_trace_dir
from transaction_journal import _default_journal_dir

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestDeploymentConfigs:
    def test_vercel_json_valid_and_routes_api_index(self):
        path = os.path.join(ROOT_DIR, "vercel.json")
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        assert cfg["version"] == 2
        assert cfg["builds"][0]["src"] == "api/index.py"
        assert cfg["env"]["MCP_RUNTIME_DIR"] == "/tmp"
        assert any(r["src"] == "/api/(.*)" for r in cfg["routes"])

    def test_render_yaml_has_health_check_and_bind_env(self):
        path = os.path.join(ROOT_DIR, "render.yaml")
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        assert "healthCheckPath: /api/health" in raw
        assert "startCommand: python api/index.py" in raw
        assert "HOST" in raw
        assert "0.0.0.0" in raw

    def test_vercelignore_excludes_local_venv_and_tests(self):
        path = os.path.join(ROOT_DIR, ".vercelignore")
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            lines = {ln.strip() for ln in f if ln.strip() and not ln.startswith("#")}
        assert "venv/" in lines
        assert "tests/" in lines


class TestRuntimeDetectionAndPaths:
    def test_detects_vercel_environment(self, monkeypatch):
        monkeypatch.setenv("VERCEL", "1")
        monkeypatch.setenv("VERCEL_ENV", "preview")
        monkeypatch.setenv("VERCEL_REGION", "bom1")
        monkeypatch.delenv("RENDER", raising=False)
        info = get_deployment_info()
        assert info["status"] == "ok"
        assert info["platform"] == "vercel"
        assert info["environment"] == "preview"
        assert info["region"] == "bom1"

    def test_detects_render_environment(self, monkeypatch):
        monkeypatch.delenv("VERCEL", raising=False)
        monkeypatch.delenv("VERCEL_ENV", raising=False)
        monkeypatch.setenv("RENDER", "true")
        monkeypatch.setenv("RENDER_GIT_BRANCH", "main")
        monkeypatch.setenv("RENDER_REGION", "frankfurt")
        info = get_deployment_info()
        assert info["platform"] == "render"
        assert info["environment"] == "main"
        assert info["region"] == "frankfurt"

    def test_runtime_dirs_fallback_to_temp_on_vercel(self, monkeypatch):
        monkeypatch.delenv("MCP_RUNTIME_DIR", raising=False)
        monkeypatch.setenv("VERCEL", "1")
        expected = tempfile.gettempdir()
        assert resolve_runtime_dir() == expected
        assert _default_trace_dir() == expected
        assert _default_journal_dir() == expected

    def test_runtime_dirs_respect_explicit_env_var(self, monkeypatch, tmp_path):
        custom = str(tmp_path / "custom_runtime")
        monkeypatch.setenv("MCP_RUNTIME_DIR", custom)
        assert resolve_runtime_dir() == custom
        assert _default_trace_dir() == custom
        assert _default_journal_dir() == custom
        assert os.path.isdir(custom)


class TestWebConsoleHttpEndpoints:
    @pytest.fixture()
    def live_server(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        yield f"http://127.0.0.1:{port}"
        srv.shutdown()
        srv.server_close()

    def test_health_endpoint_and_security_headers(self, live_server):
        with urllib.request.urlopen(f"{live_server}/api/health") as resp:
            assert resp.status == 200
            assert resp.headers.get("X-Content-Type-Options") == "nosniff"
            assert "no-store" in (resp.headers.get("Cache-Control") or "")
            body = json.loads(resp.read().decode("utf-8"))
        assert body["status"] == "ok"
        assert body["tools_registered"] >= 13

    def test_options_cors_preflight(self, live_server):
        req = urllib.request.Request(f"{live_server}/api/execute", method="OPTIONS")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 204
            assert resp.headers.get("Access-Control-Allow-Origin") == "*"

    def test_invalid_json_returns_400(self, live_server):
        req = urllib.request.Request(
            f"{live_server}/api/execute",
            data=b"{bad json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req)
        assert exc_info.value.code == 400

    def test_state_endpoint_exposes_quota_and_runtime(self, live_server):
        with urllib.request.urlopen(f"{live_server}/api/state") as resp:
            assert resp.status == 200
            body = json.loads(resp.read().decode("utf-8"))
        assert isinstance(body["rate_remaining"], int)
        assert body["runtime"]["status"] == "ok"
        assert isinstance(body["issues"], list)

    def test_reset_sandbox_restores_policy_and_issues(self):
        handle_api_action({"action": "toggle_freeze"})
        handle_api_action({"action": "rbac_switch", "role": "read_only"})
        res = handle_api_action({"action": "reset_sandbox"})
        assert res["result"]["status"] == "sandbox_reset"
        assert SANDBOX["policy"]["allow_writes"] is True
        assert SANDBOX["policy"]["active_role"] == "admin"
        assert SANDBOX["rate_remaining"] == 4991

    def test_favicon_returns_204(self, live_server):
        with urllib.request.urlopen(f"{live_server}/favicon.ico") as resp:
            assert resp.status == 204

    def test_inspector_actions_execute_real_mcp_tools(self, monkeypatch, tmp_path):
        monkeypatch.setattr("tracer.TRACES_FILE", str(tmp_path / "inspector_traces.jsonl"))
        monkeypatch.setattr("transaction_journal.JOURNAL_FILE", str(tmp_path / "inspector_tx.json"))

        sem = handle_api_action({"action": "semantic_search", "query": "authentication"})["result"]
        assert sem["status"] == "success"
        assert sem["ranking_method"] == "hybrid_rrf_tfidf"

        tr = handle_api_action({"action": "trace_history"})["result"]
        assert tr["status"] == "success"
        assert "slo_summary" in tr

        tx = handle_api_action({"action": "tx_history"})["result"]
        assert tx["status"] == "success"
        assert "integrity" in tx

        rl = handle_api_action({"action": "rate_limit"})["result"]
        assert rl["limit"] == 5000
        assert rl["remaining"] == SANDBOX["rate_remaining"]
