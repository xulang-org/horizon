# Horizon 观澜浏览器与网页引擎

[English](README.md) · [简体中文](README.zh-CN.md)

独立、零外部仓库依赖的纯 Xu 网页浏览器与可嵌入 WebView 引擎（`github.com/xulang-org/horizon`），支持跨平台运行于 **macOS**（`arm64` / `x64`）、**Linux**（`x64`）、**Windows**（`x64`）、**XUOS**（`xuos-x64` / `xuos-arm64`）以及无外壳（chrome-free）**无头 / 移动端 / 嵌入式 WebView** 目标。

## 多平台与多端运行矩阵

| 目标平台 / 形态 | 窗口 / 显示 | 音频 | 配置 / 缓存路径 | 修饰键 | 验证状态 |
|---|---|---|---|---|---|
| `macos-arm64` / `macos-x64` | `#window`（纯 Xu AppKit/Metal） | `#audio/stream` | `~/Library/Application Support/Horizon`、`~/Library/Caches/Horizon` | `Cmd` | 已编译、单元测试、原生 GUI/无头冒烟测试 + `.app` 打包 |
| `linux-x64` | `#window`（纯 Xu X11）/ 无头模式 | `#audio/stream` | `$XDG_DATA_HOME/horizon` / `~/.local/share/horizon` | `Ctrl` | 6 目标交叉校验、`horizon.desktop` 打包、CI 验证 |
| `windows-x64` | `#window`（纯 Xu Win32）/ 无头模式 | `#audio/stream` | `%LOCALAPPDATA%\Horizon`、`%USERPROFILE%\Downloads` | `Ctrl` | 6 目标交叉校验、`.zip` 打包、CI 验证 |
| `xuos-x64` / `xuos-arm64` | Ring-3 `XuosRingHeader` + 帧缓冲 VMO | `SYS_SOUND_PLAY` ABI | `/tmp` + VFS `/etc/*.ttf` | `Ctrl` | 已编译为 `.xex`，零外部 `../xuos` 依赖 |
| Headless / 移动端 / 平板 / 嵌入式 | 软件光栅化器 + PNG 导出（`--viewport-only`） | 可选（`--no-audio`） | 默认或 `--profile-dir <dir>` | 统一鼠标/触摸/按键 | 完整自动化测试 + 可运行 `examples/*.xu` |

## 分层架构（13 个无环模块包）

完整的依赖有向无环图（DAG）、安全边界、高可用设计与子系统内部机制请参阅 [ARCHITECTURE.zh-CN.md](ARCHITECTURE.zh-CN.md)。

- `core/`（`primitives.xu`、`util.xu`、`encoding.xu`、`gbk_table.xu`、`theme_css.xu`）：共享常量、结构体、URL/SOP/颜色/CSS 工具函数、GBK/UTF-8 解码表以及双模 CSS Token 样式表。
- `i18n/`（`i18n.xu`）：UI 本地化字典（`en-US` / `zh-CN` / `ja-JP`）。
- `platform/`（`caps.xu`、`paths.xu`、`desktop.xu`、`gpu_desktop.xu`、`framebuffer.xu`、`cancel.xu`、`macos_arm64.xu`、`macos_x64.xu`、`linux.xu`、`windows.xu`、`xuos.xu`、`xuos_abi.xu`）：统一的 `PlatformCaps`、`platform_warm_desktop_stack()`、OS 原生配置/缓存/下载目录、防崩溃原子文件写入（`atomic_write_file`）、自适应快捷键与多语系系统字体回退发现、`#window` + `#audio/stream` + Metal 交换链呈现器及软件回退（`$hosted`）以及自包含的 XUOS Ring-3/XuRing ABI（`$xuos`）。
- `gfx/`（`canvas2d.xu`）：软件 2D 光栅化器、渐变、阴影、矢量图元与 TTF/CJK 字体排版。
- `dom/`（`dom.xu`）：活体 DOM 树、HTML5 异构 SVG/MathML/表单状态/校验/template 解析、声明式 Shadow DOM 与 `getHTML`/`setHTMLUnsafe`/`parseHTMLUnsafe`、Invoker Commands（`command`/`commandfor`）、`ElementInternals` 与 `:state(...)`、原子级 `moveBefore`、互斥 `<details name>`、`<dialog closedby>`、`inert` 子树、几何计算与事件分发，以及选择器匹配（`querySelector` / `matches`）。
- `img/`（`img.xu`、`vp8.xu`）：PNG/JPEG/GIF（含动画 GIF）/ICO/WebP（无损 `VP8L` + 纯 Xu RFC 6386 有损 `VP8 ` 与 RFC 9649 `VP8X`/`ALPH`）/BMP/SVG（支持 CSS 裁剪）解码器与光栅化器。
- `media/`（`media.xu`）：支持 HLS/WebVTT 字幕轨的 HTML5 `<audio>`/`<video>`、`canPlayType`、`TimeRanges`、按源隔离、WebAudio DSP 状态以及 `#media/xumbridge` 编解码器报告。
- `wasm/`（`vm.xu`、`simd.xu`、`jit.xu`）：Wasm 2.0 + 定宽 SIMD128（236 条 `0xFD` 指令）校验器、纯 Xu 解释器、AArch64 基线 JIT，以及完整 JS API（`Memory`、支持 `funcref`/`externref` 的多表 `Table`、`Global`、`compileStreaming`/`instantiateStreaming`、可重入宿主调用）。
- `net/`（`net.xu`、`parallel.xu`、`parallel_xuos.xu`、`resilience.xu`、`cache.xu`、`csp.xu`、`woff2.xu`）：纯 Xu TLS 1.3/1.2、HTTP/1.1 分帧 + `PATCH` + HTTP/2、协程并发子资源预取（`parallel.xu`、`parallel_xuos.xu`）、HTTP/HTTPS 代理（`HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY`/`NO_PROXY` + `CONNECT`）、幂等重试退避、有界 RFC-7234 `ETag`/`Last-Modified`/`Cache-Control` 304 缓存、Cookie/CORS/CSP/SSRF 防护、WOFF2→TTF Web 字体解码、gzip/brotli/zstd/deflate 解压，以及按源隔离的 `localStorage`/`IndexedDB` 持久化。
- `style/`（`types.xu`、`css.xu`、`anim.xu`、`layout.xu`、`mathml.xu`）：CSS3/4 层叠（`calc()`/`min()`/`max()`/`clamp()`、`var()`、多级 `@layer`、`@import`、`:has()`/`:is()`/`:where()`/`:state()`、复杂 `@media` 范围查询、`@supports selector(...)`）、CSS 滚动驱动动画（`scroll()`、`view()`、命名时间线、`animation-range`）、视图过渡（`view-transition-name`）、`field-sizing`/`interpolate-size`、BFC/IFC/Flexbox/Grid（`subgrid`/`auto-fit`/`minmax`）/Table 布局、锚点定位（anchor positioning）、层叠上下文合成、`object-fit`/`background-repeat`、CSS 2D/3D 变换与命中测试、MathML Core 二维公式排版（`mathml.xu`），以及零重排内部滚动。
- `js/`（`value.xu`、`parse.xu`、`stdlib.xu`、`canvas.xu`、`webgl.xu`、`webgl2.xu`、`wgsl.xu`、`webgpu.xu`、`webaudio.xu`、`urlpattern.xu`、`vm.xu`、`builtins.xu`、`webapi.xu`、`dnd_a11y.xu`、`async_net.xu`、`gc.xu`、`storage_api.xu`、`worker.xu`、`webrtc.xu`、`websocket.xu`、`bc.xu`、`eval.xu`）：带有同步字节码编译器/VM（`bc.xu`）、对象形状树（`JsShape`）与单态形状/环境内联缓存（`JsBcIc`，支持透明 AST 回退）的 ES2025/2026 VM；严格模式、TDZ、执行预算；ESM 实时绑定/重导出/`import.meta`/动态 `import()`/顶层 `await`/Import Attributes `with { type: 'json' }`/Import Maps；标记-清除 GC 与弱引用 ephemeron；内部槽安全加固；非阻塞异步 `fetch` + `AbortController`/`AbortSignal.timeout`/XHR2/`EventSource`；`URLPattern`、`Document.prototype.startViewTransition`、拖放（`DataTransfer`/`DragEvent`/`FileList`）、异步 `ClipboardItem`、AOM/ARIA 反射、WAAPI（`KeyframeEffect`/`Animation`/`DocumentTimeline`）、现代 `Intl`（`Segmenter`/`PluralRules`/`ListFormat`/`DisplayNames`）、`CookieStore`、Brotli/Zstd `CompressionStream`、真实 `MutationObserver`/`IntersectionObserver`/`ResizeObserver`/`PerformanceObserver`；RGBA Canvas 2D（`Path2D`）+ `OffscreenCanvas` + `ImageBitmap`/`createImageBitmap`；软件 WebGL 1.0/2.0 + GLSL ES 1.00/3.00；软件 WebGPU + WGSL 计算/渲染引擎；WebAudio DSP 节点图；WebCrypto（`HMAC`/`AES-GCM`）；`CacheStorage`/`Cache`；持久化 `IndexedDB`；隔离 JS `Worker`、同源 `SharedWorker` 与 `BroadcastChannel`；WebRTC 1.0 与 WebSocket 协议栈。
- `engine/`（`config.xu`、`ext.xu`、`manifest.xu`、`doc_init.xu`、`health.xu`、`input.xu`、`fonts.xu`、`storage.xu`、`context.xu`、`rpc.xu`、`webview.xu`、`render.xu`、`surface_texture.xu`）：无外壳多端 `WebView` API（`engine_config_mobile`/`tablet`/`headless`/`set_form_factor`），与 `browser/` 共享 `doc_init.xu` 统一 HTML5/CSS/WebFont/脚本/媒体引导管线，提供外部 GPU 表面纹理桥（`surface_texture.xu`）；声明式扩展包（`load_extension_dir`、`set_extension_enabled`、`reload_extension`、`unload_extension`，支持含 `content_scripts`、`net_rules`、`routes` 的 `manifest.json` 及路径穿越校验）；`EngineContext` 多标签会话；原子 TSV Cookie/localStorage/扩展持久化（`storage.xu`）；URL 拦截/请求头策略引擎；`DOC_START`/`DOC_END` 用户脚本与用户样式；按需启用的 `window.horizon.postMessage` 宿主桥；统一触摸/鼠标/滚轮/按键输入；DOM 选择器操作与可观测性（`click_selector`、`fill_selector`、`query_selector_all_json`、`wait_for_selector`、`wait_for_js`、`console_logs_json`、`cookies_json`、`local_storage_json`、`screenshot_png_base64`）；HAR 导出；多上下文/多页面 NDJSON stdio RPC 守护进程（[RPC_PROTOCOL.zh-CN.md](RPC_PROTOCOL.zh-CN.md)）；熔断器（`OK -> DEGRADED -> TRIPPED -> recover()`）；以及单行 JSON 诊断（`diagnostics_json()`）。
- `browser/`（`state.xu`、`theme.xu`、`chrome_layout.xu`、`components.xu`、`command_palette.xu`、`page_shell.xu`、`pages.xu`、`ui.xu`）：多标签浏览器外壳，支持同步 **Obsidian Dark（曜石黑）** / **Warm Titanium Paper Light（宣纸白）** 双主题（[DESIGN.zh-CN.md](DESIGN.zh-CN.md)）、`Cmd/Ctrl+K` 命令面板、Quiet Horizon Capsule 静默胶囊与分层站点/引擎弹窗、DevTools 2.0（实时视口盒模型高亮叠加层、DOM 树缩进与 `[hidden]` 徽章、可点击网络请求详情）、内置 `horizon://` 页面（`home`、`net`、`extensions`、`settings`、`bookmarks`、`history`、`downloads`、`docs`、`html5test` 66/66 已验证）、共享 `BrHttpCache`、原子持久化 `cookies.tsv` 与 `extensions.tsv`（`--profile-dir`）、`--offline` 与 `--user-agent` 对齐、顶层与子资源策略执行、按标签页隔离的 JS 熔断器以及浏览器外壳 UI 渲染。
- `examples/`（`embed_webview.xu`、`headless_audit.xu`、`test_extensions.py`、`rpc_client.py`、`rpc_client.mjs`、`sample_extension/`）：可运行的 WebView 嵌入示例、移动端/策略/宿主桥自动化示例、端到端扩展 CLI/RPC/浏览器外壳测试套件、声明式扩展示例包，以及零依赖 Python 与 Node.js stdio RPC 客户端 SDK。
- `scripts/`（`check_version.py`、`install_xu_sdk.py`、`package.py`）：版本对齐与独立边界检查脚本、SHA-256 校验的 Xu SDK 安装器，以及跨平台分发/macOS `.app` 打包脚本。

## 前置条件

- **Xu 工具链**（`../xu/bin/xu` 或 `PATH` 中的 `xu`，版本锁定在 `xu.xun`；零外部 SDL3 依赖）。

## 快速开始与 CLI 选项

```bash
# 编译原生二进制并查看平台能力
make build
./build/horizon --version
./build/horizon --caps
./build/horizon --smoke

# 启动图形界面（桌面端）或内置 WebRTC 演示页
./build/horizon
./build/horizon horizon://webrtc

# 无头 / 多端 WebView、自动化 CLI 与 Stdio RPC SDK
./build/horizon --headless --viewport-only --mobile --dump-diag-json "data:text/html,<h1>Mobile</h1>"
./build/horizon --headless --viewport-only --block-url "*://tracker.test/*" --dump-diag-json "https://tracker.test/ad"
./build/horizon --headless --viewport-only --wait-selector "#ready" --eval-js "document.title" --dump-dom "data:text/html,<h1 id=ready>OK</h1>"
./build/horizon --headless --viewport-only --dump-har "data:text/html,<h1>Trace</h1>"
./build/horizon --headless --viewport-only --load-extension examples/sample_extension --dump-diag-json "app://ext-demo/index.html"
./build/horizon --serve-stdio   # 多上下文/多页面 NDJSON stdio RPC 服务（见 RPC_PROTOCOL.zh-CN.md）
./build/horizon --headless --viewport-only --tablet --user-agent "CustomApp/1.0" --screenshot build/tablet.png "https://xulang.org/"
./build/horizon --headless --profile-dir /tmp/my-profile horizon://settings

# 示例、测试、静态交叉检查、独立性校验与打包
make example
make audit-example
make ext-test
make rpc-test
make rpc-node-test
make test
make check
make all-targets
make verify-version
make verify-standalone
make xuos-x64 xuos-arm64
make package
make package-macos-app   # 仅在 macOS 上运行
```

## 嵌入 `horizon/engine`

```xu
@main

hplat #"github.com/xulang-org/horizon/platform"
hengine #"github.com/xulang-org/horizon/engine"

fn main() int {
    $fonts := hengine.engine_fonts_load(false) >>> (err) { << 1 }
    hengine.engine_fonts_bind_svg($&fonts)

    $cfg := hengine.engine_config_mobile()
    cfg.enable_host_bridge = true
    $wv := hengine.webview_new(cfg)
    wv.add_net_policy("*://ads.example/*", hengine.ENG_ACT_BLOCK, "", "")
    wv.add_user_script("app://*", "window.horizon.postMessage('boot', 'ok');", hengine.ENG_RUN_DOC_START)
    wv.register_route("app://home", "text/html", "<html><body><h1>Hello Horizon</h1></body></html>")

    _ := wv.navigate("app://home")
    _ := wv.send_touch(hengine.ENG_TOUCH_START, 1, 120, 400)
    _ := wv.send_touch(hengine.ENG_TOUCH_END, 1, 120, 400)
    println(wv.diagnostics_json())
    wv.close()
    << 0
}
```


## 参考文献与致谢

本仓库涉及的学术论文、技术规范与开放标准完整致谢清单见 [REFERENCES.md](REFERENCES.md)（每次正式发布前强制核对并更新）。

## 许可证

本项目采用 [Xu Commercial License 1.0](LICENSE) 商业授权协议（个人学习、非商业与评估用途免费；任何商业、企业、生产环境使用及 AI/ML 训练与数据挖掘均需获取书面商业授权，详见 [xulang.org](https://xulang.org)）。
