"""One question to one model through Claude Code, under the owner's subscription sign-in, started clean.

"Clean" means the second Claude is shown our system text and our prompt and nothing else. Each thing Claude
Code would otherwise load has its own switch below; none is trusted alone, and the door checks every run by
the tokens it read and by what it reports it started with.

What the program prints is read as it comes, because one thing it does must be stopped at once: when a
model's reply is cut off at the limit of what it may write, Claude Code tells the model so and starts it
again, up to three times, and each time the model thinks from nothing. On 2026-12-29 one question took four
times its worst case that way and brought no answer. So the first such message ends the run.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from suite.domain.asking import NO_RESULT, Answer, Carrier, Launch, Question, StartUp, Usage
from suite.domain.private import MARK

# Environment switches: nothing of the owner's instruction files or of Claude's notes is loaded, no connector
# of the account is attached, the program does not update itself in the middle of an experiment, and it
# never hands a question to another model than the one named (it does so by itself when the model's maker
# declines a question in the model's place; seen on 2026-12-29, when Opus 5.5 answered for Opus 5.6).
SWITCHES = {
    "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",
    "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
    "CLAUDE_CODE_NO_MODEL_FALLBACK": "1",
    "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
    "DISABLE_AUTOUPDATER": "1",
}
# Command-line switches: no built-in tool, no tool server, no customisation (skills, plug-ins, hooks, agents),
# no settings file of the user or of a project, no commands, and no transcript kept in the owner's folders.
FLAGS = (
    "--tools",
    "",
    "--strict-mcp-config",
    "--safe-mode",
    "--restricted",
    "--disable-slash-commands",
    "--no-session-persistence",
)


# What Claude Code itself adds to a clean start, as measured with version 2.1.358 on 2026-12-29: one tool
# for a fixed answer shape, its built-in agents and plug-ins (listed, but with no tool to reach them), and
# about 1,100 tokens of its own standing text. A new version that adds more shows up as a finding.
CARRIER = Carrier(
    answer_tool="StructuredOutput",
    agents=frozenset({"claude", "Explore", "general-purpose", "Plan", "web-fetch"}),
    plugins=frozenset(
        {
            "cc-plugin-agents-md",
            "cc-plugin-telemetry",
            "cc-plugin-privacy",
            "cc-plugin-plugin-authoring",
            "cc-plugin-flag-gate",
            "cc-plugin-flag",
            "cc-plugin-verbs",
        }
    ),
    tokens=1300,
    standing_text=(Path(__file__).parent / "claude_code_standing.txt").read_text(encoding="utf-8"),
    # Claude Code tells every session the account's e-mail address, and has no switch for it.
    tells=(f"The user's email address is {MARK}.",),
)


CUT_OFF = "its reply was cut off at the limit of what it may write; stopped before it was started again"
# How the program begins what it tells a model whose reply was cut off (read in the program itself, version
# 2.1.358: three sentences begin the first way, and the second is for a reply cut off inside a tool call).
_CUT_OFF_WORDS = (
    "Output token limit hit",
    "Your response was cut off because it exceeded the output token limit",
)


def started_again(line: str) -> bool:
    """Whether this line of the program's output is it telling the model that its reply was cut off, which
    it does just before it starts the model again."""
    try:
        message = json.loads(line)
    except json.JSONDecodeError:
        return False
    if not isinstance(message, dict) or message.get("type") != "user":
        return False
    content = (message.get("message") or {}).get("content")
    parts = content if isinstance(content, list) else [{"text": content}]
    said = "".join(str(part.get("text") or "") for part in parts if isinstance(part, dict))
    return said.lstrip().startswith(_CUT_OFF_WORDS)


@dataclass(frozen=True)
class _Ran:
    printed: str  # everything read from the program, up to where the reading ended
    complaints: str  # what it wrote to its error output
    code: int
    stopped: str  # why we stopped it; empty when it ended by itself


@dataclass(frozen=True)
class ClaudeCode:
    """`home` is where the sign-in is found; nothing else of the caller's environment is passed on. The
    time limit is for a run that hangs, not a limit on thinking: a model writing its maker's maximum at a
    slow pace is done well within the hour."""

    program: str
    home: str
    clean_room: Path
    timeout_seconds: int = 3600
    path: str = "/usr/local/bin:/usr/bin:/bin"
    carrier: Carrier = CARRIER

    def launch(self, question: Question, model_name: str) -> Launch:
        argv = [self.program, "-p", "--model", model_name, "--system-prompt", question.system, *FLAGS]
        argv += ["--effort", question.effort.value, "--output-format", "stream-json", "--verbose"]
        if question.answer_schema is not None:
            argv += ["--json-schema", json.dumps(question.answer_schema, sort_keys=True)]
        env = {
            "HOME": self.home,
            "PATH": self.path,
            "LANG": "C.UTF-8",
            "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(question.max_output_tokens),
            **SWITCHES,
        }
        return Launch(argv=tuple(argv), env=env, cwd=str(self.clean_room), stdin=question.prompt)

    def ask(self, question: Question, model_name: str) -> Answer:
        launch = self.launch(question, model_name)
        self.clean_room.mkdir(mode=0o700, parents=True, exist_ok=True)
        if any(self.clean_room.iterdir()):
            return Answer(
                raw="",
                launch=launch,
                error=f"the clean room {self.clean_room} is not empty; nothing was sent",
            )
        started = time.monotonic()
        try:
            ran = self._run(launch)
        except OSError as failure:
            return Answer(raw="", launch=launch, error=f"the program could not be started: {failure}")
        seconds = round(time.monotonic() - started, 1)
        answer = self.read(ran.printed).model_copy(update={"launch": launch, "seconds": seconds})
        if ran.stopped:
            # A result that was already printed when the time ran out stands.
            return answer.model_copy(update={"error": ran.stopped}) if answer.error == NO_RESULT else answer
        if ran.code != 0 and not answer.error:
            answer = answer.model_copy(update={"error": f"the program ended with code {ran.code}"})
        if answer.error and ran.complaints.strip():
            answer = answer.model_copy(update={"error": f"{answer.error}: {ran.complaints.strip()[-2000:]}"})
        return answer

    def read(self, printed: str) -> Answer:
        return read_output(printed)

    def _run(self, launch: Launch) -> _Ran:
        """Start the program and read what it prints line by line, until it ends, the time runs out, or it
        is about to start the model again."""
        with (
            tempfile.TemporaryFile("w+", encoding="utf-8") as given,
            tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as complaints,
        ):
            given.write(launch.stdin)
            given.seek(0)
            process = subprocess.Popen(
                launch.argv,
                stdin=given,
                stdout=subprocess.PIPE,
                stderr=complaints,
                env=launch.env,
                cwd=launch.cwd,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            assert process.stdout is not None
            late = threading.Event()

            def out_of_time() -> None:
                late.set()
                process.kill()

            clock = threading.Timer(self.timeout_seconds, out_of_time)
            clock.start()
            lines, stopped = [], ""
            try:
                for line in process.stdout:
                    lines.append(line)
                    if started_again(line):
                        stopped = CUT_OFF
                        process.kill()
                        break
                code = process.wait()
            except BaseException:
                process.kill()
                process.wait()
                raise
            finally:
                clock.cancel()
                process.stdout.close()
            if late.is_set() and not stopped:
                stopped = f"no answer after {self.timeout_seconds} seconds; stopped"
            complaints.seek(0)
            return _Ran("".join(lines), complaints.read(), code, stopped)


def read_output(printed: str) -> Answer:
    """What Claude Code printed for one question (one JSON message a line), read into an answer."""
    messages: list[dict[str, Any]] = []
    for line in printed.splitlines():
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(message, dict):
            messages.append(message)
    start = next((m for m in messages if m.get("type") == "system" and m.get("subtype") == "init"), None)
    result = next((m for m in reversed(messages) if m.get("type") == "result"), None)
    refused = next(
        (
            m["rate_limit_info"]
            for m in messages
            if m.get("type") == "rate_limit_event"
            and m.get("rate_limit_info", {}).get("status") == "rejected"
        ),
        None,
    )
    refusal = next(
        (m for m in messages if m.get("type") == "system" and str(m.get("subtype")).startswith(REFUSAL)), None
    )
    answer = Answer(raw=printed, start=_start_up(start) if start else None)
    if result is None:
        return answer.model_copy(update={"usage": _taken_so_far(messages), "error": NO_RESULT})
    structured = result.get("structured_output")
    declined = _declined(refusal) if refusal else ""
    if not declined and result.get("stop_reason") == "refusal":
        declined = "the run stopped as a refusal, with no reason given"
    error = ""
    if refused is not None:
        resets = refused.get("resetsAt", "an unknown time")
        error = f"the subscription's usage limit was reached (it resets at {resets})"
    elif declined and (refusal or {}).get("subtype") != HANDED_ON:
        error = f"the model asked declined to answer ({declined})"
    elif result.get("is_error") or result.get("subtype") != "success":
        told = "; ".join(result.get("errors") or []) or str(result.get("result") or result.get("subtype"))
        error = _without_ids(told)
    return answer.model_copy(
        update={
            "text": _without_ids(str(result.get("result") or "")),
            "structured": structured if isinstance(structured, dict) else None,
            "models_used": tuple(result.get("modelUsage") or {}),
            "usage": _usage(result),
            "cost_usd": result.get("total_cost_usd"),
            "error": error,
            "declined": declined,
        }
    )


# The ids of a request and of a message, which Claude Code prints in what it says about an error. They name
# the account's own traffic and say nothing about the answer, so the record keeps the text without them
# (the raw output, which is not tracked, keeps everything).
_IDS = re.compile(r"\b(?:req|msg)_[0-9A-Za-z]{8,}")


def _without_ids(text: str) -> str:
    return _IDS.sub("(an id, removed)", text)


# The notices Claude Code prints when a model's maker declines a question in the model's place: one when it
# hands the question on to another model, another when it does not.
REFUSAL, HANDED_ON = "model_refusal", "model_refusal_fallback"


def _declined(refusal: dict[str, Any]) -> str:
    """Why the model asked declined, in the carrier's words: the safeguard's name and what it says."""
    said = (refusal.get("api_refusal_category"), refusal.get("api_refusal_explanation"))
    return ": ".join(str(part) for part in said if part) or str(refusal.get("content") or "no reason given")


def _usage(result: dict[str, Any]) -> Usage:
    """Every token the question took. Where more than one model was used the run's own count is the last
    model's alone, so the table by model is added up; a run without figures there gives its own count."""
    by_model = [table for table in (result.get("modelUsage") or {}).values() if isinstance(table, dict)]
    summed = Usage(
        input=sum(int(table.get("inputTokens") or 0) for table in by_model),
        cache_write=sum(int(table.get("cacheCreationInputTokens") or 0) for table in by_model),
        cache_read=sum(int(table.get("cacheReadInputTokens") or 0) for table in by_model),
        output=sum(int(table.get("outputTokens") or 0) for table in by_model),
    )
    own = result.get("usage") or {}
    return (
        summed
        if summed.total
        else Usage(
            input=int(own.get("input_tokens") or 0),
            cache_write=int(own.get("cache_creation_input_tokens") or 0),
            cache_read=int(own.get("cache_read_input_tokens") or 0),
            output=int(own.get("output_tokens") or 0),
        )
    )


def _taken_so_far(messages: list[dict[str, Any]]) -> Usage:
    """What a run without a result took, put together from what it printed on the way. What each reply of
    the model read is counted once, however many parts the reply was printed in. What was written is the
    program's running count of the model's thinking over every reply. Both are lower bounds, and marked as
    an estimate: the program prints what a reply read only once its first part is whole, and no count of
    the answer's own words until the run ends."""
    read: dict[str, dict[str, Any]] = {}
    thought = 0
    for message in messages:
        kind, inner = message.get("type"), message.get("message")
        if kind == "assistant" and isinstance(inner, dict):
            read[str(inner.get("id") or f"part {len(read)}")] = inner.get("usage") or {}
        elif kind == "system" and message.get("subtype") == "thinking_tokens":
            thought += int(message.get("estimated_tokens_delta") or 0)
    taken = Usage(
        input=sum(int(one.get("input_tokens") or 0) for one in read.values()),
        cache_write=sum(int(one.get("cache_creation_input_tokens") or 0) for one in read.values()),
        cache_read=sum(int(one.get("cache_read_input_tokens") or 0) for one in read.values()),
        output=thought,
    )
    return taken.model_copy(update={"estimated": True}) if taken.total else taken


def _names(entries: Any) -> tuple[str, ...]:
    return tuple(str(e.get("name", e)) if isinstance(e, dict) else str(e) for e in entries or ())


def _start_up(message: dict[str, Any]) -> StartUp:
    return StartUp(
        model=str(message.get("model", "")),
        tools=_names(message.get("tools")),
        mcp_servers=_names(message.get("mcp_servers")),
        skills=_names(message.get("skills")),
        commands=_names(message.get("slash_commands")),
        agents=_names(message.get("agents")),
        plugins=_names(message.get("plugins")),
        key_source=str(message.get("apiKeySource", "")),
        carrier_version=str(message.get("claude_code_version", "")),
    )
