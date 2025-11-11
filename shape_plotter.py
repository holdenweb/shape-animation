import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from math import sin, cos, pi

def parse_and_plot(data, coords):
    """
    Parse data string and plot shapes using matplotlib patches.

    Parameters:
    -----------
    data : str
        Multi-line string with shape definitions
    coords : dict
        Dictionary mapping coordinate keys (e.g., 'x0', 'y2') to numerical values
    """
    fig, ax = plt.subplots(figsize=(10, 8))
    # plt.axis('off')

    scale_factor = 24.0
    matrix = transform(pi*2, scale_factor, (1200, 1200))

    lines = data.strip().split('\n')

    for line in lines:
        if not line.strip():
            continue

        parts = line.strip().split()
        shape_type = parts[0]
        coord_keys = parts[1:]
        coord_values = [coords[k] if 'x' in k or 'y' in k else int(k) for k in coord_keys]
        hg_points = np.array(
            [
                (coord_values[i], coord_values[i+1], 1)
                    for i in range(0, len(coord_values), 2)
             ]
        )
        tf_points = hg_points @ matrix
        points = tf_points[:, :2]
        print("Points;", hg_points, points)

        if shape_type == 'poly':
            draw_poly(points, ax)

        elif shape_type == 'arc':
            draw_arc(points, ax)

        elif shape_type == 'dot':
            draw_dot(points,  ax)

    # Set axis properties
    ax.set_aspect('equal')
    ax.autoscale()
    return fig, ax

def transform(theta, s, t):
    xt, yt = t
    return np.array([
        [s * cos(theta), -s * sin(theta), xt],
        [s * sin(theta), s * cos(theta), yt],
        [0, 0, 1]
    ])

# Note we could move to an architecture where each shape
# is modelled by a class. Leaving it for now.

def draw_dot(points, ax):
    # Parse dot coordinates
    (x_val, y_val), (width, height) = points
    print(points)
    radius = width - x_val  # Adjust this if needed based on your coordinate scale
    circle = patches.Circle((x_val, y_val), radius,
                           facecolor='black',
                           edgecolor='black',
                           linewidth=1)
    ax.add_patch(circle)

def draw_arc(points, ax):
    # Parse arc endpoints
    (x1, y1), (x2, y2) = points

    # Calculate arc center (90-degree arc, convex to the left)
    # For a 90-degree arc, the center is at distance r from both endpoints
    # where r = distance_between_endpoints / sqrt(2)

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

    # Calculate angles
    angle1 = np.degrees(np.arctan2(y1 - center_y, x1 - center_x))
    angle2 = np.degrees(np.arctan2(y2 - center_y, x2 - center_x))

    # Ensure we draw the correct 90-degree arc
    # Normalize angles to ensure we go counterclockwise from angle1 to angle2
    if angle2 < angle1:
        angle2 += 360
    if angle2 - angle1 > 180:
        angle1, angle2 = angle2, angle1 + 360

    # Create arc patch
    arc = patches.Arc((center_x, center_y), 2*radius, 2*radius,
                    angle=0, theta1=angle1, theta2=angle2,
                    color='black', linewidth=8)
    ax.add_patch(arc)

def draw_poly(points, ax):

    # Create and add polygon patch
    polygon = patches.Polygon(points, closed=True,
                             facecolor='black',
                             edgecolor='black',
                             linewidth=1)
    ax.add_patch(polygon)


if __name__ == "__main__":

    X = [15, 175, 615, 785, 882, 962, 1141, 1214, 1291, 1379, 1439, 1530, 1615, 1679, 1717, 1851, 1925, 2085, 2215]
    Y = [87, 935, 1046, 1144, 1257, 2109, 2197, 2287]

    minx, miny = min(X), min(Y)
    X = np.array(X, dtype="f") - minx
    Y = np.array(Y, dtype="f") - miny

    maxx, maxy = max(X), max(Y)
    X = X / maxx
    Y = Y / maxy

    #X = minmax_scale(X)
    #Y = minmax_scale(Y)

    print(X); print(Y), print(np.dtype(Y[0]))

    # Data comprising the Holden Web logo
    data = """\
poly x0 y1 x0 y4 x1 y4 x1 y1
poly x0 y2 x0 y3 x3 y3 x3 y2
poly x2 y1 x2 y4 x3 y4 x3 y1
poly x5 y1 x6 y1 x9 y4 x7 y4
poly x9 y4 x7 y4 x10 y1 x12 y1
poly x10 y1 x12 y1 x15 y4 x13 y4
poly x15 y4 x13 y4 x16 y1 x17 y1
arc x8 y0 x8 y5
dot x8 y5 x9 y5
dot x8 y0 x9 y0
"""

    coords = {}
    for i, x in enumerate(X):
        coords[f"x{i}"] = X[i]
    for i, y in enumerate(Y):
        coords[f"y{i}"] = -Y[i]

    fig, ax = parse_and_plot(data, coords)
    plt.show()