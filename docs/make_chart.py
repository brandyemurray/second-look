"""Draws docs/images/comparison.png from the recorded results. Run: python docs/make_chart.py (needs matplotlib)"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROWS = ["Keyword filter", "Second Look,\npattern reader", "Second Look,\nClaude reader"]
PANELS = [("Qualified people\nscreened out", 26, [12, 0, 0]), ("Unqualified people\nlet through", 14, [5, 0, 3]), ("Applicants asked\na question", 40, [0, 20, 6])]
INK, MUTED, BAR = "#1C2624", "#5B6865", "#1F7A74"
plt.rcParams["font.family"] = "DejaVu Sans"
fig, axes = plt.subplots(1, 3, figsize=(12, 5.2), sharey=True, facecolor="#FBFBF9")
for ax, (title, total, vals) in zip(axes, PANELS):
    ax.set_facecolor("#FBFBF9")
    ax.barh(range(3), [v / total for v in vals], height=.38, color=BAR)
    for y, v in enumerate(vals):
        ax.text(v / total + .02, y, str(v), va="center", fontsize=17, color=INK, fontweight="bold")
    ax.set_title(f"{title}", loc="left", fontsize=13, color=INK, fontweight="bold", pad=24)
    ax.text(0, 1.03, f"out of {total}", transform=ax.transAxes, fontsize=11, color=MUTED)
    ax.set_xlim(0, .62); ax.set_xticks([]); ax.set_yticks(range(3), ROWS, fontsize=12, color=INK); ax.invert_yaxis()
    ax.tick_params(length=0)
    for s in ("top", "right", "bottom"): ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#B9C4C0")
fig.text(.012, .955, "Asking beats guessing, but a smarter reader can guess too", fontsize=17, color=INK, fontweight="bold")
fig.text(.012, .02, "40 fictional applicants, after simulated honest answers. Bars show the share of each group. Claude reader: one run, claude-haiku-5-5, Dec 31, 2026.", fontsize=10, color=MUTED)
fig.subplots_adjust(left=.135, right=.985, top=.74, bottom=.1, wspace=.12)
fig.savefig("docs/images/comparison.png", dpi=150)
