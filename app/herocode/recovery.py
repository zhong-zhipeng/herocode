"""Automatic rewind and replan on repeated identical failures.

Tracks consecutive failures sharing the same normalized signature (for example,
the same test or command failing ``FAILURE_STREAK_THRESHOLD`` times in a row).
When triggered, asks the model to select a checkpoint from ``FileHistory``,
restores files on disk, truncates ``conversation.history`` back to that
checkpoint, and injects a concise failure summary so the agent changes approach
instead of looping on broken state.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from dataclasses import dataclass, field
from typing import Any

from herocode.conversation import ConversationManager
from herocode.tools.base import TextDelta

log = logging.getLogger(__name__)

FAILURE_STREAK_THRESHOLD = 5
MAX_AUTO_REWINDS = 2
CHOOSE_TIMEOUT_SECONDS = 15.0

_CHOOSE_SYSTEM_PROMPT = (
    "You are selecting a checkpoint to rewind to after repeated identical failures.\n"
    "Output ONLY valid JSON: {\"checkpoint\": <1-based integer>, \"reason\": \"<short reason>\"}.\n"
    "Pick the earliest clean checkpoint before the failing edits started, or the "
    "checkpoint where the task still had a valid foundation."
)


_NONZERO_EXIT_RE = re.compile(r"(?:^|\n)Exit code ([1-9]\d*)(?:\s+\(([^)]+)\))?\s*$")


def _is_bash_nonzero_error(output: str) -> bool:
    """Detect real non-zero exit codes appended by Bash (which sets is_error=False)."""
    m = _NONZERO_EXIT_RE.search(output)
    if not m:
        return False
    # Ignore benign semantic hints like grep "no matches found" or diff "files differ"
    return m.group(2) is None


def _first_error_line(output: str) -> str:
    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        low = stripped.lower()
        if any(k in low for k in ("failed", "error", "assertionerror", "exception", "traceback")):
            return stripped[:140]
    for line in output.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped[:140]
    return "unknown error"


def _failure_signature(tool_name: str, arguments: Any, output: str) -> str:
    err_line = _first_error_line(output)
    if tool_name == "Bash" and isinstance(arguments, dict):
        cmd = str(arguments.get("command", "")).strip().splitlines()[0][:80]
        return f"Bash:{cmd}|{err_line}"
    return f"{tool_name}|{err_line}"


def _extract_json_obj(raw: str) -> dict[str, Any] | None:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE | re.DOTALL).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        obj = json.loads(text[start : end + 1])
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


@dataclass
class RewindOutcome:
    """Result of an automatic rewind."""

    checkpoint_index: int  # 0-based
    restored_files: list[str]
    reason: str
    signature: str
    streak: int
    notice: str


@dataclass
class FailureTracker:
    """Detects repeated consecutive failures with the same signature."""

    threshold: int = FAILURE_STREAK_THRESHOLD
    max_rewinds: int = MAX_AUTO_REWINDS
    signature: str = ""
    streak: int = 0
    rewinds_used: int = 0
    attempts: list[str] = field(default_factory=list)

    def reset_streak(self) -> None:
        self.signature = ""
        self.streak = 0
        self.attempts.clear()

    def record(
        self,
        tool_name: str,
        arguments: Any,
        output: str,
        is_error: bool,
    ) -> bool:
        """Record a tool execution result. Returns True when auto-rewind should fire."""
        effective_error = is_error or (
            tool_name == "Bash" and _is_bash_nonzero_error(output)
        )
        if not effective_error:
            self.reset_streak()
            return False

        sig = _failure_signature(tool_name, arguments, output)
        err_line = _first_error_line(output)
        if sig == self.signature:
            self.streak += 1
        else:
            self.signature = sig
            self.streak = 1
            self.attempts.clear()

        if isinstance(arguments, dict) and arguments.get("command"):
            label = f"{tool_name}({str(arguments['command'])[:80]}): {err_line}"
        else:
            label = f"{tool_name}: {err_line}"
        self.attempts.append(label)

        return (
            self.streak >= self.threshold
            and self.rewinds_used < self.max_rewinds
        )


class AutoRewindController:
    """Coordinates checkpoint selection, file/history restoration, and replan prompt."""

    def __init__(
        self,
        *,
        enabled: bool | None = None,
        threshold: int = FAILURE_STREAK_THRESHOLD,
        max_rewinds: int = MAX_AUTO_REWINDS,
        timeout_seconds: float = CHOOSE_TIMEOUT_SECONDS,
    ) -> None:
        if enabled is None:
            env_val = os.environ.get("HEROCODE_AUTO_REWIND", "1").strip().lower()
            enabled = env_val not in ("0", "false", "no", "off")
        self.enabled = enabled
        self.tracker = FailureTracker(threshold=threshold, max_rewinds=max_rewinds)
        self.timeout_seconds = timeout_seconds

    def record_result(
        self,
        tool_name: str,
        arguments: Any,
        output: str,
        is_error: bool,
    ) -> bool:
        if not self.enabled:
            return False
        return self.tracker.record(tool_name, arguments, output, is_error)

    async def _choose_checkpoint(
        self,
        client: Any,
        protocol: str,
        snapshots: list[Any],
        signature: str,
        attempts: list[str],
    ) -> tuple[int, str]:
        lines = [
            f"Repeated failure ({len(attempts)} consecutive times): {signature}",
            "Recent attempts:",
            *[f"- {a}" for a in attempts[-5:]],
            "",
            "Available checkpoints:",
            *[
                f"{i + 1}. (msg={s.message_index}) {s.user_text[:80]}"
                for i, s in enumerate(snapshots)
            ],
        ]
        prompt = "\n".join(lines)
        default_idx = 0

        try:
            temp_conv = ConversationManager()
            temp_conv.add_user_message(prompt)
            chunks: list[str] = []

            async def _collect() -> str:
                async for event in client.stream(
                    conversation=temp_conv,
                    system=_CHOOSE_SYSTEM_PROMPT,
                    tools=None,
                ):
                    if isinstance(event, TextDelta):
                        chunks.append(event.text)
                return "".join(chunks)

            raw = await asyncio.wait_for(_collect(), timeout=self.timeout_seconds)
            obj = _extract_json_obj(raw)
            if obj is not None:
                chosen = int(obj.get("checkpoint", 1)) - 1
                if 0 <= chosen < len(snapshots):
                    reason = str(obj.get("reason", "")).strip() or "agent selected checkpoint"
                    return chosen, reason
        except Exception as exc:
            log.debug("[auto_rewind] checkpoint choice fell back to default: %s", exc)

        return default_idx, "earliest available clean checkpoint before failing streak"

    async def rewind(
        self,
        client: Any,
        protocol: str,
        conversation: ConversationManager,
        file_history: Any,
    ) -> RewindOutcome | None:
        """Select a checkpoint, restore files + conversation, and inject failure context."""
        if not self.enabled or file_history is None:
            return None
        snapshots = file_history.get_snapshots()
        if not snapshots:
            return None

        signature = self.tracker.signature
        attempts = list(self.tracker.attempts)
        streak = self.tracker.streak

        idx, reason = await self._choose_checkpoint(
            client, protocol, snapshots, signature, attempts
        )
        snapshot = snapshots[idx]
        restored = file_history.rewind(idx)

        # Truncate conversation back to the chosen checkpoint
        if 0 <= snapshot.message_index <= len(conversation.history):
            conversation.history = conversation.history[: snapshot.message_index]
        conversation.baseline_tokens = 0
        conversation.anchor_count = 0
        conversation.last_input_tokens = 0

        attempt_lines = "\n".join(f"- {a}" for a in attempts[-5:])
        replan_msg = (
            f"[Auto-Rewind] Triggered after {streak} consecutive identical failures.\n"
            f"Restored to checkpoint #{idx + 1} ({reason}); "
            f"restored {len(restored)} file(s).\n"
            f"Failure signature: {signature}\n"
            f"Failed attempts (do NOT repeat these):\n{attempt_lines}\n"
            "Take a different approach from this clean state."
        )
        conversation.add_user_message(replan_msg)

        self.tracker.rewinds_used += 1
        self.tracker.reset_streak()

        notice = (
            f"⟲ 连续 {streak} 次相同失败，已自动回退到检查点 #{idx + 1}"
            f"（恢复 {len(restored)} 个文件）并注入失败原因"
        )
        log.info("[auto_rewind] %s", notice)
        return RewindOutcome(
            checkpoint_index=idx,
            restored_files=restored,
            reason=reason,
            signature=signature,
            streak=streak,
            notice=notice,
        )
