"""Shared chart style for the research notebook.

One look for every figure: validated categorical palette (slot order is fixed and never cycled),
recessive grid and axes, thin marks, titles that state what the chart shows.
"""
from pathlib import Path
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))

# Reference palette (light mode). Fixed order: slot 1 = departures, slot 2 = arrivals everywhere.
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXT, TEXT2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
DIR_COLOR = {"D": BLUE, "A": ORANGE}
DIR_NAME = {"D": "Departures", "A": "Arrivals"}


def setup():
    mpl.rcParams.update({
        "figure.figsize": (8, 3.6), "figure.dpi": 110, "savefig.dpi": 110,
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
        "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.titlepad": 10, "axes.labelcolor": TEXT2, "axes.edgecolor": GRID, "text.color": TEXT,
        "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "lines.linewidth": 2, "lines.markersize": 6, "legend.frameon": False,
        "axes.prop_cycle": mpl.cycler(color=[BLUE, ORANGE, AQUA, YELLOW]),
    })


def caption(ax, text):
    """Caveat/source line at the bottom of the figure, so it travels with the image."""
    ax.figure._caption = text


def time_axis(ax):
    """Israel-time date axis: 'dd.mm HH:MM'."""
    import matplotlib.dates as mdates
    loc = mdates.AutoDateLocator(minticks=4, maxticks=8, tz="Asia/Jerusalem")
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m\n%H:%M", tz="Asia/Jerusalem"))


def rtl(md: str):
    """Hebrew prose generated from the data (numbers update on every run)."""
    display(Markdown(f'<div dir="rtl">\n\n{md}\n\n</div>'))


def done(fig=None):
    fig = fig or plt.gcf()
    cap = getattr(fig, "_caption", None)
    if cap:
        fig.tight_layout(rect=[0, 0.07, 1, 1])
        fig.text(0.01, 0.015, cap, fontsize=8, color=TEXT2, ha="left", va="bottom")
    else:
        fig.tight_layout()
    plt.show()


def clean_name(s: str) -> str:
    return " ".join(str(s).split()).title().replace("El Al Israel Airlines", "El Al")
