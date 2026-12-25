# Horizon 架构设计

Horizon 采用独立、严格无环的纯 Xu 代码库架构（`github.com/xulang-org/horizon`），同时面向完整的桌面/操作系统浏览器外壳以及无外壳嵌入式无头/移动端 WebView 场景设计。

## 1. 分层结构与无环包依赖图（DAG）

所有包严格向下游单向依赖，零循环依赖，也不假设存在外部同级检出目录：

```
                       main.xu (CLI / event loops)
                          |
                       browser (tabs, horizon:// pages, window chrome)
                          |
                       engine (WebView, presets, policies, user scripts/styles, HA, unified input)
                     /    |     \
                   js   style   fonts/render
                  /  \   /   \
               dom   net   img  media  wasm
                      |     |     |     |
                      +-----+--+--+-----+
                               |
                      gfx   platform   i18n
                       \       |       /
                        +------+------+
                               |
                             core
```

- **外壳与引擎分离**：`engine/`（`WebView`、`EngineConfig`、`EngineFonts`、`render_to_raster`、`save_screenshot_png`）对浏览器外壳保持零依赖（仅 `browser/` 导入 `engine/` 或更底层模块，绝不反向依赖）。
- **独立性边界**：`platform/xuos_abi.xu` 与 `platform/xuos.xu` 直接在仓库内部内嵌 Ring-3 XuRing 及 VFS/网络/音频系统调用 ABI。`scripts/check_version.py` 强制校验不存在任何 `../xuos` 引用。

## 2. 多平台抽象层（`platform/`）

- **能力探测（`platform/caps.xu`）**：`platform_caps()` 暴露操作系统标识（`PLAT_MACOS`、`PLAT_LINUX`、`PLAT_WINDOWS`、`PLAT_XUOS`）、窗口控制按钮方位、HiDPI 支持、Wasm AArch64 基线 JIT 可用性、键盘修饰键标签（`platform_mod_label()` -> `Cmd` 或 `Ctrl`）、栈预热（`platform_warm_desktop_stack()`），以及资源发现（`platform_find_asset()`，依次查找 `HORIZON_ASSETS`、可执行文件相对路径 `assets/`、`platform_system_script_fonts()` 多语系字体与 `platform_system_fallback_fonts()` 符号/全局回退 TTF）。
- **原生路径（`platform/paths.xu`）**：`platform_resolve_data_dir`、`platform_resolve_cache_dir` 与 `platform_resolve_downloads_dir` 将持久化状态（书签、历史、偏好设置、会话、下载、`horizon_ls.txt`、`cookies.tsv`）映射至原生系统目录（macOS 上为 `~/Library/...`，Linux 上为 XDG 目录，Windows 上为 `%LOCALAPPDATA%` / `%APPDATA%` / `%USERPROFILE%\Downloads`，XUOS 上为 `/tmp`），并支持通过 `--profile-dir` / `HORIZON_PROFILE_DIR` 在运行时覆盖。所有浏览器和引擎的持久化写入均使用 `atomic_write_file`。
- **桌面与系统后端**：
  - `platform/desktop.xu` 与 `platform/gpu_desktop.xu`：`#window` + `#audio/stream` 纯 Xu 桌面原生集成（macOS AppKit/Metal、Linux X11/Vulkan、Windows Win32/D3D12），内置 Metal 交换链呈现器与软件回退，零外部 SDL3 依赖。
  - `platform/cancel.xu`：防崩溃 `atomic_write_file`（在宿主系统上先写 `.tmp` 再原子重命名）与取消信号轮询。

## 3. 网络、安全与弹性机制（`net/`、`core/`、`js/`、`wasm/`）

- **安全红线**：
  - 严格同源/Cookie 隔离（Domain 反公共后缀匹配、Path 前缀匹配、`Secure` 与 `HttpOnly` 强制约束、`net/csp.xu` CSP/CORS 源校验）。
  - HTTP 请求头 CRLF 净化（`br_sanitize_hdr_part`）、重定向链 SSRF 防护、受限 `file://` 路径穿越检查，以及诊断日志中的 URL 用户信息脱敏。
  - 执行前先经由加固的 Wasm 1.0 结构/类型校验器（`wasm/vm.xu`）验证，提供完整 Wasm JS API（`Memory`/`Table`/`Global`/流式编译/可重入宿主调用），并具备隔离的 HJS 内部槽（`js_is_internal_non_sym_key`）与 `JsEnv.is_isolated` Worker/PaintWorklet 作用域隔离。
  - 现代 Web 平台 API（`js/dnd_a11y.xu`、`js/web_apis_v050.xu`、`js/web_apis_v060.xu`、`js/web_apis_v070.xu`、`js/web_apis_v080.xu`、`js/web_apis_v090.xu`、`js/web_apis_v010.xu`、`js/web_apis_v011.xu`、`js/web_apis_v012.xu`）：拖放、`ClipboardItem`、WAI-ARIA 1.2 无障碍树、WAAPI、`Intl.Segmenter`、`CookieStore`、OPFS（`navigator.storage.getDirectory` 与 Worker `createSyncAccessHandle`）、Web Locks（`navigator.locks`）、Navigation API（`window.navigation`）、`URL.parse`/`canParse`、CSS Typed OM、CSS Custom Highlights、CSS Houdini Paint Worklet（`paint()`）、`MediaRecorder`、WebCodecs（`VideoFrame`/`AudioData`/`ImageDecoder`/`VideoColorSpace`）、`MediaCapabilities`、Permissions、Wake Lock、Screen Orientation、HTML Sanitizer（`Sanitizer`、`el.setHTML`、`Document.parseHTML`）、Trusted Types（`window.trustedTypes`）、`ReportingObserver`、非对称 WebCrypto（`Ed25519`、`ECDSA` P-256/P-384/P-521、`ECDH`、`X25519`/`X448` 与 OKP JWK）、WebAuthn Level 3 虚拟通行密钥、响应式 `<img>` `currentSrc`/`decode`、`CloseWatcher`、画中画（PiP）、Web Speech 语音合成、Gamepad 手柄、Notifications、Battery、Geolocation、Prioritized Task Scheduling（`scheduler.postTask`/`yield`、`TaskController`/`TaskSignal`）、`requestIdleCallback`、`VisualViewport`、WebCrypto `PBKDF2`/`HKDF`/`AES-CBC`/`AES-CTR`/`AES-KW`/`wrapKey`/`unwrapKey`/`JWK`、实时 CSSOM 分组与关键帧规则变更、`URL.revokeObjectURL`、Push/Sync/Payment/DeviceOrientation/DeviceMotion、Web Share、Badging、类型化 Web Vitals 与 Performance Timing（`PerformanceNavigationTiming`、`PerformanceResourceTiming`、`FP`/`FCP`/`LCP`/`CLS`/`INP`）、WebCrypto RSA（`RSA-OAEP`、`RSASSA-PKCS1-v1_5`、`RSA-PSS`、RSA JWK）、`ByteLengthQueuingStrategy`/`CountQueuingStrategy`/`ReadableStream.from`、XPath 1.0（`document.evaluate`、`XPathResult`、`XPathEvaluator`）、实时 `FontFace`/`FontFaceSet`、Fullscreen API（`:fullscreen`/`::backdrop`）、实时 `MediaQueryList` 变更事件、CSSOM View（`checkVisibility`、`caretPositionFromPoint`、`scrollend`）、Page Visibility、Media Session、EyeDropper、Keyboard Map、Geometry Interfaces（`DOMPoint`/`DOMRect`/`DOMQuad`/`DOMMatrix`）、ECMA-402 `Intl.Locale`/`Intl.DurationFormat`/`getCanonicalLocales`/`supportedValuesOf`、`SpeechRecognition`、Client Hints（`userAgentData`）、`NetworkInformation`、`VirtualKeyboard`、`WindowControlsOverlay`、Document PiP、`ScrollTimeline`/`ViewTimeline`、`CSSPositionTryRule`、`CSSViewTransitionRule`（`@view-transition`）、`PressureObserver`/`PressureRecord`、`IdleDetector`、`window.getScreenDetails()`（`ScreenDetails`/`ScreenDetailed`）、`EditContext`/`TextUpdateEvent`、`WebSocketStream`、`ChaCha20-Poly1305`/`Ed448`/`SHA-3`/`Argon2id`、File System Access 选择器（`showOpenFilePicker`/`showSaveFilePicker`/`showDirectoryPicker`）、CSS Typed OM 变换与数学值（`CSSTransformValue`、`CSSMath*`）、`WebTransport`、Pointer Lock 2.0、`StaticRange`、Service Worker 扩展（`periodicSync`/`backgroundFetch`/`navigationPreload`/`index`）、后量子 WebCrypto（`ML-KEM-768`/`1024`、`ML-DSA-65`、`KMAC128`/`256`、`SHAKE128`/`256`）、Speculation Rules/Prerendering、`isEqualNode`/`normalize`、`AudioWorklet`/`ConstantSource`/`ChannelSplitter`/`Merger`、`PasswordCredential`/`FederatedCredential`、Presentation API、Contact Picker 与标准平台事件构造函数。
  - 真实 WebCrypto（`crypto.getRandomValues` + `crypto.subtle` `HMAC`/`AES-GCM`/`SHA-*`）、GBK/UTF-8 字符集嗅探（`core/encoding.xu`、`core/gbk_table.xu`），以及按源持久化存储的 `localStorage` 与 `IndexedDB`（`net/net.xu`）。
- **代理、重试、Web 字体与缓存**：
  - `net/resilience.xu`：解析 `HTTPS_PROXY`、`HTTP_PROXY`、`ALL_PROXY` 及 `NO_PROXY` 通配符/后缀规则，执行 HTTP 转发请求或 TLS `CONNECT` 隧道，并提供带指数退避（`150ms`..`1200ms`）的有界幂等（`GET`/`HEAD`/`OPTIONS`）重试。
  - `net/cache.xu`：有界 RFC-7234 LRU HTTP 缓存，支持 `Cache-Control`（`no-store`、`no-cache`、`must-revalidate`、`max-age`）、`ETag`（`If-None-Match`）、`Last-Modified`（`If-Modified-Since`）、HTTP `304` 重验证、`PATCH`/HTTP/2 分帧以及隐私会话豁免。
  - `net/woff2.xu`：纯 Xu WOFF2→TTF 字体表与 Brotli 解码器，为 `@font-face` 与 SVG Web 字体绑定提供底层支持。
  - `net/parallel.xu` 与 `net/parallel_xuos.xu`：基于分片工作协程的并发子资源预取。

## 4. 可扩展性、多端输入与高可用（`engine/`）

- **可扩展性（`engine/ext.xu`、`engine/manifest.xu`、`engine/webview.xu`）**：
  - 网络策略引擎（`add_net_policy`，支持 `ENG_ACT_BLOCK` 与 `ENG_ACT_ADD_HEADER`，在顶层导航、重定向、外部脚本以及 CSS/图像子资源加载时统一求值）。
  - 声明式扩展包（`manifest.xu`、`--load-extension <dir>`、`load_extension_dir`、`set_extension_enabled`、`reload_extension`、`unload_extension`），加载按所属扩展隔离的 `content_scripts`（`js`/`css`/`run_at`）、`net_rules` 与 `routes`（将虚拟 `app://` 资源解析为缓存的样式表/图像，配备严格路径穿越拒绝与原子化 `extensions.tsv` 配置文件持久化）。
  - `add_user_script`（`ENG_RUN_DOC_START` / `ENG_RUN_DOC_END`）与 `add_user_style`，基于通配符 URL 模式进行匹配注入。
  - 按需启用的沙箱化双向宿主桥（`enable_host_bridge`）：向 JS 注入 `window.horizon.postMessage(ch, payload)` 并由 `drain_host_messages()` 读取，同时 `emit_host_event(name, json)` 可向页面监听器派发 `CustomEvent`。默认禁用。
- **多端预设与输入（`engine/config.xu`、`engine/input.xu`）**：
  - `engine_config_default()`、`engine_config_mobile()`（`390x844@2x`，触摸）、`engine_config_tablet()`（`820x1180@2x`，触摸）、`engine_config_headless()`。
  - 统一的 `send_touch`（手势移动/滑动滚动与轻触点击）、`send_mouse`（悬停/聚焦/点击）、`send_wheel`、`send_key`（DOM `keydown` 分发与方向键滚动回退）、`set_dark_mode` 以及 `set_zoom`。
- **高可用（`engine/health.xu`）**：
  - 连续 JS/DOM 预算错误追踪器实现状态迁移 `ENG_HEALTH_OK -> ENG_HEALTH_DEGRADED -> ENG_HEALTH_TRIPPED`，熔断失控脚本直到宿主显式调用 `wv.recover()` 恢复。
  - `wv.diagnostics_json()` 输出单行转义 JSON 遥测数据（`url`、`status_code`、`form_factor`、`touch_enabled`、`dom_nodes`、`health`、`trip_count`、`cache_hits`、`cache_misses`、`last_err`）。
- **会话上下文、存储、查询与 Stdio RPC（`engine/storage.xu`、`engine/context.xu`、`engine/rpc.xu`）**：
  - `EngineContext` 在相互隔离的子 `WebView` 实例之间共享 Cookie 罐、`BrHttpCache`、网络策略规则及用户脚本/样式。
  - `storage.xu` 通过防崩溃原子 TSV 文件（`atomic_write_file`）持久化 Cookie 与 `localStorage`，并提供 MIME 类型映射（`eng_mime_for_path`）。
  - `webview.xu` 提供 `query_selector_*`、`query_selector_all_json`、`wait_for_selector`、`wait_for_js`、`click_selector`、`fill_selector`、`set_form_factor`、`reload`、`register_route_file`、`console_logs_json`、`cookies_json`、`local_storage_json`/`set_local_storage`/`clear_local_storage`、`set_cookie`、`screenshot_png_base64` 与 `export_har_json`。
  - `engine/rpc.xu` 提供 `EngineRpcSession`，用于多上下文（`<= 16`）、多页面（`<= 32`）的 NDJSON stdio RPC 自动化控制（`horizon --serve-stdio`，参见 [RPC_PROTOCOL.zh-CN.md](RPC_PROTOCOL.zh-CN.md)），内置 **Chrome DevTools Protocol（CDP）** 与 **W3C WebDriver BiDi** JSON-RPC 适配层，具备延迟字体加载机制及 Python/Node.js SDK 客户端（`examples/rpc_client.py`、`examples/rpc_client.mjs`）。
  - `engine/surface_texture.xu` 为宿主嵌入提供外部 GPU 表面纹理桥。

## 5. 浏览器外壳 UI 架构与高可用对齐（`browser/`）

- **模块化浏览器 UI**（`browser/` 内零可变全局变量）：
  - `theme.xu`：双模 **Obsidian Dark（曜石黑）** 与 **Warm Titanium Paper Light（宣纸白）** 语义色板（`HorizonTheme`、`br_theme_resolve`、隐私窗口着色以及 `XuIcons` 内置页图标映射——详见 [DESIGN.zh-CN.md](DESIGN.zh-CN.md)）。
  - `chrome_layout.xu`：单一事实来源的几何计算（`ChromeLayout`、`br_compute_chrome_layout`、智能 `bookmarks_bar_mode` 自动折叠、静默底部默认布局以及基于 `br_capsule_state` 的动态 Quiet Horizon Capsule 状态与宽度）。
  - `components.xu`：共享卡片容器（`ui_draw_surface_card`）、图标按钮（`ui_draw_icon_btn`）、Horizon 品牌线（`ui_draw_horizon_line`）、浮动链接悬停胶囊（`ui_draw_hover_link_pill`）、UTF-8 安全的标签页标题省略（`br_ellipsize_text`）以及 HUD 轻提示。
  - `command_palette.xu`：`Cmd/Ctrl+K` / `Cmd/Ctrl+Shift+P` 命令面板（`br_palette_items`、`br_palette_exec`、`ui_draw_command_palette`），索引本地化浏览器动作、已打开标签页、`horizon://` 目标页与书签。
  - `page_shell.xu` 与 `core/theme_css.xu`：单一来源双模 CSS Token 体系（`hz_design_tokens_css` + `hz_lab_page_css`），同时驱动 `browser/` 外壳页（`hz_render_app_shell`、`hz_render_start_shell`、`hz_render_notice_shell`、`hz_render_reader_shell`）与底层 `js/` + `wasm/` 实验页，并保持包依赖 DAG 严格无环。多平台运行时语言切换（`en-US`、`zh-CN`、`ja-JP`）通过 `--locale`、`HORIZON_LOCALE`、`horizon://settings?locale=` 与 `i18n/i18n.xu` 贯通。
- `AqBrowserState` 共享有界 LRU `BrHttpCache`、`EngineNetPolicyRule` 规则（统一覆盖顶层导航、外部脚本与 `<link rel="stylesheet">` CSS 子资源）、`EngineUserScript`（`DOC_START`/`DOC_END`）、`EngineUserStyle`、`EngineRouteRule` 以及 `EngineExtensionInfo` 扩展包（`--block-url`、`--user-script`、`--user-style`、`--load-extension`、`--offline`、`--user-agent`）。
- 持久化 Cookie（`cookies.tsv`）与扩展（`extensions.tsv`）按 `--profile-dir` 通过 `horizon://settings?cookies=save|load`、`horizon://extensions?save=1|load=1` 以及启动/退出钩子进行原子加载与保存。
- 每个 `AqBrowserTab` 跨延迟脚本、定时器与 RAF 帧维护独立的 `EngineHealthState` 熔断器，对异常熔断的标签页执行短路隔离，且不影响同级标签页。
- `horizon://net` 实时呈现 `HTTP Cache`、`Policy Rules`、`Offline Mode` 开关（`?offline=0|1`）及 `Tab Health` 表格，支持一键 `horizon://net?recover=<idx>` 恢复；`horizon://extensions` 展示已加载扩展包（启用/禁用/重载/移除/保存/加载）、虚拟路由、生效策略规则、用户脚本及用户样式，并提供直观控制入口；DevTools 2.0 新增实时视口盒模型高亮叠加层、DOM 树缩进与 `[hidden]` 徽章、以及可点击网络请求详情（`browser/pages.xu`、`browser/ui.xu`）。

## 6. Web 平台与引擎统一（`engine/doc_init.xu`、`style/`、`js/`、`img/`、`media/`）

- **统一文档引导（`engine/doc_init.xu`）**：`WebView`（`engine/webview.xu`）与桌面/OS 浏览器外壳（`browser/ui.xu`）共用同一套 HTML5/SVG/MathML 解析、表单校验状态、样式表级联（`@layer`/`@import`）、WOFF2 Web 字体注册、延迟/模块脚本执行以及 `<audio>`/`<video>` 初始化通路。
- **CSS3 层叠、布局与合成（`style/`、`gfx/`、`img/`）**：多级 `@layer` 与 `@import` 循环检测、`:has()`/`:is()`/`:where()`/`:dir(rtl)`/动态悬停重样式、复杂 `@media` 范围查询、`@supports selector(...)`、BFC/IFC/Flexbox/Grid（`auto-fit`/`minmax`）/Table 布局（含半透明 `bg_alpha`、富文本行内单元格与 CJK 换行）、MathML Core 二维公式排版（`style/mathml.xu`）、层叠上下文交错绘制、`object-fit`/`background-repeat`、带透视缩放与背面剔除的 CSS 2D/3D 变换、外部 `<iframe src>` 子文档视觉合成、Unicode UAX #9 双向文本（RTL）重排与 Flex 反向排列、零重排内部滚动、动画 GIF/ICO/WebP（无损 `VP8L` + `img/vp8.xu` 纯 Xu RFC 6386 有损 `VP8 ` 与 RFC 9649 `VP8X`/`ALPH`）/SVG CSS 裁剪以及支持 `Path2D` 矢量路径的完整 RGBA Canvas 2D（`js/canvas.xu`）。
- **ES2025 运行时、异步网络、存储与 Worker（`js/`）**：ES2025 + ES 模块（实时绑定、重导出、`import.meta`、动态 `import()`、顶层 `await`、`<script type="importmap">`）、子资源完整性校验 SRI（`net/csp.xu`）、IME 组合输入生命周期（`CompositionEvent`）、支持可取消 `beforeinput` 的富文本 `contenteditable` 编辑、拖放（`DataTransfer`/`DragEvent`/`FileList`）、异步 `ClipboardItem`、WAI-ARIA 1.2 / ACCNAME 1.2 无障碍语义树与 AOM 反射（`dom/dom.xu`、`js/dnd_a11y.xu`）、WAAPI（`KeyframeEffect`/`Animation`/`DocumentTimeline`）、现代 `Intl`（`Segmenter`/`PluralRules`/`ListFormat`/`DisplayNames`）、`CookieStore`、Brotli/Zstd `CompressionStream`（`js/streams.xu`）、带弱引用 ephemeron 的标记-清除 GC（`js/gc.xu`）、非阻塞异步 `fetch` + `AbortController`/XHR2/`EventSource`（`js/async_net.xu`）、真实 `MutationObserver`/`IntersectionObserver`/`ResizeObserver`、`CacheStorage`/`Cache`、按源持久化 `IndexedDB` + `PerformanceObserver`（`js/storage_api.xu`）以及隔离 JS `Worker`、同源 `SharedWorker` 与 `BroadcastChannel`（`js/worker.xu`）。
- **媒体（`media/`）**：HLS/WebVTT 字幕轨、`canPlayType`、`TimeRanges`、按源隔离以及 `#media/xumbridge` 编解码器遥测。
