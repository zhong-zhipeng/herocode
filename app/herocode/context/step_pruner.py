"""Step-level context pruning (two turns behind, pair-safe).

Groups each tool interaction as one step: an ``assistant`` message carrying
``tool_uses`` paired with the immediately following ``user`` message carrying
``tool_results``. After each tool turn, if the step two turns earlier exceeds
``PRUNE_THRESHOLD_TOKENS``, asks a lightweight model to strip redundant text
(preserving XML tags and key error lines) and replaces the two paired messages
with a single plain-text ``assistant`` message.

Because the replacement message carries no ``tool_uses``, API tool-pairing
constraints remain valid. Any error, timeout, or insufficient savings falls
back to the original messages untouched.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from dataclasses import dataclass
from typing import Any

from herocode.conversation import ConversationManager, Message, ToolResultBlock
from herocode.tools.base import TextDelta

log = logging.getLogger(__name__)

CONTEXT_BEFORE = 1
CONTEXT_AFTER = 2
PRUNE_THRESHOLD_TOKENS = 1000
MIN_SAVINGS_RATIO = 0.20  # Must save at least 20% to write back
PRUNE_TIMEOUT_SECONDS = 15.0

_PRUNE_SYSTEM_PROMPT = (
    "You compress a single historical agent tool step to save context tokens.\n"
    "Rules:\n"
    "1. Delete ONLY redundant or irrelevant text (e.g., passing test lines, unrelated code).\n"
    "2. Replace every deleted span with `... (<short note>)` such as "
    "`... (expected output)` or `... (unrelated function foo)`.\n"
    "3. Keep ALL errors, tracebacks, file paths, line numbers, key conclusions, "
    "and XML tags (<step>, <think>, <call>, <result>) intact.\n"
    "4. Output ONLY the compressed `<step id=\"...\">...</step>` block for the target step."
)


def estimate_tokens(text: str) -> int:
    """Fast character-based token estimate."""
    return max(1, len(text) // 4) if text else 0


@dataclass
class StepRecord:
    """Tracks one ``(assistant[tool_uses], user[tool_results])`` pair."""

    step_id: int
    history_index: int
    rendered: str
    orig_tokens: int
    pruned: bool = False


@dataclass
class PruneResult:
    """Summary returned when a step is pruned."""

    step_id: int
    before_tokens: int
    after_tokens: int
    saved_tokens: int


def _render_step(
    step_id: int,
    assistant_msg: Message,
    tool_results: list[ToolResultBlock],
) -> str:
    parts = [f'<step id="{step_id}">']
    if assistant_msg.content.strip():
        parts.append(f"<think>{assistant_msg.content.strip()}</think>")
    for tu in assistant_msg.tool_uses:
        try:
            args = json.dumps(tu.arguments, ensure_ascii=False)
        except (TypeError, ValueError):
            args = str(tu.arguments)
        parts.append(f'<call tool="{tu.tool_name}">{args}</call>')
    for tr in tool_results:
        status = " error=\"true\"" if tr.is_error else ""
        parts.append(f"<result{status}>\n{tr.content}\n</result>")
    parts.append("</step>")
    return "\n".join(parts)


def _is_valid_pair(history: list[Message], index: int) -> bool:
    if index < 0 or index + 1 >= len(history):
        return False
    a_msg, u_msg = history[index], history[index + 1]
    return (
        a_msg.role == "assistant"
        and bool(a_msg.tool_uses)
        and u_msg.role == "user"
        and bool(u_msg.tool_results)
    )


class StepPruner:
    """Prunes the step ``CONTEXT_AFTER`` turns behind using a helper model."""

    def __init__(
        self,
        *,
        enabled: bool | None = None,
        threshold_tokens: int = PRUNE_THRESHOLD_TOKENS,
        min_savings_ratio: float = MIN_SAVINGS_RATIO,
        max_calls: int | None = None,
        timeout_seconds: float = PRUNE_TIMEOUT_SECONDS,
    ) -> None:
        if enabled is None:
            env_val = os.environ.get("HEROCODE_PRUNE_ENABLED", "1").strip().lower()
            enabled = env_val not in ("0", "false", "no", "off")
        if max_calls is None:
            raw_cap = os.environ.get("HEROCODE_PRUNE_MAX_CALLS", "").strip()
            max_calls = int(raw_cap) if raw_cap.isdigit() and int(raw_cap) > 0 else None
        self.enabled = enabled
        self.threshold_tokens = threshold_tokens
        self.min_savings_ratio = min_savings_ratio
        self.max_calls = max_calls
        self.timeout_seconds = timeout_seconds
        self.steps: list[StepRecord] = []
        self._calls_used = 0
        self._next_step_id = 0

    def reset(self) -> None:
        """Clear tracked indices after compaction or rewind."""
        self.steps.clear()
        self._next_step_id = 0

    def record_step(
        self,
        conversation: ConversationManager,
        tool_results: list[ToolResultBlock],
    ) -> None:
        """Record the tool step just appended to ``conversation.history``."""
        history = conversation.history
        pos = len(history) - 2
        if not _is_valid_pair(history, pos):
            return
        rendered = _render_step(self._next_step_id, history[pos], tool_results)
        self.steps.append(
            StepRecord(
                step_id=self._next_step_id,
                history_index=pos,
                rendered=rendered,
                orig_tokens=estimate_tokens(rendered),
            )
        )
        self._next_step_id += 1

    def _target_index(self) -> int | None:
        idx = len(self.steps) - 1 - CONTEXT_AFTER
        if idx < 0:
            return None
        return idx

    def _build_prompt(self, target_idx: int) -> str:
        start = max(0, target_idx - CONTEXT_BEFORE)
        end = min(len(self.steps), target_idx + CONTEXT_AFTER + 1)
        sections: list[str] = []
        for i in range(start, end):
            label = "TARGET (compress this)" if i == target_idx else "CONTEXT (read-only)"
            sections.append(f"### {label}\n{self.steps[i].rendered}")
        return "\n\n".join(sections)

    def _should_accept(self, before_tokens: int, after_tokens: int) -> bool:
        if after_tokens <= 0 or after_tokens >= before_tokens:
            return False
        saved_ratio = (before_tokens - after_tokens) / before_tokens
        return saved_ratio >= self.min_savings_ratio

    async def _call_model(
        self,
        client: Any,
        protocol: str,
        prompt: str,
    ) -> str:
        temp_conv = ConversationManager()
        temp_conv.add_user_message(prompt)
        chunks: list[str] = []
        async for event in client.stream(
            conversation=temp_conv,
            system=_PRUNE_SYSTEM_PROMPT,
            tools=None,
        ):
            if isinstance(event, TextDelta):
                chunks.append(event.text)
        return "".join(chunks).strip()

    async def maybe_prune(
        self,
        client: Any,
        protocol: str,
        conversation: ConversationManager,
    ) -> PruneResult | None:
        """Attempt to prune the step two turns behind. Never raises."""
        if not self.enabled:
            return None
        if self.max_calls is not None and self._calls_used >= self.max_calls:
            return None
        target_idx = self._target_index()
        if target_idx is None:
            return None

        target = self.steps[target_idx]
        if target.pruned or target.orig_tokens < self.threshold_tokens:
            return None

        history = conversation.history
        pos = target.history_index
        if not _is_valid_pair(history, pos):
            return None

        prompt = self._build_prompt(target_idx)
        self._calls_used += 1
        try:
            pruned_text = await asyncio.wait_for(
                self._call_model(client, protocol, prompt),
                timeout=self.timeout_seconds,
            )
        except Exception as exc:
            log.debug("[step_pruner] skipped step=%d due to error: %s", target.step_id, exc)
            return None

        if not pruned_text or "<step" not in pruned_text:
            return None

        after_tokens = estimate_tokens(pruned_text)
        if not self._should_accept(target.orig_tokens, after_tokens):
            log.debug(
                "[step_pruner] rejected step=%d (%d -> %d tokens)",
                target.step_id,
                target.orig_tokens,
                after_tokens,
            )
            return None

        # Replace paired (assistant[tool_uses], user[tool_results]) with a
        # single plain-text assistant message so tool pairing stays valid.
        replacement = Message(role="assistant", content=pruned_text)
        history[pos : pos + 2] = [replacement]

        target.pruned = True
        target.rendered = pruned_text
        for subsequent in self.steps[target_idx + 1 :]:
            subsequent.history_index -= 1

        saved = target.orig_tokens - after_tokens
        log.info(
            "[step_pruner] pruned step=%d (%d -> %d tokens, saved %d)",
            target.step_id,
            target.orig_tokens,
            after_tokens,
            saved,
        )
        return PruneResult(
            step_id=target.step_id,
            before_tokens=target.orig_tokens,
            after_tokens=after_tokens,
            saved_tokens=saved,
        )
