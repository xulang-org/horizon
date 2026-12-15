# Horizon 视觉设计体系（“观澜 · 曜石宣纸”）

Horizon 在日常内容优先的静谧浏览体验与完备的纯 Xu 浏览器引擎及开发者运行时之间取得平衡。技术与诊断能力均被干净地收纳在 Quiet Horizon Capsule 静默胶囊、`Cmd/Ctrl+K` 命令面板、分组式“更多操作”菜单以及专用 `horizon://` 工作区之后。

## 1. 视觉标识与双模 Token

浏览器外壳表面（`browser/theme.xu` 中的 `br_theme_resolve`）、内置 `horizon://` 页面（`browser/page_shell.xu` 中的 `hz_page_base_css`）以及 JS/Wasm 引擎实验室与检查器（`core/theme_css.xu` 中的 `hz_design_tokens_css` + `hz_lab_page_css`）在 `:root` 与 `@media (prefers-color-scheme: light)` 之间共享精确一致的十六进制色值：

| 语义 Token | CSS 变量 | Obsidian Dark（曜石黑） | Warm Titanium Paper Light（宣纸白） | 用途 |
|---|---|---|---|---|
| Frame | `--hz-frame` | `#0B0A0F` | `#EFECE6` | 标签栏、导轨外壳背景 |
| Surface | `--hz-surface` | `#14121C` | `#FAF9F6` | 工具栏、页面画布、当前标签填充 |
| Elevated | `--hz-elevated` | `#1B1826` | `#FFFFFF` | 浮动菜单、弹窗、卡片、起始页输入框 |
| Subtle | `--hz-subtle` | `#221F30` | `#F3F0EA` | 静息态胶囊、表头、缩放微件 |
| Hover | `--hz-hover` | `#2A263A` | `#E8E4DC` | 交互悬停态 |
| Hairline Border | `--hz-border` | `#2A2738` | `#E3DFD7` | 瑞士 1px 结构分隔线与卡片描边 |
| Strong Border | `--hz-border-strong` | `#3D3852` | `#CFC9BD` | 弹窗外框、聚焦输入框描边 |
| Ink Primary | `--hz-ink` | `#F4F3F8` | `#14121B` | 主文本标签、标题、聚焦 URL |
| Ink Secondary | `--hz-ink-2` | `#9C97AD` | `#5B566B` | URL 路径段、副标题、非活动标签 |
| Ink Muted | `--hz-muted` | `#8E88A3` | `#666178` | URL 协议头、元信息、WCAG AA 辅助说明 |
| Brand Accent | `--hz-brand` | `#FF385C` | `#E11D48` | Horizon 品牌线（`2px`）、主操作按钮、激活边框 |
| Brand Soft | `--hz-brand-soft` | `#381420` | `#FFF1F2` | 侧边栏当前项与激活偏好胶囊填充 |
| Semantic OK | `--hz-ok` | `#10B981` | `#059669` | 已验证 TLS、阅读模式、健康状态 |
| Semantic Warn | `--hz-warn` | `#F59E0B` | `#D97706` | 离线模式徽标、非安全 HTTP、书签星标 |
| Semantic Info | `--hz-info` | `#38BDF8` | `#0284C7` | 链接、扩展数量胶囊 |
| Semantic Private | — | `#A855F7` | `#7C3AED` | 隐私标签页与胶囊着色（`#120E1D` / `#F3EFFA` 框架底色） |
| Semantic Danger | `--hz-danger` | `#FB7185` | `#E11D48` | 熔断器 Guard 状态与关闭悬停高亮 |

## 2. 字体排印、间距与工艺规范

- **字体栈**：内置 Lato（UI 与正文）、思源黑体 CN（CJK）、JetBrains Mono（`mono.ttf` 用于 URL 协议/路径、DevTools 遥测、`<pre>`/`<code>`）以及 `icons.ttf`（`XuIcons Regular v2.0.0` 矢量字形）。
- **间距与圆角**：以 4px 为基本节奏，采用 1px 瑞士细线分隔结构外壳；克制的圆角规范（徽标 `4px`、工具栏按钮/菜单项 `6px`、地址栏/输入框 `8px`、面板/弹窗 `10px`、命令面板/对话框 `12px`）。
- **内容优先工艺准则**：
  - 禁止装饰性的粗左右边框条（`border-left: 4px`）、禁止标题上方的眉标（eyebrow kicker）、禁止渐变文字、禁止千篇一律的填充卡片网格。
  - 数值指标、缩放百分比与请求表均采用等宽数字（`tabular-nums`）。

## 3. 外壳拓扑与界面表面

通过 `browser/` 下的解耦模块协同实现：

1. **外壳几何（`browser/chrome_layout.xu`）**：
   - **标签栏（`38px`）**：Horizon 品牌线（活动标签顶部 `2px` 边线）、仅在活动/悬停标签上静默显示的关闭图标、固定标签页紧凑圆点、随操作系统自适应的窗口控制按钮。
   - **导航与地址栏（`36px`）**：后退/前进/刷新/主页、自适应地址栏（`theme.xu`）、命令面板启动器（`Q`、`Cmd/Ctrl+K`）、分组式“更多操作”菜单（`...`）。
   - **智能书签栏（`24px`）**：支持 `HZ_BM_MODE_AUTO`（当 `user_bms` 为空时自动折叠以留出完整内容高度）、`ALWAYS` 或 `NEVER`（`Cmd/Ctrl+Shift+B` 或 `horizon://settings`）。
   - **静默底部**：底部状态栏默认隐藏（`show_status_bar = false`），仅在悬停链接时于左下角呈现极简浮动链接胶囊（`browser/components.xu` 中的 `ui_draw_hover_link_pill`）。
2. **Quiet Horizon Capsule 静默胶囊（`br_capsule_state`）**：
   - 普通浏览时保持沉静的 `24px` 纯图标徽标；仅当存在可展示状态时动态展开（`Offline` `64px`、`Guard` `62px`、`Private` `64px`，或在非内置页面存在活跃扩展计数时展开为 `40px`）。
   - 点击弹出**分层站点与引擎弹窗**（第 1 层：连接状态、清除 Cookie、缩放 `-/100%/+`、复制 URL、阅读模式；引擎页脚：扩展管理、网络诊断、离线切换以及熔断触发时的“恢复标签页 JS”入口）。
3. **命令面板（`browser/command_palette.xu`）**：
   - 可通过 `Cmd/Ctrl+K`、`Cmd/Ctrl+Shift+P`、工具栏启动器或“更多操作”菜单呼出；在单一键盘可导航浮层中过滤浏览器操作、已打开标签页、`horizon://` 页面与已保存书签（`Up`/`Down`/`Enter`/`Esc`），并支持多语言显示标签（`en-US`、`zh-CN`、`ja-JP`）及全语言下的英文关键词匹配。
4. **统一 `horizon://` 页面外壳与多语言支持（`browser/page_shell.xu`、`core/theme_css.xu`、`i18n/i18n.xu`）**：
   - **起始页外壳（`hz_render_start_shell`）**：居中的 `horizon://home` 起始页，提供 `?q=` 网页/URL 搜索栏、固定常用入口与克制的会话/工具页脚。
   - **应用外壳（`hz_render_app_shell`）**：`196px` 本地化导航侧栏 + 排版页头 + 主工作区，覆盖 `settings`、`extensions`、`net`、`bookmarks`、`history`、`downloads`、`docs`、`html5test` 与 `webrtc`。视口宽度低于 `780px` 时自动折叠为顶部换行导航栏（`@media (max-width: 780px)`）。
   - **实验室 CSS（`hz_lab_page_css`）**：位于 `core/theme_css.xu` 的独立无环双模样式，在不破坏包依赖 DAG 的前提下驱动 `horizon://js`、`horizon://wasm` 与 `.wasm` 二进制检查页。
   - **提示与阅读外壳（`hz_render_notice_shell`、`hz_render_reader_shell`）**：为 `403`/`404`/`502`/`503` 错误提示与专注阅读模式（`Cmd/Ctrl+Shift+E`）提供一致的双模页面。
   - **本地化（`--locale`、`horizon://settings?locale=`）**：通过 `platform_host_locale_get/set` 支持持久化 `en-US`、`zh-CN` 与 `ja-JP` UI/页面语言切换。
