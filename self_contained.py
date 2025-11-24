from matplotlib import pyplot as plt
from matplotlib import animation
from matplotlib.axis import Axis
from matplotlib.patches import Wedge, Circle, Polygon, Rectangle
from matplotlib.transforms import Affine2D, Bbox
from math import pi, sqrt
import numpy as np
import random
import pytweening

# typing hacks
from matplotlib.axes import Axes

# --- GLOBAL/INIT SETUP ---
# Define parameters
nx = 20
ny = 20
ARC_LINEWIDTH = 3


# Non-standardised logo coordinate data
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
    75,
]
Y = [87, 935, 1046, 1144, 1257, 2109, 2197, 2287]

# Data comprising the Holden Web logo
data = """\
poly 2 3 1 1 x0 y1 x0 y4 x1 y4 x1 y1
poly 0 1 0 0 x0 y2 x0 y3 x3 y3 x3 y2
poly 0 1 0 0 x2 y1 x2 y4 x3 y4 x3 y1
poly 0 1 0 0 x5 y1 x6 y1 x9 y4 x7 y4
poly 0 1 0 0 x9 y4 x7 y4 x10 y1 x12 y1
poly 0 1 0 0 x10 y1 x12 y1 x15 y4 x13 y4
poly 0 1 0 0 x15 y4 x13 y4 x16 y1 x17 y1
arc 3 4 0.15 0.15 x19 x8 y0 x8 y5
dot 0 1 0 0 x8 y5 x9 y5
dot 0 1 0 0 x8 y0 x9 y0
"""

# Animation parameters
ANI_FRAMES = STILL_START = 200
STILL_FRAMES = 50
ZOOM_START = STILL_START + STILL_FRAMES
ZOOM_FRAMES = 150
TOTAL_FRAMES = ZOOM_START + ZOOM_FRAMES


class ShapeDefinition:


    def __init__(
        self, theta: float, s: float, xt: float, yt: float, shape: str, *args, **kwargs
    ):
        shapes: dict[str, type[MyPatch]] = {
            "poly": MyPolygon,
            "dot": MyCircle,
            "arc": MyArc,
        }
        p_type: type[MyPatch] = shapes[shape]
        self.patch: MyPatch = p_type(self, *args, color='black', **kwargs)
        self.theta = theta
        self.s = s
        self.t = (xt, yt)
        self.lw = self.patch.get_linewidth()
        self.shape = shape
        self.theta = 1 + (15 * pi * random.random())
        self.s = 10 * random.random()
        self.t = (random.random() * 8 - 4, random.random() * 8 - 4)

    def set_centroid(self, x: float, y: float):
        self.centroid: tuple[float, float] = (x, y)


class MyArc(Wedge):
    """
    A filled, annular segment (Wedge) used to represent a thick arc.
    The visible width is defined by the 'width' parameter, which scales with data units.
    """

    def __init__(self, sh: ShapeDefinition, args, **kwargs):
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
        sh.set_centroid(mid_x, mid_y)

        # Calculate angles
        angle1 = np.degrees(np.arctan2(y1 - center_y, x1 - center_x))
        angle2 = np.degrees(np.arctan2(y2 - center_y, x2 - center_x))

        # Ensure we draw the correct 90-degree arc
        # Normalize angles to ensure we go counterclockwise from angle1 to angle2
        if angle2 < angle1:
            angle2 += 360
        if angle2 - angle1 > 180:
            angle1, angle2 = angle2, angle1 + 360

        # 2. Set the desired colors and properties.
        arc_color = kwargs.pop('color', kwargs.pop('ec', 'black'))  # Get desired color

        # Create the annular segment (Wedge with thickness)
        super().__init__(
            self.centre,
            radius + (thickness / 2),  # Outer radius (r)
            theta1=angle1,
            theta2=angle2,
            width=thickness,  # Defines the thickness of the filled ring segment (in data units)
            # Crucial: Set properties to meet the new spec
            linewidth=0.0,  # NO outline (avoids scaling issues)
            edgecolor='none',  # NO outline
            facecolor=arc_color,  # Fill the width with the arc color
            **kwargs,
        )


class MyPolygon(Polygon):

    def __init__(self, shape, coords, *args, **kwargs):
        points = pairs_of(coords)
        shape.set_centroid(*(sum(q) / len(q) for q in zip(*points)))
        super().__init__(points, *args, **kwargs)


class MyCircle(Circle):

    def __init__(self, shape, coords, *args, **kwargs):
        (cx, cy), (px, py) = pairs_of(coords)
        shape.set_centroid(cx, cy)
        radius = sqrt((px - cx) ** 2 + (py - cy) ** 2)
        super().__init__(shape.centroid, radius, *args, **kwargs)


type MyPatch = MyArc | MyCircle | MyPolygon


def pairs_of(coords):
    points = list((coords[i], coords[i + 1]) for i in range(0, len(coords), 2))
    return points




# Insert this function into your code, perhaps before draw_scene
def _update_bounding_box(ax: Axes, patches: list[MyPatch], show_bbox: bool):
    """
    Calculates the combined bounding box for all patches and updates a
    persistent Rectangle object if show_bbox is True.
    """
    # Use a persistent attribute on the Axes to store the bbox rectangle
    bbox_rect: Rectangle = getattr(ax, '_bbox_rect', None)

    if not show_bbox and bbox_rect is not None:
        # Hide the rectangle if it exists but is no longer needed
        bbox_rect.set_visible(False)
        return

    if not show_bbox:
        # Nothing to do if not showing and it doesn't exist
        return

    # Calculate the union of all patch window extents
    # Note: get_window_extent returns the bounding box in figure/display units.
    # The transformation ax.transAxes.inverted() converts these units back to
    # the 0-to-1 range of the Axes, giving a figure-relative Bbox.
    bb = [
        patch.get_window_extent().transformed(ax.transAxes.inverted())
        for patch in patches
        if patch.get_visible() # Only include visible patches
    ]

    if not bb:
        return # Nothing to bound

    bbox: Bbox = Bbox.union(bb)

    if bbox_rect is None:
        # Create the Rectangle on the first call
        bbox_rect = Rectangle(
            bbox.p0,
            bbox.width,
            bbox.height,
            color='red', # Use a visible color
            linewidth=2,
            fill=False, # Don't fill the box
            zorder=10,  # Ensure it draws on top
        )
        # We attach the rectangle to the figure's transform space so it scales
        # with the entire axes view, not the data coordinates.
        bbox_rect.set_transform(ax.transAxes)
        ax.add_patch(bbox_rect)
        ax._bbox_rect = bbox_rect # Store it persistently

    # Update the existing rectangle's position and size
    bbox_rect.set_xy(bbox.p0)
    bbox_rect.set_width(bbox.width)
    bbox_rect.set_height(bbox.height)
    bbox_rect.set_visible(True)

def create_shapes(data: str, coords: dict[str, float]) -> list[ShapeDefinition]:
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
                float(theta), float(s), float(tx), float(ty), shape_type, coord_values
            )
        )

    return result


def init(shape_list: list[ShapeDefinition], ax: Axes) -> list[MyPatch]:
    # Get them on the axes, but keep them invisible until transformed
    return draw_scene(0, shape_list, ax, visible=False)


def draw_scene(
    i: int, shape_defs: list[ShapeDefinition], ax: Axes, visible=True, show_bbox=False
):

    tween_val = pytweening.easeOutCubic(i / ANI_FRAMES)
    progress = 1 - tween_val  # We run backwards ;-)

    patches = []
    for shape in shape_defs:
        cp = shape.patch
        patches.append(cp)
        scale_factor = 1 + (shape.s - 1) * progress

        ## 1. Calculate the rotation and translation for frame 'i'
        theta_rad = shape.theta * progress  # Full rotation over 200 frames
        center_x, center_y = shape.centroid
        xt, yt = np.array(shape.t) * progress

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
        tfm = (
            tfm.rotate(theta_rad)
            .translate(x_from_origin, y_from_origin)
            .scale(scale_factor)
            .translate(xt, yt)
        )

        # 3. Apply the combined transform to the existing patch
        cp.set_visible(visible)
        cp.set_transform(tfm + ax.transData)  # Re-apply the full transform

    # --- Bounding Box Update (NEW/REPLACED LOGIC) ---
    _update_bounding_box(ax, patches, show_bbox)
    # --------------------------------------------------

    return patches


def logo_animation(
    i, shape_list: list[ShapeDefinition], ax: Axes, show_bbox: bool
) -> list[MyPatch]:
    """
    Updates the position and rotation of a list of patches for each frame 'i'.
    """
    return draw_scene(i + 1, shape_list, ax, show_bbox=show_bbox)

def axes_animation(
    i, shape_defs: list[ShapeDefinition], ax: Axes, show_bbox: bool
) -> list[MyPatch]:

    # Get initial and final limits from the axes object
    START_ORIG, START_LIMIT = ax.get_xlim() # Get the limits at the start of the zoom phase
    END_ORIG, END_LIMIT = ax._final_xlim # Use the stored calculated limits

    t = i / ZOOM_FRAMES

    # Interpolate for the X-axis
    current_orig_x = START_ORIG + (END_ORIG - START_ORIG) * t
    current_limit_x = START_LIMIT + (END_LIMIT - START_LIMIT) * t

    # Since the aspect ratio is maintained, Y limits must match X limits
    # Get Y-limits from the stored target limits
    Y_START_ORIG, Y_START_LIMIT = ax.get_ylim()
    Y_END_ORIG, Y_END_LIMIT = ax._final_ylim

    # Interpolate for the Y-axis
    current_orig_y = Y_START_ORIG + (Y_END_ORIG - Y_START_ORIG) * t
    current_limit_y = Y_START_LIMIT + (Y_END_LIMIT - Y_START_LIMIT) * t

    # Set the new axis limits
    ax.set_xlim(current_orig_x, current_limit_x)
    ax.set_ylim(current_orig_y, current_limit_y)

    patches = [s.patch for s in shape_defs]
    _update_bounding_box(ax, patches, show_bbox)
    return patches


def ani_controller(
    i, shape_defs: list[ShapeDefinition], ax: Axes, show_bbox: bool
) -> list[MyPatch]:
    if i < STILL_START:
        return logo_animation(i, shape_defs, ax, show_bbox)
    elif i < ZOOM_START:
        return [s.patch for s in shape_defs]
    else:
        return axes_animation(i - ZOOM_START, shape_defs, ax, show_bbox)


def run_animation(
    X,
    Y,
    data,
    START_ORIG,
    START_LIMIT,
    init,
    show_bbox=False,
) -> animation.FuncAnimation:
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

    coords = {}
    for i, x in enumerate(XX):
        coords[f"x{i}"] = x
    for i, y in enumerate(YY):
        coords[f"y{i}"] = -y + 1

    shape_defs: list[ShapeDefinition] = create_shapes(data, coords)
    # --- NEW LIMITS CALCULATION ---
    # 1. Get the bounding box of the final, un-transformed graphic
    final_bbox_data = get_final_bbox_data(shape_defs)

    # Bounding box dimensions
    width = final_bbox_data.width
    height = final_bbox_data.height
    center_x = final_bbox_data.x0 + width / 2
    center_y = final_bbox_data.y0 + height / 2

    # 2. Determine the limit based on the largest dimension and 95% rule
    # The visible data range should be max(width, height) / 0.95
    # i.e., largest_dim = 95% of the axis span
    largest_dim = max(width, height)
    target_span = largest_dim / 0.95

    # 3. Calculate the new END_ORIG and END_LIMIT to center the graphic
    # The axis span must be 'target_span' on both axes to maintain aspect ratio (ax.set_aspect(1))
    new_end_xlim = (center_x - target_span / 2, center_x + target_span / 2)
    new_end_ylim = (center_y - target_span / 2, center_y + target_span / 2)

    # Setup figure and axes
    fig, ax = plt.subplots()
    fig.set_figwidth(10)
    fig.set_figheight(8)
    ax.set_axis_off()
    ax.set_aspect(1)
    fig.tight_layout()
    # Store the new limits on the axes object for use in the animation loop
    ax._final_xlim = new_end_xlim
    ax._final_ylim = new_end_ylim
    # --------------------------------

    ax.set_xlim(START_ORIG, START_LIMIT)  # Added margin for translation
    ax.set_ylim(START_ORIG, START_LIMIT)

    # Add patches to axes
    for holder in shape_defs:
        ax.add_patch(holder.patch)
        holder.patch.set_visible(False)

    # Note: init_func must accept the arguments passed via fargs.
    # It's cleaner here to initialize outside and just pass the object directly.

    anim = animation.FuncAnimation(
        fig,
        ani_controller,
        # Pass the rectangle object as a fixed argument to 'animate'
        fargs=(shape_defs, ax, show_bbox),
        init_func=lambda: init(shape_defs, ax),  # Use a lambda to call init correctly
        frames=TOTAL_FRAMES,
        interval=20,
        blit=False,
        # repeat_delay=8000,
        repeat=False,
    )

    return anim


def get_final_bbox_data(shape_defs: list[ShapeDefinition]) -> Bbox:
    """
    Calculates the Bbox of the final, un-transformed graphic in data coordinates.
    """
    # Temporarily apply the final transform (i=ANI_FRAMES) and get the extent

    # 1. Manually calculate the final transform for i = ANI_FRAMES
    final_transform = Affine2D()

    # In the draw_scene logic, when i = ANI_FRAMES, the progress is 0.
    # progress = 1 - pytweening.easeOutCubic(ANI_FRAMES / ANI_FRAMES) = 0
    # This means scale_factor=1, theta_rad=0, and xt/yt = 0.
    # The final transform is just the data transform.

    # 2. Get the list of vertex points for all patches
    points = []
    for shape_def in shape_defs:
        patch = shape_def.patch
        # Patch vertices are defined in data coordinates (0-to-1 range)

        # NOTE: get_path().get_extents() returns the bounds in the patch's
        # coordinate system (which is Data Coordinates here, since no transform
        # is set on the patches yet).

        # We need the extent of the patch's path *before* any transform.
        # This assumes the original patches (before animation) are in the
        # 0-to-1 data coordinate space.
        ####### patch.get_window_extent().transformed(ax.transAxes.inverted())
        extent = patch.get_window_extent()
        if extent is not None:
             points.extend([extent.p0, extent.p1])

    # Create the bounding box from these points
    if not points:
        return Bbox([[0, 0], [1, 1]]) # Default to the original extent

    # Calculate the union of all extents
    return Bbox.union(
        [
            Bbox.from_extents(p[0], p[1], p[2], p[3])
            for p in np.array(points).reshape(-1, 4)
        ]
    )

def main():
    # Injects dependencies, some of which might better be globals.
    # However, this is the state of the art.
    START_ORIG = -3
    START_LIMIT = 4
    return run_animation(X, Y, data, START_ORIG, START_LIMIT, init, show_bbox=False)

if __name__ == "__main__":

    anim = main()
    plt.show()
    print("Done!")
