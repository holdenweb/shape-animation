from matplotlib import pyplot as plt
from matplotlib import animation
from matplotlib.patches import Wedge, Circle, Polygon
from matplotlib.transforms import Affine2D
from math import pi, sqrt
import numpy as np
import random

# typing hacks
from collections.abc import Iterator
from matplotlib.axes import Axes

# --- GLOBAL/INIT SETUP ---
# Define parameters
nx = 20
ny = 20
FRAMES = 200
ARC_LINEWIDTH = 3


class MyArc(Wedge):
    """
    A filled, annular segment (Wedge) used to represent a thick arc.
    The visible width is defined by the 'width' parameter, which scales with data units.
    """


    def __init__(self, args, **kwargs):
        # Calculate arc center (90-degree arc, convex to the left)
        # For a 90-degree arc, the center is at distance r from both endpoints
        # where r = distance_between_endpoints / sqrt(2)
        thickness, x1, y1, x2, y2 = args
        dx = x2 - x1
        dy = y2 - y1
        distance = np.sqrt(dx**2 + dy**2)
        radius = distance / np.sqrt(2)

        # Midpoint between endpoints
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2

        # Perpendicular direction (to the right of the line from p1 to p2)
        # Rotate the direction vector 90 degrees clockwise
        perp_x = dy
        perp_y = -dx
        perp_length = np.sqrt(perp_x**2 + perp_y**2)
        perp_x /= perp_length
        perp_y /= perp_length

        # Center is at midpoint + perpendicular * (radius / sqrt(2))
        # For a 90-degree arc, distance from midpoint to center is r/sqrt(2)
        offset = radius / np.sqrt(2)
        center_x = mid_x - perp_x * offset
        center_y = mid_y - perp_y * offset
        self.centre = (center_x, center_y)
        self.centroid = (mid_x, mid_y)

        # Calculate angles
        angle1 = np.degrees(np.arctan2(y1 - center_y, x1 - center_x))
        angle2 = np.degrees(np.arctan2(y2 - center_y, x2 - center_x))

        # Ensure we draw the correct 90-degree arc
        # Normalize angles to ensure we go counterclockwise from angle1 to angle2
        if angle2 < angle1:
            angle2 += 360
        if angle2 - angle1 > 180:
            angle1, angle2 = angle2, angle1 + 360

        # 1. Determine the thickness ('width' in data units)
        # We need to use a value from the source data/kwargs for the thickness.
        # Since the original patch used 'linewidth', we'll accept a 'thickness' kwarg
        # or use a default if not found in the source data.
        thickness = kwargs.pop(
            'thickness', 0.05
        )  # Assume a thickness of 0.05 if not specified

        # 2. Set the desired colors and properties.
        arc_color = kwargs.pop('color', kwargs.pop('ec', 'black'))  # Get desired color

        # Create the annular segment (Wedge with thickness)
        super().__init__(
            self.centre,
            radius,  # Outer radius (r)
            theta1=angle1,
            theta2=angle2,
            width=thickness,  # Defines the thickness of the filled ring segment (in data units)
            # Crucial: Set properties to meet the new spec
            linewidth=0.0,  # NO outline (avoids scaling issues)
            edgecolor='none',  # NO outline
            facecolor=arc_color,  # Fill the width with the arc color
            **kwargs,
        )

        self.arc_width = thickness

    # def __init__(self, thickness, coords, *args, **kwargs):
    # x1, y1, x2, y2 = coords
    ## Calculate arc center (90-degree arc, convex to the left)
    ## For a 90-degree arc, the center is at distance r from both endpoints
    ## where r = distance_between_endpoints / sqrt(2)

    # dx = x2 - x1
    # dy = y2 - y1
    # distance = np.sqrt(dx**2 + dy**2)
    # radius = distance / np.sqrt(2)

    ## Midpoint between endpoints
    # mid_x = (x1 + x2) / 2
    # mid_y = (y1 + y2) / 2

    ## Perpendicular direction (to the right of the line from p1 to p2)
    ## Rotate the direction vector 90 degrees clockwise
    # perp_x = dy
    # perp_y = -dx
    # perp_length = np.sqrt(perp_x**2 + perp_y**2)
    # perp_x /= perp_length
    # perp_y /= perp_length

    ## Center is at midpoint + perpendicular * (radius / sqrt(2))
    ## For a 90-degree arc, distance from midpoint to center is r/sqrt(2)
    # offset = radius / np.sqrt(2)
    # center_x = mid_x - perp_x * offset
    # center_y = mid_y - perp_y * offset
    # self.centre = (center_x, center_y)
    # self.centroid = (mid_x, mid_y)

    ## Calculate angles
    # angle1 = np.degrees(np.arctan2(y1 - center_y, x1 - center_x))
    # angle2 = np.degrees(np.arctan2(y2 - center_y, x2 - center_x))

    ## Ensure we draw the correct 90-degree arc
    ## Normalize angles to ensure we go counterclockwise from angle1 to angle2
    # if angle2 < angle1:
    # angle2 += 360
    # if angle2 - angle1 > 180:
    # angle1, angle2 = angle2, angle1 + 360

    ## Create arc patch
    # super().__init__(
    # self.centre,
    # 2 * radius,
    # 2 * radius,
    # angle=0,
    # theta1=angle1,
    # theta2=angle2,
    # color='black',
    # linewidth=ARC_LINEWIDTH,
    # )


class MyPolygon(Polygon):

    def __init__(self, coords, *args, **kwargs):
        points = pairs_of(coords)
        self.centroid = tuple(sum(q) / len(q) for q in zip(*points))
        super().__init__(points, *args, **kwargs)


class MyCircle(Circle):

    def __init__(self, coords, *args, **kwargs):
        self.centroid, (px, py) = pairs_of(coords)
        cx, cy = self.centroid
        radius = sqrt((px - cx) ** 2 + (py - cy) ** 2)
        super().__init__(self.centroid, radius, *args, **kwargs)


class ShapeDefinition:

    def __init__(self, shape, theta, s, xt, yt, *args, **kwargs):
        patch_type = lambda shape: (
            MyPolygon
            if shape == "poly"
            else MyCircle if shape == "dot" else MyArc if shape == "arc" else None
        )
        p_type = patch_type(shape)
        self.patch = p = p_type(*args, color='black', **kwargs)
        p.theta = theta
        p.s = s
        p.t = (xt, yt)
        p.lw = p.get_linewidth()
        p.shape = shape
        p.theta = 1 + (8 * pi * random.random())
        p.s = 10 * random.random()
        p.t = (random.random() * 5 - 2.5, random.random() * 5 - 2.5)


def pairs_of(coords):
    points = list((coords[i], coords[i + 1]) for i in range(0, len(coords), 2))
    return points


def marshal(data, coords) -> list[ShapeDefinition]:
    """
    Parse data string and plot shapes using matplotlib patches.

    Parameters:
    -----------
    data : str
        Multi-line string with shape definitions
    coords : dict
        Dictionary mapping coordinate keys (e.g., 'x0', 'y2') to numerical values
    """
    lines = data.strip().splitlines()

    result = []
    for line in lines:
        if not (line := line.strip()):
            continue

        parts = line.strip().split()
        shape_type, theta, s, tx, ty, *coord_keys = parts
        coord_values = [
            coords[k] if 'x' in k or 'y' in k else float(k) for k in coord_keys
        ]
        result.append(
            ShapeDefinition(
                shape_type, float(theta), float(s), float(tx), float(ty), coord_values
            )
        )

    return result


def draw_scene(
    patch_list: Iterator[MyArc | MyCircle | MyPolygon], i: int, ax: Axes, visible=True
):
    progress = 1 - i / FRAMES
    for cp in patch_list:

        scale_factor = 1 + (cp.s - 1) * progress
        cp.set_linewidth(cp.lw * scale_factor)

        ## 1. Calculate the rotation and translation for frame 'i'
        theta_rad = cp.theta * progress  # Full rotation over 200 frames
        center_x, center_y = cp.centroid
        xt, yt = np.array(cp.t) * progress

        # Define the pre-rotation translation (Move center TO origin)
        x_to_origin = -center_x
        y_to_origin = -center_y

        # Define the post-rotation translation (Move origin BACK to center)
        x_from_origin = center_x
        y_from_origin = center_y

        # 2. Define the combined Affine Transform
        tfm = Affine2D()

        # 2a. Translate to Origin
        tfm = tfm.translate(x_to_origin, y_to_origin)

        # 2b. Rotate (The ONLY operation done at the origin)
        tfm = tfm.rotate(theta_rad)

        # 2c. Translate back from Origin (restores the patch's original position)
        tfm = tfm.translate(x_from_origin, y_from_origin)

        tfm = tfm.scale(scale_factor)

        # 2d. Apply the Animation Offset (The final translation)
        tfm = tfm.translate(xt, yt)

        # 3. Apply the combined transform to the existing patch
        cp.set_transform(tfm + ax.transData)
        cp.set_visible(visible)


def init(
    patch_list: Iterator[MyArc | MyCircle | MyPolygon], ax: Axes
) -> Iterator[MyArc | MyCircle | MyPolygon]:
    draw_scene(patch_list, FRAMES, ax, visible=False)
    return patch_list


def animate(
    i, patch_holders: list[MyArc | MyCircle | MyPolygon], ax: Axes
) -> Iterator[MyArc | MyCircle | MyPolygon]:
    """
    Updates the position and rotation of a list of patches for each frame 'i'.
    """
    draw_scene(my_patches := [cp.patch for cp in patch_holders], i + 1, ax)
    # 4. Return the list of modified artists (required for blitting)

    return my_patches


if __name__ == "__main__":

    X = [
        15,
        175,
        615,
        785,
        882,
        962,
        1141,
        1214,
        1291,
        1379,
        1439,
        1530,
        1615,
        1679,
        1717,
        1851,
        1925,
        2085,
        2215,
        100,
    ]
    Y = [87, 935, 1046, 1144, 1257, 2109, 2197, 2287]

    # Standardise the X and Y ranges
    # This is the format the values should be
    # stored in, and why they are referenced
    # symbolically in the logo specification.
    minx, miny = min(X), min(Y)
    XX = np.array(X, dtype="f") - minx
    YY = np.array(Y, dtype="f") - miny

    maxx, maxy = max(X), max(Y)
    XX = XX / maxx
    YY = YY / maxy

    # Data comprising the Holden Web logo
    data = """\
poly 2 3 1 1 x0 y1 x0 y4 x1 y4 x1 y1
poly 0 1 0 0 x0 y2 x0 y3 x3 y3 x3 y2
poly 0 1 0 0 x2 y1 x2 y4 x3 y4 x3 y1
poly 0 1 0 0 x5 y1 x6 y1 x9 y4 x7 y4
poly 0 1 0 0 x9 y4 x7 y4 x10 y1 x12 y1
poly 0 1 0 0 x10 y1 x12 y1 x15 y4 x13 y4
poly 0 1 0 0 x15 y4 x13 y4 x16 y1 x17 y1
arc 3 4 0.15 0.15 x18 x8 y0 x8 y5
dot 0 1 0 0 x8 y5 x9 y5
dot 0 1 0 0 x8 y0 x9 y0
"""

    coords = {}
    for i, x in enumerate(XX):
        coords[f"x{i}"] = x
    for i, y in enumerate(YY):
        coords[f"y{i}"] = -y + 1

    shape_specs: list[ShapeDefinition] = marshal(data, coords)
    # Setup figure and axes
    fig, ax = plt.subplots()
    ax.set_aspect(1)
    ax.set_xlim(-4, 4)  # Added margin for translation
    ax.set_ylim(-4, 4)

    # Add patches to axes
    for holder in shape_specs:
        ax.add_patch(holder.patch)
        holder.patch.set_visible(False)

    # Note: init_func must accept the arguments passed via fargs.
    # It's cleaner here to initialize outside and just pass the object directly.

    anim = animation.FuncAnimation(
        fig,
        animate,
        # Pass the rectangle object as a fixed argument to 'animate'
        fargs=(shape_specs, ax),
        init_func=lambda: init(
            (sp.patch for sp in shape_specs), ax
        ),  # Use a lambda to call init correctly
        frames=FRAMES,
        interval=20,
        blit=True,
        # repeat_delay=8000,
        repeat=False,
    )

    plt.show()
    print("Done!")
