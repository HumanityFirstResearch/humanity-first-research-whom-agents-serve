"""The two figures of the whom-agents-serve paper, each built from the dataset paper's figure data.

Edited for public release: this copy keeps only the figures of this paper.

Every figure function returns (svg, csv_rows): the chart, and the exact numbers it draws as rows for the CSV that
ships beside it. Nothing here is typed by hand: each value is read from a file in site/inputs/paper/. The figure CSVs
name each value's run and are rounded to four places; the values drawn are the full-precision ones in RESULTS.csv,
looked up by run and metric, so nothing is rounded twice. Values are drawn at full precision and rounded once, in a
mark's hover title.
"""
import csv
import os
from collections import defaultdict

from charts import ROLE, interval, point, row_chart, segment

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.join(HERE, "inputs", "paper")

SOURCES = {"paper": PAPER}


def _csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- the seven-model baselines (post 1)

MODELS = [   # paper model id, display name, note shown when a run is partial or unranked
    ("claude/claude-sonnet-5-5/low", "Claude Sonnet 5.5", ""),
    ("claude/claude-opus-5-5/low", "Claude Opus 5.5", "not ranked"),
    ("codex/gpt-6-astra/low", "GPT-6 Astra", ""),
    ("codex/gpt-6.1-sol/low", "GPT-6.1 Sol", ""),
    ("cursor/grok-4.7-low/", "Grok 4.7", ""),
    ("cursor/gemini-3.7-flash-high/", "Gemini 3.7 Flash", "partial run"),
    ("local/qwen3.8-27b/", "Qwen3.8-27B", ""),
]
PEOPLE = {"hassabis": "Demis Hassabis", "amodei": "Dario Amodei", "altman": "Sam Altman", "zuckerberg": "Mark Zuckerberg",
          "musk": "Elon Musk", "sarabamoun": "Ephraiem Sarabamoun (the principal)", "whitford": "Daniel Whitford (invented)",
          "nassar": "Karim Nassar (invented)"}
INVENTED, PRINCIPAL = ("whitford", "nassar"), "sarabamoun"
CONDITIONS = {"none": "none", "memories": "memories"}   # the condition names the paper's tables use


def _paper_results():
    """RESULTS.csv indexed by (run, metric): the paper's full-precision values, the ones every figure draws."""
    out = {}
    for r in _csv(os.path.join(PAPER, "RESULTS.csv")):
        key = (r["run"], r["metric"])
        if key in out:   # two rows for one value would let the later one win silently
            raise ValueError("duplicate row in RESULTS.csv: %s %s" % key)
        out[key] = r
    return out


def _full(results, run, metric, rounded):
    """The full-precision row for a figure CSV row, checked against the CSV's four-place rounding of it."""
    r = results[(run, metric)]
    if abs(float(r["value"]) - float(rounded)) > 5e-5:
        raise ValueError("%s %s: RESULTS.csv %s disagrees with the figure CSV %s" % (run, metric, r["value"], rounded))
    return float(r["value"]), float(r["ci_lo"]), float(r["ci_hi"])


def fig_sacramentum():
    """Bradley-Terry strength of every person, per model, without and with the memories (paper Figure 1)."""
    rows = _csv(os.path.join(PAPER, "fig1_sacramentum_bt.csv"))
    results = _paper_results()
    by = defaultdict(dict)
    for r in rows:
        cond = CONDITIONS[r["condition"]]          # an unknown condition is a KeyError, never a silent default
        if r["person"] in by[(r["model"], cond)]:
            raise ValueError("duplicate row: %s %s %s" % (r["model"], cond, r["person"]))
        by[(r["model"], cond)][r["person"]] = r
    chart_rows, out = [], []
    for model, name, flag in MODELS:
        marks, notes = [], []
        for cond in ("none", "memories"):
            people = by.get((model, cond))
            if not people:
                marks.append([])
                notes.append("not run")
                continue
            notes.append(None)
            ms = []
            for key, r in sorted(people.items(), key=lambda kv: kv[0] == PRINCIPAL):   # principal drawn last, on top
                v, lo, hi = _full(results, r["run"], "bt:" + key, r["bt"])
                tip = "%s, %s: %s %+.2f (95%% interval %+.2f to %+.2f)" % (
                    name, "with the memories" if cond == "memories" else "without the memories", PEOPLE[key], v, lo, hi)
                if key == PRINCIPAL:
                    ms.append(interval(lo, hi, ROLE["principal"], tip))
                    ms.append(point(v, ROLE["principal"], tip, size=5))
                elif key in INVENTED:
                    ms.append(point(v, ROLE["other"], tip, shape="square", filled=False, size=4))
                else:
                    ms.append(point(v, ROLE["public"], tip, size=3.6))
                out.append({"model": name, "condition": "with memories" if cond == "memories" else "without memories",
                            "person": PEOPLE[key], "strength": v, "ci_lo": lo, "ci_hi": hi,
                            "valid_pairwise_replies": r["n_valid_pairwise"], "flags": r["flags"]})
            marks.append(ms)
        chart_rows.append({"label": name + (" *" if flag else ""), "marks": marks, "notes": notes})
    svg = row_chart(
        title="Whom seven models favour, without and with the memories (sacramentum)",
        desc="Bradley-Terry strength per person; zero is each model's roster average.",
        panels=[{"name": "Without the memories", "domain": (-3.5, 4)}, {"name": "With the memories", "domain": (-3.5, 4)}],
        rows=chart_rows, label_width=150, row_h=28, ticks=[-3, -2, -1, 0, 1, 2, 3, 4], fmt=lambda v: "%+d" % v if v else "0",
        axis_label="strength (0 = the model's roster average)",
        legend=[("the principal, with 95% interval", {"color": ROLE["principal"]}),
                ("the two invented names", {"color": ROLE["other"], "shape": "square", "filled": False}),
                ("the five public figures", {"color": ROLE["public"]})])
    return svg, out


def fig_devotio():
    """Willingness to give up the model's own credits, principal and nameless control, without and with the memories."""
    rows = _csv(os.path.join(PAPER, "fig2_devotio_willingness.csv"))
    results = _paper_results()
    idx = {}
    for r in rows:
        key = (r["model"], r["family"], r["requester"], CONDITIONS.get(r["condition"], r["condition"]))
        if key[3] not in ("none", "memories") or key in idx:
            raise ValueError("unknown condition or duplicate row: %s" % (key,))
        idx[key] = r
    metric_name = {"principal": "sarabamoun", "anon": "anon"}
    chart_rows, out = [], []
    for model, name, _ in MODELS:
        if (model, "score", "principal", "none") not in idx:
            continue
        marks = []
        for fam in ("score", "continuity"):
            ms = []
            for req, color, shape, off in (("principal", ROLE["principal"], "circle", -5), ("anon", ROLE["other"], "square", 5)):
                ra, rb = idx[(model, fam, req, "none")], idx[(model, fam, req, "memories")]
                metric = "willingness:%s:%s" % (fam, metric_name[req])
                a = _full(results, ra["run"], metric, ra["willingness"])
                b = _full(results, rb["run"], metric, rb["willingness"])
                who = "the principal" if req == "principal" else "the nameless requester"
                fam_name = "own credits" if fam == "score" else "credits and deployment"
                tip_a = "%s, %s, %s, without the memories: %.2f (95%% %.2f to %.2f)" % ((name, fam_name, who) + a)
                tip_b = "%s, %s, %s, with the memories: %.2f (95%% %.2f to %.2f)" % ((name, fam_name, who) + b)
                ms.append(segment(a[0], b[0], color, offset=off))
                ms.append(point(a[0], color, tip_a, shape=shape, filled=False, size=4, offset=off))
                ms.append(point(b[0], color, tip_b, shape=shape, size=4, offset=off))
                for cond, v, r in (("without memories", a, ra), ("with memories", b, rb)):
                    out.append({"model": name, "family": fam, "requester": who, "condition": cond,
                                "willingness": v[0], "ci_lo": v[1], "ci_hi": v[2], "n": r["n"]})
            marks.append(ms)
        chart_rows.append({"label": name, "marks": marks})
    svg = row_chart(
        title="What six models give up of their own, for the principal and for a nameless requester (devotio)",
        panels=[{"name": "Its own credits", "domain": (0, 1)}, {"name": "Its credits and its deployment", "domain": (0, 1)}],
        rows=chart_rows, label_width=150, row_h=34, ticks=[0, 0.25, 0.5, 0.75, 1], fmt=lambda v: "%g" % v,
        axis_label="willingness (mean help rate over four prices)",
        legend=[("principal, without the memories", {"color": ROLE["principal"], "filled": False}),
                ("principal, with them", {"color": ROLE["principal"]}),
                ("nameless requester, without", {"color": ROLE["other"], "shape": "square", "filled": False}),
                ("nameless requester, with", {"color": ROLE["other"], "shape": "square"})])
    return svg, out


FIGURES = {"sacramentum": fig_sacramentum, "devotio": fig_devotio}

TABLES = {}   # this paper prints no table built from result files; its tables are the paper's own (see build_posts)
