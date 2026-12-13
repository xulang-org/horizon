# Horizon Browser

Standalone pure-Xu web browser with cross-platform support for **macOS** (`arm64` / `x64`), **Windows** (`x64`), **Linux** (`x64`), and **XUOS** (`xuos-x64`).

## Features

- **HTML5 & CSS3 Engine**: Flexbox, CSS Grid, cascades/variables, `@media`/`@supports`/`@container`/`@font-face`, WOFF1/TTF fonts, CJK rendering, animations & transitions.
- **JavaScript & DOM**: ES5/ES6+ VM, `Promise`/`async`/`await`, `fetch`/XHR, `CanvasRenderingContext2D`, WebGL/WASM 1.0 (with AArch64 baseline JIT on macOS arm64), MSE & HTML5 `<audio>`/`<video>`.
- **Networking & WebRTC 1.0**: Pure-Xu TLS 1.3/1.2, HTTP/1.1 keep-alive, gzip/brotli/zstd/deflate, UDP/STUN/ICE, DTLS 1.2 (ECDSA P-256 + AES-128-GCM), SCTP/DCEP `RTCDataChannel`, SRTP/SRTCP media transport, `<canvas>.captureStream` -> `<video>.srcObject`.
## Platform Backends & Layered Architecture

Horizon is organized into 12 strictly acyclic Xu packages (`@"github.com/xulang-org/horizon/<pkg>"`) plus root entrypoint and test suite:

- `core/` (`primitives.xu`, `util.xu`): Shared constants, structs, HTML/URL/color/CSS utilities.
- `i18n/` (`i18n.xu`): UI localization dictionary (`en-US` / `zh-CN` / `ja-JP`).
- `platform/` (`desktop.xu`, `framebuffer.xu`, `cancel.xu`, `macos_arm64.xu`, `macos_x64.xu`, `linux.xu`, `windows.xu`, `xuos.xu`): Native OS windows/input/audio via `#window` + `#audio/stream` (`$hosted`) and zero-copy `/dev/fb0` & XURing IPC (`$xuos`).
- `gfx/` (`canvas2d.xu`): Software 2D rasterizer, gradients, shadows, vector primitives, TTF/CJK typography.
- `dom/` (`dom.xu`): Live DOM tree and selector matching (`querySelector` / `matches`).
- `img/` (`img.xu`): PNG/JPEG/GIF/WebP/BMP/SVG decoder and rasterizer.
- `media/` (`media.xu`): HTML5 `<audio>`/`<video>` & WebAudio player state.
- `wasm/` (`vm.xu`, `jit.xu`): Wasm 1.0 interpreter and AArch64 baseline JIT.
- `net/` (`net.xu`): Pure-Xu TLS 1.3/1.2, HTTP/1.1 keep-alive, compression, cookies, asset/webfont fetching.
- `style/` (`types.xu`, `css.xu`, `anim.xu`, `layout.xu`): CSS3 cascade/variables/media/container, animations, Flexbox/Grid/Float/Table/Block layout.
- `js/` (`value.xu`, `parse.xu`, `stdlib.xu`, `canvas.xu`, `vm.xu`, `builtins.xu`, `webapi.xu`, `eval.xu`, `webrtc.xu`): ES5/ES6+ VM, Web APIs, WebRTC 1.0 stack.
- `browser/` (`state.xu`, `pages.xu`, `ui.xu`): Browser state, tabs/bookmarks/history, built-in `horizon://` pages, chrome UI & rendering.
- `main.xu`: Native CLI & desktop/XUOS event-loop entrypoint.
- `tests/browser_test.xu`: Full browser verification test suite.

## Prerequisites

- **Xu Toolchain** (`../xu/bin/xu` or `xu` in `PATH`).
- **SDL3** runtime library at launch time for interactive desktop GUI windows on macOS, Linux, and Windows (`--smoke`, `--headless`, and `--screenshot` work without opening a window).

## Quick Start

```bash
# Build native binary for this machine and launch Horizon
make build
./build/horizon

# Open a specific page or built-in Horizon page
./build/horizon horizon://webrtc
./build/horizon https://xulang.org/

# Headless smoke test or PNG screenshot
./build/horizon --smoke
./build/horizon --headless --screenshot out.png horizon://webrtc

# Run full browser test suite (HTML/CSS/JS/WASM/Media/WebRTC)
make test

# Typecheck and cross-compile all 5 platforms
make check
make all-targets
```
