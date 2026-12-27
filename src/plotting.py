"""Ortak grafik stili."""
import matplotlib.pyplot as plt

from liverlens import FIGURES

BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9c9c9c"
CLASS_COLORS = {0: BLUE, 1: ORANGE}
CLASS_NAMES = {0: "Kullanmıyor (N)", 1: "Kullanıyor (Y)"}


def set_style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#c8c8c8", "axes.labelcolor": "#444444",
        "xtick.color": "#444444", "ytick.color": "#444444",
        "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True,
        "legend.frameon": False, "lines.linewidth": 2})


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png")
