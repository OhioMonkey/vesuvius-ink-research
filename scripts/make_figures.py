"""Makes the three report charts from the per-run score files in results/. Every seed is a dot. No model or prediction files needed.
usage: python scripts/make_figures.py   (needs matplotlib and numpy; run it in the repo's main folder)"""
import json, csv, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
INK, GREY, GRID = "#191919", "#666666", "#e4e4e4"; COL = {"normal": "#f47230", "blend50": "#257de0"}; NAME = {"normal": "Normal tuning", "blend50": "50/50 blend"}; MARK = {"normal": "s", "blend50": "o"}; SIDE = {"normal": -.09, "blend50": .09}; DOTS = {"normal": -.27, "blend50": .27}     # averages in the middle, seeds outside, so nothing hides a seed
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "svg.fonttype": "none", "svg.hashsalt": "bot"})
load = lambda f: json.load(open(f)); s2, s3 = load("results/step-02/all_runs.json"), load("results/step-03/all_runs.json"); o2, o3 = load("results/step-02/original.json"), load("results/step-03/original.json")
assert len(s2) == 30 and len(s3) == 46; rows = []
def row(step, page, x, r, m, q, o): rows.append(dict(step=step, page=page, x=x, seed=r["seed"], run=r["run"], version=m, auc=q["auc"], auc_change=q["auc"] - o["auc"], false_ink=q["false_ink"], false_ink_change=q["false_ink"] - o["false_ink"]))
for r in s2:
    for m in COL: row("step 2 letters", r["test"], str(r["letters"]), r, m, r["scores"][m], o2[r["test"]])
for r in s3:
    if r["kind"] not in ("main", "1letter", "10letters"): continue
    for m in COL:
        for w in r["test"]:
            q = r["scores"][m][w]
            if r["kind"] == "main": row("step 3 length", w, str(r["steps"]), r, m, q, o3[w])
            if w == "prize" and (r["kind"] != "main" or (r["steps"] == 2000 and r["seed"] <= 3)): row("step 3 letters (hint)", w, {"1letter": "1", "main": "3", "10letters": "10"}[r["kind"]], r, m, q, o3[w])
with open("results/figures/data.csv", "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows({k: round(v, 5) if isinstance(v, float) else v for k, v in r.items()} for r in rows)
def pick(step, page, x, m, k): return np.array([r[k] for r in sorted(rows, key=lambda r: r["seed"]) if (r["step"], r["page"], r["x"], r["version"]) == (step, page, x, m)])
def panel(ax, step, page, xs, k, title, sub, labels, scale=1, n=None):
    ax.axhline(0, color=GREY, lw=1.5, ls=(0, (6, 4)), zorder=2); ax.set_axisbelow(True); ax.grid(axis="y", color=GRID, lw=.8); ax.tick_params(length=0)
    for e in ax.spines.values(): e.set_visible(False)
    for m in COL:
        mean = []
        for i, x in enumerate(xs):
            v = pick(step, page, x, m, k) * scale; assert len(v) == n, (step, page, x, m, len(v)); mean.append(v.mean()); jit = np.linspace(-.09, .09, n)
            ax.scatter(i + DOTS[m] + jit, v, s=20, marker=MARK[m], color=COL[m], alpha=.75, edgecolor="white", lw=.5, zorder=6)
        at = np.arange(len(xs)) + SIDE[m]; ax.plot(at, mean, color=COL[m], lw=2, zorder=4, solid_capstyle="round"); ax.scatter(at, mean, s=62, marker=MARK[m], color=COL[m], edgecolor="white", lw=1.6, zorder=5)
    ax.set_xticks(range(len(xs)), labels); ax.set_xlim(-.45, len(xs) - .55); ax.text(0, 1.115, title, transform=ax.transAxes, weight="bold", fontsize=9.5); ax.text(0, 1.035, sub, transform=ax.transAxes, color=GREY, fontsize=8)
def finish(fig, axes, name, title, ylab, better, note):
    fig.text(.012, .955, title, fontsize=12.5, weight="bold"); axes[0].set_ylabel(ylab); lo = min(a.get_ylim()[0] for a in axes[:1])
    h = [Line2D([], [], color=COL[m], marker=MARK[m], ms=7, mec="white", lw=2, label=NAME[m]) for m in COL] + [Line2D([], [], color=GREY, marker="o", ms=4.5, lw=0, alpha=.6, label="One seed"), Line2D([], [], color=GREY, lw=1.5, ls=(0, (4, 3)), label="Original Argus V3")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(.005, .94), ncol=4, frameon=False, fontsize=8.5, handletextpad=.5, columnspacing=1.6); fig.text(.012, .016, better + "  " + note, fontsize=7.8, color=GREY)
    for e in ("png", "svg"): fig.savefig(f"results/figures/{name}.{e}", dpi=200, facecolor="white", metadata={"Date": None} if e == "svg" else {"Software": None})
    plt.close(fig)
def fig3(k, scale, specs, widths):
    fig, ax = plt.subplots(1, len(specs), figsize=(9.2, 4.3), sharey=True, gridspec_kw={"width_ratios": widths}); fig.subplots_adjust(left=.078, right=.99, top=.725, bottom=.165, wspace=.09)
    for a, s in zip(ax, specs): panel(a, *s[:3], k, *s[3:6], scale=scale, n=s[6]); a.set_xlabel(s[7])
    return fig, ax
L = ["100", "500", "2,000", "8,000"]; LL = ("100", "500", "2000", "8000")
f, a = fig3("auc_change", 1, [("step 2 letters", "w058", ("1", "3", "all"), "PHerc. 1447, page w058", "5 seeds, 500 steps", ["1", "3", "all 12"], 5, "Training letters"), ("step 2 letters", "w060", ("1", "3", "all"), "PHerc. 1447, page w060", "5 seeds, 500 steps", ["1", "3", "all 10"], 5, "Training letters"), ("step 3 letters (hint)", "prize", ("1", "3", "10"), "PHerc. 0846A, main page", "Hint only: 3 seeds, 2,000 steps", ["1", "3", "10"], 3, "Training letters")], [1, 1, 1])
finish(f, a, "1-letters", "With one letter, the blend is safer than normal tuning", "AUC, change from the original", "Above the dashed line is better than the original.", "Large marks are averages. Each run is tested on a page it did not train on.")
f, a = fig3("auc_change", 1, [("step 3 length", "prize", LL, "PHerc. 0846A, main page", "Expert-read letters. This page decides the verdict", L, 8, "Training steps"), ("step 3 length", "abf2", LL, "PHerc. 0846A, second page", "Letters by eye, not approved by an expert", L, 8, "Training steps")], [1, 1])
finish(f, a, "2-training-length", "On the main page, long training hurts normal tuning more than the blend", "AUC, change from the original", "Above the dashed line is better than the original.", "Large marks are averages. 8 seeds, 3 training letters.")
f, a = fig3("false_ink_change", 100, [("step 3 length", "prize", LL, "0846A main page, by length", f"8 seeds. Original: {o3['prize']['false_ink']:.1%}", L, 8, "Training steps"), ("step 3 length", "abf2", LL, "0846A second page, by length", f"8 seeds. Original: {o3['abf2']['false_ink']:.1%}", L, 8, "Training steps"), ("step 2 letters", "w058", ("1", "3", "all"), "1447 w058, by letters", f"5 seeds. Original: {o2['w058']['false_ink']:.1%}", ["1", "3", "all 12"], 5, "Training letters"), ("step 2 letters", "w060", ("1", "3", "all"), "1447 w060, by letters", f"5 seeds. Original: {o2['w060']['false_ink']:.1%}", ["1", "3", "all 10"], 5, "Training letters")], [4, 4, 3, 3])
finish(f, a, "3-false-ink", "False ink usually falls, but not on every page or seed", "False ink, change in points", "Below the dashed line is better.", "False ink: blank papyrus marked as ink when 80% of the real ink is found. Large marks are averages.")
for st in ("step 2 letters", "step 3 length", "step 3 letters (hint)"):
    for pg in sorted({r["page"] for r in rows if r["step"] == st}):
        for x in dict.fromkeys(r["x"] for r in rows if r["step"] == st): print(st, pg, x, *[f"{m}: AUC {pick(st, pg, x, m, 'auc').mean():.4f} ({pick(st, pg, x, m, 'auc_change').mean():+.4f}), false ink {pick(st, pg, x, m, 'false_ink').mean():.1%}, worse than original {int((pick(st, pg, x, m, 'auc_change') < 0).sum())}/{len(pick(st, pg, x, m, 'auc'))};" for m in COL])
