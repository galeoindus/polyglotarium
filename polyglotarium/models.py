"""Models — the one thing the agent cannot do without.

Two implementations ship:

    ScriptedModel   a fixed list of replies, for tests and for dry runs
    HTTPModel       any endpoint that speaks the OpenAI chat-completions shape

Both return the same Reply, so the loop never learns which one it is talking to.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class Reply:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    stop_reason: str = "stop"


class ModelError(Exception):
    pass


class Model:
    name = "model"

    def complete(self, messages: list[dict], tools: list[dict]) -> Reply:
        raise NotImplementedError


class ScriptedModel(Model):
    """Replays a fixed script. If the script runs out, it says it is done."""

    name = "scripted"

    def __init__(self, script: list[Reply]):
        self.script = list(script)
        self.calls: list[list[dict]] = []

    def complete(self, messages: list[dict], tools: list[dict]) -> Reply:
        self.calls.append(list(messages))
        if not self.script:
            return Reply(text="Done.")
        return self.script.pop(0)


class HTTPModel(Model):
    """An OpenAI-compatible endpoint: /v1/chat/completions.

    Configured from the environment so no secret is ever written to a file:

        POLY_BASE_URL   e.g. https://api.example.com/v1
        POLY_API_KEY    the bearer token
        POLY_MODEL      the model name
    """

    def __init__(self, base_url: str = "", api_key: str = "", model: str = "",
                 timeout: int = 120, temperature: float = 0.0):
        self.base_url = (base_url or os.environ.get("POLY_BASE_URL", "")).rstrip("/")
        self.api_key = api_key or os.environ.get("POLY_API_KEY", "")
        self.model = model or os.environ.get("POLY_MODEL", "")
        self.timeout = timeout
        self.temperature = temperature
        self.name = self.model or "http"
        if not self.base_url or not self.model:
            raise ModelError("POLY_BASE_URL and POLY_MODEL must be set to use the HTTP model")

    def complete(self, messages: list[dict], tools: list[dict]) -> Reply:
        body = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
        }
        if tools:
            body["tools"] = [{"type": "function", "function": t} for t in tools]
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}),
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            raise ModelError(f"the endpoint returned {exc.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError) as exc:
            raise ModelError(f"could not reach the endpoint: {exc}") from None

        choice = (payload.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        calls = []
        for call in message.get("tool_calls") or []:
            fn = call.get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {"__raw": fn.get("arguments")}
            calls.append(ToolCall(id=call.get("id") or f"call_{len(calls)}",
                                  name=fn.get("name") or "", arguments=args))
        return Reply(text=message.get("content") or "",
                     tool_calls=calls,
                     usage=payload.get("usage") or {},
                     stop_reason=choice.get("finish_reason") or "stop")
