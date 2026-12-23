from __future__ import annotations

from pathlib import Path
from typing import AsyncIterator

import pytest

from herocode.context.step_pruner import (
    CONTEXT_AFTER,
    StepPruner,
)
from herocode.conversation import ConversationManager, ToolResultBlock, ToolUseBlock
from herocode.filehistory.history import FileHistory
from herocode.recovery import AutoRewindController, FAILURE_STREAK_THRESHOLD
from herocode.tools.base import StreamEnd, TextDelta


class _FakeClient:
    def __init__(self, reply: str, should_fail: bool = False) -> None:
        self.reply = reply
        self.should_fail = should_fail
        self.calls = 0

    async def stream(
        self,
        conversation: ConversationManager,
        system: str = "",
        tools=None,
    ) -> AsyncIterator:
        self.calls += 1
        if self.should_fail:
            raise RuntimeError("helper model unavailable")
        yield TextDelta(self.reply)
        yield StreamEnd(stop_reason="end_turn", input_tokens=10, output_tokens=10)


def _append_tool_step(
    conv: ConversationManager,
    pruner: StepPruner,
    tool_id: str,
    output: str,
) -> None:
    conv.add_assistant_message(
        "running tests",
        [ToolUseBlock(tool_use_id=tool_id, tool_name="Bash", arguments={"command": "pytest"})],
    )
    results = [ToolResultBlock(tool_use_id=tool_id, content=output, is_error=False)]
    conv.add_tool_results_message(results)
    pruner.record_step(conv, results)


@pytest.mark.asyncio
async def test_step_pruner_waits_two_turns_and_preserves_pairing() -> None:
    conv = ConversationManager()
    conv.add_user_message("run pytest and fix failure")
    pruner = StepPruner(enabled=True, threshold_tokens=100, min_savings_ratio=0.20)
    big_output = "tests/test_a.py::test_ok PASSED\n" * 120  # > 3600 chars
    client = _FakeClient('<step id="0">\n<result>... (120 passed, expected output)</result>\n</step>')

    # First 2 steps should NOT trigger pruning (need CONTEXT_AFTER=2 trailing steps)
    _append_tool_step(conv, pruner, "t1", big_output)
    assert await pruner.maybe_prune(client, "anthropic", conv) is None
    _append_tool_step(conv, pruner, "t2", "ok")
    assert await pruner.maybe_prune(client, "anthropic", conv) is None
    assert client.calls == 0

    # 3rd step triggers pruning of step 0 (2 turns behind)
    _append_tool_step(conv, pruner, "t3", "ok")
    res = await pruner.maybe_prune(client, "anthropic", conv)
    assert res is not None
    assert res.step_id == 0
    assert res.saved_tokens / res.before_tokens >= 0.20

    # Pair (assistant[tool_uses], user[tool_results]) replaced by single plain-text assistant
    replaced = conv.history[1]
    assert replaced.role == "assistant"
    assert not replaced.tool_uses
    assert "expected output" in replaced.content
    # Subsequent step history_index shifted down by 1
    assert pruner.steps[1].history_index == 2
    assert pruner.steps[2].history_index == 4
    # Length: 1 user + 1 pruned assistant + 2*(assistant+user) = 6
    assert len(conv.history) == 6
    assert CONTEXT_AFTER == 2


@pytest.mark.asyncio
async def test_step_pruner_falls_back_on_error_or_low_savings() -> None:
    conv = ConversationManager()
    conv.add_user_message("run")
    pruner = StepPruner(enabled=True, threshold_tokens=50, min_savings_ratio=0.20)
    big_output = "line\n" * 200

    for i in range(3):
        _append_tool_step(conv, pruner, f"t{i}", big_output)

    # Error falls back silently, leaves history intact
    bad_client = _FakeClient("", should_fail=True)
    orig_len = len(conv.history)
    assert await pruner.maybe_prune(bad_client, "anthropic", conv) is None
    assert len(conv.history) == orig_len

    # Output with low savings is rejected
    weak_client = _FakeClient("<step id=\"0\">" + big_output + "</step>")
    assert await pruner.maybe_prune(weak_client, "anthropic", conv) is None
    assert len(conv.history) == orig_len


@pytest.mark.asyncio
async def test_auto_rewind_triggers_at_threshold_and_restores(tmp_path: Path) -> None:
    target = tmp_path / "calc.py"
    target.write_text("def add(a, b): return a + b\n", encoding="utf-8")

    fh = FileHistory(str(tmp_path), "sess-1")
    fh.track_edit(str(target))
    conv = ConversationManager()
    conv.add_user_message("fix calc")
    fh.make_snapshot(len(conv.history), "initial working calc")

    # Mutate file and append noisy failed turns
    target.write_text("def add(a, b): return a - b\n", encoding="utf-8")
    conv.add_assistant_message("bad edit")
    conv.add_user_message("still failing")

    ctrl = AutoRewindController(enabled=True, threshold=FAILURE_STREAK_THRESHOLD, max_rewinds=2)
    fired = False
    for i in range(FAILURE_STREAK_THRESHOLD):
        fired = ctrl.record_result(
            "Bash",
            {"command": "pytest tests/test_calc.py"},
            "AssertionError: assert -1 == 3\nFAILED tests/test_calc.py::test_add",
            is_error=True,
        )
        if i < FAILURE_STREAK_THRESHOLD - 1:
            assert fired is False
    assert fired is True

    client = _FakeClient('{"checkpoint": 1, "reason": "clean state before bad edit"}')
    outcome = await ctrl.rewind(client, "anthropic", conv, fh)
    assert outcome is not None
    assert outcome.checkpoint_index == 0
    assert outcome.streak == 5
    # File restored on disk
    assert target.read_text(encoding="utf-8") == "def add(a, b): return a + b\n"
    # Conversation truncated to checkpoint + injected replan notice
    assert len(conv.history) == 2
    assert "[Auto-Rewind]" in conv.history[-1].content
    assert "do NOT repeat these" in conv.history[-1].content


def test_auto_rewind_detects_bash_exit_code_with_is_error_false() -> None:
    ctrl = AutoRewindController(enabled=True, threshold=FAILURE_STREAK_THRESHOLD)
    # Benign grep exit code 1 hint must NOT trigger
    assert ctrl.record_result("Bash", {"command": "grep foo a.py"}, "Exit code 1 (no matches found)", False) is False
    # Real pytest/python exit code 1 with is_error=False MUST trigger on 5th repeat
    for i in range(FAILURE_STREAK_THRESHOLD):
        fired = ctrl.record_result(
            "Bash",
            {"command": "python3 check.py"},
            "AssertionError: expected 5, got 4\n\nExit code 1",
            is_error=False,
        )
        assert fired is (i == FAILURE_STREAK_THRESHOLD - 1)
