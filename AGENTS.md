# For agents working on this site

`README.md` says what's where. A push to `main` is live a minute later.

## Screenshots

The phone pictures in `img/app/` are real screenshots of the released apps, taken by `tools/shoot.py` on an emulator.

- **Suggest new ones after a substantial change**, such as a release that visibly changes a screen shown here, or a new section on the page that shows the app. One sentence is enough: "Now would be a good time for new screenshots, because …"
- **Take them only once Nick says yes.** Not with every release, and not in CI: it takes about 15 minutes, and an emulator running on the PC.
- `img/app/versions.txt` says which releases the current ones show. Compare it with the latest releases before suggesting anything.
- Only from the emulator, never from Nick's phone, and only with what may be published: the script's own page and comic, and films under a free licence, credited on the page.
- Only the released apps, not debug builds: visitors can't download what those show.
- Look at every new picture before publishing it. The script can't tell whether a wrong word was tapped or a film didn't load.
- Other sessions may use emulators on the same PC: at most two at once. The script's own is `emulator-5590`; leave the others alone.

`img/setup/`, the setup guide's pictures, are taken by hand. They need new ones when Yomitori's first start or Android's settings change; the same rule applies.
