"""An emulator over adb: reads what's on its screen, and taps things by their text."""
import html, re, subprocess, time

SERIAL = "emulator-5590"


def adb(*args, binary=False, check=True):
    done = subprocess.run(["adb", "-s", SERIAL, *args], capture_output=True, timeout=600)
    if check and done.returncode:
        raise RuntimeError(f"adb {' '.join(args)}: {(done.stderr or done.stdout).decode(errors='replace')}")
    return done.stdout if binary else done.stdout.decode("utf-8", "replace")


def shell(command, check=False):
    return adb("shell", command, check=check)


def screen():
    """What's on the screen: (text, description, id, (left, top, right, bottom), ticked) of everything that has one"""
    # While a video plays there's no dump; then nothing is found, rather than what was there before
    shell("rm -f /sdcard/ui.xml; uiautomator dump /sdcard/ui.xml")
    xml = adb("exec-out", "cat", "/sdcard/ui.xml", check=False)
    found = []
    for node in re.findall(r"<node [^>]*>", xml):
        of = {k: html.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', node)}
        text, about, name = of.get("text", ""), of.get("content-desc", ""), of.get("resource-id", "")
        if text or about or name:
            box = tuple(int(n) for n in re.findall(r"\d+", of["bounds"]))
            found.append((text, about, name.split("/")[-1], box, of.get("checked") == "true"))
    return found


def find(pattern, on=None):
    """The first thing whose text, description or id is all of [pattern]"""
    for item in on if on is not None else screen():
        if any(re.fullmatch(pattern, part, re.S) for part in item[:3] if part):
            return item


def wait(pattern, seconds=20):
    end = time.time() + seconds
    while True:
        item = find(pattern)
        if item:
            return item
        if time.time() > end:
            raise RuntimeError(f"“{pattern}” didn't show up. There is: " + " | ".join(i[0] or i[1] for i in screen() if i[0] or i[1]))
        time.sleep(0.5)


def tap_at(x, y, pause=1.0):
    shell(f"input tap {int(x)} {int(y)}")
    time.sleep(pause)


def tap(pattern, seconds=20, pause=1.0):
    left, top, right, bottom = wait(pattern, seconds)[3]
    tap_at((left + right) / 2, (top + bottom) / 2, pause)


def swipe(up=1000):
    """Scrolls down by [up] pixels"""
    shell(f"input swipe 540 {1200 + up // 2} 540 {1200 - up // 2} 500")
    time.sleep(1)


def seek(pattern, pages=6):
    """Scrolls down until [pattern] shows up"""
    for _ in range(pages):
        item = find(pattern)
        if item:
            return item
        swipe()
    return wait(pattern, 1)


def back(times=1):
    for _ in range(times):
        shell("input keyevent 4")
        time.sleep(1)


def picture():
    return adb("exec-out", "screencap", "-p", binary=True)
