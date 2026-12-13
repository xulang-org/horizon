# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Everyday Desktop & Mobile Browsers**: Users seeking a calm, fast, lightweight, content-first browser with familiar classic horizontal ergonomics, distraction-free reading, and synchronized Dark/Light appearance.
- **Developers & Engine Embedders (Secondary / On-Demand)**: Engineers using Horizon's pure-Xu engine, extension manifests, network diagnostics, offline/cache controls, DevTools inspector, headless screenshots, and stdio JSON-RPC automation without leaving technical clutter in everyday chrome.

## Product Purpose

Horizon (观澜) is a standalone, pure-Xu web browser and embeddable multi-platform rendering engine engineered with zero C/C++ dependencies. Success means delivering serene, high-clarity daily browsing where page content takes full visual priority while Horizon's transparent engine capabilities—extension policies, network health, offline mode, keyboard command dispatch, and built-in `horizon://` utilities—stay one quiet action away.

## Positioning

A 100% pure-Xu, zero-C/C++ cross-platform browser and inspectable engine (macOS arm64/x64, Linux x64, Windows x64, XUOS x64/arm64) combining pure-Xu TLS 1.3, CSS3, ES5/ES6 JavaScript, WebAssembly 1.0, WebRTC, declarative extensions, and per-tab circuit-breaker resilience in a single self-contained native binary.

## Operating Context

- **Browser Shell & Desktop Window**: Classic horizontal tab strip, navigation bar, smart omnibox, collapsible bookmarks bar, and floating link preview across desktop (`1440×900` / `1280×800`), compact (`800×600`), tablet (`820×1180`), and mobile (`390×844`) viewports.
- **Built-in `horizon://` Surfaces**: HTML5/CSS3 pages rendered through Horizon's own DOM/CSS engine (`horizon://home`, `settings`, `bookmarks`, `history`, `downloads`, `extensions`, `net`, `docs`, `js`, `wasm`, `webrtc`, `html5test`, Reader Mode, and 403/404/503/network notice pages).
- **Keyboard & Command Workflows**: Platform-adaptive shortcuts (`Cmd` on macOS, `Ctrl` on Windows/Linux/XUOS) via `platform_shortcut()`, plus global `Cmd/Ctrl+K` Command Palette.
- **Native 2D Canvas Chrome + Web Hybrid**: The browser chrome itself renders directly on native 2D canvas primitives (`browser/` + `gfx/`), while all `horizon://` internal pages and web documents render via Horizon's HTML5/CSS3 layout engine (`style/` + `dom/`).

## Capabilities and Constraints

- **Standalone Purity**: Zero imports from `../xuos`; all 6 build targets (`macos-arm64`, `macos-x64`, `linux-x64`, `windows-x64`, `xuos-x64`, `xuos-arm64`) must type-check and build cleanly.
- **Zero Mutable Global Slot Regressions**: Must keep clean Xu compiler global-slot discipline across modules.
- **Bundled Typography & Iconography**: `assets/font.ttf` (Lato), `assets/cjk.ttf` (Source Han Sans CN subset), `assets/mono.ttf` (JetBrains Mono), and `assets/icons.ttf` (`XuIcons Regular v2.0.0`, 370 glyphs).
- **Supported CSS Subset in Pure-Xu Engine**: Supports CSS variables (`var(--*)`), `@media (prefers-color-scheme: dark|light)`, `@media (max-width: ...)`, Flex, Grid, border-radius, box-shadow, pseudo-classes, and animations (`style/css.xu`, `style/layout.xu`).
- **Offline, Extension, Cookie & Profile Persistence**: Profile-scoped atomic TSV/text storage (`horizon_prefs.txt`, `bookmarks.txt`, `history.txt`, `downloads.txt`, `cookies.tsv`, `extensions.tsv`).

## Brand Commitments

- **Name**: Horizon (中文名：观澜).
- **XU Brand Identity Alignment (`VI_MANUAL.md` v2.6.0)**: Cinnabar Red accent (`#E11D48` light / `#FF385C` dark), Obsidian Void dark surfaces (`#0B0A0F` / `#14121C` / `#1B1826`), Warm Titanium Paper light surfaces (`#EFECE6` / `#FAF9F6` / `#FFFFFF`), Swiss 1px hairline grid precision, 4px spacing scale, and bundled `XuIcons Regular v2.0.0`.
- **Dual-Mode Parity**: Both native browser chrome and every `horizon://` internal page must respond coherently to Light and Dark modes.

## Evidence on Hand

- Native bundled assets in `assets/` (`font.ttf`, `cjk.ttf`, `mono.ttf`, `icons.ttf`, `FONT_LICENSE.txt`).
- Working pure-Xu browser UI (`browser/state.xu`, `browser/pages.xu`, `browser/ui.xu`), graphics (`gfx/canvas2d.xu`), platform layer (`platform/`), i18n dictionary (`i18n/i18n.xu`), and extension example (`examples/sample_extension/`).
- Live architecture, protocol, and optimization docs (`ARCHITECTURE.md`, `RPC_PROTOCOL.md`, `README.md`).

## Product Principles

1. **Content-First Serenity**: Maximize page canvas space by default; collapse empty auxiliary bars (`bookmarks_bar_mode=auto`) and suppress permanent diagnostic bottom chrome unless opted in.
2. **Quiet Until Needed**: Surface security, offline, privacy, extension, or JS-guard indicators gracefully only when active or noteworthy; tuck deeper controls into the Site & Engine Popover, Command Palette, and `horizon://` console pages.
3. **Classic Ergonomics, Signature Precision**: Keep familiar horizontal tab and address bar muscle memory while stamping Horizon's "Cinnabar Horizon Line" and Swiss hairline geometry on every state.
4. **Unified Chrome & Page World**: Zero visual seam between native canvas chrome and HTML/CSS `horizon://` pages across Obsidian Dark and Warm Titanium Paper Light themes.
5. **Cross-Platform Honesty**: Every shortcut hint, file path abstraction, and window control adapts truthfully to macOS, Linux, Windows, and XUOS.
