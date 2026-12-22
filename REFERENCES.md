# References & Acknowledgments

> **Maintenance Rule**: This file is audited and updated before every release (and whenever new algorithms, papers, protocols, or technical standards are introduced).

**Horizon** (`github.com/xulang-org/horizon`) implements a pure-Xu web browser and embeddable WebView engine guided by the following academic papers and open web/networking standards.

## Web Platform, HTML, CSS & JavaScript

- **HTML, DOM, URL & Fetch Living Standards**: WHATWG [*HTML Living Standard*](https://html.spec.whatwg.org/) (incl. the HTML5 Adoption Agency Algorithm in `dom/dom.xu`, `<iframe>` browsing contexts, `<script type="importmap">`, `Path2D`, and `SharedWorker`), [*DOM Standard*](https://dom.spec.whatwg.org/), [*URL Standard*](https://url.spec.whatwg.org/), and [*Fetch Standard*](https://fetch.spec.whatwg.org/) — `dom/`, `core/`, `net/`, `style/layout.xu`, `js/canvas.xu`, `js/eval.xu`, `js/worker.xu`.
- **CSS Specifications**: W3C [*CSS Box Model*](https://www.w3.org/TR/css-box-3/), [*Cascading and Inheritance*](https://www.w3.org/TR/css-cascade-5/), [*Flexible Box Layout*](https://www.w3.org/TR/css-flexbox-1/), [*Grid Layout*](https://www.w3.org/TR/css-grid-1/), [*Selectors*](https://www.w3.org/TR/selectors-4/), [*Custom Properties*](https://www.w3.org/TR/css-variables-1/), and [*CSS Transforms Module Level 2*](https://www.w3.org/TR/css-transforms-2/) — `style/`, `engine/`, `core/theme_css.xu`.
- **UI Events & Input Events**: W3C [*UI Events*](https://www.w3.org/TR/uievents/) (`CompositionEvent`, IME composition lifecycle) and [*Input Events Level 2*](https://www.w3.org/TR/input-events-2/) (cancelable `beforeinput`, rich `contenteditable` editing) — `js/webapi.xu`, `js/eval.xu`, `engine/webview.xu`, `browser/ui.xu`.
- **Accessibility, MathML, Animations & Clipboard**: W3C [*WAI-ARIA 1.2*](https://www.w3.org/TR/wai-aria-1.2/), [*Accessible Name and Description Computation 1.2*](https://www.w3.org/TR/accname-1.2/), and [*HTML Accessibility API Mappings 1.0*](https://www.w3.org/TR/html-aam-1.0/) (`dom/dom.xu`, `js/dnd_a11y.xu`, `engine/webview.xu`, `engine/rpc.xu`); W3C [*MathML Core*](https://www.w3.org/TR/mathml-core/) (`style/mathml.xu`, `style/layout.xu`); W3C [*Web Animations Level 1*](https://www.w3.org/TR/web-animations-1/) and [*Clipboard API and events*](https://www.w3.org/TR/clipboard-apis/) (`js/dnd_a11y.xu`, `js/webapi.xu`).
- **ECMAScript, Intl, Cookie Store & WebCrypto**: Ecma International [*ECMA-262 (ECMAScript)*](https://tc39.es/ecma262/) and [*ECMA-402 (Internationalization API)*](https://tc39.es/ecma402/) (`js/dnd_a11y.xu`); WHATWG [*Cookie Store Standard*](https://cookiestore.spec.whatwg.org/) (`js/dnd_a11y.xu`); W3C [*Web Cryptography API*](https://www.w3.org/TR/WebCryptoAPI/) — `js/`, `js/webapi.xu`.

## Graphics, Compositing, Fonts & Images

- **Porter–Duff Compositing**: Thomas K. Porter & Tom Duff (SIGGRAPH 1984), [*Compositing Digital Images*](https://doi.org/10.1145/800031.808606) — `gfx/canvas2d.xu`.
- **WebFonts & Image Codecs**: W3C [*WOFF File Format 2.0*](https://www.w3.org/TR/WOFF2/) and IETF [*RFC 7932 (Brotli)*](https://www.rfc-editor.org/rfc/rfc7932) (`net/woff2.xu`); IETF [*RFC 2083 (PNG)*](https://www.rfc-editor.org/rfc/rfc2083), ITU-T T.81 (JPEG), IETF [*RFC 9649 (WebP)*](https://www.rfc-editor.org/rfc/rfc9649), and W3C [*SVG 2*](https://www.w3.org/TR/SVG2/) — `img/`, `gfx/`.
- **Text Encoding & Unicode**: IETF [*RFC 3629 (UTF-8)*](https://www.rfc-editor.org/rfc/rfc3629), Unicode [*UAX #9 (Bidirectional Algorithm)*](https://www.unicode.org/reports/tr9/) (`core/util.xu`, `dom/dom.xu`, `style/layout.xu`), [*UAX #14 (Line Breaking Algorithm)*](https://www.unicode.org/reports/tr14/), and [*UAX #29 (Unicode Text Segmentation)*](https://www.unicode.org/reports/tr29/) (`js/dnd_a11y.xu`) — `core/encoding.xu`, `gfx/`.
- **Compression Streams**: WHATWG [*Compression Streams Standard*](https://compression.spec.whatwg.org/) and IETF [*RFC 8878 (Zstandard)*](https://www.rfc-editor.org/rfc/rfc8878) — `js/streams.xu`.

## Networking, Caching, Security & Real-Time Media

- **HTTP Semantics, Caching & HTTP/2**: IETF [*RFC 9110 (HTTP Semantics)*](https://www.rfc-editor.org/rfc/rfc9110), [*RFC 9111 (HTTP Caching)*](https://www.rfc-editor.org/rfc/rfc9111) / [*RFC 7234*](https://www.rfc-editor.org/rfc/rfc7234) (`net/cache.xu`), and [*RFC 9113 (HTTP/2)*](https://www.rfc-editor.org/rfc/rfc9113) — `net/`.
- **TLS 1.3 & WebSocket**: IETF [*RFC 8446 (TLS 1.3)*](https://www.rfc-editor.org/rfc/rfc8446) and [*RFC 6455 (WebSocket)*](https://www.rfc-editor.org/rfc/rfc6455) — `net/`.
- **WebRTC Data Channels**: IETF [*RFC 6347 (DTLS 1.2)*](https://www.rfc-editor.org/rfc/rfc6347), [*RFC 5288*](https://www.rfc-editor.org/rfc/rfc5288), [*RFC 5764*](https://www.rfc-editor.org/rfc/rfc5764), [*RFC 7627*](https://www.rfc-editor.org/rfc/rfc7627), [*RFC 4960 (SCTP)*](https://www.rfc-editor.org/rfc/rfc4960), and [*RFC 8832 (DCEP)*](https://www.rfc-editor.org/rfc/rfc8832) — `js/webrtc.xu`.
- **Subresource Integrity**: W3C [*Subresource Integrity (SRI)*](https://www.w3.org/TR/SRI/) — `net/csp.xu`, `engine/doc_init.xu`, `engine/webview.xu`, `browser/pages.xu`, `js/webapi.xu`, `js/async_net.xu`.

## Automation & Remote Debugging Protocols

- **WebDriver BiDi & Chrome DevTools Protocol**: W3C [*WebDriver BiDi*](https://www.w3.org/TR/webdriver-bidi/) and [*Chrome DevTools Protocol (CDP)*](https://chromedevtools.github.io/devtools-protocol/) — `engine/rpc.xu`.
- **Origin Private File System (OPFS) & Storage**: WHATWG [*File System Standard*](https://fs.spec.whatwg.org/) and [*Storage Standard*](https://storage.spec.whatwg.org/) — `js/web_apis_v050.xu`, `js/worker.xu`.
- **Web Locks API**: W3C [*Web Locks API*](https://w3c.github.io/web-locks/) — `js/web_apis_v050.xu`.
- **Navigation API & URL Standard**: WHATWG [*HTML Living Standard — Navigation API*](https://html.spec.whatwg.org/multipage/nav-history-apis.html#navigation-api) and [*URL Standard*](https://url.spec.whatwg.org/) (`URL.parse`, `URL.canParse`) — `js/web_apis_v050.xu`, `js/builtins.xu`, `js/webapi.xu`.
- **CSS Houdini, Typed OM & Custom Highlights**: W3C [*CSS Typed OM Level 1*](https://www.w3.org/TR/css-typed-om-1/), [*CSS Painting API Level 1*](https://www.w3.org/TR/css-paint-api-1/), and [*CSS Custom Highlight API Module Level 1*](https://www.w3.org/TR/css-highlight-api-1/) — `js/web_apis_v050.xu`, `style/css.xu`, `style/layout.xu`, `net/net.xu`, `engine/doc_init.xu`.
- **MediaStream Recording & WebCodecs**: W3C [*MediaStream Recording*](https://www.w3.org/TR/mediastream-recording/) (`MediaRecorder`, `BlobEvent`) and [*WebCodecs*](https://www.w3.org/TR/webcodecs/) (`VideoFrame`, `AudioData`, `EncodedVideoChunk`, `EncodedAudioChunk`, `VideoEncoder`/`VideoDecoder`, `AudioEncoder`/`AudioDecoder`) — `js/web_apis_v050.xu`, `js/canvas.xu`.
- **Permissions, Wake Lock & Screen Orientation**: W3C [*Permissions*](https://www.w3.org/TR/permissions/), [*Screen Wake Lock API*](https://www.w3.org/TR/screen-wake-lock/), and [*Screen Orientation*](https://www.w3.org/TR/screen-orientation/) — `js/web_apis_v050.xu`, `js/vm.xu`.
