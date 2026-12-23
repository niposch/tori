# tori.niposch.de

The landing page for [Yomitori](https://github.com/niposch/yomitori) and [Kikitori](https://github.com/niposch/kikitori), two Android apps for learning Japanese.

It's one HTML file without a build step. GitHub Pages serves the `main` branch, so a push is live a minute later.

- `img/`: the apps' icons, the birds, and Yomitori's screenshots (from its README).
- `fonts/`: [Zen Maru Gothic](https://github.com/googlefonts/zen-marugothic) under the [SIL Open Font License](fonts/OFL.txt), from the npm package `@fontsource/zen-maru-gothic`. Only the parts with characters used on the page are here: new Japanese text may need more of them, added to `fonts/fonts.css`.

The download buttons ask GitHub for each app's latest release. Without one they say "Not out yet", otherwise they link to its APK (Kikitori: the one for `arm64-v8a`).
