"""Reusable Axin scientific-figure defaults, independent of project/data paths."""
from pathlib import Path
import matplotlib as mpl
from matplotlib import font_manager
PALETTE = dict(blue="#155382", green="#008278", orange="#C95B29", purple="#715496", ink="#193549", grey="#748598")

def apply_style(chinese=False):
    """Call before making plots; explicit publication/user styles take precedence."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    preferred = (["Microsoft YaHei", "Noto Sans CJK SC", "SimHei", "Arial", "DejaVu Sans"]
                 if chinese else ["Arial", "Liberation Sans", "DejaVu Sans"])
    fonts = [f for f in preferred if f in installed] or ["DejaVu Sans"]
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": fonts, "font.size": 8,
        "xtick.labelsize": 7.2, "ytick.labelsize": 7.2, "axes.labelsize": 8,
        "axes.titlesize": 9, "axes.titleweight": "bold", "text.color": PALETTE["ink"],
        "axes.labelcolor": PALETTE["ink"], "axes.titlecolor": PALETTE["ink"],
        "xtick.color": PALETTE["ink"], "ytick.color": PALETTE["ink"], "axes.edgecolor": PALETTE["ink"],
        "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .65,
        "legend.frameon": False, "legend.fontsize": 7.3, "pdf.fonttype": 42,
        "svg.fonttype": "none", "axes.unicode_minus": True, "lines.linewidth": 1.1,
        "path.simplify": False, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "axes.prop_cycle": mpl.cycler(color=[PALETTE[x] for x in ("blue","green","orange","purple","grey")]),
    })
    return dict(PALETTE)

def panel_title(ax, letter, title):
    ax.set_title(f"{letter}   {title}", loc="left", pad=8)

def save_figure(fig, output_stem, *, dpi=450, tight=False, overwrite=False):
    """Save editable vector and raster outputs. Preserve declared canvas by default."""
    stem = Path(output_stem)
    paths = [stem.parent / (stem.name + "." + ext) for ext in ("pdf", "svg", "png")]
    if not overwrite and any(p.exists() for p in paths):
        raise FileExistsError("Choose a new output stem or explicitly authorize overwrite.")
    stem.parent.mkdir(parents=True, exist_ok=True)
    kwargs = dict(facecolor="white")
    if tight:
        kwargs.update(bbox_inches="tight", pad_inches=.08)
    for p in paths:
        fig.savefig(p, dpi=dpi, **kwargs)
    return paths
