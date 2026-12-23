#!/usr/bin/env node
/**
 * Zero-dependency ESM Node.js SDK client driving Horizon over `--serve-stdio` NDJSON RPC.
 */
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

export class HorizonClient {
  constructor(binary = "./build/horizon", extraArgs = []) {
    this.proc = spawn(binary, ["--serve-stdio", ...extraArgs], {
      stdio: ["pipe", "pipe", "pipe"],
    });
    this._nextId = 1;
    this._waiters = new Map();
    this._closed = false;
    this._stderr = "";

    this.proc.stderr.on("data", (chunk) => {
      this._stderr += chunk.toString("utf8");
    });

    this.rl = readline.createInterface({ input: this.proc.stdout });
    this.rl.on("line", (line) => {
      if (!line.trim()) return;
      const msg = JSON.parse(line);
      const waiter = this._waiters.get(msg.id);
      if (waiter) {
        this._waiters.delete(msg.id);
        waiter.resolve(msg);
      }
    });

    this.exitPromise = new Promise((resolve) => {
      this.proc.on("close", (code) => {
        this._closed = true;
        for (const [, w] of this._waiters) {
          w.reject(new Error(`Horizon exited early (${code}): ${this._stderr}`));
        }
        this._waiters.clear();
        resolve(code ?? 1);
      });
    });
  }

  async rawCall(method, params = {}) {
    if (this._closed) {
      throw new Error(`Horizon process already closed (${method})`);
    }
    const id = this._nextId++;
    const payload = JSON.stringify({ id, method, params }) + "\n";
    return await new Promise((resolve, reject) => {
      this._waiters.set(id, { resolve, reject });
      this.proc.stdin.write(payload);
    });
  }

  async call(method, params = {}) {
    const resp = await this.rawCall(method, params);
    if (!resp.ok) {
      throw new Error(`RPC ${method} failed: ${JSON.stringify(resp)}`);
    }
    return resp;
  }

  async close() {
    try {
      await this.call("quit");
    } catch {
      // Ignore if process already closed
    }
    this.rl.close();
    return await this.exitPromise;
  }
}

async function main() {
  let bin = "./build/horizon";
  const argv = process.argv.slice(2);
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--bin" && i + 1 < argv.length) {
      bin = argv[i + 1];
      i++;
    }
  }

  const cli = new HorizonClient(bin, ["--mobile", "--host-bridge"]);
  let rc = 1;
  try {
    const pong = await cli.call("ping");
    assert.equal(pong.pong, true);
    assert.equal(pong.multi_page, true);

    await cli.call("register_route", {
      prefix: "app://node-demo",
      mime: "text/html",
      body:
        "<!doctype html><html><head><title>Node SDK</title></head><body>" +
        "<input id='q' value=''>" +
        "<a id='go' href='app://after'>Go</a>" +
        "<ul><li class='n'>One</li><li class='n'>Two</li></ul>" +
        "<script>window.horizon.postMessage('node','ready');</script>" +
        "</body></html>",
    });
    await cli.call("register_route", {
      prefix: "app://after",
      mime: "text/html",
      body: "<h1>After</h1>",
    });

    const nav = await cli.call("navigate", { url: "app://node-demo" });
    assert.equal(nav.status_code, 200);

    const fill = await cli.call("fill_selector", { selector: "#q", value: "horizon" });
    assert.equal(fill.filled, true);

    const qa = await cli.call("query_all", { selector: "li.n" });
    assert.equal(qa.elements.length, 2);
    assert.equal(qa.elements[0].text, "One");

    const clk = await cli.call("click_selector", { selector: "#go" });
    assert.equal(clk.url, "app://after");

    const msgs = await cli.call("drain_host_messages");
    assert.equal(msgs.messages.length, 1);
    assert.equal(msgs.messages[0].channel, "node");

    const privCtx = await cli.call("new_context", { is_private: true });
    const privPage = await cli.call("new_page", {
      context_id: privCtx.context_id,
      form_factor: "tablet",
      url: "app://after",
    });
    const lst = await cli.call("list_pages");
    assert.equal(lst.pages.length, 2);

    const diag = await cli.call("diagnostics", { page_id: privPage.page_id });
    assert.equal(diag.diagnostics.form_factor, "tablet");

    await cli.call("close_context", { context_id: privCtx.context_id });

    // M8 observability, localStorage, wait_js & zero-disk base64 PNG screenshot
    await cli.call("eval_js", {
      code: "console.log('m8-node-log'); setTimeout(function(){ window.__m8_n = true; }, 5);",
    });
    const wj = await cli.call("wait_js", { expr: "window.__m8_n === true", max_ticks: 10, step_ms: 10 });
    assert.equal(wj.matched, true);
    const logs = await cli.call("console_logs", { limit: 20 });
    assert.equal(logs.logs.some((x) => x.includes("m8-node-log")), true);

    await cli.call("set_local_storage", { key: "nk", value: "nv" });
    const ls = await cli.call("local_storage");
    assert.equal(ls.items.some((it) => it.key === "nk" && it.value === "nv"), true);
    await cli.call("clear_local_storage");
    assert.equal((await cli.call("local_storage")).items.length, 0);

    const shot = await cli.call("screenshot_base64");
    assert.equal(shot.mime, "image/png");
    const pngHdr = Buffer.from(shot.base64, "base64").subarray(0, 8);
    assert.deepEqual([...pngHdr], [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

    // M9 declarative extension manifest bundle, virtual subresources & policy block
    const extDir = fileURLToPath(new URL("./sample_extension", import.meta.url));
    const loaded = await cli.call("load_extension", { dir: extDir });
    assert.equal(loaded.extension.name, "horizon-sample-ext");
    assert.equal(loaded.extension.route_count, 3);
    const exts = await cli.call("list_extensions");
    assert.equal(exts.extensions.some((e) => e.name === "horizon-sample-ext" && e.version === "1.0.0"), true);
    const navExt = await cli.call("navigate", { url: "app://ext-demo/index.html" });
    assert.equal(navExt.status_code, 200);
    assert.equal((await cli.call("eval_js", { code: "window.__ext_loaded === true" })).result, "true");
    assert.equal((await cli.call("query", { selector: "#ext-status" })).text, "injected-by-horizon-sample-ext");
    const blk = await cli.call("navigate", { url: "https://blocked.ext.test/ad" });
    assert.equal(blk.status_code, 403);
    // M10 extension lifecycle: toggle disabled/enabled, hot-reload, unload
    const dis = await cli.call("set_extension_enabled", { name: "horizon-sample-ext", enabled: false });
    assert.equal(dis.extension.enabled, false);
    const en = await cli.call("set_extension_enabled", { name: "horizon-sample-ext", enabled: true });
    assert.equal(en.extension.enabled, true);
    const rl = await cli.call("reload_extension", { name: "horizon-sample-ext" });
    assert.equal(rl.reloaded, true);
    const unl = await cli.call("unload_extension", { name: "horizon-sample-ext" });
    assert.equal(unl.unloaded, true);
    assert.equal((await cli.call("list_extensions")).extensions.length, 0);

    // M36/M37 standard CDP & W3C WebDriver BiDi adapter smoke checks
    const cdpVer = await cli.rawCall("Browser.getVersion");
    assert.equal(cdpVer.result.product, "Horizon/0.11.0");
    const cdpEv = await cli.rawCall("Runtime.evaluate", { expression: "20 + 22" });
    assert.equal(cdpEv.result.result.value, 42);
    const cdpDoc = await cli.rawCall("DOM.getDocument");
    const cdpQ = await cli.rawCall("DOM.querySelector", { nodeId: cdpDoc.result.root.nodeId, selector: "body" });
    assert.equal(cdpQ.result.nodeId > 0, true);
    const cdpAx = await cli.rawCall("Accessibility.getFullAXTree");
    assert.equal(Array.isArray(cdpAx.result.nodes) && cdpAx.result.nodes.length >= 1, true);
    await cli.call("load_html", { url: "app://rpc/v040", html: "<!doctype html><html><body><input id='up' type='file'><button aria-label='Go'>x</button></body></html>" });
    const cdpAxQ = await cli.rawCall("Accessibility.queryAXTree", { role: "button", accessibleName: "Go" });
    assert.equal(cdpAxQ.result.nodes.length, 1);
    const cdpSf = await cli.rawCall("DOM.setFileInputFiles", { selector: "#up", files: [{ name: "note.txt", mimeType: "text/plain", content: "hi" }] });
    assert.equal("error" in cdpSf, false);
    assert.equal((await cli.call("eval_js", { code: "document.getElementById('up').files[0].name" })).result, "note.txt");

    const bidiSt = await cli.rawCall("session.status");
    assert.equal(bidiSt.type, "success");
    assert.equal(bidiSt.result.ready, true);
    const bidiEv = await cli.rawCall("script.evaluate", { expression: "7 * 6" });
    assert.equal(bidiEv.result.result.value, 42);
    const bidiLoc = await cli.rawCall("browsingContext.locateNodes", { locator: { type: "css", value: "body" } });
    assert.equal(bidiLoc.result.nodes.length >= 1, true);
  } finally {
    rc = await cli.close();
  }
  assert.equal(rc, 0);
  console.log("PASS: Horizon Node.js stdio RPC E2E verified");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
