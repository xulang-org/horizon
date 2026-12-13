# Horizon Browser & Web Engine

Standalone pure-Xu web browser and embeddable WebView engine (`github.com/xulang-org/horizon`) with zero external repository dependencies and cross-platform support for **macOS** (`arm64` / `x64`), **Windows** (`x64`), **Linux** (`x64`), and **XUOS** (`xuos-x64` / `xuos-arm64`).

## Features

- **Embeddable `engine` Package**: Chrome-free `WebView` API with isolated cookies/storage/history, virtual `app://` routes, `load_html`/`navigate`/`eval_js`/`tick`/`layout`/`click`, and offscreen software/PNG rendering (`render_to_raster` / `save_screenshot_png`).
- **HTML5 & CSS3 Engine**: Flexbox, CSS Grid, cascades/variables, `@media`/`@supports`/`@container`/`@font-face`, WOFF1/TTF fonts, CJK rendering, animations & transitions.
- **JavaScript & DOM**: ES5/ES6+ VM, `Promise`/`async`/`await`, `fetch`/XHR, `CanvasRenderingContext2D`, WebGL/WASM 1.0 (with AArch64 baseline JIT on macOS arm64), MSE & HTML5 `<audio>`/`<video>`.
- **Networking & WebRTC 1.0**: Pure-Xu TLS 1.3/1.2, HTTP/1.1 keep-alive, gzip/brotli/zstd/deflate, UDP/STUN/ICE, DTLS 1.2 (ECDSA P-256 + AES-128-GCM), SCTP/DCEP `RTCDataChannel`, SRTP/SRTCP media transport, `<canvas>.captureStream` -> `<video>.srcObject`.

## Layered Architecture

Horizon is organized into 13 strictly acyclic Xu packages (`@"github.com/xulang-org/horizon/<pkg>"`), runnable examples, and test suite:

- `core/` (`primitives.xu`, `util.xu`): Shared constants, structs, URL/SOP/color/CSS utilities.
- `i18n/` (`i18n.xu`): UI localization dictionary (`en-US` / `zh-CN` / `ja-JP`).
- `platform/` (`caps.xu`, `desktop.xu`, `framebuffer.xu`, `cancel.xu`, `macos_arm64.xu`, `macos_x64.xu`, `linux.xu`, `windows.xu`, `xuos.xu`, `xuos_abi.xu`): Unified platform capability detection (`PlatformCaps`), native OS windows/input/audio via `#window` + `#audio/stream` (`$hosted`), and self-contained XUOS Ring-3/XuRing ABI (`$xuos`).
- `gfx/` (`canvas2d.xu`): Software 2D rasterizer, gradients, shadows, vector primitives, TTF/CJK typography.
- `dom/` (`dom.xu`): Live DOM tree and selector matching (`querySelector` / `matches`).
- `img/` (`img.xu`): PNG/JPEG/GIF/WebP/BMP/SVG decoder and rasterizer.
- `media/` (`media.xu`): HTML5 `<audio>`/`<video>` & WebAudio player state and honest `#media/xumbridge` codec reporting.
- `wasm/` (`vm.xu`, `jit.xu`): Wasm 1.0 validator, interpreter, and AArch64 baseline JIT.
- `net/` (`net.xu`): Pure-Xu TLS 1.3/1.2, HTTP/1.1 keep-alive, CORS/SSRF/cookie guards, compression, asset/webfont fetching.
- `style/` (`types.xu`, `css.xu`, `anim.xu`, `layout.xu`): CSS3 cascade/variables/media/container, animations, Flexbox/Grid/Float/Table/Block layout.
- `js/` (`value.xu`, `parse.xu`, `stdlib.xu`, `canvas.xu`, `vm.xu`, `builtins.xu`, `webapi.xu`, `eval.xu`, `webrtc.xu`, `websocket.xu`): ES5/ES6+ VM, Web APIs, WebRTC 1.0 & WebSocket stacks.
- `engine/` (`config.xu`, `fonts.xu`, `webview.xu`, `render.xu`): Chrome-free embeddable `WebView` engine API.
- `browser/` (`state.xu`, `pages.xu`, `ui.xu`): Browser shell state, tabs/bookmarks/history, built-in `horizon://` pages, chrome UI & rendering.
- `main.xu`: Native CLI & desktop/XUOS event-loop entrypoint.
- `examples/embed_webview.xu`: Minimal standalone `engine.WebView` embedder example.
- `tests/browser_test.xu`: Full browser & engine verification suite.

## Prerequisites

- **Xu Toolchain** (`../xu/bin/xu` or `xu` in `PATH`).
- **SDL3** runtime library at launch time for interactive desktop GUI windows on macOS, Linux, and Windows (`--smoke`, `--headless`, `--viewport-only`, `--screenshot`, `--caps`, and `--version` work without opening a window).

## Quick Start

```bash
# Build native binary for this machine and launch Horizon
make build
./build/horizon
./build/horizon --version
./build/horizon --caps

# Open a specific page or built-in Horizon page
./build/horizon horizon://webrtc
./build/horizon https://xulang.org/

# Headless smoke test, full browser screenshot, or chrome-free WebView screenshot
./build/horizon --smoke
./build/horizon --headless --screenshot out.png horizon://webrtc
./build/horizon --headless --viewport-only --screenshot viewport.png "data:text/html,<h1>Hello</h1>"

# Run full test suite or embeddable WebView example
make test
make example

# Typecheck and cross-compile all 6 targets (macOS arm64/x64, Linux x64, Windows x64, XUOS x64/arm64)
make check
make all-targets
```

## Embedding `horizon/engine`

```xu
@main

hplat #"github.com/xulang-org/horizon/platform"
hengine #"github.com/xulang-org/horizon/engine"

fn main() int {
    $fonts := hengine.engine_fonts_load(false) >>> (err) { << 1 }
    hengine.engine_fonts_bind_svg($&fonts)
    $wv := hengine.webview_new(hengine.engine_config_default())
    _ := wv.navigate("data:text/html,<h1>Hello Horizon</h1>")
    _ := wv.save_screenshot_png(&"out.png", &fonts.fstack, $&fonts.fatlas, &fonts.mfstack, $&fonts.matlas)
    wv.close()
    << 0
}
```
