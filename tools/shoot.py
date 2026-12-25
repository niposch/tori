"""Takes the page's screenshots of both apps on an emulator. README.md says how, AGENTS.md says when."""
import base64, io, re, sys, time
from PIL import Image, ImageChops, ImageStat
import emulator, pages
from phone import adb, back, find, picture, screen, seek, shell, swipe, tap, tap_at, wait

OUT = pages.SITE / "img" / "app"
READER = "de.niposch.yomitori/de.niposch.yomitori.YomitoriAccessibilityService"
# Yomitori's floating button, where it is until someone moves it
BUTTON = 1017, 1200


def grab():
    return Image.open(io.BytesIO(picture())).convert("RGB")


def steady(seconds=8):
    """The screen, once it has stopped changing"""
    before, end = grab(), time.time() + seconds
    while time.time() < end:
        time.sleep(0.4)
        now = grab()
        if not ImageChops.difference(before, now).getbbox():
            break
        before = now
    return before


def save(image, name, width):
    OUT.mkdir(exist_ok=True)
    image.resize((width, round(image.height * width / image.width)), Image.LANCZOS).save(OUT / f"{name}.webp", quality=82, method=6)
    print(name, flush=True)


def reader(on):
    """Yomitori's accessibility service, and with it its floating button"""
    shell(f"settings put secure enabled_accessibility_services {READER if on else 'none/none'}; settings put secure accessibility_enabled {int(on)}")
    time.sleep(1.5)


def status_bar():
    """The same time and full battery in every picture, and no notifications"""
    shell("for app in yomitori kikitori; do pm revoke de.niposch.$app android.permission.POST_NOTIFICATIONS; done")
    shell("settings put global sysui_demo_allowed 1")
    for what in ("enter", "clock -e hhmm 0930", "battery -e level 100 -e plugged false", "network -e wifi show -e level 4 -e fully true -e mobile hide", "notifications -e visible false"):
        shell(f"am broadcast -a com.android.systemui.demo -e command {what}")


def view(code, text):
    """Shows a page in Android's own viewer, which has nothing around it but the page's title"""
    data = base64.b64encode(text.encode()).decode()
    shell(f"am start -S -n com.android.htmlviewer/.HTMLViewerActivity -a android.intent.action.VIEW -t text/html -d 'data:text/html;charset=utf-8;base64,{data}'")
    wait(re.escape(pages.title(code)))
    # The title is there a moment before the page
    end = time.time() + 15
    while time.time() < end:
        image = steady()
        if image.crop((0, 212, 1080, 2336)).convert("L").getextrema()[0] < 80:
            return image
    raise RuntimeError(f"The page in {NAMES[code]} stayed empty")


def marked(image):
    """The middle of the word that's marked"""
    red, green, blue = image.split()
    high, low = (lambda c: c.point(lambda v: 255 * (v > 235))), (lambda c: c.point(lambda v: 255 * (v < 20)))
    left, top, right, bottom = ImageChops.multiply(ImageChops.multiply(high(red), low(green)), high(blue)).getbbox()
    return (left + right) / 2, (top + bottom) / 2


def look_up(at, name):
    tap_at(*at, pause=2)
    wait("Close.*", 5)
    if not find(rf"{name[-2:].upper()}(\s+auto)?"):
        # Yomitori 6.8.0 takes a page in Ukrainian for Russian if both are learned: the language is chosen, as people would
        print(f"{name}: the language wasn't noticed", flush=True)
        tap(r"\w\w\s+auto")
        seek(rf".*\b{NAMES[name[-2:]]}")
        tap(rf".*\b{NAMES[name[-2:]]}", pause=2)
    save(steady(), name, 720)
    if not find(r"\w\w\s+auto"):
        tap("[A-Z][A-Z]")
        # At the top of the list, which opens at the language chosen
        swipe(-1400)
        swipe(-1400)
        tap("Auto.*", pause=2)


def bring(name):
    """Scrolls the row of languages on Yomitori's home screen until [name] is all there"""
    for way in [600] * 6 + [-900] * 6 + [600] * 6:
        chip = find(name)
        if chip and (chip[3][0] > 60 or name == OWN["ja"]) and chip[3][2] < 1030:
            return chip[3]
        shell(f"input swipe {540 + way // 2} 443 {540 - way // 2} 443 600")
        time.sleep(0.7)
    raise RuntimeError(f"There's no {name} in the row")


def home(codes):
    """Yomitori's home screen, with each language chosen and a few words of it searched"""
    def show():
        shell("am start -n de.niposch.yomitori/.SearchActivity -f 0x10008000")
        time.sleep(3)
        if "mInputShown=true" in shell("dumpsys input_method"):
            back()

    reader(True)
    show()
    # An offer that's gone once it's been looked at
    if find("More to download"):
        tap("More to download", pause=3)
        show()
    for code in codes:
        if find("Clear"):
            tap("Clear")
            if find("OK|Clear"):
                tap("OK|Clear")
        x0, y0, x1, y1 = bring(OWN[code])
        tap_at((x0 + x1) / 2, (y0 + y1) / 2, 1.5)
        for word in [re.search(r"\[(.*?)\]", "".join(pages.STORY["comic"][code]))[1]] + [part[1] for part in pages.LINES[code] if isinstance(part, list)]:
            shell(f"am start -f 0x10008000 -n de.niposch.yomitori/.SearchActivity --es de.niposch.yomitori.QUERY '{word}'")
            time.sleep(3)
        show()
        bring(OWN[code])
        time.sleep(1.5)
        save(steady(), f"home-{code}", 720)


def yomitori(codes):
    """A word tapped on a page, and one in a comic, for each language"""
    reader(False)
    comics = {}
    for code in codes:
        at = marked(view(code, pages.comic(code, marked=2)))
        view(code, pages.comic(code)).crop((0, 212, 1080, 2336)).save(OUT.parent / "comic.png")
        adb("push", str(OUT.parent / "comic.png"), f"/sdcard/Pictures/comic-{code}.png")
        # Yomitori shows the picture in the middle of the screen
        comics[code] = at[0], at[1] - 212 + (2400 - 2124) / 2
    (OUT.parent / "comic.png").unlink()
    shell("content call --method scan_volume --uri content://media --arg external_primary")
    listed = shell("content query --uri content://media/external/images/media --projection _id:_display_name")
    ids = {code: number for number, code in re.findall(r"_id=(\d+), _display_name=comic-(\w\w)\.png", listed)}
    reader(True)
    for code in codes:
        at = marked(view(code, pages.page(code, marked=2 if code == "id" else 1)))
        view(code, pages.page(code))
        tap_at(*BUTTON, pause=3)
        look_up(at, f"page-{code}")
        back(2)
        shell(f"am start -n de.niposch.yomitori/.OpenActivity -a android.intent.action.VIEW -t image/png -d content://media/external/images/media/{ids[code]} --grant-read-uri-permission")
        time.sleep(4)
        look_up(comics[code], f"comic-{code}")
        back(3)


# Blender's films (CC BY 3.0, credited on the page): the second to play from, the picture to stop at (it comes up to 25 s later) and the languages it has subtitles in
FILMS = {
    ("eRsGyueVLvQ", 200, "sintel"): "en es fr de it pt nl ru pl sv tr el uk zh ja",
    ("R6MlUcmOul8", 15, "tears"): "cs id",
}
NAMES = dict(ja="Japanese", en="English", es="Spanish", fr="French", de="German", it="Italian", ko="Korean", zh="Chinese", pt="Portuguese",
             ru="Russian", nl="Dutch", sv="Swedish", tr="Turkish", pl="Polish", el="Greek", uk="Ukrainian", cs="Czech", id="Indonesian")
# As Yomitori calls them
OWN = dict(ja="日本語", en="English", es="Español", fr="Français", de="Deutsch", it="Italiano", ko="한국어", zh="中文", pt="Português",
           ru="Русский", nl="Nederlands", sv="Svenska", tr="Türkçe", pl="Polski", el="Ελληνικά", uk="Українська", cs="Čeština", id="Bahasa Indonesia")
# Kikitori's play button and its immersion menu, upright; an empty part of the film and the button for the lines beside it, in full screen
PLAY, MENU, FILM, BESIDE = (539, 2258), (1017, 734), (700, 300), (2085, 74)
# The tabs under the film
LINES_TAB, READY_TAB = (108, 734), (505, 734)


def turn(sideways):
    shell(f"settings put system accelerometer_rotation 0; settings put system user_rotation {int(sideways)}")
    time.sleep(3)


def play_until(film, second, moment):
    """Plays the film and stops it when it looks like tools/[moment].webp"""
    wanted = Image.open(pages.TOOLS / f"{moment}.webp").convert("RGB")
    for _ in range(3):
        shell("am force-stop de.niposch.kikitori")
        shell(f"am start -a android.intent.action.VIEW -d 'https://www.youtube.com/watch?v={film}&t={second}' -p de.niposch.kikitori")
        end = time.time() + 45
        while time.time() < end:
            now = grab().crop((0, 150, 1080, 584)).resize(wanted.size)
            if sum(ImageStat.Stat(ImageChops.difference(now, wanted)).mean) / 3 < 14:
                # Nothing on Kikitori's player can be found by its text, so it's tapped by place
                return tap_at(*PLAY, pause=2)
    raise RuntimeError(f"Didn't see tools/{moment}.webp in {film}")


def kikitori(codes):
    """The film paused at one line, upright and in full screen, with each language's subtitles"""
    reader(False)
    for (film, second, moment), has in FILMS.items():
        wanted = [code for code in has.split() if code in codes]
        if not wanted:
            continue
        play_until(film, second, moment)
        # In full screen the lines beside the film are off to begin with, then they stay
        turn(True)
        tap_at(*FILM, pause=0.7)
        tap_at(*BESIDE, pause=2)
        tap_at(*FILM, pause=1)
        turn(False)
        for code in wanted:
            tap_at(*MENU, pause=1.5)
            tap(NAMES[code])
            tap("Done", pause=4)
            save(steady(), f"lines-{code}", 720)
            turn(True)
            save(steady(), f"full-{code}", 1600)
            turn(False)
            if code == "ja":
                tap_at(*READY_TAB, pause=8)
                save(steady(), "ready-ja", 720)
                tap_at(*LINES_TAB)
    turn(False)


if __name__ == "__main__":
    mine = not emulator.running()
    if mine:
        emulator.start()
    try:
        emulator.update()
        emulator.first_start()
        status_bar()
        apps = {"home": home, "yomitori": yomitori, "kikitori": kikitori}
        given = sys.argv[1:]
        for app in [a for a in given if a in apps] or apps:
            apps[app]([c for c in given if c in pages.LINES] or list(pages.LINES))
        (OUT / "versions.txt").write_text("".join(f"{package} {emulator.version(package)}\n" for package in emulator.APPS), newline="\n")
    finally:
        if mine:
            emulator.stop()
