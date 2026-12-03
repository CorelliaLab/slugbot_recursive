#!/usr/bin/env python3
"""Regenerate the numbers on site/index.html from paper/generated/numbers.tex, so the site never carries hand-typed results.
Rewrites the abstract (from paper/slugbot.tex) and the result captions under "What we found". Usage: python3 tools/build_site.py"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
nums = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", (R / "paper/generated/numbers.tex").read_text()))
tex = (R / "paper/slugbot.tex").read_text()


def detex(s):
    s = re.sub(r"\\(\w+)(\{\})?", lambda m: nums.get(m.group(1), m.group(0)), s)
    s = re.sub(r"\\textit\{([^}]*)\}", r"<i>\1</i>", s); s = re.sub(r"\\emph\{([^}]*)\}", r"<em>\1</em>", s)
    s = s.replace(r"\%", "%").replace("--", "–").replace(r"$1/T$", "1/<i>T</i>").replace(r"$\sqrt{h}$", "√<i>h</i>").replace("~", " ").replace(r"\ ", " ").replace(r"vs.\ ", "vs. ")
    s = s.replace(r"\noindent", "").strip()
    assert "\\" not in s and "$" not in s, s
    return s


ab = detex(tex[tex.index(r"\begin{abstract}") + len(r"\begin{abstract}"):tex.index(r"\end{abstract}")])
N = lambda k: nums[k]
CAP = {
    "One robot's own map of the mound": f"One robot's private map, assembled only from contact lists passed between touching neighbors, in a compass frame all robots share.",
    "Map quality vs loss, rate, drift and pairing error": f"Maps survive heavy message loss but not slow messages. Misidentified contacts bend the map; in the full life cycle, up to 5% pairing error kept the culminated share within {N('eqMargin')} points in most paired comparisons.",
    "Message-rate scaling": f"The message rate the maps need falls as 1/<i>T</i> in the message lifetime (exponent {N('scaleExpT')}) and grows sublinearly with body size (exponent {N('scaleExpH')} on hop eccentricity, {N('scaleExpHAll')} if it is averaged over broken bodies; not separable from <i>N</i> here).",
    "Life-cycle outcomes": f"Full life cycles from starvation, 40 runs per condition. On own maps {N('culOwn')}% of the swarm culminates, on touch alone {N('culNoMap')}%, with exact positions {N('culOraclePos')}%. A lone robot that heads for the lamp on its own does better still ({N('culPhoto')}%).",
}
p = R / "site/index.html"; t = p.read_text()
s = t.index('<div class="abstract">'); e = t.index('</div>', s)
t = t[:s] + '<div class="abstract">\n' + ab + '\n' + t[e:]
t = t.replace('alt="Hop-count law for the message rate"', 'alt="Message-rate scaling"')
for alt, cap in CAP.items():
    pat = re.compile(r'(alt="' + re.escape(alt) + r'"[^>]*>\s*<figcaption>)(.*?)(</figcaption>)', re.S)
    t, k = pat.subn(lambda m: m.group(1) + cap + m.group(3), t)
    assert k == 1, alt
p.write_text(t)
print("site/index.html regenerated from numbers.tex")
