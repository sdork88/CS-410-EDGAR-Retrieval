from functools import partial

from matplotlib.axes import Axes
from matplotlib.backend_bases import MouseEvent
from matplotlib.collections import PathCollection
from matplotlib.figure import Figure
from matplotlib.text import Annotation

def show_tooltip(event: MouseEvent, axes: Axes, annotation: Annotation,
                 collections: list[PathCollection], tooltips: list[list[str]]) -> None:
    """Show the tooltip of the point under the mouse, or hide it.

    Args:
        event (MouseEvent): Mouse movement event.
        axes (Axes): Axes where the points are drawn.
        annotation (Annotation): Text box used as tooltip.
        collections (list[PathCollection]): Drawn point groups, from bottom to top.
        tooltips (list[list[str]]): Tooltip texts of each group, same order as collections.

    Returns:
        None
    """
    if event.inaxes == axes:
        # Check the top groups first
        for collection, texts in zip(reversed(collections), reversed(tooltips)):
            contains, info = collection.contains(event)
            if contains:
                index = info["ind"][0]
                annotation.xy = collection.get_offsets()[index]
                annotation.set_text(texts[index])
                annotation.set_visible(True)
                event.canvas.draw_idle()
                return
    if annotation.get_visible():
        annotation.set_visible(False)
        event.canvas.draw_idle()

def attach_tooltip(figure: Figure, axes: Axes, collections: list[PathCollection],
                   tooltips: list[list[str]]) -> None:
    """Show a tooltip with the given text when the mouse is over a point.

    Args:
        figure (Figure): Figure whose canvas receives the mouse events.
        axes (Axes): Axes where the points are drawn.
        collections (list[PathCollection]): Drawn point groups, from bottom to top.
        tooltips (list[list[str]]): Tooltip texts of each group, same order as collections.

    Returns:
        None
    """
    annotation = axes.annotate("", xy = (0, 0), xytext = (12, 12), textcoords = "offset points",
                               bbox = dict(boxstyle = "round", fc = "white", ec = "gray"),
                               fontsize = 8, zorder = 10)
    annotation.set_visible(False)
    figure.canvas.mpl_connect("motion_notify_event", partial(
        show_tooltip, axes = axes, annotation = annotation,
        collections = collections, tooltips = tooltips))