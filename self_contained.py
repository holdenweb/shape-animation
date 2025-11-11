import numpy as np
from matplotlib import pyplot as plt
from matplotlib import animation
from matplotlib.transforms import Affine2D
from math import pi, degrees

# --- GLOBAL/INIT SETUP ---
# Define parameters
nx = 20
ny = 20
frames = 200

# Setup figure and axes
fig = plt.figure()
ax = plt.gca()
ax.set_aspect(1)
plt.axis([0, nx, 0, ny])

# Create the single patch we will reuse and modify
# We define it globally or as a variable outside init/animate for easy access.
rect = None

def init(rect):
    """Initializes the animation by creating and adding the patch."""

    # 1. Create the patch (a single Rectangle object)

    # 2. Add it to the axes
    ax.add_patch(rect)

    # 3. Return the list of artists (patches) that need to be drawn
    return [rect]

def animate(i, rect):
    """
    Updates the position and rotation of the single patch for each frame 'i'.

    The external transformation is now responsible for BOTH rotation and translation.
    """

    # 1. Calculate the rotation and translation for frame 'i'
    theta_rad = pi * 2 * i / float(frames) # Full rotation over 200 frames
    xt = i / 40.0  # Gradually increasing offset
    yt = i / 40.0

    # 2. Define the combined Affine Transform (Scale=1, Rotate=theta, Translate=tv)
    # The transform logic from your previous attempt is used here for accuracy.
    tfm = Affine2D()
    # The order is Scale -> Rotate -> Translate
    tfm = tfm.scale(1).rotate(theta_rad).translate(xt, yt)

    # 3. Apply the combined transform to the existing patch
    # Note: We must chain with ax.transData to ensure the transform
    # is relative to the data coordinates (0-20), not the figure coordinates.
    rect.set_transform(tfm + ax.transData)

    # 4. Return the list of modified artists (required for blitting)
    return [rect]

if __name__ == "__main__":

    # Setup figure and axes
    fig, ax = plt.subplots()
    ax.set_aspect(1)
    ax.set_xlim(0, nx + 10)  # Added margin for translation
    ax.set_ylim(0, ny + 10)

    # --- NO GLOBAL VARIABLE NEEDED ---
    # Create the patch instance locally
    single_rectangle = plt.Rectangle(
        (5, 7.5), 10, 5,
        color='black',
        rotation_point=('center')
    )

    # Note: init_func must accept the arguments passed via fargs.
    # It's cleaner here to initialize outside and just pass the object directly.

    anim = animation.FuncAnimation(
        fig,
        animate,
        # Pass the rectangle object as a fixed argument to 'animate'
        fargs=(single_rectangle,),
        init_func=lambda: init(single_rectangle), # Use a lambda to call init correctly
        frames=frames,
        interval=20,
        blit=True
    )

    plt.show()
