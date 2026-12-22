# Horizon Stdio NDJSON RPC 协议

Horizon 通过 `horizon --serve-stdio` 提供基于换行分隔 JSON（NDJSON）的 stdio RPC 守护进程，使外部编排器（Python、Node.js、Go、Rust、XU 及 CI 测试框架）能够在无窗口外壳的情况下控制相互隔离的浏览器上下文与无头 WebView 页面。

## 1. 传输与报文封装

- **启动命令**：`./build/horizon --serve-stdio [--mobile|--tablet|--headless] [--host-bridge] [--offline] [--profile-dir <dir>] [--block-url <pat>] [--user-script <path>] [--user-style <path>] [--load-extension <dir>]`
- **帧格式**：每行一个以 `\n` 结尾的紧凑 UTF-8 JSON 对象（单行最大 `1 MB`）。
- **字体加载**：系统字体与 SVG 字体仅在首次收到 `screenshot` 请求时延迟加载，从而保证非渲染类查询的高速响应。
- **请求格式**：
  ```json
  {"id": 1, "method": "navigate", "params": {"url": "app://home", "page_id": 1}}
  ```
- **响应格式**：
  - 成功：`{"id": 1, "ok": true, ...}`
  - 失败：`{"id": 1, "ok": false, "error": "reason"}`
- **多页面路由**：`EngineRpcSession` 启动时默认创建上下文 `1` 与活动页面 `1`。所有页面级方法均可接受可选的 `params.page_id`；若省略，则作用于当前的 `active_page_idx`。
- **资源上限**：最多支持 `16` 个并发打开上下文（`RPC_MAX_CONTEXTS`）与 `32` 个并发打开页面（`RPC_MAX_PAGES`），采用墓碑槽位复用机制且不会导致活动视图索引漂移。

## 2. 会话、上下文与页面管理方法（8 个）

| 方法 | 参数 | 响应字段 |
|---|---|---|
| `new_context` | `profile_dir?`, `is_private?` | `context_id`, `is_private` |
| `list_contexts` | - | `contexts: [{context_id, is_private, cookie_count, policy_count, views_spawned}]` |
| `close_context` | `context_id` | `closed`（同步非隐私 Cookie、关闭所属页面、拒绝关闭最后一个打开上下文） |
| `new_page` | `context_id?`, `form_factor?`, `url?`, `activate?` | `page_id`, `context_id`, `url` |
| `list_pages` | - | `pages: [{page_id, context_id, active, url, title, health, form_factor}]` |
| `switch_page` | `page_id` | `page_id` |
| `close_page` | `page_id` | `closed` |
| `sync_context` | `page_id?` | `context_id`, `cookie_count`（若配置了 `profile_dir` 则持久化至 `cookies.tsv`，并同步至非隐私同级页面） |

## 3. 页面与自动化方法（58 个）

所有页面方法均接受可选的 `page_id`：

- **生命周期**：`ping`（`pong`、`version`、`multi_page`、`contexts`、`pages`）、`quit`（`bye`）
- **导航与历史**：`navigate`（`url`）、`back`、`forward`、`reload`、`load_html`（`url?`、`html`）
- **DOM 与 JS**：`eval_js`（`code`）、`wait_js`（`expr`、`max_ticks?`、`step_ms?`）、`query`（`selector`、`attr?`）、`query_all`（`selector`、`limit?`）、`wait_selector`（`selector`、`max_ticks?`、`step_ms?`）、`html`、`text`、`console_logs`（`limit?`、`clear?`）
- **交互与输入**：`click`（`x`、`y`）、`click_selector`（`selector`）、`fill_selector`（`selector`、`value`）、`set_input_files`（`selector`、`files`）、`drag_and_drop`（`source`、`target`）、`get_ax_tree`、`touch`（`phase`、`touch_id`、`x`、`y`）、`wheel`（`x`、`y`、`dx`、`dy`）、`key`（`key`、`mods?`）、`ime_start`、`ime_update`（`text`）、`ime_commit`（`text`）、`ime_cancel`
- **视口与形态预设**：`resize`（`width`、`height`、`dpr?`）、`set_form_factor`（`preset`：`desktop|mobile|tablet|headless`）、`set_dark_mode`（`dark`）、`set_zoom`（`zoom_pct`）
- **策略、路由、扩展与脚本**：`add_policy`（`pattern`、`action`、`hdr_name?`、`hdr_val?`）、`clear_policies`、`add_user_script`（`pattern?`、`code`、`run_at?`）、`add_user_style`（`pattern?`、`css`）、`register_route`（`prefix`、`mime?`、`body`）、`register_route_file`（`prefix`、`path`）、`load_extension`（`dir`）、`list_extensions`、`set_extension_enabled`（`name`、`enabled`）、`reload_extension`（`name`）、`unload_extension`（`name`）
- **Cookie、存储与宿主桥**：`cookies`、`set_cookie`（`domain`、`path?`、`name`、`value`、`secure?`、`http_only?`）、`clear_cookies`、`local_storage`、`set_local_storage`（`key`、`value`）、`clear_local_storage`、`drain_host_messages`、`emit_host_event`（`event`、`payload`）
- **事件循环、渲染、HAR 与高可用**：`tick`（`dt_ms?`）、`screenshot`（`path`）、`screenshot_base64`、`health`、`recover`、`diagnostics`、`har`

## 4. 标准协议适配层（CDP 与 W3C WebDriver BiDi）

同一个 `--serve-stdio` NDJSON 数据流也会自动识别并分发以下标准自动化协议：

- **Chrome DevTools Protocol（CDP）**（`Domain.method`，首字母大写）：返回 `{"id": ..., "result": {...}}` 或 `{"id": ..., "error": {"code": -32601, "message": "..."}}`。已支持域：`Browser.getVersion`、`Target.{getTargets,createTarget,closeTarget,attachToTarget}`、`Page.{enable,navigate,reload,getFrameTree,captureScreenshot}`、`Runtime.{enable,evaluate}`、`DOM.{enable,getDocument,querySelector,querySelectorAll,getOuterHTML,setFileInputFiles}`、`Accessibility.{enable,getFullAXTree,queryAXTree}`、`Input.{dispatchMouseEvent,dispatchKeyEvent,dispatchDragEvent,imeSetComposition,insertText}`、`Network.{enable,getCookies,setCookie,clearBrowserCookies}`、`Emulation.setDeviceMetricsOverride`。
- **W3C WebDriver BiDi**（`session.*`、`browsingContext.*`、`script.*`、`input.*`、`storage.*`）：返回 `{"type": "success", "id": ..., "result": {...}}` 或 `{"type": "error", "id": ..., "error": "...", "message": "..."}`。已支持命令：`session.{status,new}`、`browsingContext.{create,close,getTree,navigate,reload,captureScreenshot,locateNodes}`、`script.evaluate`、`input.performActions`、`storage.{getCookies,setCookie,deleteCookies}`。

## 5. 参考 SDK 示例

- **Python**（零外部依赖）：`python3 examples/rpc_client.py --bin ./build/horizon`
- **Node.js ESM**（零外部依赖）：`node examples/rpc_client.mjs --bin ./build/horizon`
