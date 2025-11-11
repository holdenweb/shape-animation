# Source - https://stackoverflow.com/a/19990223
# Posted by Molly
# Retrieved 2025-11-10, License - CC BY-SA 3.0

import numpy as np
from matplotlib import pyplot as plt
from matplotlib import animation
from math import pi, degrees

from lost_my_way import create_patches, transform

nx = 20
ny = 20
frames = 200

fig = plt.figure()
plt.axis([0,nx,0,ny])
ax = plt.gca()
ax.set_aspect(1)

def init():
    # initialize an empty list of patches
    return []

def animate(i):
    # draw circles, select to color for the circles based on the input argument i.
    someColors = ['r', 'b', 'g', 'm', 'y']
    patches = []
    patch = plt.Rectangle(
        (5, 7.5), 10, 5, angle=degrees(pi * 2 * i / 200.0), rotation_point=('center')
    )
    #patch.set_transform(transform(i / 20.0, 1, (i / 20, i / 20)))
    patches.append(ax.add_patch(patch))
    return patches

anim = animation.FuncAnimation(
    fig, animate, init_func=init, frames=frames, interval=20, blit=True
)
plt.show()
plt.Polygon