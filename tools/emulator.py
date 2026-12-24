"""The emulator the screenshots are taken on: makes it, starts it, puts the released apps on it"""
import os, pathlib, subprocess, tempfile, time

from phone import SERIAL, adb, back, find, screen, seek, shell, swipe, tap, tap_at, wait

NAME = "screenshots"
SDK = pathlib.Path(os.environ.get("ANDROID_HOME") or pathlib.Path(os.environ.get("LOCALAPPDATA", pathlib.Path.home())) / "Android/Sdk")
AVDS = pathlib.Path.home() / ".android/avd"
IMAGE = "system-images/android-36.1/google_apis_playstore/x86_64/"
# A phone of 1080x2400: the places tapped in shoot.py are for this size
CONFIG = f"""AvdId={NAME}
PlayStore.enabled=true
abi.type=x86_64
avd.ini.displayname={NAME}
avd.ini.encoding=UTF-8
disk.dataPartition.size=32G
hw.cpu.arch=x86_64
hw.cpu.ncore=8
hw.gpu.enabled=yes
hw.gpu.mode=auto
hw.initialOrientation=portrait
hw.keyboard=yes
hw.lcd.density=420
hw.lcd.height=2400
hw.lcd.width=1080
hw.mainKeys=no
hw.ramSize=6144
image.sysdir.1={IMAGE}
tag.id=google_apis_playstore
target=android-36.1
"""
APPS = {"de.niposch.yomitori": ("niposch/yomitori", "yomitori-*.apk"), "de.niposch.kikitori": ("niposch/kikitori", "*universal.apk")}
LANGUAGES = "Japanese English Spanish French German Italian Korean Chinese Portuguese Russian Dutch Swedish Turkish Polish Greek Ukrainian Czech Indonesian".split()


def running():
    return any(line.split()[:2] == [SERIAL, "device"] for line in subprocess.run(["adb", "devices"], capture_output=True, text=True).stdout.splitlines())


def start():
    if not (AVDS / f"{NAME}.ini").exists():
        if not (SDK / IMAGE).exists():
            raise SystemExit(f"There's no {SDK / IMAGE}: install it with Android Studio's SDK Manager")
        (AVDS / f"{NAME}.avd").mkdir(parents=True, exist_ok=True)
        (AVDS / f"{NAME}.avd/config.ini").write_text(CONFIG)
        (AVDS / f"{NAME}.ini").write_text(f"avd.ini.encoding=UTF-8\npath={AVDS / NAME}.avd\ntarget=android-36.1\n")
    subprocess.Popen([str(SDK / "emulator/emulator"), "-avd", NAME, "-port", SERIAL.split("-")[1], "-no-window", "-no-audio", "-no-boot-anim", "-no-snapshot"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.time() + 180
    while "1" not in shell("getprop sys.boot_completed") or "package:" not in shell("pm path android"):
        if time.time() > end:
            raise SystemExit("The emulator didn't start")
        time.sleep(2)
    time.sleep(5)


def stop():
    """Shuts it down as one would a phone: switched off hard, it can lose files written just before, such as dictionaries"""
    adb("shell", "sync; reboot -p", check=False)
    end = time.time() + 60
    while SERIAL in subprocess.run(["adb", "devices"], capture_output=True, text=True).stdout:
        if time.time() > end:
            return adb("emu", "kill", check=False)
        time.sleep(1)


def version(package):
    return shell(f"dumpsys package {package} | grep -m1 versionName").strip().split("=")[-1]


def update():
    """Installs the apps' latest releases, if they aren't there yet"""
    for package, (repo, file) in APPS.items():
        tag = subprocess.run(["gh", "release", "view", "-R", repo, "--json", "tagName", "-q", ".tagName"], capture_output=True, text=True, check=True).stdout.strip()
        has = version(package)
        if not has or has.split("-")[0] not in tag:
            with tempfile.TemporaryDirectory() as folder:
                subprocess.run(["gh", "release", "download", tag, "-R", repo, "-p", file, "-D", folder], check=True)
                adb("install", "-r", str(next(pathlib.Path(folder).iterdir())))
        print(package, tag, "" if has else "(new)", flush=True)
    shell("settings put secure immersive_mode_confirmations confirmed; settings put system screen_off_timeout 1800000; for s in window_animation transition_animation animator_duration; do settings put global ${s}_scale 0; done")


def tick(names, confirm):
    """Ticks each of [names] in the list of languages that's open"""
    left = set(names)
    for _ in range(12):
        for text, _, _, (x0, y0, x1, y1), ticked in screen():
            name = text.split(" · ")[-1]
            if name in left and y1 < 2150:
                if not ticked:
                    tap_at((x0 + x1) / 2, (y0 + y1) / 2, 0.2)
                left.discard(name)
        if not left:
            return tap(confirm)
        swipe(800)
    raise RuntimeError(f"Not in the list: {left}")


def speak_english():
    """The page is in English, so words are explained in it. Left alone, Yomitori takes another language, as English is among those learned"""
    tap("My main language")
    tap("English")
    if find("OK"):
        tap("OK")


def first_start():
    """Goes through both apps' first start, with every language and its dictionaries (about 400 MB)"""
    if "/data/" not in shell("pm path de.niposch.yomitori"):
        raise SystemExit("Yomitori isn't installed")
    shell("dumpsys deviceidle whitelist +de.niposch.yomitori; pm grant de.niposch.yomitori android.permission.POST_NOTIFICATIONS; monkey -p de.niposch.yomitori 1")
    time.sleep(4)
    if not find("Choose a language"):
        return
    tap("Choose a language")
    tick(LANGUAGES, "OK")
    speak_english()
    for _ in range(12):
        if find("Next"):
            break
        swipe(1400)
    tap("Next")
    seek("Download.*")
    tap("Download.*", pause=3)
    shell("pm grant de.niposch.kikitori android.permission.POST_NOTIFICATIONS; monkey -p de.niposch.kikitori 1")
    tap("Choose a language")
    tick(LANGUAGES, "Done")
    tap("Next")
    tap("Done")
    print("Getting the dictionaries", flush=True)
    end = time.time() + 1200
    while "de.niposch.yomitori/.downloads.DownloadService" in shell("dumpsys activity services de.niposch.yomitori"):
        if time.time() > end:
            raise SystemExit("The dictionaries didn't arrive")
        time.sleep(10)
