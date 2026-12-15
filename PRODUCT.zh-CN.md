# 产品定位与多端规范

<!-- impeccable:product-schema 1 -->

## 运行平台

web

## 目标用户

- **日常桌面端与移动端浏览器用户**：追求宁静、快速、轻量、以内容为先的浏览体验，拥有熟悉的经典横向交互手感、无干扰阅读模式以及同步的深色/浅色外观。
- **开发者与引擎集成方（次级 / 按需触发）**：使用 Horizon 纯 Xu 引擎、扩展清单、网络诊断、离线/缓存控制、DevTools 检查器、无头截图以及 stdio JSON-RPC 自动化的工程师，同时确保技术复杂度不会干扰日常浏览器界面。

## 产品目标

Horizon（观澜）是一款独立、零 C/C++ 依赖的纯 Xu 网页浏览器与可嵌入多端渲染引擎。其成功标准在于提供清澄、高可读性的日常浏览体验，让页面内容始终占据绝对视觉中心，同时将 Horizon 透明的引擎能力——扩展策略、网络健康度、离线模式、键盘命令调度与内置 `horizon://` 工具集——安放在一步轻触即可触达的静默交互之后。

## 产品定位

100% 纯 Xu 实现、零 C/C++ 依赖的跨平台浏览器与可检视引擎（macOS arm64/x64、Linux x64、Windows x64、XUOS x64/arm64），在单一自包含原生二进制中集成了纯 Xu TLS 1.3、CSS3、ES5/ES6 JavaScript、WebAssembly 1.0、WebRTC、声明式扩展以及按标签页隔离的熔断弹性机制。

## 运行上下文

- **浏览器外壳与桌面窗口**：横跨桌面（`1440×900` / `1280×800`）、紧凑窗口（`800×600`）、平板（`820×1180`）与手机（`390×844`）视口的经典横向标签栏、导航栏、智能地址栏（Omnibox）、可折叠书签栏与浮动链接预览。
- **内置 `horizon://` 界面**：完全经由 Horizon 自身 DOM/CSS 引擎渲染的 HTML5/CSS3 页面（`horizon://home`、`settings`、`bookmarks`、`history`、`downloads`、`extensions`、`net`、`docs`、`js`、`wasm`、`webrtc`、`html5test`、阅读模式以及 403/404/503/网络异常提示页）。
- **键盘与命令工作流**：通过 `platform_shortcut()` 实现平台自适应快捷键（macOS 为 `Cmd`，Windows/Linux/XUOS 为 `Ctrl`），并配备全局 `Cmd/Ctrl+K` 命令面板。
- **原生 2D 画布外壳 + Web 混合架构**：浏览器外壳本身直接绘制在原生 2D 画布图元之上（`browser/` + `gfx/`），而所有 `horizon://` 内置页面与外部网页文档均由 Horizon 的 HTML5/CSS3 排版引擎（`style/` + `dom/`）渲染。

## 能力与约束

- **独立纯净性**：零导入 `../xuos`；全部 6 个构建目标（`macos-arm64`、`macos-x64`、`linux-x64`、`windows-x64`、`xuos-x64`、`xuos-arm64`）必须通过类型检查并干净编译。
- **零可变全局槽回归**：各模块之间必须严格遵守 Xu 编译器的全局槽规范。
- **内置字体与图标库**：`assets/font.ttf`（Lato）、`assets/cjk.ttf`（思源黑体 CN 子集）、`assets/mono.ttf`（JetBrains Mono）以及 `assets/icons.ttf`（`XuIcons Regular v2.0.0`，370 个图标字形）。
- **纯 Xu 引擎支持的 CSS 子集**：支持 CSS 变量（`var(--*)`）、`@media (prefers-color-scheme: dark|light)`、`@media (max-width: ...)`、Flex、Grid、`border-radius`、`box-shadow`、伪类及动画（`style/css.xu`、`style/layout.xu`）。
- **离线、扩展、Cookie 与配置文件持久化**：按配置文件作用域隔离的原子 TSV/文本存储（`horizon_prefs.txt`、`bookmarks.txt`、`history.txt`、`downloads.txt`、`cookies.tsv`、`extensions.tsv`）。

## 品牌承诺

- **名称**：Horizon（中文名：观澜）。
- **XU 品牌视觉对齐（`VI_MANUAL.md` v2.6.0）**：朱砂红强调色（浅色 `#E11D48` / 深色 `#FF385C`）、曜石黑（Obsidian Void）深色表面（`#0B0A0F` / `#14121C` / `#1B1826`）、暖钛宣纸（Warm Titanium Paper）浅色表面（`#EFECE6` / `#FAF9F6` / `#FFFFFF`）、瑞士 1px 细线网格精度、4px 间距基准以及内置 `XuIcons Regular v2.0.0`。
- **双模一致性**：原生浏览器外壳与每一张 `horizon://` 内置页面均需对浅色与深色模式作出协调一致的响应。

## 现有依据

- `assets/` 中的原生打包资源（`font.ttf`、`cjk.ttf`、`mono.ttf`、`icons.ttf`、`FONT_LICENSE.txt`）。
- 可运行的纯 Xu 浏览器 UI（`browser/state.xu`、`browser/pages.xu`、`browser/ui.xu`）、图形层（`gfx/canvas2d.xu`）、平台层（`platform/`）、国际化词典（`i18n/i18n.xu`）以及扩展示例（`examples/sample_extension/`）。
- 现行架构、协议与优化文档（`ARCHITECTURE.md`、`RPC_PROTOCOL.md`、`README.md`）。

## 产品原则

1. **内容优先的静谧感**：默认最大化页面画布空间；自动收起空白辅助栏（`bookmarks_bar_mode=auto`），除非用户主动开启，否则隐藏常驻的底部诊断栏。
2. **按需显现的克制力**：仅在安全、离线、隐私、扩展或 JS 守卫状态处于激活或值得注意时优雅展示指示器；将深层控制收纳进站点与引擎弹窗、命令面板及 `horizon://` 控制台页面。
3. **经典手感，精准印记**：保留用户熟悉的横向标签页与地址栏肌肉记忆，同时在每个界面状态上烙印 Horizon 的“朱砂地平线（Cinnabar Horizon Line）”与瑞士细线几何感。
4. **外壳与页面的视觉统一**：在曜石黑与宣纸白双主题下，消除原生画布外壳与 HTML/CSS `horizon://` 页面之间的视觉接缝。
5. **跨平台诚实适配**：每一处快捷键提示、文件路径抽象与窗口控制按钮均如实适配 macOS、Linux、Windows 与 XUOS。
