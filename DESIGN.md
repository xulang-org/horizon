# Horizon Design System ("观澜 · 曜石宣纸")

Horizon balances everyday content-first serenity with a complete pure-Xu browser engine and developer runtime. Technical and diagnostic power stays tucked cleanly behind the Quiet Horizon Capsule, `Cmd/Ctrl+K` Command Palette, grouped More Actions menu, and dedicated `horizon://` workspaces.

## 1. Visual Identity & Dual-Mode Tokens

Chrome surfaces (`browser/theme.xu` via `br_theme_resolve`), built-in `horizon://` pages (`browser/page_shell.xu` via `hz_page_base_css`), and JS/Wasm engine labs & inspectors (`core/theme_css.xu` via `hz_design_tokens_css` + `hz_lab_page_css`) share exact hex parity across `:root` and `@media (prefers-color-scheme: light)`:

| Semantic Token | CSS Variable | Obsidian Dark | Warm Titanium Paper Light | Purpose |
|---|---|---|---|---|
| Frame | `--hz-frame` | `#0B0A0F` | `#EFECE6` | Tab strip, rail chrome background |
| Surface | `--hz-surface` | `#14121C` | `#FAF9F6` | Toolbar, page canvas, active tab fill |
| Elevated | `--hz-elevated` | `#1B1826` | `#FFFFFF` | Floating menus, popovers, cards, Start input |
| Subtle | `--hz-subtle` | `#221F30` | `#F3F0EA` | Resting pills, table headers, zoom chip |
| Hover | `--hz-hover` | `#2A263A` | `#E8E4DC` | Interactive hover states |
| Hairline Border | `--hz-border` | `#2A2738` | `#E3DFD7` | Swiss 1px structural dividers & card strokes |
| Strong Border | `--hz-border-strong` | `#3D3852` | `#CFC9BD` | Popover outlines, focused input rings |
| Ink Primary | `--hz-ink` | `#F4F3F8` | `#14121B` | Primary labels, headings, focused URL |
| Ink Secondary | `--hz-ink-2` | `#9C97AD` | `#5B566B` | URL path segments, subtitles, inactive tabs |
| Ink Muted | `--hz-muted` | `#8E88A3` | `#666178` | URL scheme, metadata, WCAG AA captions |
| Brand Accent | `--hz-brand` | `#FF385C` | `#E11D48` | Horizon Line (`2px`), primary CTAs, active rings |
| Brand Soft | `--hz-brand-soft` | `#381420` | `#FFF1F2` | Active sidebar link & active preference pill fill |
| Semantic OK | `--hz-ok` | `#10B981` | `#059669` | Verified TLS, reader mode, healthy status |
| Semantic Warn | `--hz-warn` | `#F59E0B` | `#D97706` | Offline mode badge, insecure HTTP, bookmarks star |
| Semantic Info | `--hz-info` | `#38BDF8` | `#0284C7` | Links, extension count capsule |
| Semantic Private | — | `#A855F7` | `#7C3AED` | Private tab & capsule tint (`#120E1D` / `#F3EFFA` frame) |
| Semantic Danger | `--hz-danger` | `#FB7185` | `#E11D48` | Circuit-breaker Guard state & close hover |

## 2. Typography, Spacing & Craft Discipline

- **Font Stack**: Bundled Lato (UI & prose), Source Han Sans CN (CJK), JetBrains Mono (`mono.ttf` for URL schemes/paths, DevTools telemetry, `<pre>`/`<code>`), and `icons.ttf` (`XuIcons Regular v2.0.0` vector glyphs).
- **Spacing & Radii**: 4px base rhythm with 1px Swiss hairlines separating structural chrome; restrained corner radii (`4px` badges, `6px` toolbar buttons/menu items, `8px` omnibox/inputs, `10px` panels/popovers, `12px` Command Palette/dialogs).
- **Content-First Craft**:
  - Zero decorative heavy left/right border strips (`border-left: 4px`), zero eyebrow kickers above headlines, zero gradient text, and zero uniform filler card grids.
  - Numeric metrics, zoom percentages, and request tables use tabular numerals (`tabular-nums`).

## 3. Chrome Topology & Surfaces

Implemented across decoupled modules in `browser/`:

1. **Chrome Geometry (`browser/chrome_layout.xu`)**:
   - **Tab Strip (`38px`)**: Horizon Brand Line (`2px` top edge on active tab), close glyph shown calmly on active/hovered tabs, pinned tab compact dots, OS-aware window controls.
   - **Navigation & Omnibox (`36px`)**: Back/Forward/Reload/Home, adaptive Omnibox (`theme.xu`), Command Palette launcher (`Q`, `Cmd/Ctrl+K`), grouped More Actions menu (`...`).
   - **Smart Bookmarks Bar (`24px`)**: `HZ_BM_MODE_AUTO` (collapses when `user_bms` is empty so content gets full height), `ALWAYS`, or `NEVER` (`Cmd/Ctrl+Shift+B` or `horizon://settings`).
   - **Quiet Bottom**: Bottom status bar defaults to hidden (`show_status_bar = false`), replaced on link hover by a minimal bottom-left floating link pill (`ui_draw_hover_link_pill` in `browser/components.xu`).
2. **Quiet Horizon Capsule (`br_capsule_state`)**:
   - Calm `24px` icon-only badge during normal browsing; dynamically expands only when surfaceable status is active (`Offline` `64px`, `Guard` `62px`, `Private` `64px`, or active extension count `40px` on non-internal pages).
   - Clicking opens the **Layered Site & Engine Popover** (Layer 1: Connection, Clear Cookies, Zoom `-/100%/+`, Copy URL, Reader Mode; Engine Footer: Extensions, Network, Offline toggle, and contextual Recover Tab JS when tripped).
3. **Command Palette (`browser/command_palette.xu`)**:
   - Invoked via `Cmd/Ctrl+K`, `Cmd/Ctrl+Shift+P`, toolbar launcher, or More Actions menu; filters browser actions, open tabs, `horizon://` pages, and saved bookmarks from a single keyboard-navigable overlay (`Up`/`Down`/`Enter`/`Esc`), with locale-aware display labels (`en-US`, `zh-CN`, `ja-JP`) and English keyword matching in every locale.
4. **Unified `horizon://` Page Shells & Multi-Locale Support (`browser/page_shell.xu`, `core/theme_css.xu`, `i18n/i18n.xu`)**:
   - **Start Shell (`hz_render_start_shell`)**: Centered `horizon://home` Start Page with `?q=` web/URL search bar, pinned destinations, and subtle session/utility footer.
   - **App Shell (`hz_render_app_shell`)**: `196px` localized navigation rail + typographic header + main workspace for `settings`, `extensions`, `net`, `bookmarks`, `history`, `downloads`, `docs`, `html5test`, and `webrtc`. Collapses cleanly into a wrapped top bar below `780px` (`@media (max-width: 780px)`).
   - **Lab CSS (`hz_lab_page_css`)**: Standalone acyclic dual-mode styles in `core/theme_css.xu` powering `horizon://js`, `horizon://wasm`, and `.wasm` binary inspector pages without violating the package DAG.
   - **Notice & Reader Shells (`hz_render_notice_shell`, `hz_render_reader_shell`)**: Consistent dual-mode surfaces for `403`/`404`/`502`/`503` notices and focused reading mode (`Cmd/Ctrl+Shift+E`).
   - **Localization (`--locale`, `horizon://settings?locale=`)**: Supports persisted `en-US`, `zh-CN`, and `ja-JP` UI/page switching via `platform_host_locale_get/set`.
