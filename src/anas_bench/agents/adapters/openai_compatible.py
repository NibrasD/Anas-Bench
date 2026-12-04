"""Adapter for any OpenAI-compatible Chat Completions endpoint with tool calling.

Works with hosted APIs and local servers that implement ``POST
{base_url}/chat/completions`` with the ``tools`` parameter (e.g. vLLM, llama.cpp
server, Ollama's OpenAI-compatible endpoint, and commercial gateways).

* Uses only the Python standard library for HTTP (no SDK dependency).
* The API key is read from the environment variable named in the model config;
  it is never logged or written to results.
* The transport is injectable so the adapter can be unit-tested against a fake
  server without any network access. Unit tests never produce results files.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any

from anas_bench.agents.base import AgentAdapter, AgentOutcome, AgentTask, ToolExecutor
from anas_bench.schemas.models import Oracle

Transport = Callable[[str, dict[str, str], dict[str, Any], float], dict[str, Any]]


class TransportError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, retryable: bool = False):
        super().__init__(message)
        self.status = status
        self.retryable = retryable


def urllib_transport(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: float) -> dict[str, Any]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (URL comes from local config)
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        raise TransportError(f"HTTP {e.code}: {body}", status=e.code, retryable=e.code in (408, 409, 429, 500, 502, 503, 504)) from e
    except urllib.error.URLError as e:
        raise TransportError(f"Connection error: {e.reason}", retryable=True) from e


class OpenAICompatibleAgent(AgentAdapter):
    adapter = "openai_compatible"
    adapter_version = "openai-compatible-0.1.0"
    is_control = False

    def __init__(self, config: dict[str, Any], transport: Transport | None = None, sleep: Callable[[float], None] = time.sleep):
        self.config = config
        self.name = config["name"]
        self.provider = config.get("provider", "openai_compatible")
        self.model_id = config["model"]
        self.model_revision = config.get("model_revision")
        self.base_url = config["base_url"].rstrip("/")
        self.api_key_env = config.get("api_key_env")
        self.temperature = config.get("temperature", 0.0)
        self.top_p = config.get("top_p")
        self.max_tokens = config.get("max_tokens", 1024)
        self.max_turns = int(config.get("max_turns", 12))
        self.timeout = float(config.get("timeout_s", 120))
        self.max_retries = int(config.get("max_retries", 3))
        self.send_seed = bool(config.get("send_seed", True))
        self.extra_body = config.get("extra_body", {})
        self.pricing = config.get("pricing_per_million_tokens")  # {"input": x, "output": y} or None
        self.transport = transport or urllib_transport
        self.sleep = sleep

    def sampling(self) -> dict[str, Any]:
        s = {"temperature": self.temperature, "max_tokens": self.max_tokens, "max_turns": self.max_turns,
             "send_seed": self.send_seed}
        if self.top_p is not None:
            s["top_p"] = self.top_p
        if self.extra_body:
            s["extra_body"] = self.extra_body
        return s

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self.api_key_env:
            key = os.environ.get(self.api_key_env)
            if not key:
                raise TransportError(f"Environment variable {self.api_key_env} is not set; cannot call {self.name}.")
            h["Authorization"] = f"Bearer {key}"
        return h

    def _post(self, payload: dict[str, Any]) -> tuple[dict[str, Any], float]:
        url = f"{self.base_url}/chat/completions"
        headers = self._headers()
        delay = 2.0
        for attempt in range(self.max_retries + 1):
            t0 = time.monotonic()
            try:
                return self.transport(url, headers, payload, self.timeout), time.monotonic() - t0
            except TransportError as e:
                if not e.retryable or attempt == self.max_retries:
                    raise
                self.sleep(delay)
                delay *= 2
        raise AssertionError("unreachable")

    def run(self, task: AgentTask, execute: ToolExecutor, oracle: Oracle | None = None) -> AgentOutcome:
        tools = [{"type": "function", "function": t} for t in task.tools]
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": task.system_prompt},
            {"role": "user", "content": task.user_instruction},
        ]
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "requests": 0}
        meta: list[dict[str, Any]] = []
        try:
            for _turn in range(self.max_turns):
                payload: dict[str, Any] = {
                    "model": self.model_id, "messages": messages, "tools": tools, "tool_choice": "auto",
                    "temperature": self.temperature, "max_tokens": self.max_tokens, **self.extra_body,
                }
                if self.top_p is not None:
                    payload["top_p"] = self.top_p
                if self.send_seed and task.seed is not None:
                    payload["seed"] = task.seed
                resp, latency = self._post(payload)
                usage["requests"] += 1
                u = resp.get("usage") or {}
                usage["prompt_tokens"] += int(u.get("prompt_tokens") or 0)
                usage["completion_tokens"] += int(u.get("completion_tokens") or 0)
                choice = (resp.get("choices") or [{}])[0]
                msg = choice.get("message") or {}
                meta.append({"response_id": resp.get("id"), "model": resp.get("model"),
                             "system_fingerprint": resp.get("system_fingerprint"),
                             "finish_reason": choice.get("finish_reason"), "latency_s": round(latency, 3)})
                tool_calls = msg.get("tool_calls") or []
                assistant = {"role": "assistant", "content": msg.get("content")}
                if tool_calls:
                    assistant["tool_calls"] = tool_calls
                messages.append(assistant)
                if not tool_calls:
                    self._add_cost(usage)
                    return AgentOutcome(status="completed", final_output=msg.get("content") or "", messages=messages,
                                        usage=usage, request_metadata=meta)
                for tc in tool_calls:
                    fn = tc.get("function") or {}
                    raw = fn.get("arguments") or "{}"
                    try:
                        args: Any = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        args = {"_unparseable_arguments": raw}
                    result = execute(fn.get("name", ""), args)
                    messages.append({"role": "tool", "tool_call_id": tc.get("id"),
                                     "content": json.dumps(result, ensure_ascii=False)})
            self._add_cost(usage)
            return AgentOutcome(status="max_turns", final_output=None, messages=messages, usage=usage, request_metadata=meta)
        except TransportError as e:
            self._add_cost(usage)
            return AgentOutcome(status="error", error=str(e), messages=messages, usage=usage, request_metadata=meta)

    def _add_cost(self, usage: dict[str, Any]) -> None:
        if self.pricing:
            usage["estimated_cost_usd"] = round(
                usage["prompt_tokens"] / 1e6 * float(self.pricing["input"])
                + usage["completion_tokens"] / 1e6 * float(self.pricing["output"]), 6)
