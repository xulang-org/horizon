# Horizon Architecture

Horizon is structured as a standalone, strictly acyclic pure-Xu codebase (`github.com/xulang-org/horizon`) designed for both full desktop/OS browser shells and chrome-free embedded headless/mobile WebViews.

## 1. Layering & Acyclic Package DAG

Packages strictly depend downward with zero cycles and zero external sibling checkout assumptions:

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

- **Chrome vs Engine Separation**: `engine/` (`WebView`, `EngineConfig`, `EngineFonts`, `render_to_raster`, `save_screenshot_png`) contains zero browser chrome dependencies (`browser/` imports `engine/` or lower layers, never the reverse).
- **Standalone Boundary**: `platform/xuos_abi.xu` and `platform/xuos.xu` embed the Ring-3 XuRing & VFS/net/audio syscall ABI directly in-repo. `scripts/check_version.py` enforces zero `../xuos` references.

## 2. Multi-Platform Abstraction (`platform/`)

- **Capabilities (`platform/caps.xu`)**: `platform_caps()` exposes OS identity (`PLAT_MACOS`, `PLAT_LINUX`, `PLAT_WINDOWS`, `PLAT_XUOS`), window control side, HiDPI support, Wasm AArch64 baseline JIT availability, keyboard modifier label (`platform_mod_label()` -> `Cmd` vs `Ctrl`), stack warming (`platform_warm_desktop_stack()`), and asset discovery (`platform_find_asset()` with `HORIZON_ASSETS`, executable-relative `assets/`, pan-Unicode system script fonts via `platform_system_script_fonts()`, and OS symbol/fallback TTFs via `platform_system_fallback_fonts()`).
- **Native Paths (`platform/paths.xu`)**: `platform_resolve_data_dir`, `platform_resolve_cache_dir`, and `platform_resolve_downloads_dir` map persistent state (bookmarks, history, prefs, session, downloads, `horizon_ls.txt`, `cookies.tsv`) to native OS directories (`~/Library/...` on macOS, XDG dirs on Linux, `%LOCALAPPDATA%` / `%APPDATA%` / `%USERPROFILE%\Downloads` on Windows, `/tmp` on XUOS), with runtime override via `--profile-dir` / `HORIZON_PROFILE_DIR`. All persistent browser and engine writes use `atomic_write_file`.
- **Desktop & OS Backends**:
  - `platform/desktop.xu` & `platform/gpu_desktop.xu`: `#window` + `#audio/stream` pure-Xu OS desktop integration (macOS AppKit/Metal, Linux X11/Vulkan, Windows Win32/D3D12) with Metal swapchain presenter and software fallback (zero external SDL3 dependency).
  - `platform/cancel.xu`: Crash-safe `atomic_write_file` (`.tmp` write + atomic rename on hosted systems) and cancellation polling.

## 3. Networking, Security & Resilience (`net/`, `core/`, `js/`, `wasm/`)

- **Security Redlines**:
  - Strict origin/cookie isolation (Domain anti-public-suffix matching, Path prefix matching, `Secure` & `HttpOnly` enforcement, `net/csp.xu` CSP/CORS origin verification).
  - HTTP header CRLF sanitization (`br_sanitize_hdr_part`), SSRF prevention on redirect chains, restricted `file://` path traversal checks, and URL userinfo stripping from diagnostics logs.
  - Hardened Wasm 1.0 structural/type validator (`wasm/vm.xu`) prior to execution, full Wasm JS API (`Memory`/`Table`/`Global`/streaming/re-entrant host calls), and isolated HJS internal slots (`js_is_internal_non_sym_key`) + `JsEnv.is_isolated` Worker/PaintWorklet scoping.
  - Modern web platform APIs (`js/dnd_a11y.xu`, `js/web_apis_v050.xu`, `js/web_apis_v060.xu`, `js/web_apis_v070.xu`, `js/web_apis_v080.xu`, `js/web_apis_v090.xu`, `js/web_apis_v010.xu`, `js/web_apis_v011.xu`, `js/web_apis_v012.xu`): Drag & Drop, `ClipboardItem`, WAI-ARIA 1.2 AX tree, WAAPI, `Intl.Segmenter`, `CookieStore`, OPFS (`navigator.storage.getDirectory` + Worker `createSyncAccessHandle`), Web Locks (`navigator.locks`), Navigation API (`window.navigation`), `URL.parse`/`canParse`, CSS Typed OM, CSS Custom Highlights, CSS Houdini Paint Worklet (`paint()`), `MediaRecorder`, WebCodecs (`VideoFrame`/`AudioData`/`ImageDecoder`/`VideoColorSpace`), `MediaCapabilities`, Permissions, Wake Lock, Screen Orientation, HTML Sanitizer (`Sanitizer`, `el.setHTML`, `Document.parseHTML`), Trusted Types (`window.trustedTypes`), `ReportingObserver`, Asymmetric WebCrypto (`Ed25519`, `ECDSA` P-256/P-384/P-521, `ECDH`, `X25519`/`X448` + OKP JWK), WebAuthn Level 3 virtual passkeys, responsive `<img>` `currentSrc`/`decode`, `CloseWatcher`, Picture-in-Picture, Web Speech Synthesis, Gamepad, Notifications, Battery, Geolocation, Prioritized Task Scheduling (`scheduler.postTask`/`yield`, `TaskController`/`TaskSignal`), `requestIdleCallback`, `VisualViewport`, WebCrypto `PBKDF2`/`HKDF`/`AES-CBC`/`AES-CTR`/`AES-KW`/`wrapKey`/`unwrapKey`/`JWK`, live CSSOM grouping & keyframes mutation, `URL.revokeObjectURL`, Push/Sync/Payment/DeviceOrientation/DeviceMotion, Web Share, Badging, typed Web Vitals & Performance Timing (`PerformanceNavigationTiming`, `PerformanceResourceTiming`, `FP`/`FCP`/`LCP`/`CLS`/`INP`), WebCrypto RSA (`RSA-OAEP`, `RSASSA-PKCS1-v1_5`, `RSA-PSS`, RSA JWK), `ByteLengthQueuingStrategy`/`CountQueuingStrategy`/`ReadableStream.from`, XPath 1.0 (`document.evaluate`, `XPathResult`, `XPathEvaluator`), live `FontFace`/`FontFaceSet`, Fullscreen API (`:fullscreen`/`::backdrop`), live `MediaQueryList` changes, CSSOM View (`checkVisibility`, `caretPositionFromPoint`, `scrollend`), Page Visibility, Media Session, EyeDropper, Keyboard Map, Geometry Interfaces (`DOMPoint`/`DOMRect`/`DOMQuad`/`DOMMatrix`), ECMA-402 `Intl.Locale`/`Intl.DurationFormat`/`getCanonicalLocales`/`supportedValuesOf`, `SpeechRecognition`, Client Hints (`userAgentData`), `NetworkInformation`, `VirtualKeyboard`, `WindowControlsOverlay`, Document PiP, `ScrollTimeline`/`ViewTimeline`, `CSSPositionTryRule`, `CSSViewTransitionRule` (`@view-transition`), `PressureObserver`/`PressureRecord`, `IdleDetector`, `window.getScreenDetails()` (`ScreenDetails`/`ScreenDetailed`), `EditContext`/`TextUpdateEvent`, `WebSocketStream`, `ChaCha20-Poly1305`/`Ed448`/`SHA-3`/`Argon2id`, File System Access Pickers (`showOpenFilePicker`/`showSaveFilePicker`/`showDirectoryPicker`), CSS Typed OM Transforms & Math (`CSSTransformValue`, `CSSMath*`), `WebTransport`, Pointer Lock 2.0, `StaticRange`, SW extensions (`periodicSync`/`backgroundFetch`/`navigationPreload`/`index`), Post-Quantum WebCrypto (`ML-KEM-768`/`1024`, `ML-DSA-65`, `KMAC128`/`256`, `SHAKE128`/`256`), Speculation Rules/Prerendering, `isEqualNode`/`normalize`, `AudioWorklet`/`ConstantSource`/`ChannelSplitter`/`Merger`, `PasswordCredential`/`FederatedCredential`, Presentation API, Contact Picker, and standard platform Event constructors.
  - Real WebCrypto (`crypto.getRandomValues` + `crypto.subtle` `HMAC`/`AES-GCM`/`SHA-*`), GBK/UTF-8 charset sniffing (`core/encoding.xu`, `core/gbk_table.xu`), and origin-scoped persistent `localStorage` & `IndexedDB` (`net/net.xu`).
- **Proxy, Retries, WebFonts & Caching**:
  - `net/resilience.xu`: Resolves `HTTPS_PROXY`, `HTTP_PROXY`, `ALL_PROXY`, and `NO_PROXY` wildcard/suffix rules, performing HTTP forward requests or TLS `CONNECT` tunnels plus bounded idempotent (`GET`/`HEAD`/`OPTIONS`) retry with exponential backoff (`150ms`..`1200ms`).
  - `net/cache.xu`: Bounded RFC-7234 LRU HTTP cache supporting `Cache-Control` (`no-store`, `no-cache`, `must-revalidate`, `max-age`), `ETag` (`If-None-Match`), `Last-Modified` (`If-Modified-Since`), HTTP `304` revalidation, `PATCH`/HTTP/2 framing, and private-session opt-out.
  - `net/woff2.xu`: Pure-Xu WOFF2→TTF table/Brotli decoder backing `@font-face` and SVG webfont binding.
  - `net/parallel.xu` & `net/parallel_xuos.xu`: Coroutine-parallel subresource prefetching with per-worker partitions.

## 4. Extensibility, Multi-End Input & High Availability (`engine/`)

- **Extensibility (`engine/ext.xu`, `engine/manifest.xu`, `engine/webview.xu`)**:
  - Network policy engine (`add_net_policy` with `ENG_ACT_BLOCK` and `ENG_ACT_ADD_HEADER`, evaluated across top-level navigations, redirects, external scripts, and CSS/image subresources).
  - Declarative extension bundles (`manifest.xu`, `--load-extension <dir>`, `load_extension_dir`, `set_extension_enabled`, `reload_extension`, `unload_extension`) loading owner-scoped `content_scripts` (`js`/`css`/`run_at`), `net_rules`, and `routes` (virtual `app://` assets resolved as cached stylesheets/images with strict path-traversal rejection and atomic `extensions.tsv` profile persistence).
  - `add_user_script` (`ENG_RUN_DOC_START` / `ENG_RUN_DOC_END`) and `add_user_style` matched against wildcard URL patterns.
  - Opt-in sandboxed bidirectional host bridge (`enable_host_bridge`): injects `window.horizon.postMessage(ch, payload)` into JS, drained via `drain_host_messages()`, and `emit_host_event(name, json)` dispatches `CustomEvent` back to page listeners. Disabled by default.
- **Multi-End Presets & Input (`engine/config.xu`, `engine/input.xu`)**:
  - `engine_config_default()`, `engine_config_mobile()` (`390x844@2x`, touch), `engine_config_tablet()` (`820x1180@2x`, touch), `engine_config_headless()`.
  - Unified `send_touch` (gesture move/swipe scrolling + tap-to-click), `send_mouse` (hover/focus/click), `send_wheel`, `send_key` (DOM `keydown` dispatch + scroll key fallbacks), `set_dark_mode`, and `set_zoom`.
- **High Availability (`engine/health.xu`)**:
  - Consecutive JS/DOM-budget error tracker transitions `ENG_HEALTH_OK -> ENG_HEALTH_DEGRADED -> ENG_HEALTH_TRIPPED`, short-circuiting runaway scripts until explicit host recovery (`wv.recover()`).
  - `wv.diagnostics_json()` emits single-line escaped JSON telemetry (`url`, `status_code`, `form_factor`, `touch_enabled`, `dom_nodes`, `health`, `trip_count`, `cache_hits`, `cache_misses`, `last_err`).
- **Session Context, Storage, Query & Stdio RPC (`engine/storage.xu`, `engine/context.xu`, `engine/rpc.xu`)**:
  - `EngineContext` shares cookie jars, `BrHttpCache`, network policy rules, and user scripts/styles across isolated child `WebView` instances.
  - `storage.xu` persists cookies and `localStorage` via crash-safe atomic TSV files (`atomic_write_file`) and exposes MIME mapping (`eng_mime_for_path`).
  - `webview.xu` provides `query_selector_*`, `query_selector_all_json`, `wait_for_selector`, `wait_for_js`, `click_selector`, `fill_selector`, `set_form_factor`, `reload`, `register_route_file`, `console_logs_json`, `cookies_json`, `local_storage_json`/`set_local_storage`/`clear_local_storage`, `set_cookie`, `screenshot_png_base64`, and `export_har_json`.
  - `engine/rpc.xu` provides `EngineRpcSession` for multi-context (`<= 16`), multi-page (`<= 32`) NDJSON stdio RPC automation (`horizon --serve-stdio`, [RPC_PROTOCOL.md](RPC_PROTOCOL.md)) with built-in **Chrome DevTools Protocol (CDP)** and **W3C WebDriver BiDi** JSON-RPC adapters, lazy font loading, and Python/Node.js SDK clients (`examples/rpc_client.py`, `examples/rpc_client.mjs`).
  - `engine/surface_texture.xu` provides the external GPU surface texture bridge for embedders.

## 5. Browser Shell UI Architecture & HA Parity (`browser/`)

- **Modular Browser UI** (zero mutable globals across `browser/`):
  - `theme.xu`: Dual-mode **Obsidian Dark** & **Warm Titanium Paper Light** semantic palette (`HorizonTheme`, `br_theme_resolve`, private frame tinting, and `XuIcons` internal page icon mapping — documented in [DESIGN.md](DESIGN.md)).
  - `chrome_layout.xu`: Single-source-of-truth geometry (`ChromeLayout`, `br_compute_chrome_layout`, smart `bookmarks_bar_mode` auto-collapse, quiet bottom defaults, and dynamic Quiet Horizon Capsule state/width via `br_capsule_state`).
  - `components.xu`: Shared surface cards (`ui_draw_surface_card`), icon buttons (`ui_draw_icon_btn`), Horizon Brand Line (`ui_draw_horizon_line`), floating link hover pill (`ui_draw_hover_link_pill`), UTF-8-safe tab title ellipsis (`br_ellipsize_text`), and HUD toasts.
  - `command_palette.xu`: `Cmd/Ctrl+K` / `Cmd/Ctrl+Shift+P` Command Palette (`br_palette_items`, `br_palette_exec`, `ui_draw_command_palette`) indexing localized browser actions, open tabs, `horizon://` destinations, and bookmarks.
  - `page_shell.xu` & `core/theme_css.xu`: Single-source dual-mode CSS token system (`hz_design_tokens_css` + `hz_lab_page_css`) powering both `browser/` shells (`hz_render_app_shell`, `hz_render_start_shell`, `hz_render_notice_shell`, `hz_render_reader_shell`) and lower-layer `js/` + `wasm/` pages while keeping the DAG strictly acyclic. Multi-platform runtime locale switching (`en-US`, `zh-CN`, `ja-JP`) is wired via `--locale`, `HORIZON_LOCALE`, `horizon://settings?locale=`, and `i18n/i18n.xu`.
- `AqBrowserState` shares a bounded LRU `BrHttpCache`, `EngineNetPolicyRule` rules (enforced across navigations, external scripts, and `<link rel="stylesheet">` CSS subresources), `EngineUserScript` (`DOC_START`/`DOC_END`), `EngineUserStyle`, `EngineRouteRule`, and `EngineExtensionInfo` bundles (`--block-url`, `--user-script`, `--user-style`, `--load-extension`, `--offline`, `--user-agent`).
- Persistent cookies (`cookies.tsv`) and extensions (`extensions.tsv`) load/save atomically per `--profile-dir` via `horizon://settings?cookies=save|load`, `horizon://extensions?save=1|load=1`, and startup/shutdown hooks.
- Each `AqBrowserTab` tracks an independent `EngineHealthState` circuit breaker across deferred scripts, timers, and RAF frames, short-circuiting tripped tabs without affecting sibling tabs.
- `horizon://net` surfaces live `HTTP Cache`, `Policy Rules`, `Offline Mode` toggle (`?offline=0|1`), and `Tab Health` tables with one-click `horizon://net?recover=<idx>` recovery; `horizon://extensions` surfaces loaded extension bundles (enable/disable/reload/remove/save/load), virtual routes, active policy rules, user scripts, and user styles with clear controls; DevTools 2.0 adds a live viewport box-model highlight overlay, DOM tree indentation with `[hidden]` badges, and clickable Network request details (`browser/pages.xu`, `browser/ui.xu`).

## 6. Web Platform & Engine Unification (`engine/doc_init.xu`, `style/`, `js/`, `img/`, `media/`)

- **Unified Document Bootstrap (`engine/doc_init.xu`)**: `WebView` (`engine/webview.xu`) and the desktop/OS shell (`browser/ui.xu`) share one HTML5/SVG/MathML parse, form validation state, stylesheet cascade (`@layer`/`@import`), WOFF2 webfont registration, deferred/module script execution, and `<audio>`/`<video>` initialization path.
- **CSS3 Cascade, Layout & Compositing (`style/`, `gfx/`, `img/`)**: Multi-level `@layer` and `@import` cycle detection, `:has()`/`:is()`/`:where()`/`:dir(rtl)`/dynamic hover restyle, complex `@media` range queries, `@supports selector(...)`, BFC/IFC/Flexbox/Grid (`auto-fit`/`minmax`)/Table layout (incl. translucent `bg_alpha`, rich inline cells, CJK wrapping), MathML Core 2D formula layout (`style/mathml.xu`), anchor positioning, stacking-context interleaved paint, `object-fit`/`background-repeat`, 2D/3D CSS transforms with perspective foreshortening & backface culling, external `<iframe src>` sub-document visual compositing, Unicode UAX #9 Bidi RTL reordering & flex reversal, zero-relayout inner scroll, animated GIF/ICO/WebP (lossless `VP8L` + pure-Xu RFC 6386 lossy `VP8 ` & RFC 9649 `VP8X`/`ALPH` in `img/vp8.xu`)/SVG CSS clipping, and full RGBA Canvas 2D with `Path2D` vector paths (`js/canvas.xu`).
- **ES2025 Runtime, Async Net, Storage & Workers (`js/`)**: ES2025 + ES Modules (live bindings, re-exports, `import.meta`, dynamic `import()`, top-level `await`, `<script type="importmap">`), Subresource Integrity (`net/csp.xu`), IME composition lifecycle (`CompositionEvent`), rich `contenteditable` editing with cancelable `beforeinput`, Drag & Drop (`DataTransfer`/`DragEvent`/`FileList`), Async `ClipboardItem`, WAI-ARIA 1.2 / ACCNAME 1.2 accessibility tree & AOM reflection (`dom/dom.xu`, `js/dnd_a11y.xu`), WAAPI (`KeyframeEffect`/`Animation`/`DocumentTimeline`), modern `Intl` (`Segmenter`/`PluralRules`/`ListFormat`/`DisplayNames`), `CookieStore`, Brotli/Zstd `CompressionStream` (`js/streams.xu`), mark-sweep GC with weak ephemerons (`js/gc.xu`), non-blocking async `fetch`+`AbortController`/XHR2/`EventSource` (`js/async_net.xu`), real `MutationObserver`/`IntersectionObserver`/`ResizeObserver`, `CacheStorage`/`Cache`, origin-persistent `IndexedDB` + `PerformanceObserver` (`js/storage_api.xu`), and isolated JS `Worker`, same-origin `SharedWorker` & `BroadcastChannel` (`js/worker.xu`).
- **Media (`media/`)**: HLS/WebVTT tracks, `canPlayType`, `TimeRanges`, per-origin isolation, and `#media/xumbridge` codec telemetry.
