import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

def parse_and_plot(data, coords):
    """
    Parse the data string and plot shapes using matplotlib patches.
    
    Parameters:
    -----------
    data : str
        Multi-line string with shape definitions
    coords : dict
        Dictionary mapping coordinate keys (e.g., 'x0', 'y2') to numerical values
    """
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Parse each line
    for line in data.strip().split('\n'):
        if not line.strip():
            continue
            
        parts = line.split()
        shape_type = parts[0]
        coord_keys = parts[1:]
        
        if shape_type == 'poly':
            # Parse polygon vertices
            vertices = []
            for i in range(0, len(coord_keys), 2):
                x = coords[coord_keys[i]]
                y = coords[coord_keys[i + 1]]
                vertices.append([x, y])
            
            # Create and add polygon patch
            polygon = mpatches.Polygon(vertices, closed=True, 
                                      facecolor='lightblue', 
                                      edgecolor='black', 
                                      linewidth=1.5)
            ax.add_patch(polygon)
            
        elif shape_type == 'arc':
            # Parse arc endpoints
            x1, y1 = coords[coord_keys[0]], coords[coord_keys[1]]
            x2, y2 = coords[coord_keys[2]], coords[coord_keys[3]]
            
            # Create 90-degree arc convex to the left
            # The center is to the right of the arc
            
            # Midpoint of the line segment
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2
            
            # Direction vector from point 1 to point 2
            dx = x2 - x1
            dy = y2 - y1
            
            # Radius is half the distance between points (for 90-degree arc)
            radius = np.sqrt(dx**2 + dy**2) / 2
            
            # Perpendicular vector (to the right, for convex to left)
            # Rotate 90 degrees clockwise: (dx, dy) -> (dy, -dx)
            perp_x = dy
            perp_y = -dx
            perp_length = np.sqrt(perp_x**2 + perp_y**2)
            perp_x /= perp_length
            perp_y /= perp_length
            
            # Center of the arc (to the right)
            cx = mx - perp_x * radius
            cy = my - perp_y * radius
            
            # Calculate angles for the arc
            angle1 = np.degrees(np.arctan2(y1 - cy, x1 - cx))
            angle2 = np.degrees(np.arctan2(y2 - cy, x2 - cx))
            
            # Ensure we draw the shorter arc (90 degrees)
            # For convex to left, we go counterclockwise
            if angle2 < angle1:
                angle2 += 360
            if angle2 - angle1 > 180:
                angle1, angle2 = angle2, angle1 + 360
                
            # Create arc patch
            arc = mpatches.Arc((cx, cy), 2*radius, 2*radius, 
                              angle=0, theta1=angle1, theta2=angle2,
                              edgecolor='red', linewidth=2)
            ax.add_patch(arc)
            
        elif shape_type == 'dot':
            # Parse dot center
            x = coords[coord_keys[0]]
            y = coords[coord_keys[1]]
            
            # Create circle with radius 72 (in data units)
            circle = mpatches.Circle((x, y), radius=72, 
                                    facecolor='darkblue', 
                                    edgecolor='black', 
                                    linewidth=1)
            ax.add_patch(circle)
    
    # Set equal aspect ratio and adjust limits
    ax.set_aspect('equal')
    ax.autoscale()
    ax.margins(0.1)
    ax.grid(True, alpha=0.3)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title('Shape Plot')
    
    return fig, ax


# Example usage
if __name__ == "__main__":

    X = [15, 175, 615, 785, 882, 962, 1141, 1214, 1291, 1379, 1439, 1530, 1615, 1679, 1717, 1851, 1925, 2085]
    Y = [-28, 87, 935, 1046, 1144, 1257, 2109, 2197]

    # Sample data
    data = """\
poly x0 y2 x0 y5 x1 y5 x1 y2
poly x0 y3 x0 y4 x3 y4 x3 y3
poly x2 y2 x2 y5 x3 y5 x3 y2
poly x5 y2 x6 y2 x9 y5 x7 y5
poly x9 y5 x7 y5 x10 y2 x12 y2
poly x10 y2 x12 y2 x15 y5 x13 y5
poly x15 y5 x13 y5 x16 y2 x17 y2
arc x8 y1 x8 y6
dot x8 y6
dot x8 y1
"""
    
    coords = {}
    for i, x in enumerate(X):
        coords[f"x{i}"] = X[i]
    for i, y in enumerate(Y):
        coords[f"y{i}"] = -Y[i]


    fig, ax = parse_and_plot(data, coords)
    plt.show()