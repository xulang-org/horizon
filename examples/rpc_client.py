#!/usr/bin/env python3
"""Minimal zero-dependency Python SDK client driving Horizon over --serve-stdio NDJSON RPC."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys


class HorizonClient:
    def __init__(self, binary: str, extra_args: list[str] | None = None) -> None:
        cmd = [binary, "--serve-stdio", *(extra_args or [])]
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._next_id = 1

    def call(self, method: str, params: dict | None = None) -> dict:
        if not self.proc.stdin or not self.proc.stdout:
            raise RuntimeError("stdio pipes unavailable")
        req_id = self._next_id
        self._next_id += 1
        req = {"id": req_id, "method": method, "params": params or {}}
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            err = self.proc.stderr.read() if self.proc.stderr else ""
            raise RuntimeError(f"Horizon EOF on {method}: {err}")
        resp = json.loads(line)
        if not resp.get("ok"):
            raise RuntimeError(f"RPC {method} failed: {resp}")
        return resp

    def close(self) -> int:
        try:
            self.call("quit")
        except Exception:
            pass
        return self.proc.wait(timeout=10)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bin", default="./build/horizon", help="Path to horizon executable")
    args = ap.parse_args()

    cli = HorizonClient(args.bin, ["--mobile", "--host-bridge"])
    try:
        pong = cli.call("ping")
        assert pong["pong"] is True and pong["version"] == "0.2.0"

        pol = cli.call("add_policy", {"pattern": "*://ads.test/*", "action": 1})
        assert pol["added"] is True

        rt = cli.call(
            "register_route",
            {
                "prefix": "app://rpc-demo",
                "mime": "text/html",
                "body": (
                    "<!doctype html><html><head><title>RPC Demo</title></head><body>"
                    "<h1 id='ttl'>Horizon RPC</h1>"
                    "<div id='tall' style='height:1800px'>Scrollable</div>"
                    "<script>"
                    "setTimeout(function(){ document.getElementById('ttl').textContent='Async Ready'; }, 5);"
                    "window.horizon.postMessage('boot', 'rpc-ok');"
                    "</script></body></html>"
                ),
            },
        )
        assert rt["registered"] is True

        nav = cli.call("navigate", {"url": "app://rpc-demo"})
        assert nav["navigated"] is True and nav["status_code"] == 200

        ws = cli.call("wait_selector", {"selector": "#ttl", "max_ticks": 10, "step_ms": 10})
        assert ws["found"] is True

        q = cli.call("query", {"selector": "#ttl"})
        assert q["exists"] is True and q["text"] == "Async Ready"

        cli.call("touch", {"phase": 0, "touch_id": 1, "x": 180, "y": 600})
        t_move = cli.call("touch", {"phase": 1, "touch_id": 1, "x": 180, "y": 420})
        cli.call("touch", {"phase": 2, "touch_id": 1, "x": 180, "y": 420})
        assert t_move["scroll_y"] > 0

        ev = cli.call("eval_js", {"code": "1 + 2 + 3"})
        assert ev["result"] == "6"

        msgs = cli.call("drain_host_messages")
        assert len(msgs["messages"]) == 1
        assert msgs["messages"][0]["channel"] == "boot"
        assert msgs["messages"][0]["payload"] == "rpc-ok"

        diag = cli.call("diagnostics")
        assert diag["diagnostics"]["form_factor"] == "mobile"
        assert diag["diagnostics"]["touch_enabled"] is True

        har = cli.call("har")
        assert har["har"]["log"]["version"] == "1.2"
    finally:
        rc = cli.close()

    if rc != 0:
        print(f"FAIL: horizon exited with {rc}", file=sys.stderr)
        return rc
    print("PASS: Horizon stdio RPC E2E verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
