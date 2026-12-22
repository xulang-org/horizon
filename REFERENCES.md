# References & Acknowledgments

> **Maintenance Rule**: This file is audited and updated before every release (and whenever new algorithms, papers, protocols, or technical standards are introduced).

**Horizon** (`github.com/xulang-org/horizon`) implements a pure-Xu web browser and embeddable WebView engine guided by the following academic papers and open web/networking standards.

## Web Platform, HTML, CSS & JavaScript

- **HTML, DOM, URL & Fetch Living Standards**: WHATWG [*HTML Living Standard*](https://html.spec.whatwg.org/) (incl. the HTML5 Adoption Agency Algorithm in `dom/dom.xu`, `<iframe>` browsing contexts, `<script type="importmap">`, `Path2D`, and `SharedWorker`), [*DOM Standard*](https://dom.spec.whatwg.org/), [*URL Standard*](https://url.spec.whatwg.org/), and [*Fetch Standard*](https://fetch.spec.whatwg.org/) — `dom/`, `core/`, `net/`, `style/layout.xu`, `js/canvas.xu`, `js/eval.xu`, `js/worker.xu`.
- **CSS Specifications**: W3C [*CSS Box Model*](https://www.w3.org/TR/css-box-3/), [*Cascading and Inheritance*](https://www.w3.org/TR/css-cascade-5/), [*Flexible Box Layout*](https://www.w3.org/TR/css-flexbox-1/), [*Grid Layout*](https://www.w3.org/TR/css-grid-1/), [*Selectors*](https://www.w3.org/TR/selectors-4/), [*Custom Properties*](https://www.w3.org/TR/css-variables-1/), and [*CSS Transforms Module Level 2*](https://www.w3.org/TR/css-transforms-2/) — `style/`, `engine/`, `core/theme_css.xu`.
- **UI Events & Input Events**: W3C [*UI Events*](https://www.w3.org/TR/uievents/) (`CompositionEvent`, IME composition lifecycle) and [*Input Events Level 2*](https://www.w3.org/TR/input-events-2/) (cancelable `beforeinput`, rich `contenteditable` editing) — `js/webapi.xu`, `js/eval.xu`, `engine/webview.xu`, `browser/ui.xu`.
- **ECMAScript & WebCrypto**: Ecma International [*ECMA-262 (ECMAScript)*](https://tc39.es/ecma262/); W3C [*Web Cryptography API*](https://www.w3.org/TR/WebCryptoAPI/) — `js/`, `js/webapi.xu`.

## Graphics, Compositing, Fonts & Images

- **Porter–Duff Compositing**: Thomas K. Porter & Tom Duff (SIGGRAPH 1984), [*Compositing Digital Images*](https://doi.org/10.1145/800031.808606) — `gfx/canvas2d.xu`.
- **WebFonts & Image Codecs**: W3C [*WOFF File Format 2.0*](https://www.w3.org/TR/WOFF2/) and IETF [*RFC 7932 (Brotli)*](https://www.rfc-editor.org/rfc/rfc7932) (`net/woff2.xu`); IETF [*RFC 2083 (PNG)*](https://www.rfc-editor.org/rfc/rfc2083), ITU-T T.81 (JPEG), IETF [*RFC 9649 (WebP)*](https://www.rfc-editor.org/rfc/rfc9649), and W3C [*SVG 2*](https://www.w3.org/TR/SVG2/) — `img/`, `gfx/`.
- **Text Encoding & Unicode**: IETF [*RFC 3629 (UTF-8)*](https://www.rfc-editor.org/rfc/rfc3629), Unicode [*UAX #9 (Bidirectional Algorithm)*](https://www.unicode.org/reports/tr9/) (`core/util.xu`, `dom/dom.xu`, `style/layout.xu`), and [*UAX #14 (Line Breaking Algorithm)*](https://www.unicode.org/reports/tr14/) — `core/encoding.xu`, `gfx/`.

## Networking, Caching, Security & Real-Time Media

- **HTTP Semantics, Caching & HTTP/2**: IETF [*RFC 9110 (HTTP Semantics)*](https://www.rfc-editor.org/rfc/rfc9110), [*RFC 9111 (HTTP Caching)*](https://www.rfc-editor.org/rfc/rfc9111) / [*RFC 7234*](https://www.rfc-editor.org/rfc/rfc7234) (`net/cache.xu`), and [*RFC 9113 (HTTP/2)*](https://www.rfc-editor.org/rfc/rfc9113) — `net/`.
- **TLS 1.3 & WebSocket**: IETF [*RFC 8446 (TLS 1.3)*](https://www.rfc-editor.org/rfc/rfc8446) and [*RFC 6455 (WebSocket)*](https://www.rfc-editor.org/rfc/rfc6455) — `net/`.
- **WebRTC Data Channels**: IETF [*RFC 6347 (DTLS 1.2)*](https://www.rfc-editor.org/rfc/rfc6347), [*RFC 5288*](https://www.rfc-editor.org/rfc/rfc5288), [*RFC 5764*](https://www.rfc-editor.org/rfc/rfc5764), [*RFC 7627*](https://www.rfc-editor.org/rfc/rfc7627), [*RFC 4960 (SCTP)*](https://www.rfc-editor.org/rfc/rfc4960), and [*RFC 8832 (DCEP)*](https://www.rfc-editor.org/rfc/rfc8832) — `js/webrtc.xu`.
- **Subresource Integrity**: W3C [*Subresource Integrity (SRI)*](https://www.w3.org/TR/SRI/) — `net/csp.xu`, `engine/doc_init.xu`, `engine/webview.xu`, `browser/pages.xu`, `js/webapi.xu`, `js/async_net.xu`.

## Automation & Remote Debugging Protocols

- **WebDriver BiDi & Chrome DevTools Protocol**: W3C [*WebDriver BiDi*](https://www.w3.org/TR/webdriver-bidi/) and [*Chrome DevTools Protocol (CDP)*](https://chromedevtools.github.io/devtools-protocol/) — `engine/rpc.xu`.
