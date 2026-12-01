"""Build self-contained slide decks.

Each  <name>.src.html  in this folder is turned into  ../<dayN>/<name>.html
with the shared CSS (shared/gimm-deck.css + shared/decks/<name>.css) and JS (shared/), d3, the GBSG2 data and the GIMM logos inlined, so the result works offline.
The day folder is taken from the file name prefix (Day1_..., Day2_...).

Usage:  python slides/_build/build.py
"""
import base64, json, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent
d3 = (HERE / "d3.min.js").read_text(encoding="utf-8")
shared = lambda f: (HERE / "shared" / f).read_text(encoding="utf-8")
data = json.dumps(json.loads((HERE / "gbsg2.json").read_text()), separators=(",", ":"))
logo = lambda f: "data:image/png;base64," + base64.b64encode((HERE / f).read_bytes()).decode()

# course order and published-page ids, intro deck first (day 0); also the intro deck's lecture index (__JSON:decks__)
decks = json.loads((HERE / "decks.json").read_text(encoding="utf-8"))
order = [pathlib.Path(d["f"]).stem for d in decks]


def deck_css(name):
    """/*CSS*/ -> shared/gimm-deck.css, then shared/decks/<name>.css (this deck's own rules, if any; they come last so they override)."""
    own = HERE / "shared" / "decks" / f"{name}.css"
    return shared("gimm-deck.css") + ("\n" + own.read_text(encoding="utf-8") if own.exists() else "")


def link(d, label, margin):
    return f'<p style="margin:{margin}"><a class="btn nextdeck" data-f="{d["f"]}" data-u="{d["u"]}">{label}</a></p>'


def next_button(name):
    """__NEXT__ (last slide) -> button to the following deck; none after the last one."""
    i = order.index(name)
    if i + 1 == len(decks):
        return ""
    d = decks[i + 1]
    return link(d, "Open the first lecture ›" if i == 0 else f"Open the next lecture: {d['t']} ›", "22px 0 0")


def prev_button(name):
    """__PREV__ (title slide) -> button back to the preceding deck; none for the intro deck."""
    i = order.index(name)
    if i == 0:
        return ""
    d = decks[i - 1]
    return link(d, f"‹ Back to the {d['t'].lower()}" if i == 1 else f"‹ Previous lecture: {d['t']}", "34px 0 0")


for src in sorted(HERE.glob("*.src.html")):
    name = src.name.replace(".src.html", "")
    day = re.match(r"(Day\d+)_", name).group(1).lower()
    html = (src.read_text(encoding="utf-8")
            .replace("/*CSS*/", deck_css(name))
            .replace("/*DECKJS*/", shared("deck.js"))
            .replace("/*GBSG2*/", shared("gbsg2.js"))
            .replace("/*D3*/", d3).replace("__DATA__", data)
            .replace("__LOGO_NEG__", logo("logo_neg.png"))
            .replace("__LOGO_POS__", logo("logo_pos.png"))
            .replace("__NEXT__", next_button(name))
            .replace("__PREV__", prev_button(name)))
    # extra datasets: __JSON:name__ inlines name.json from this folder (e.g. __JSON:lung__)
    html = re.sub(r"__JSON:(\w+)__", lambda m: json.dumps(json.loads((HERE / f"{m.group(1)}.json").read_text()), separators=(",", ":")), html)
    out = HERE.parent / day / f"{name}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"built {out.relative_to(HERE.parent.parent)}  ({len(html)//1024} KB)")
