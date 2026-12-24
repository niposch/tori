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
STORY = json.loads((pathlib.Path(__file__).parent / "story.json").read_text("utf-8"))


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
    a, b, c, d = STORY[code]
    gap = SPACED(code)
    return html(code, f"{GARDEN}<p>{a}{gap}{b}</p><p>{sentence(code, marked)}</p><p>{c}</p><p>{d}</p>", "p{margin:20px 20px}")


def comic(code, marked=None):
    a, b, c, d = STORY[code]
    garden = GARDEN.replace("<svg ", '<svg preserveAspectRatio="xMidYMax slice" ', 1)
    panel = lambda words: f'<div>{garden}{"".join(f"<p>{w}</p>" for w in words)}</div>'
    return html(code, panel([a, b]) + panel([sentence(code, marked)]) + panel([c, d]), """
body{background:#fff;padding:14px;display:grid;gap:12px;height:545px;grid-template-rows:1fr 1.15fr 1fr}
div{border:3px solid #2B2118;position:relative;overflow:hidden}svg{position:absolute;inset:0;height:100%}div:not(:nth-child(2)) svg{filter:grayscale(1) contrast(1.15)}
p{position:absolute;margin:0;background:#fff;border:2.5px solid #2B2118;border-radius:40px;padding:8px 18px;font-size:20px;line-height:1.4;max-width:62%;text-align:center}
p:nth-of-type(1){left:14px;top:14px}p:nth-of-type(2){right:14px;bottom:14px}div:nth-child(2) p{left:50%;transform:translateX(-50%);width:max-content;max-width:78%;box-sizing:border-box}""")
