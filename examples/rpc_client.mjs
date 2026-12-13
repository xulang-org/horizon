#!/usr/bin/env node
/**
 * Zero-dependency ESM Node.js SDK client driving Horizon over `--serve-stdio` NDJSON RPC.
 */
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import readline from "node:readline";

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

  async call(method, params = {}) {
    if (this._closed) {
      throw new Error(`Horizon process already closed (${method})`);
    }
    const id = this._nextId++;
    const payload = JSON.stringify({ id, method, params }) + "\n";
    const resp = await new Promise((resolve, reject) => {
      this._waiters.set(id, { resolve, reject });
      this.proc.stdin.write(payload);
    });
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
