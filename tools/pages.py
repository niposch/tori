"""The page and the comic Yomitori is shown on, from the sentence index.html has for each language and story.json, what's said around it"""
import json, pathlib, re

SITE = pathlib.Path(__file__).resolve().parent.parent
INDEX = (SITE / "index.html").read_text("utf-8")
GARDEN = re.sub(r"<\?xml.*?\?>", "", (SITE / "img/garden.svg").read_text("utf-8"))
SPACED = lambda code: "" if code in ("ja", "zh") else " "
MARK = "#ff00ff"


def const(name):
    """An object written in index.html's script, all but JSON already"""
    text = re.search(rf"const {name}=(\{{.*?\}});\n", INDEX, re.S)[1]
    return json.loads(re.sub(r"([{,]\s*)(\w\w):", r'\1"\2":', text))


LINES = const("lines")
# What's said around that sentence on the page, and in the comic, where the word to tap is in brackets
TOOLS = pathlib.Path(__file__).resolve().parent
STORY = json.loads((TOOLS / "story.json").read_text("utf-8"))
art = lambda path: re.sub(r"<svg ", '<svg preserveAspectRatio="xMidYMax meet" ', path.read_text("utf-8").strip(), count=1)
YOMI, KIKI = art(SITE / "img/bird-yomi.svg"), art(SITE / "img/bird-kiki.svg")
APPLE, CORE = art(TOOLS / "apple.svg"), art(TOOLS / "core.svg")
# Facing the other way, with their letters the right way round
YOMI_LEFT, KIKI_RIGHT = art(TOOLS / "yomi-left.svg"), art(TOOLS / "kiki-right.svg")


def sentence(code, marked):
    """[marked]: which of its words is in a colour of its own, to find its place: 0 the bird, 1 what it does, 2 the garden (some dictionaries know rude meanings of "bird")"""
    word = lambda w: f'<span style="background:{MARK};color:{MARK}">{w[0]}</span>' if w[2] == marked else w[0]
    return "".join(w if isinstance(w, str) else word(w) for w in LINES[code])


def title(code):
    """What stands in the bar above the page: the sentence's birds, as "garden" alone is the same word in Russian and Ukrainian"""
    word = next(w[0] for w in LINES[code] if w[2:3] == [0])
    return word[0].upper() + word[1:]


def html(code, body, style):
    return f"""<!DOCTYPE html><html lang="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{title(code)}</title><style>body{{margin:0;background:#FFFDF6;color:#2B2118;font:26px/1.6 sans-serif}}svg{{display:block;width:100%}}{style}</style></head><body>{body}</body></html>"""


def page(code, marked=None):
    a, b, c, d = STORY["page"][code]
    gap = SPACED(code)
    return html(code, f"{GARDEN}<p>{a}{gap}{b}</p><p>{sentence(code, marked)}</p><p>{c}</p><p>{d}</p>", "p{margin:20px 20px}")


def comic(code, marked=False):
    word = rf'<span style="background:{MARK};color:{MARK}">\1</span>' if marked else r"\1"
    a, b, c, d = (re.sub(r"\[(.*?)\]", word, line) for line in STORY["comic"][code])
    hills = re.sub(r"<svg x=.*?</svg>", "", GARDEN, flags=re.S).replace("<svg ", '<svg preserveAspectRatio="xMidYMax slice" ', 1)
    thing = lambda drawing, place: f'<i style="{place}">{drawing}</i>'
    left, right, first, then = YOMI, KIKI, "left:4%;top:6%", "right:4%;top:22%"
    if code == "ja":
        # Written downwards, and the bubble on the right is read first
        left, right, first, then = KIKI_RIGHT, YOMI_LEFT, "right:4%;top:6%", "left:4%;top:6%"
    return html(code, f"""<div>{hills}{thing(YOMI, "width:23%;left:11%;bottom:9%")}{thing(APPLE, "width:11%;left:42%;bottom:10%")}<p style="right:4%;top:7%">{a}</p></div>
<div style="background:#FFE39A">{thing(KIKI, "width:28%;right:5%;bottom:5%")}{thing(CORE, "width:11%;right:38%;bottom:6%")}<p style="left:4%;top:7%">{b}</p></div>
<div style="background:repeating-conic-gradient(from 0deg at 50% 75%,#F7B7A3 0 10deg,#FFD9CB 0 20deg)">{thing(left, "width:24%;left:16%;bottom:6%")}{thing(right, "width:24%;right:16%;bottom:6%")}<p style="{first}">{c}</p><p style="{then}">{d}</p></div>""", """
body{background:#fff;padding:12px;display:grid;gap:9px;height:620px;grid-template-rows:repeat(3,1fr);font:700 21px/1.3 sans-serif}
div{border:3px solid #2B2118;border-radius:3px;position:relative;overflow:hidden}div>svg{position:absolute;inset:0;height:100%}
i{position:absolute;display:block}
p{position:absolute;margin:0;background:#fff;border:2.5px solid #2B2118;border-radius:36px;padding:9px 18px;max-width:62%;box-sizing:border-box;text-wrap:balance}:lang(ja) p{writing-mode:vertical-rl;padding:14px 8px;font-size:20px}""")
