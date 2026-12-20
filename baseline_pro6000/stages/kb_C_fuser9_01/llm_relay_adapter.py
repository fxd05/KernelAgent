#!/usr/bin/env python3
"""Plugboard-style LLM relay adapter for KernelAgent (reasoning-aware).

KernelAgent's RelayProvider POSTs {"messages", "model", "reasoning", ...} to
LLM_RELAY_URL and expects a JSON list of {"output": ...}. This adapter translates
that protocol to the local OpenAI-compatible AI gateway on 127.0.0.1:10810
(via SSH reverse tunnel), forwarding reasoning settings to the cloud model.

Request params are passed through to the gateway as-is (model, temperature,
top_p, max_tokens, and reasoning_effort). The gateway further passes them to
the WorkBuddy cloud SDK.
"""

import json
import os
import re
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GATEWAY = os.environ.get("AI_GATEWAY_URL", "http://127.0.0.1:10810/v1/chat/completions")
TOKEN = os.environ.get("AI_GATEWAY_TOKEN", "")
MODEL = os.environ.get("AI_GATEWAY_MODEL", "deepseek-v4-pro")
TIMEOUT = int(os.environ.get("AI_GATEWAY_TIMEOUT_S", "300"))
RETRIES = int(os.environ.get("AI_GATEWAY_RETRIES", "4"))
LOG = os.environ.get("LLM_RELAY_LOG", os.path.expanduser("~/data_disk/KernelAgent/logs/llm_relay_adapter.log"))
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def log(msg):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass


def call_gateway(messages, temperature, max_tokens, top_p, reasoning_effort=None):
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": min(int(max_tokens), 32000),
        "top_p": top_p,
        "stream": False,
    }
    # Pass reasoning through to the gateway, which forwards it to the cloud SDK.
    payload["thinking"] = {"type":"enabled" if reasoning_effort else "disabled"}
    if reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort

    req = urllib.request.Request(
        GATEWAY,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {TOKEN}",
        },
        method="POST",
    )
    last_exc = None
    for attempt in range(1, RETRIES + 1):
        try:
            with OPENER.open(req, timeout=TIMEOUT) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            log("finish=%s usage=%s" % (data["choices"][0].get("finish_reason"), data.get("usage")))
            message = data["choices"][0]["message"]
            content = message.get("content") or ""
            # Strip internal safety markup occasionally leaked by the model.
            content = re.sub(r"<ds_safety>.*?</ds_safety>", "", content, flags=re.S).strip()
            rid = data.get("id")
            log(f"OK model={MODEL} reasoning={reasoning_effort} n_chars={len(content)}")
            return content, rid
        except Exception as exc:
            last_exc = exc
            if attempt < RETRIES:
                wait = min(2 ** (attempt - 1), 8)
                log(f"RETRY attempt={attempt}/{RETRIES} {type(exc).__name__}: {exc} (wait {wait}s)")
                time.sleep(wait)
    raise last_exc


def _to_reasoning_effort(reasoning):
    """Map KernelAgent `reasoning` forms to OpenAI `reasoning_effort` string."""
    if not reasoning:
        return None
    if isinstance(reasoning, str):
        return reasoning or None
    if isinstance(reasoning, dict):
        effort = reasoning.get("effort")
        if effort:
            return str(effort)
        # Some call sites send {"enabled": true}
        if reasoning.get("enabled") is True:
            return "high"
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _json(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._json(200, {"status": "ok", "model": MODEL,
                         "adapter": "kernelagent-plugboard", "reasoning": True})

    def do_POST(self):
        messages = []
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            messages = data.get("messages", [])
            n = max(1, min(int(data.get("n", 1)), 4))
            reasoning_effort = _to_reasoning_effort(
                data.get("reasoning") or data.get("reasoning_effort"))
            results = []
            for _ in range(n):
                content, rid = call_gateway(
                    messages,
                    data.get("temperature", 0.7),
                    data.get("max_tokens", 8192),
                    data.get("top_p", 1.0),
                    reasoning_effort,
                )
                results.append({"output": content, "plugboard_request_id": rid})
            self._json(200, results)
        except Exception as exc:
            log(f"ERROR {type(exc).__name__}: {exc}")
            # Dump the failing prompt for content-based WAF diagnosis.
            try:
                dump_dir = os.path.expanduser("~/data_disk/KernelAgent/logs/relay_failures")
                os.makedirs(dump_dir, exist_ok=True)
                fn = os.path.join(dump_dir, f"fail_{int(time.time()*1000)}.json")
                with open(fn, "w", encoding="utf-8") as f:
                    json.dump({"error": str(exc), "messages": messages}, f, ensure_ascii=False, indent=2)
                log(f"DUMPED failing prompt to {fn}")
            except Exception:
                pass
            self._json(500, {"error": f"{type(exc).__name__}: {exc}"})

    def log_message(self, fmt, *args):
        log(fmt % args)


if __name__ == "__main__":
    port = int(os.environ.get("LLM_RELAY_PORT", "11434"))
    log(f"START adapter on :{port} model={MODEL} reasoning passthrough enabled")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
