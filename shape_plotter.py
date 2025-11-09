import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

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
    plt.axis('off')
    
    lines = data.strip().split('\n')
    
    for line in lines:
        if not line.strip():
            continue
            
        parts = line.strip().split()
        shape_type = parts[0]
        coord_keys = parts[1:]
        
        if shape_type == 'poly':
            # Parse polygon coordinates
            points = []
            for i in range(0, len(coord_keys), 2):
                x_key = coord_keys[i]
                y_key = coord_keys[i + 1]
                x_val = coords[x_key]
                y_val = coords[y_key]
                points.append([x_val, y_val])
            
            # Create and add polygon patch
            polygon = patches.Polygon(points, closed=True, 
                                     facecolor='black', 
                                     edgecolor='black', 
                                     linewidth=1)
            ax.add_patch(polygon)
            
        elif shape_type == 'arc':
            # Parse arc endpoints
            x1_key, y1_key, x2_key, y2_key = coord_keys
            x1, y1 = coords[x1_key], coords[y1_key]
            x2, y2 = coords[x2_key], coords[y2_key]
            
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
            
        elif shape_type == 'dot':
            # Parse dot coordinates
            x_key, y_key = coord_keys
            x_val = coords[x_key]
            y_val = coords[y_key]
            
            # Create filled circle with radius 72 (interpret as 0.72 in plot units)
            radius = 80  # Adjust this if needed based on your coordinate scale
            circle = patches.Circle((x_val, y_val), radius,
                                   facecolor='black',
                                   edgecolor='black',
                                   linewidth=1)
            ax.add_patch(circle)
    
    # Set axis properties
    ax.set_aspect('equal')
    ax.autoscale()
    # ax.grid(True, alpha=0.3)
    # ax.set_xlabel('X')
    # ax.set_ylabel('Y')
    # ax.set_title('Shape Plot')
    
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