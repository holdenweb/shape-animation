from matplotlib import pyplot as plt
from matplotlib import animation
from matplotlib.transforms import Affine2D
from math import pi

# --- GLOBAL/INIT SETUP ---
# Define parameters
nx = 20
ny = 20
frames = 200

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

    ## 1. Calculate the rotation and translation for frame 'i'
    theta_rad = pi * 2 * i / float(frames) # Full rotation over 200 frames
    xt = i / 10.0  # Gradually increasing offset
    yt = i / 10.0

    #xpre, ypre = (
        #-rect.get_width()rect.get_x() / 2,
        #-(rect.get_height() + rect.get_y()) / 2,
    #)
    #xpost, ypost = -xpre, -ypre
    ## 2. Define the combined Affine Transform (Scale=1, Rotate=theta, Translate=tv)
    ## The transform logic from your previous attempt is used here for accuracy.
    #tfm = Affine2D()
    ## The order is Scale -> Rotate -> Translate
    #tfm = (
        #tfm.translate(xpre, ypre)
        #.rotate(theta_rad)
        #.translate(xpost, ypost)
        #.scale(1)
        #.translate(xt, yt)
    #)

    ## 3. Apply the combined transform to the existing patch
    ## Note: We must chain with ax.transData to ensure the transform
    ## is relative to the data coordinates (0-20), not the figure coordinates.
    #rect.set_transform(tfm + ax.transData)
    # Get the rectangle's dimensions and starting point
    x_base = rect.get_x()
    y_base = rect.get_y()
    width = rect.get_width()
    height = rect.get_height()

    # Calculate the CENTRE of the rectangle (the rotation point)
    center_x = x_base + width / 2.0
    center_y = y_base + height / 2.0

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

    tfm = tfm.scale(0.5 + i / frames)

    # 2d. Apply the Animation Offset (The final translation)
    tfm = tfm.translate(xt, yt)

    # 3. Apply the combined transform to the existing patch
    ax = rect.axes # Retrieve ax from the patch itself (better practice)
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
