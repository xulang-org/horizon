# Horizon Stdio NDJSON RPC Protocol

Horizon exposes a newline-delimited JSON (NDJSON) stdio RPC daemon via `horizon --serve-stdio`, enabling external orchestrators (Python, Node.js, Go, Rust, XU, CI harnesses) to control isolated browser contexts and headless WebView pages without window chrome.

## 1. Transport & Envelope

- **Launch**: `./build/horizon --serve-stdio [--mobile|--tablet|--headless] [--host-bridge] [--offline] [--profile-dir <dir>] [--block-url <pat>] [--user-script <path>] [--user-style <path>] [--load-extension <dir>]`
- **Framing**: One compact UTF-8 JSON object per `\n`-terminated line (`1 MB` max line length).
- **Fonts**: System/SVG fonts are loaded lazily only on the first `screenshot` request, keeping non-render queries fast.
- **Request**:
  ```json
  {"id": 1, "method": "navigate", "params": {"url": "app://home", "page_id": 1}}
  ```
- **Response**:
  - Success: `{"id": 1, "ok": true, ...}`
  - Error: `{"id": 1, "ok": false, "error": "reason"}`
- **Multi-Page Routing**: `EngineRpcSession` boots with context `1` and active page `1`. Any page-level method accepts optional `params.page_id`; if omitted, it targets the current `active_page_idx`.
- **Resource Caps**: Maximum `16` concurrent open contexts (`RPC_MAX_CONTEXTS`) and `32` concurrent open pages (`RPC_MAX_PAGES`), using tombstone slot reuse without shifting active views.

## 2. Session, Context & Page Methods (8)

| Method | Params | Response Keys |
|---|---|---|
| `new_context` | `profile_dir?`, `is_private?` | `context_id`, `is_private` |
| `list_contexts` | - | `contexts: [{context_id, is_private, cookie_count, policy_count, views_spawned}]` |
| `close_context` | `context_id` | `closed` (syncs non-private cookies, closes owned pages, refuses last open context) |
| `new_page` | `context_id?`, `form_factor?`, `url?`, `activate?` | `page_id`, `context_id`, `url` |
| `list_pages` | - | `pages: [{page_id, context_id, active, url, title, health, form_factor}]` |
| `switch_page` | `page_id` | `page_id` |
| `close_page` | `page_id` | `closed` |
| `sync_context` | `page_id?` | `context_id`, `cookie_count` (persists to `cookies.tsv` if `profile_dir` set & propagates across non-private sibling pages) |

## 3. Page & Automation Methods (58)

All page methods accept optional `page_id`:

- **Lifecycle**: `ping` (`pong`, `version`, `multi_page`, `contexts`, `pages`), `quit` (`bye`)
- **Navigation & History**: `navigate` (`url`), `back`, `forward`, `reload`, `load_html` (`url?`, `html`)
- **DOM & JS**: `eval_js` (`code`), `wait_js` (`expr`, `max_ticks?`, `step_ms?`), `query` (`selector`, `attr?`), `query_all` (`selector`, `limit?`), `wait_selector` (`selector`, `max_ticks?`, `step_ms?`), `html`, `text`, `console_logs` (`limit?`, `clear?`)
- **Actions & Input**: `click` (`x`, `y`), `click_selector` (`selector`), `fill_selector` (`selector`, `value`), `set_input_files` (`selector`, `files`), `drag_and_drop` (`source`, `target`), `get_ax_tree`, `touch` (`phase`, `touch_id`, `x`, `y`), `wheel` (`x`, `y`, `dx`, `dy`), `key` (`key`, `mods?`), `ime_start`, `ime_update` (`text`), `ime_commit` (`text`), `ime_cancel`
- **Viewport & Preset**: `resize` (`width`, `height`, `dpr?`), `set_form_factor` (`preset`: `desktop|mobile|tablet|headless`), `set_dark_mode` (`dark`), `set_zoom` (`zoom_pct`)
- **Policies, Routes, Extensions & Scripts**: `add_policy` (`pattern`, `action`, `hdr_name?`, `hdr_val?`), `clear_policies`, `add_user_script` (`pattern?`, `code`, `run_at?`), `add_user_style` (`pattern?`, `css`), `register_route` (`prefix`, `mime?`, `body`), `register_route_file` (`prefix`, `path`), `load_extension` (`dir`), `list_extensions`, `set_extension_enabled` (`name`, `enabled`), `reload_extension` (`name`), `unload_extension` (`name`)
- **Cookies, Storage & Host Bridge**: `cookies`, `set_cookie` (`domain`, `path?`, `name`, `value`, `secure?`, `http_only?`), `clear_cookies`, `local_storage`, `set_local_storage` (`key`, `value`), `clear_local_storage`, `drain_host_messages`, `emit_host_event` (`event`, `payload`)
- **Loop, Render, HAR & HA**: `tick` (`dt_ms?`), `screenshot` (`path`), `screenshot_base64`, `health`, `recover`, `diagnostics`, `har`

## 4. Standard Protocol Adapters (CDP & W3C WebDriver BiDi)

The same `--serve-stdio` NDJSON stream also auto-detects and dispatches standard automation protocols:

- **Chrome DevTools Protocol (CDP)** (`Domain.method`, uppercase initial): responds with `{"id": ..., "result": {...}}` or `{"id": ..., "error": {"code": -32601, "message": "..."}}`. Supported domains: `Browser.getVersion`, `Target.{getTargets,createTarget,closeTarget,attachToTarget}`, `Page.{enable,navigate,reload,getFrameTree,captureScreenshot}`, `Runtime.{enable,evaluate}`, `DOM.{enable,getDocument,querySelector,querySelectorAll,getOuterHTML,setFileInputFiles}`, `Accessibility.{enable,getFullAXTree,queryAXTree}`, `Input.{dispatchMouseEvent,dispatchKeyEvent,dispatchDragEvent,imeSetComposition,insertText}`, `Network.{enable,getCookies,setCookie,clearBrowserCookies}`, `Emulation.setDeviceMetricsOverride`.
- **W3C WebDriver BiDi** (`session.*`, `browsingContext.*`, `script.*`, `input.*`, `storage.*`): responds with `{"type": "success", "id": ..., "result": {...}}` or `{"type": "error", "id": ..., "error": "...", "message": "..."}`. Supported commands: `session.{status,new}`, `browsingContext.{create,close,getTree,navigate,reload,captureScreenshot,locateNodes}`, `script.evaluate`, `input.performActions`, `storage.{getCookies,setCookie,deleteCookies}`.

## 5. Reference SDK Examples

- **Python** (zero deps): `python3 examples/rpc_client.py --bin ./build/horizon`
- **Node.js ESM** (zero deps): `node examples/rpc_client.mjs --bin ./build/horizon`
