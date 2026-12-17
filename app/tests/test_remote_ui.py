from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
from websockets.http11 import Request

from herocode.config import ProviderConfig
from herocode.conversation import ConversationManager, Message
from herocode.memory.session import SessionManager
from herocode.permissions import PermissionMode
from herocode.remote import RemoteServer
from herocode.web_content import INDEX_HTML


def _make_provider() -> ProviderConfig:
    return ProviderConfig(
        name="test-provider",
        protocol="openai-compat",
        base_url="http://127.0.0.1:9/v1",
        api_key="test-key",
        model="demo-model",
    )


def test_index_html_defaults_light_and_offline() -> None:
    assert 'data-theme="light"' in INDEX_HTML
    assert "<script src=" not in INDEX_HTML
    for element_id in (
        "new-chat-btn",
        "session-list",
        "model-picker-btn",
        "model-popover",
        "model-flyout",
        "effort-sub",
        "ctx-sub",
        "perm-picker-btn",
        "perm-popover",
        "slash-menu",
        "theme-toggle",
        "fullscreen-toggle",
        "ws-picker-btn",
        "ws-popover",
        "context-menu",
        "preview-pane",
        "workspace-modal",
        "send-btn",
    ):
        assert f'id="{element_id}"' in INDEX_HTML
    assert "<svg " in INDEX_HTML
    assert "/Users/" not in INDEX_HTML
    assert "C:\\" not in INDEX_HTML


def test_remote_http_routing() -> None:
    server = RemoteServer(providers=[_make_provider()])
    conn = MagicMock()

    root_resp = server._process_http_request(conn, Request("/", []))
    assert root_resp is not None
    assert root_resp.status_code == 200
    assert b"HeroCode" in root_resp.body

    ws_resp = server._process_http_request(conn, Request("/ws", []))
    assert ws_resp is None

    missing_resp = server._process_http_request(conn, Request("/missing", []))
    assert missing_resp is not None
    assert missing_resp.status_code == 404


def test_model_state_payload() -> None:
    server = RemoteServer(providers=[_make_provider()])
    agent = MagicMock()
    agent.permission_mode = PermissionMode.PLAN
    server.agent = agent

    payload = server._model_state()
    assert payload["type"] == "model_state"
    data = payload["data"]
    assert data["active"] == "demo-model"
    assert data["models"] == ["demo-model"]
    assert data["permissionMode"] == "plan"
    assert "reasoningEffort" in data


@pytest.mark.asyncio
async def test_session_list_new_and_resume(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    server = RemoteServer(providers=[_make_provider()])
    server.session_manager = SessionManager(str(tmp_path))
    server.session = server.session_manager.create()
    server.session_id = server.session.session_id
    server.conversation = ConversationManager()
    server.agent = MagicMock()
    server.agent.permission_mode = PermissionMode.DEFAULT
    server.agent.clear_active_skills = MagicMock()

    first_id = server.session_id
    server.session.append(Message(role="user", content="first task"))
    server.session.append(Message(role="assistant", content="first reply"))

    sent: list[dict] = []
    ws = MagicMock()
    ws.send = AsyncMock(side_effect=lambda raw: sent.append(json.loads(raw)))
    server._connections.add(ws)

    # List excludes timestamps/paths
    items = server._build_session_list()
    assert items[0]["id"] == first_id
    assert items[0]["title"] == "first task"
    assert set(items[0].keys()) == {"id", "title"}

    # Create a new session
    await server._new_session(ws)
    second_id = server.session_id
    assert second_id != first_id
    assert any(m["type"] == "clear" for m in sent)

    # Resume the first session and replay messages
    sent.clear()
    await server._resume_session(ws, first_id)
    assert server.session_id == first_id
    assert any(m["type"] == "replay_user" and m["data"]["content"] == "first task" for m in sent)
    assert any(m["type"] == "replay_assistant" and m["data"]["content"] == "first reply" for m in sent)


@pytest.mark.asyncio
async def test_provider_save_edit_sanitized_and_delete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "herocode.remote.list_provider_models", AsyncMock(return_value=["deepseek-chat"])
    )
    server = RemoteServer(
        providers=[
            ProviderConfig(
                name="unconfigured",
                protocol="openai-compat",
                base_url="https://api.openai.com/v1",
                api_key="",
                model="gpt-4o",
            )
        ]
    )
    server.agent = MagicMock()
    server.agent.permission_mode = PermissionMode.DEFAULT
    sent: list[dict] = []
    ws = MagicMock()
    ws.send = AsyncMock(side_effect=lambda raw: sent.append(json.loads(raw)))
    server._connections.add(ws)

    # Initial payload flags needsSetup and hides placeholder
    initial = server._build_providers_payload()
    assert initial["needsSetup"] is True
    assert initial["items"] == []

    # Save first real provider
    await server._save_provider(
        ws,
        {
            "name": "deepseek",
            "protocol": "openai-compat",
            "base_url": "https://api.deepseek.com/v1",
            "model": "deepseek-chat",
            "api_key": "secret-placeholder",
            "thinking": False,
            "activate": True,
        },
    )
    assert (tmp_path / ".herocode" / "config.yaml").exists()
    payload = server._build_providers_payload()
    assert payload["needsSetup"] is False
    assert payload["activeName"] == "deepseek"
    assert "api_key" not in payload["items"][0]
    assert "secret-placeholder" not in json.dumps(payload)

    # Edit without re-entering API key preserves existing key
    await server._save_provider(
        ws,
        {
            "originalName": "deepseek",
            "name": "deepseek",
            "protocol": "openai-compat",
            "base_url": "https://api.deepseek.com/v1",
            "model": "deepseek-reasoner",
            "api_key": "",
            "thinking": True,
            "activate": True,
        },
    )
    assert server.providers[0].api_key == "secret-placeholder"
    assert server.providers[0].model == "deepseek-reasoner"

    # Add second provider, then deleting first switches cleanly
    await server._save_provider(
        ws,
        {
            "name": "backup",
            "protocol": "openai-compat",
            "base_url": "http://127.0.0.1:9/v1",
            "model": "demo-model",
            "api_key": "backup-secret",
            "activate": False,
        },
    )
    assert len(server.providers) == 2
    await server._delete_provider(ws, "deepseek")
    assert [p.name for p in server.providers] == ["backup"]
    assert server._active_provider.name == "backup"

    # Deleting the last remaining provider transitions cleanly to needsSetup
    await server._delete_provider(ws, "backup")
    assert server._build_providers_payload()["needsSetup"] is True


def test_workspace_files_and_download_security(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    demo_file = tmp_path / "quick_sort.py"
    demo_file.write_text("print('ok')\n", encoding="utf-8")
    outside = tmp_path.parent / "secret_outside_test.txt"
    outside.write_text("nope", encoding="utf-8")
    try:
        server = RemoteServer(providers=[_make_provider()])
        server._record_recent_file("quick_sort.py")

        files = server._build_workspace_files()
        assert files[0]["path"] == "quick_sort.py"
        assert files[0]["name"] == "quick_sort.py"
        assert files[0]["recent"] is True

        # Download succeeds for workspace file
        conn = MagicMock()
        ok_resp = server._process_http_request(conn, Request("/download?path=quick_sort.py", []))
        assert ok_resp is not None
        assert ok_resp.status_code == 200
        assert ok_resp.body == b"print('ok')\n"

        # Path traversal is rejected
        bad_resp = server._process_http_request(
            conn, Request("/download?path=../secret_outside_test.txt", [])
        )
        assert bad_resp is not None
        assert bad_resp.status_code == 404
    finally:
        if outside.exists():
            outside.unlink()


@pytest.mark.asyncio
async def test_rewind_to_user_truncates_history_and_disk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    server = RemoteServer(providers=[_make_provider()])
    server.session_manager = SessionManager(str(tmp_path))
    server.session = server.session_manager.create()
    server.session_id = server.session.session_id
    server.conversation = ConversationManager()

    for role, content in [
        ("user", "first"),
        ("assistant", "reply-1"),
        ("user", "second"),
        ("assistant", "reply-2"),
    ]:
        msg = Message(role=role, content=content)
        server.conversation.history.append(msg)
        server.session.append(msg)

    sent: list[dict] = []
    ws = MagicMock()
    ws.send = AsyncMock(side_effect=lambda raw: sent.append(json.loads(raw)))
    server._connections.add(ws)

    # Rewind to before the second user message (index 1)
    await server._handle_rewind_to_user(ws, 1, None)
    assert [(m.role, m.content) for m in server.conversation.history] == [
        ("user", "first"),
        ("assistant", "reply-1"),
    ]
    resumed = server.session_manager.resume(server.session_id)
    assert resumed is not None
    assert [(m.role, m.content) for m in resumed.messages] == [
        ("user", "first"),
        ("assistant", "reply-1"),
    ]



