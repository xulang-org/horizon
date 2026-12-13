#!/usr/bin/env python3
"""Zero-dependency end-to-end test suite for Horizon declarative extensions across CLI, browser shell, and stdio RPC."""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def run_cli(binary: str, args: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [binary, *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )


def parse_last_json_line(text: str) -> dict:
    for line in reversed(text.splitlines()):
        s = line.strip()
        if s.startswith("{") and s.endswith("}"):
            return json.loads(s)
    raise AssertionError(f"No JSON object found in output:\n{text}")


class RpcClient:
    def __init__(self, binary: str, extra_args: list[str] | None = None) -> None:
        self.proc = subprocess.Popen(
            [binary, "--serve-stdio", *(extra_args or [])],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._next_id = 1

    def call(self, method: str, params: dict | None = None, expect_ok: bool = True) -> dict:
        assert self.proc.stdin is not None and self.proc.stdout is not None
        req_id = self._next_id
        self._next_id += 1
        req = {"id": req_id, "method": method, "params": params or {}}
        self.proc.stdin.write(json.dumps(req, separators=(",", ":")) + "\n")
        self.proc.stdin.flush()
        raw = self.proc.stdout.readline()
        if not raw:
            stderr = self.proc.stderr.read() if self.proc.stderr else ""
            raise RuntimeError(f"EOF from horizon on {method}; stderr={stderr!r}")
        resp = json.loads(raw)
        assert resp.get("id") == req_id, f"ID mismatch: {resp}"
        if expect_ok and not resp.get("ok"):
            raise AssertionError(f"RPC {method} failed: {resp}")
        if not expect_ok:
            assert not resp.get("ok"), f"Expected RPC error on {method}, got {resp}"
        return resp

    def close(self) -> int:
        try:
            self.call("quit")
        except Exception:
            pass
        if self.proc.stdin:
            self.proc.stdin.close()
        return self.proc.wait(timeout=15)


def write_multi_ext_fixture(root: Path) -> Path:
    ext2 = root / "ext2"
    (ext2 / "assets").mkdir(parents=True, exist_ok=True)
    (ext2 / "start.js").write_text(
        "window.__ext_seq = (window.__ext_seq || '') + 'S';", encoding="utf-8"
    )
    (ext2 / "end.js").write_text(
        "window.__ext_seq = (window.__ext_seq || '') + 'E';", encoding="utf-8"
    )
    (ext2 / "assets" / "rel.css").write_text(
        "body { background: #0f172a; } .box { padding: 8px; }", encoding="utf-8"
    )
    (ext2 / "assets" / "dot.svg").write_text(
        "<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'>"
        "<circle cx='12' cy='12' r='10' fill='#38bdf8'/></svg>",
        encoding="utf-8",
    )
    (ext2 / "assets" / "rel.js").write_text(
        "window.__rel_script = 'loaded';", encoding="utf-8"
    )
    (ext2 / "index.html").write_text(
        "<!doctype html><html><head><title>Ext2 App</title>"
        "<link rel='stylesheet' href='assets/rel.css'></head><body>"
        "<div class='box'><img id='dot' src='assets/dot.svg' width='24' height='24'>"
        "<a id='next' href='page2.html'>Page2</a></div>"
        "<script>window.__ext_seq = (window.__ext_seq || '') + 'P';</script>"
        "<script src='assets/rel.js'></script>"
        "<script src='https://blocked.ext.test/ad.js'></script>"
        "</body></html>",
        encoding="utf-8",
    )
    (ext2 / "page2.html").write_text(
        "<html><head><title>Ext2 Page2</title></head><body><h1>Page2</h1></body></html>",
        encoding="utf-8",
    )
    manifest = {
        "name": "horizon-rel-ext",
        "version": "2.0.0",
        "description": "Relative subresources + allow override + DOC_START/DOC_END test bundle",
        "content_scripts": [
            {"matches": ["app://rel-test/*"], "js": ["start.js"], "run_at": "document_start"},
            {"matches": ["app://rel-test/*"], "js": ["end.js"], "run_at": "document_end"},
        ],
        "net_rules": [
            {"pattern": "*://policy.ext.test/*", "action": "block"},
            {"pattern": "*://policy.ext.test/allow/*", "action": "allow"},
        ],
        "routes": [
            {"prefix": "app://rel-test/index.html", "file": "index.html"},
            {"prefix": "app://rel-test/page2.html", "file": "page2.html"},
            {"prefix": "app://rel-test/assets/rel.css", "file": "assets/rel.css"},
            {"prefix": "app://rel-test/assets/dot.svg", "file": "assets/dot.svg"},
            {"prefix": "app://rel-test/assets/rel.js", "file": "assets/rel.js"},
        ],
    }
    (ext2 / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return ext2


def verify_viewport_mode(binary: str, sample_ext: Path, tmp: Path) -> None:
    shot_path = tmp / "ext_demo.png"
    res = run_cli(
        binary,
        [
            "--headless",
            "--viewport-only",
            "--offline",
            "--load-extension",
            str(sample_ext),
            "--eval-js",
            "document.getElementById('ext-status').textContent",
            "--dump-diag-json",
            "--screenshot",
            str(shot_path),
            "app://ext-demo/index.html",
        ],
    )
    assert res.returncode == 0, f"viewport sample_extension failed:\n{res.stdout}\n{res.stderr}"
    assert "injected-by-horizon-sample-ext" in res.stdout, res.stdout
    diag = parse_last_json_line(res.stdout)
    assert diag["url"] == "app://ext-demo/index.html", diag
    assert diag["status_code"] == 200, diag
    assert diag["dom_nodes"] > 0 and diag["imgs"] >= 1, diag
    png_bytes = shot_path.read_bytes()
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n" and len(png_bytes) > 128

    blk = run_cli(
        binary,
        [
            "--headless",
            "--viewport-only",
            "--offline",
            "--load-extension",
            str(sample_ext),
            "--dump-diag-json",
            "https://blocked.ext.test/ad",
        ],
    )
    assert blk.returncode == 0, blk.stderr
    blk_diag = parse_last_json_line(blk.stdout)
    assert blk_diag["status_code"] == 403, blk_diag

    ext2 = write_multi_ext_fixture(tmp)
    multi = run_cli(
        binary,
        [
            "--headless",
            "--viewport-only",
            "--load-extension",
            str(sample_ext),
            "--load-extension",
            str(ext2),
            "--eval-js",
            "window.__ext_seq + ':' + window.__rel_script",
            "--dump-diag-json",
            "--dump-har",
            "app://rel-test/index.html",
        ],
    )
    assert multi.returncode == 0, multi.stderr
    assert "SPE:loaded" in multi.stdout, multi.stdout
    lines = [ln.strip() for ln in multi.stdout.splitlines() if ln.strip().startswith("{")]
    assert len(lines) >= 2, multi.stdout
    m_diag = json.loads(lines[-2])
    m_har = json.loads(lines[-1])
    assert m_diag["status_code"] == 200 and m_diag["imgs"] >= 1, m_diag
    har_entries = m_har["log"]["entries"]
    assert any(
        e["request"]["url"] == "https://blocked.ext.test/ad.js" and e["response"]["status"] == 403
        for e in har_entries
    ), har_entries

    # Negative CLI load-extension checks (missing, malformed JSON, path traversal)
    bad_json = tmp / "bad_json"
    bad_json.mkdir()
    (bad_json / "manifest.json").write_text("{not valid json", encoding="utf-8")

    bad_trav = tmp / "bad_trav"
    bad_trav.mkdir()
    (bad_trav / "manifest.json").write_text(
        json.dumps(
            {"name": "trav", "content_scripts": [{"matches": ["*"], "js": ["../escape.js"]}]}
        ),
        encoding="utf-8",
    )

    for bad_dir in (tmp / "nonexistent_dir", bad_json, bad_trav):
        neg = run_cli(
            binary,
            ["--headless", "--viewport-only", "--load-extension", str(bad_dir), "about:blank"],
        )
        assert neg.returncode != 0, f"Expected non-zero exit for invalid extension {bad_dir}"


def verify_browser_shell_mode(binary: str, sample_ext: Path, tmp: Path) -> None:
    res = run_cli(
        binary,
        [
            "--headless",
            "--load-extension",
            str(sample_ext),
            "--dump-diag-json",
            "--dump-dom",
            "app://ext-demo/index.html",
        ],
    )
    assert res.returncode == 0, f"browser shell app:// failed:\n{res.stdout}\n{res.stderr}"
    json_lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip().startswith("{")]
    assert json_lines, res.stdout
    diag = json.loads(json_lines[0])
    assert diag["url"] == "app://ext-demo/index.html", diag
    assert diag["status_code"] == 200 and diag["remote_ip"] == "app-route", diag
    assert diag["imgs"] >= 1, diag
    assert "injected-by-horizon-sample-ext" in res.stdout, res.stdout

    mgr = run_cli(
        binary,
        [
            "--headless",
            "--load-extension",
            str(sample_ext),
            "--dump-dom",
            "horizon://extensions",
        ],
    )
    assert mgr.returncode == 0, mgr.stderr
    for expected in (
        "Installed Extensions",
        "Virtual Routes",
        "horizon-sample-ext",
        "app://ext-demo/index.html",
    ):
        assert expected in mgr.stdout, f"Missing {expected!r} in horizon://extensions DOM"

    bad = run_cli(
        binary,
        ["--headless", "--load-extension", str(tmp / "missing_shell_ext"), "horizon://home"],
    )
    assert bad.returncode != 0, "Expected non-zero exit for invalid extension in browser shell"


def verify_stdio_rpc_mode(binary: str, sample_ext: Path, ext2: Path, tmp: Path) -> None:
    # Failing startup extension must fail cleanly without printing non-JSON noise on stdout
    bad_rpc = run_cli(
        binary,
        ["--serve-stdio", "--load-extension", str(tmp / "missing_rpc_ext")],
    )
    assert bad_rpc.returncode != 0 and bad_rpc.stdout.strip() == "", (
        bad_rpc.returncode,
        bad_rpc.stdout,
    )

    cli = RpcClient(binary, extra_args=["--load-extension", str(sample_ext)])
    try:
        exts = cli.call("list_extensions")["extensions"]
        assert any(e["name"] == "horizon-sample-ext" for e in exts), exts

        # Sibling page inside default context inherits preloaded extension
        p2 = cli.call("new_page", {"context_id": 1, "url": "app://ext-demo/index.html"})
        p2_id = p2["page_id"]
        assert any(
            e["name"] == "horizon-sample-ext"
            for e in cli.call("list_extensions", {"page_id": p2_id})["extensions"]
        )
        assert (
            cli.call("query", {"page_id": p2_id, "selector": "#ext-status"})["text"]
            == "injected-by-horizon-sample-ext"
        )
        shot = cli.call("screenshot_base64", {"page_id": p2_id})
        assert base64.b64decode(shot["base64"])[:8] == b"\x89PNG\r\n\x1a\n"
        diag = cli.call("diagnostics", {"page_id": p2_id})["diagnostics"]
        assert diag["status_code"] == 200 and diag["imgs"] >= 1, diag

        # Blocked policy inherited on page 2
        blk = cli.call("navigate", {"page_id": p2_id, "url": "https://blocked.ext.test/track"})
        assert blk["status_code"] == 403, blk

        # Private context must start clean (no extension leakage) and allow dynamic load_extension
        priv = cli.call("new_context", {"is_private": True})
        priv_pid = cli.call("new_page", {"context_id": priv["context_id"]})["page_id"]
        assert cli.call("list_extensions", {"page_id": priv_pid})["extensions"] == []

        loaded2 = cli.call("load_extension", {"page_id": priv_pid, "dir": str(ext2)})
        assert loaded2["extension"]["name"] == "horizon-rel-ext"
        cli.call("navigate", {"page_id": priv_pid, "url": "app://rel-test/index.html"})
        assert (
            cli.call("eval_js", {"page_id": priv_pid, "code": "window.__ext_seq + ':' + window.__rel_script"})["result"]
            == "SPE:loaded"
        )
        assert cli.call("click_selector", {"page_id": priv_pid, "selector": "#next"})["url"] == "app://rel-test/page2.html"

        # Dynamic load of invalid extension returns ok=false without crashing the daemon
        err_resp = cli.call("load_extension", {"page_id": priv_pid, "dir": str(tmp / "nope")}, expect_ok=False)
        assert "error" in err_resp
        assert cli.call("ping")["pong"] is True
    finally:
        rc = cli.close()
    assert rc == 0, f"RPC daemon exited with {rc}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bin", default="./build/horizon", help="Path to horizon binary")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    sample_ext = repo_root / "examples" / "sample_extension"
    assert sample_ext.is_dir(), f"Missing sample_extension at {sample_ext}"

    with tempfile.TemporaryDirectory(prefix="horizon_ext_e2e_") as td:
        tmp = Path(td)
        verify_viewport_mode(args.bin, sample_ext, tmp)
        verify_browser_shell_mode(args.bin, sample_ext, tmp)
        verify_stdio_rpc_mode(args.bin, sample_ext, tmp / "ext2", tmp)

    print("PASS: Horizon extension E2E suite verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
