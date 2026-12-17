"""Vector export of the coupled study's rectilinear, nearest-sample maps."""
from collections import defaultdict
from io import BytesIO
import xml.etree.ElementTree as ET

import matplotlib as mpl
import numpy as np


SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}"


def draw_bins(group, rgba):
    """Represent each run of equally coloured bins by a unit-width SVG stroke."""
    if not np.isin(rgba[:, :, 3], [0, 255]).all():
        raise ValueError("Expected opaque colours or fully masked bins")
    # Vertical runs often encode the smooth phi dependence more compactly.
    codes = np.ascontiguousarray(rgba).view(np.uint32).reshape(rgba.shape[:2])
    if np.count_nonzero(np.diff(codes, axis=0)) < np.count_nonzero(np.diff(codes, axis=1)):
        codes, rgba = codes.T, rgba.transpose(1, 0, 2)
        group.set("transform", "matrix(0 1 1 0 0 0)")
    paths = defaultdict(list)
    for y, row in enumerate(codes):
        bounds = np.r_[0, np.flatnonzero(np.diff(row)) + 1, len(row)]
        for x, end in zip(bounds[:-1], bounds[1:]):
            color = rgba[y, x]
            if color[3]:
                paths[color[:3].tobytes()].append(f"M{x} {y}h{end-x}")
    for color, runs in paths.items():
        ET.SubElement(group, SVG+"path", stroke="#"+color.hex(), d="".join(runs),
                      transform="translate(0 .5)")


def save_svg(fig, path):
    """Keep native plot geometry, replacing each image with its exact data grid."""
    ET.register_namespace("", SVG[1:-1])
    ET.register_namespace("xlink", XLINK[1:-1])
    images = {}
    for ax in fig.axes:
        for artist in ax.images:
            gid = f"grid-{len(images)}"
            artist.set_gid(gid)
            images[gid] = artist
        for artist in ax.collections:
            artist.set_rasterized(False)  # Matplotlib rasterizes long colour bars.
    buf = BytesIO()
    with mpl.rc_context({"svg.hashsalt": "nODD-coupled", "svg.fonttype": "path",
                         "image.composite_image": False}):
        fig.savefig(buf, format="svg", facecolor="white", metadata={"Date": None})
    # Matplotlib writes spaces before newlines in generated path data.
    raw = b"\n".join(line.rstrip() for line in buf.getvalue().splitlines()) + b"\n"
    if not images:
        path.write_bytes(raw)
        return

    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root = ET.fromstring(raw, parser=parser)
    defs = root.find(SVG+"defs")
    grids = {}
    for node in root.iter(SVG+"image"):
        image = images.pop(node.get("id"))
        if image.origin != "lower" or image.get_interpolation() != "nearest":
            raise ValueError("Expected a lower-origin nearest-sample map")
        rgba = image.to_rgba(image.get_array(), bytes=True)
        ny, nx = rgba.shape[:2]
        key = (rgba.shape, rgba.tobytes())
        if key not in grids:
            gid = grids[key] = f"cells-{len(grids)}"
            group = ET.SubElement(defs, SVG+"g", id=gid, fill="none",
                                  **{"shape-rendering": "crispEdges", "stroke-linecap": "butt"})
            draw_bins(group, rgba)
        # Map cell edges into the original axes, retaining Matplotlib's clip
        # group for both the full maps and the cropped forward panels.
        left, right, bottom, top = image.get_extent()
        xy = image.axes.transData.transform([(left, bottom), (right, top)])
        (x0, y0), (x1, y1) = xy * (72 / fig.dpi)
        sy = (y0-y1)/ny
        y0 = fig.get_figheight()*72 - y0
        sx = (x1-x0)/nx
        node.tag = SVG+"use"
        node.attrib.pop(XLINK+"href")
        for attr in ("x", "y", "width", "height"):
            node.attrib.pop(attr, None)
        node.set(XLINK+"href", "#"+grids[key])
        node.set("transform", f"translate({x0} {y0}) scale({sx} {sy})")
    if images:
        raise ValueError(f"Missing SVG panels: {list(images)}")
    ET.indent(root)
    path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")
