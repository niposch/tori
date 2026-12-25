# tori.niposch.de

The landing page for [Yomitori](https://github.com/niposch/yomitori) and [Kikitori](https://github.com/niposch/kikitori), two Android apps for learning a language.

It's one HTML file without a build step. GitHub Pages serves the `main` branch, so a push is live a minute later.

- `img/`: the apps' icons and the birds. `img/app/` has the screenshots, one of each kind per language learned (`page-es.webp`); the script loads the ones for the language chosen.
- `img/video/`: recordings of the apps, once there are any. Each is a line in `clips` in `index.html`; without one, the page shows no place for them.
- `tools/`: takes those screenshots, see below.
- `fonts/`: [Zen Maru Gothic](https://github.com/googlefonts/zen-marugothic) under the [SIL Open Font License](fonts/OFL.txt), from the npm package `@fontsource/zen-maru-gothic`. Only the parts with characters used on the page are here: new Japanese text may need more of them, added to `fonts/fonts.css`.

The page describes Yomitori 6.8.0 and Kikitori 1.3.0. What only works for Japanese is marked so.

## Taking the screenshots again

```
python tools/shoot.py                    all of them, about 30 minutes
python tools/shoot.py home es fr         just some (home, yomitori or kikitori), or some languages'
```

It starts an emulator of its own (`screenshots`), installs the latest releases of both apps, takes the pictures, writes them to `img/app/` and shuts the emulator down. The first time it makes the emulator and downloads the dictionaries of all 18 languages, which stay for the next time. It needs Python with Pillow, `adb` and `gh` on the path, and Android Studio's Android 16 image (`android-36.1`, Google Play, x86_64).

- `home` is Yomitori's home screen after a few words were searched.
- `page` and `comic` are Yomitori over a page and a comic made from `lines` in `index.html` and `tools/story.json`. In the comic, the word in brackets is the one tapped: choose one whose first meanings are friendly in Yomitori's dictionary.
- `lines` and `full` are Kikitori playing [Sintel](https://durian.blender.org), or [Tears of Steel](https://mango.blender.org) for Czech and Indonesian, both © Blender Foundation, CC BY 3.0. The film stops when it looks like `tools/sintel.webp` or `tools/tears.webp`. Neither has Korean subtitles, so Korean shows the English ones. `ready` is the Get ready tab, for Japanese.

If the apps' buttons move, the script stops and says what it was looking for and what was on the screen. The few places it taps without looking are at the top of `tools/shoot.py`.

`AGENTS.md` says when to take new ones.

## Keeping it up to date

How well a language is covered in another (`known` in the script) is from Yomitori's `NativeDictionaries.kt`: `de99` means 99 % of the 6,000 commonest words have a meaning in German. Update it when the dictionaries there change.

The download buttons ask GitHub for the latest release and link straight to its APK (Kikitori: the one for `arm64-v8a`). Without an answer they stay as written in the HTML.

Yomitori's first open a pop-up saying that setting it up takes a few extra taps, and `setup.html` shows every one of them. Play Protect blocks apps with an accessibility service that come from a browser, in the countries where [that protection](https://developers.google.com/android/play-protect/warning-dev-guidance) is on, and Android greys out such an app's switch. Kikitori has no such service.

`setup.html` is a list with one step per `<li>`, also readable without JavaScript. Its pictures (`img/setup/`) show Yomitori 6.8.0 on the Android 16 emulator (the download and the grey switch 6.7.0); Play Protect's two messages are rebuilt from real ones, and the Play Store is drawn. The red frame's place is in percent of the picture. When Yomitori's setup screens change, the steps under "Set up" need new pictures.
