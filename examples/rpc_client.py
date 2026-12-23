#!/usr/bin/env python3
"""Minimal zero-dependency Python SDK client driving Horizon over --serve-stdio NDJSON RPC."""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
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

    def raw_call(self, method: str, params: dict | None = None) -> dict:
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
        return json.loads(line)

    def call(self, method: str, params: dict | None = None) -> dict:
        resp = self.raw_call(method, params)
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
        assert pong["pong"] is True and pong["version"] == "0.11.0"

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

        # M7 selector actions, form-factor switching, and history
        cli.call("register_route", {
            "prefix": "app://form",
            "mime": "text/html",
            "body": (
                "<!doctype html><html><head><title>Form</title></head><body>"
                "<input id='user' value=''><button id='btn'>Go</button>"
                "<ul id='items'><li class='it'>First</li><li class='it'>Second</li></ul>"
                "<a id='next' href='app://done'>Done</a>"
                "<script>"
                "window.__evs=[];"
                "document.getElementById('user').addEventListener('change', function(){ window.__evs.push('chg'); });"
                "</script></body></html>"
            ),
        })
        cli.call("register_route", {"prefix": "app://done", "mime": "text/html", "body": "<h1>DonePage</h1>"})
        cli.call("navigate", {"url": "app://form"})
        assert cli.call("fill_selector", {"selector": "#user", "value": "Ada"})["filled"] is True
        assert cli.call("eval_js", {"code": "window.__evs.join(',')"})["result"] == "chg"
        qa = cli.call("query_all", {"selector": "li.it"})
        assert len(qa["elements"]) == 2 and qa["elements"][1]["text"] == "Second"

        assert cli.call("click_selector", {"selector": "#next"})["url"] == "app://done"
        assert cli.call("back")["url"] == "app://form"
        assert cli.call("forward")["url"] == "app://done"
        assert cli.call("reload")["navigated"] is True

        ff = cli.call("set_form_factor", {"preset": "tablet"})
        assert ff["changed"] is True and ff["form_factor"] == "tablet" and ff["width"] == 820

        # M7 multi-page & isolated private context verification
        cli.call("set_cookie", {"domain": "app.test", "path": "/", "name": "sid", "value": "pub1"})
        sync_r = cli.call("sync_context", {})
        assert sync_r["cookie_count"] == 1

        p2 = cli.call("new_page", {"context_id": 1, "form_factor": "desktop"})
        p2_id = p2["page_id"]
        assert cli.call("eval_js", {"page_id": p2_id, "code": "1"})["ok"] is True

        priv_ctx = cli.call("new_context", {"is_private": True})
        priv_cid = priv_ctx["context_id"]
        p3 = cli.call("new_page", {"context_id": priv_cid, "url": "app://done"})
        p3_id = p3["page_id"]
        assert cli.call("diagnostics", {"page_id": p3_id})["ok"] is True
        assert len(cli.call("list_pages")["pages"]) == 3

        assert cli.call("switch_page", {"page_id": 1})["page_id"] == 1
        assert cli.call("close_page", {"page_id": p3_id})["closed"] is True
        assert cli.call("close_page", {"page_id": p2_id})["closed"] is True
        assert cli.call("close_context", {"context_id": priv_cid})["closed"] is True

        # M8 observability, localStorage, wait_js & zero-disk base64 PNG screenshot
        cli.call("eval_js", {"code": "console.log('m8-py-log'); setTimeout(function(){ window.__m8_ready = true; }, 5);"})
        wj = cli.call("wait_js", {"expr": "window.__m8_ready === true", "max_ticks": 10, "step_ms": 10})
        assert wj["matched"] is True
        logs = cli.call("console_logs", {"limit": 20, "clear": False})
        assert any("m8-py-log" in item for item in logs["logs"])

        assert cli.call("set_local_storage", {"key": "pyk", "value": "pyv"})["set"] is True
        ls_items = cli.call("local_storage")["items"]
        assert any(it["key"] == "pyk" and it["value"] == "pyv" for it in ls_items)
        assert cli.call("clear_local_storage")["cleared"] is True
        assert len(cli.call("local_storage")["items"]) == 0

        cks = cli.call("cookies")["cookies"]
        assert any(c["name"] == "sid" and c["value"] == "pub1" for c in cks)

        shot = cli.call("screenshot_base64")
        assert shot["mime"] == "image/png" and shot["width"] > 0 and shot["height"] > 0
        raw_png = base64.b64decode(shot["base64"])
        assert raw_png[:8] == b"\x89PNG\r\n\x1a\n"

        # M9 declarative extension manifest bundle, virtual subresources & policy block
        ext_dir = str(Path(__file__).resolve().parent / "sample_extension")
        loaded = cli.call("load_extension", {"dir": ext_dir})
        assert loaded["extension"]["name"] == "horizon-sample-ext"
        assert loaded["extension"]["route_count"] == 3
        exts = cli.call("list_extensions")["extensions"]
        assert any(e["name"] == "horizon-sample-ext" and e["version"] == "1.0.0" for e in exts)
        nav_ext = cli.call("navigate", {"url": "app://ext-demo/index.html"})
        assert nav_ext["status_code"] == 200
        assert cli.call("eval_js", {"code": "window.__ext_loaded === true"})["result"] == "true"
        assert cli.call("query", {"selector": "#ext-status"})["text"] == "injected-by-horizon-sample-ext"
        blk = cli.call("navigate", {"url": "https://blocked.ext.test/ad"})
        assert blk["status_code"] == 403
        # M10 extension lifecycle: toggle disabled/enabled, hot-reload, unload
        dis = cli.call("set_extension_enabled", {"name": "horizon-sample-ext", "enabled": False})
        assert dis["extension"]["enabled"] is False
        en = cli.call("set_extension_enabled", {"name": "horizon-sample-ext", "enabled": True})
        assert en["extension"]["enabled"] is True
        rl = cli.call("reload_extension", {"name": "horizon-sample-ext"})
        assert rl["reloaded"] is True
        unl = cli.call("unload_extension", {"name": "horizon-sample-ext"})
        assert unl["unloaded"] is True
        assert cli.call("list_extensions")["extensions"] == []

        # M36/M37 standard CDP & W3C WebDriver BiDi adapter smoke checks
        cdp_ver = cli.raw_call("Browser.getVersion")
        assert cdp_ver["result"]["product"] == "Horizon/0.11.0"
        cdp_ev = cli.raw_call("Runtime.evaluate", {"expression": "20 + 22"})
        assert cdp_ev["result"]["result"]["type"] == "number" and cdp_ev["result"]["result"]["value"] == 42
        cdp_doc = cli.raw_call("DOM.getDocument")
        root_nid = cdp_doc["result"]["root"]["nodeId"]
        assert root_nid == 1
        cdp_q = cli.raw_call("DOM.querySelector", {"nodeId": root_nid, "selector": "body"})
        assert cdp_q["result"]["nodeId"] > 0
        cdp_ax = cli.raw_call("Accessibility.getFullAXTree")
        assert isinstance(cdp_ax["result"]["nodes"], list) and len(cdp_ax["result"]["nodes"]) >= 1
        cli.call("load_html", {"url": "app://rpc/v040", "html": "<!doctype html><html><body><input id='up' type='file'><button aria-label='Go'>x</button></body></html>"})
        cdp_axq = cli.raw_call("Accessibility.queryAXTree", {"role": "button", "accessibleName": "Go"})
        assert len(cdp_axq["result"]["nodes"]) == 1
        cdp_sf = cli.raw_call("DOM.setFileInputFiles", {"selector": "#up", "files": [{"name": "note.txt", "mimeType": "text/plain", "content": "hi"}]})
        assert "error" not in cdp_sf
        assert cli.call("eval_js", {"code": "document.getElementById('up').files[0].name"})["result"] == "note.txt"

        bidi_st = cli.raw_call("session.status")
        assert bidi_st["type"] == "success" and bidi_st["result"]["ready"] is True
        bidi_ev = cli.raw_call("script.evaluate", {"expression": "7 * 6"})
        assert bidi_ev["type"] == "success" and bidi_ev["result"]["result"]["value"] == 42
        bidi_loc = cli.raw_call("browsingContext.locateNodes", {"locator": {"type": "css", "value": "body"}})
        assert bidi_loc["type"] == "success" and len(bidi_loc["result"]["nodes"]) >= 1
    finally:
        rc = cli.close()

    if rc != 0:
        print(f"FAIL: horizon exited with {rc}", file=sys.stderr)
        return rc
    print("PASS: Horizon stdio RPC E2E verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
