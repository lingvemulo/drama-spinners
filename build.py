#!/usr/bin/env python3
"""Rebuild public/combined.html from combined.template.html and the card lists in the individual spinner pages.
Run after changing any spinner's cards:  python3 build.py"""
import json, re, pathlib
P = pathlib.Path(__file__).parent
DECKS = [  # id, page, name, icon, accent, label color
 ("ridiculous","ridiculous-characters.html","Ridiculous Characters","🤪","#ff8a33","#ffd9a8"),
 ("historical","historical-figures.html","Historical Figures","🏛️","#c9a84c","#f0dfae"),
 ("professions","professions.html","Professions","🎬","#a48bf0","#f5d58a"),
 ("emotions","emotions-spinner.html","Emotions","🎭","#e8609a","#f5c97a"),
 ("general","situations-general.html","General Situations","⚡","#00c4b4","#c9fff8"),
 ("advice","situations-advice.html","Advice Situations","💬","#7cc096","#1e3828"),
 ("crimes","situations-crimes.html","Crimes","🔍","#ee5a5a","#f4e3e3"),
 ("objects","ordinary-objects.html","Ordinary Objects","🪴","#e8a030","#ffe2ae"),
 ("games","drama-games.html","Drama Games","🎲","#7eb8f7","#d8eaff"),
]
def strings(s): return [json.loads('"%s"' % x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', s)]
out = []
for id_, page, name, icon, accent, text in DECKS:
    src = (P/"public"/page).read_text()
    if id_ == "games":
        body = re.search(r"const games = \[(.*?)\n    \];", src, re.S).group(1)
        get = lambda k: re.findall(k + r':\s*"((?:[^"\\]|\\.)*)"', body)
        n, short, how = get("name"), get("short"), get("how")
        decks = [strings(d) for d in re.findall(r"decks:\s*\[(.*?)\]", body)]
        assert len(n) == len(short) == len(how) == len(decks) > 0
        cards = [dict(t=a, s=b, how=c, decks=d) for a, b, c, d in zip(n, short, how, decks)]
        colors = ["#1c2640","#26345a","#182138","#2c3c66","#141c30","#223052"]
    else:
        cards = [dict(t=c) for c in strings(re.search(r"const cards = \[(.*?)\];", src, re.S).group(1))]
        colors = strings(re.search(r"const sliceColors = \[(.*?)\];", src, re.S).group(1))
    assert cards and colors
    out.append(dict(id=id_, page=page, name=name, icon=icon, accent=accent, text=text, colors=colors, cards=cards))
    print(f"{name}: {len(cards)}")
t = (P/"combined.template.html").read_text()
assert t.count("/*DECKS*/[]") == 1
(P/"public/combined.html").write_text(t.replace("/*DECKS*/[]", json.dumps(out, ensure_ascii=False)))
