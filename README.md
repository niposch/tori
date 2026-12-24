# tori.niposch.de

The landing page for [Yomitori](https://github.com/niposch/yomitori) and [Kikitori](https://github.com/niposch/kikitori), two Android apps for learning a language.

It's one HTML file without a build step. GitHub Pages serves the `main` branch, so a push is live a minute later.

- `img/`: the apps' icons, the birds, and screenshots from an emulator with the words and the video taken out. The script writes the words back (`lines`, `story` and `means`), so the pictures are in the language the visitor learns.
- `fonts/`: [Zen Maru Gothic](https://github.com/googlefonts/zen-marugothic) under the [SIL Open Font License](fonts/OFL.txt), from the npm package `@fontsource/zen-maru-gothic`. Only the parts with characters used on the page are here: new Japanese text may need more of them, added to `fonts/fonts.css`.

The page describes Yomitori 6.8.0 and Kikitori 1.3.0. What only works for Japanese is marked so.

How well a language is covered in another (`known` in the script) is from Yomitori's `NativeDictionaries.kt`: `de99` means 99 % of the 6,000 commonest words have a meaning in German. Update it when the dictionaries there change.

The download buttons ask GitHub for the latest release and link straight to its APK (Kikitori: the one for `arm64-v8a`). Without an answer they stay as written in the HTML.

Yomitori's first open a pop-up saying that setting it up takes a few extra taps, and `setup.html` shows every one of them. Play Protect blocks apps with an accessibility service that come from a browser, in the countries where [that protection](https://developers.google.com/android/play-protect/warning-dev-guidance) is on, and Android greys out such an app's switch. Kikitori has no such service.

`setup.html` is a list with one step per `<li>`, also readable without JavaScript. Its pictures (`img/setup/`) show Yomitori 6.8.0 on the Android 16 emulator (the download, the grey switch and the last one 6.7.0); Play Protect's two messages are rebuilt from real ones, and the Play Store is drawn. The red frame's place is in percent of the picture. When Yomitori's setup screens change, the steps under "Set up" need new pictures.
