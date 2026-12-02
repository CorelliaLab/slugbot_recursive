#!/usr/bin/env python3
"""Score one iteration of the recursive loop and update SCORES.md.

Reads   reviews/iter_NN/0[1-6]-*.md  (rubric tables; format in reviews/RUBRIC.md)
Writes  reviews/iter_NN/SCORECARD.md, reviews/scores.json, SCORES.md

Usage:  python3 tools/score.py NN ["one-line note on what changed"] [--cost "about 1.2 M tokens, 50 min"]
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REV = ROOT / "reviews"
DB = REV / "scores.json"

CRIT = [
    ("A1", "Advisor", "Claims match evidence"),
    ("A2", "Advisor", "Statistical and experimental rigor"),
    ("R1", "Reviewer 2", "Robustness to hostile probing"),
    ("R2", "Reviewer 2", "Novelty and positioning"),
    ("C1", "Champion", "Significance of the contribution"),
    ("C2", "Champion", "Clarity and narrative"),
    ("B1", "Builder", "Hardware realism of the model"),
    ("B2", "Builder", "Path to a physical build"),
    ("N1", "Naturalist", "Mechanistic fidelity"),
    ("N2", "Naturalist", "Biology used for function"),
    ("P1", "Postdoc", "Verified soundness"),
    ("P2", "Postdoc", "Reproducibility and hand-off"),
]
IDS = [c[0] for c in CRIT]
FILES = ["01-advisor.md", "02-reviewer-two.md", "03-champion.md", "04-builder.md", "05-naturalist.md", "06-postdoc-meta.md"]
NAMES = ["Advisor", "Reviewer 2", "Champion", "Builder", "Naturalist", "Postdoc"]

VENUES = {
    "Frontiers in Robotics and AI (perspective)": dict(roll=6.5, floor=5, core=None),
    "ANTS / DARS (full paper)": dict(roll=7.5, floor=6, core=7),
}
CORE = ["A1", "A2", "R1", "R2"]


def table_after(text, heading):
    m = re.search(r"^##\s+" + re.escape(heading) + r".*?$", text, re.M | re.I)
    if not m:
        return []
    rows = []
    for line in text[m.end():].splitlines():
        s = line.strip()
        if s.startswith("#"):
            break
        if not s.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip().strip("*") for c in s.strip("|").split("|")]
        if cells and cells[0] in IDS:
            rows.append(cells)
    return rows


def num(s):
    m = re.search(r"-?\d+(\.\d+)?", s)
    return float(m.group()) if m else None


def recommendation(text):
    m = re.search(r"\*\*Recommendation:\*\*\s*([^·\n*]+)", text)
    return m.group(1).strip() if m else "?"


def band(x):
    return "Reject" if x < 5 else "Major revision" if x < 6.5 else "Minor revision" if x < 8 else "Accept"


def venue_check(vec, recs):
    out = {}
    roll = sum(vec.values()) / len(vec)
    reject = any(r.lower().startswith("reject") for r in recs[:5])
    for name, v in VENUES.items():
        miss = []
        if roll < v["roll"]:
            miss.append(f"roll-up {roll:.2f} < {v['roll']}")
        low = [k for k in IDS if vec[k] < v["floor"]]
        if low:
            miss.append("below floor " + str(v["floor"]) + ": " + ", ".join(low))
        if v["core"]:
            lowc = [k for k in CORE if vec[k] < v["core"]]
            if lowc:
                miss.append(f"core < {v['core']}: " + ", ".join(lowc))
        if reject:
            miss.append("a Reject recommendation")
        out[name] = miss
    return out


def main():
    args = [a for a in sys.argv[1:]]
    cost = ""
    if "--cost" in args:
        i = args.index("--cost"); cost = args[i + 1]; del args[i:i + 2]
    it = int(args[0]); note = args[1] if len(args) > 1 else ""
    d = REV / f"iter_{it:02d}"
    texts = [(d / f).read_text() for f in FILES]
    recs = [recommendation(t) for t in texts]
    raw = {}
    for t in texts[:5]:
        for r in table_after(t, "Rubric scores"):
            raw[r[0]] = num(r[2])
    final, reasons = {}, {}
    for r in table_after(texts[5], "Final score vector"):
        final[r[0]] = num(r[3]) if len(r) > 3 else num(r[2])
        if r[0] in ("P1", "P2"):
            raw[r[0]] = final[r[0]]
        reasons[r[0]] = r[4] if len(r) > 4 else ""
    missing = [k for k in IDS if final.get(k) is None]
    if missing:
        sys.exit(f"postdoc final vector missing {missing}")
    roll = sum(final.values()) / 12
    venues = venue_check(final, recs)

    db = json.loads(DB.read_text()) if DB.exists() else {"iterations": []}
    db["iterations"] = [x for x in db["iterations"] if x["iter"] != it]
    db["iterations"].append(dict(iter=it, note=note, cost=cost, raw=raw, final=final, rollup=round(roll, 3),
                                 recommendations=dict(zip(NAMES, recs)), venues=venues))
    db["iterations"].sort(key=lambda x: x["iter"])
    DB.write_text(json.dumps(db, indent=1))

    # scorecard for this iteration
    sc = [f"# Scorecard: iteration {it:02d}", "", note, "", "| ID | Owner | Criterion | Reviewer | Final | Postdoc's reason |", "| --- | --- | --- | --- | --- | --- |"]
    for k, o, c in CRIT:
        sc.append(f"| {k} | {o} | {c} | {raw.get(k, '—'):g} | **{final[k]:g}** | {reasons.get(k, '')} |" if raw.get(k) is not None else f"| {k} | {o} | {c} | — | **{final[k]:g}** | {reasons.get(k, '')} |")
    sc += ["", f"**Roll-up:** {roll:.2f} / 10 ({band(roll)})", "", "| Reviewer | Recommendation |", "| --- | --- |"]
    sc += [f"| {n} | {r} |" for n, r in zip(NAMES, recs)]
    sc += ["", "| Venue bar | Met? |", "| --- | --- |"]
    sc += [f"| {v} | {'yes' if not m else 'no: ' + '; '.join(m)} |" for v, m in venues.items()]
    if cost:
        sc += ["", f"**Cost:** {cost}"]
    (d / "SCORECARD.md").write_text("\n".join(sc) + "\n")
    write_scores(db)
    print(f"iter {it}: roll-up {roll:.2f}; venues: " + "; ".join(f"{v}: {'MET' if not m else 'no'}" for v, m in venues.items()))


def write_scores(db):
    its = db["iterations"]
    head = "| ID | Criterion | " + " | ".join(f"it {x['iter']:02d}" for x in its) + " |"
    sep = "| --- | --- | " + " | ".join("---:" for _ in its) + " |"
    rows = [f"| {k} | {c} | " + " | ".join(f"{x['final'][k]:g}" for x in its) + " |" for k, _, c in CRIT]
    rolls = [x["rollup"] for x in its]
    deltas = ["—"] + [f"{rolls[i] - rolls[i - 1]:+.2f}" for i in range(1, len(rolls))]
    rows.append("| **Σ/12** | **Roll-up** | " + " | ".join(f"**{r:.2f}**" for r in rolls) + " |")
    rows.append("| Δ | Change from previous | " + " | ".join(deltas) + " |")
    for n in NAMES:
        rows.append(f"| rec | {n} | " + " | ".join(x["recommendations"].get(n, "?").replace(" revision", "") for x in its) + " |")
    for v in VENUES:
        rows.append(f"| bar | {v} | " + " | ".join("met" if not x["venues"][v] else "no" for x in its) + " |")
    notes = [f"- **Iteration {x['iter']:02d}.** {x['note']}" + (f" Cost: {x['cost']}." if x.get("cost") else "") + f" Scorecard: [`reviews/iter_{x['iter']:02d}/SCORECARD.md`](reviews/iter_{x['iter']:02d}/SCORECARD.md)." for x in its]
    p = ROOT / "SCORES.md"
    txt = p.read_text()
    start, end = "<!-- SCORES:BEGIN -->", "<!-- SCORES:END -->"
    body = "\n".join([head, sep, *rows, "", "### What each iteration changed", "", *notes])
    txt = txt.split(start)[0] + start + "\n" + body + "\n" + end + txt.split(end)[1]
    p.write_text(txt)


if __name__ == "__main__":
    main()
