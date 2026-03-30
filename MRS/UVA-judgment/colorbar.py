# Matplotlib library
import numpy as np
import cmasher as cmr
import matplotlib as mpl

# Function import
import matplotlib.pyplot as plt
from matplotlib import patches
from matplotlib.path import Path
from os.path import join as opj
from watermark import watermark

def bm_cbar(cb_range, figsize, lab_title, opath, cm, cond_title="", title_c="black",
    orien="horizontal", asymmetric=False, bg_blk=False, wo_tick=False, font=8):
    """Round edge colorbar for Brain activation maps
    Takes in specific plotting parameters, plot, save out and return the
    matplotlib(MPL) colormap instance.

    args:
        cb_range        : list, two items state the ranges between [min, max].
        figsize         : tuple, figure size of the colorbar. note: for visable title, y-axis must be above 0.9.
        lab_title       : str, labeling colorbar
        opath           : str, of output path
        cm              : MPL colormap instance
        cond_title      : str, condition title
        title_c         : str, a matplotlib color
        orien           : str, orientation of the colorbar, default is 'horizontal'.
        asymmetric      : default = Fasle, if true, set cmap to full spects
        bg_blk          : bool, black background
        wo_tick         : bool, without ticks
        font            : int, fontsize

    reture:
        fig      : MPL figure instance
    """

    # Colorbar config
    font_size = font  # Adjust as appropriate.
    tick_size = 6
    portion_bar = 0.75

    # Matplotlib figure configuration
    shape = Path
    fig, ax = plt.subplots(figsize=figsize)
    # ax.set_position([0.1, 0.1, 0.5, 0.5]
    fig.subplots_adjust(bottom=portion_bar)

    # Figure suptitle configuration
    if cond_title:
        fig.suptitle(cond_title, size=font_size, color=title_c)

        # Adjust position for suptitle
        box = ax.get_position()
        box.y0 = box.y0 - 0.10
        box.y1 = box.y1 - 0.10
        ax.set_position(box)

    if bg_blk:
        tick_co = "white"
    else:
        tick_co = "black"

    # Colorbar configuration
    # Color spectrum
    if asymmetric:
        low_spec = 0
        hi_spec = 1.0
    else:
        low_spec = 0.5
        hi_spec = 1.0
    cmap = cmr.get_sub_cmap(cm, low_spec, hi_spec)

    # Range of color toward normality
    norm = mpl.colors.Normalize(vmin=cb_range[0], vmax=cb_range[1])

    # Plot colorbar
    cb1 = mpl.colorbar.ColorbarBase(ax, cmap=cmap, norm=norm, orientation=orien)
    cb1.set_label(lab_title, size=font_size, color=tick_co)
    cb1.ax.tick_params(
        labelsize=tick_size,
        grid_color=tick_co,
        colors=tick_co,
        color=tick_co,
        labelcolor=tick_co,
    )
    cb1.outline.set_visible(False)
    cb1.outline.set_edgecolor(tick_co)

    # Extend colorbar
    bot = -0.05
    top = 1.05

    # Upper bound
    xy = np.array([[0, 1], [0, top], [1, top], [1, 1]])
    if orien == "horizontal":
        xy = xy[:, ::-1]

    # Make Bezier curve
    curve = [
        shape.MOVETO,
        shape.CURVE4,
        shape.CURVE4,
        shape.CURVE4,
    ]

    color = cb1.cmap(cb1.norm(cb1._values[-1]))
    patch = patches.PathPatch(
        Path(xy, curve),
        facecolor=color,
        linewidth=0,
        antialiased=False,
        transform=cb1.ax.transAxes,
        clip_on=False,
    )
    cb1.ax.add_patch(patch)

    # Lower bound
    xy = np.array([[0, 0], [0, bot], [1, bot], [1, 0]])
    if orien == "horizontal":
        xy = xy[:, ::-1]

    color = cb1.cmap(cb1.norm(cb1._values[0]))
    patch = patches.PathPatch(
        Path(xy, curve),
        facecolor=color,
        linewidth=0,
        antialiased=False,
        transform=cb1.ax.transAxes,
        clip_on=False,
    )
    cb1.ax.add_patch(patch)

    # Outline of the color bar
    xy = np.array(
        [[0, 0], [0, bot], [1, bot], [1, 0], [1, 1], [1, top], [0, top], [0, 1], [0, 0]]
    )
    if orien == "horizontal":
        xy = xy[:, ::-1]

    # Make Bezier curve
    curve = [
        shape.MOVETO,
        shape.CURVE4,
        shape.CURVE4,
        shape.CURVE4,
        shape.LINETO,
        shape.CURVE4,
        shape.CURVE4,
        shape.CURVE4,
        shape.LINETO,
    ]
    path = Path(xy, curve, closed=True)
    patch = patches.PathPatch(
        path, facecolor="None", lw=0, transform=cb1.ax.transAxes, clip_on=False
    )
    cb1.ax.add_patch(patch)
    cb1.outline.set_visible(False)
    cb1.outline.set_edgecolor(tick_co)

    if wo_tick:
        cb1.ax.set_xticks([0, 2, 4, 6, 8, 10], ["", "", "", "", "", ""])

    # Save out images
    fig.savefig(opath, dpi=300, transparent=True)
    return fig

# print(watermark(iversions = True, globals_ = globals()))
# cmasher   : 1.6.3
# numpy     : 1.21.6
# matplotlib: 3.6.2
