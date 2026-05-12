
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from numpy.linalg import norm
import magpylib as magpy
import math
import matplotlib.units as munits
import matplotlib.ticker as mticker
from units import mTUnit,mmUnit
from mpl_toolkits.mplot3d import Axes3D
from objectplot import *
import mplcursors

munits.registry['mTUnit'] = mTUnit()
munits.registry['mmUnit'] = mmUnit()

B_VALUE_DISPLAY_OFFSET = -50


Magnet_Height = 0.004
Magnet_length = 0.010
Magnet_Width = 0.010


CylinderHeight = Magnet_Height # in SI Units (m)
CylinderDiameter = Magnet_Width # in SI Units (m)

CylinderHeight = 0.0040 # in SI Units (m)
CylinderDiameter = 0.010 # in SI Units (m)

CalXRange =0.1  # in SI Units (m)

YSections = [0.0,0.0020,0.012,0.035] # in SI Units (m)
TestPlaneDistance = 0.020 # in SI Units (m)

Calcount = 301
MagNetPolarization = 0.5 #units of T


CalDensity = math.floor((Calcount-1)/CalXRange/2)

BOSP_High_limit = 23 # 23 Guass
BOSP_Low_limit = 10 # 10 Guass

BRSP_High_limit = 20 # 23 Guass
BRSP_Low_limit = 5 # 10 Guass


#fig, Ax = plt.subplots(1, 1, figsize=(20, 20))

# Create an observer grid in the xy-symmetry plane


grid = np.mgrid[-CalXRange:CalXRange:Calcount*1j, -CalXRange:CalXRange:Calcount*1j, 0:0:1j].T[0]

#grid = np.mgrid[-0.05:0.05:101j, -0.05:0.05:101j, 0:0:1j].T[0]

X, Y, Z = np.moveaxis(grid, 2, 0)*1000 # To mm

# Compute BHJM-fields of a cylinder magnet on the grid


Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0, 0, MagNetPolarization), 
    dimension=(CylinderDiameter, CylinderHeight),
    position=(0, 0, -CylinderHeight/2)
    )

#Cylinder_Object.rotate_from_angax(angle=90, axis="y")

#magpy.show(Cylinder_Object,  backend="plotly", style_magnetization_show=False)
# Create a rectangular bar magnet using Cuboid
Rectangle_Magnet_Object = magpy.magnet.Cuboid(
    polarization=(0, 0, MagNetPolarization),         # Magnetization in Tesla along z-axis
    dimension=(Magnet_length, Magnet_Width, Magnet_Height),    # Dimensions in meters (length, width, height)
    position = (0, 0, -Magnet_Height/2) # the surface to zero Z plane
)

#B_Object = Rectangle_Magnet_Object
B_Object = Cylinder_Object

B_Object.move((0, 0, TestPlaneDistance))

B = B_Object.getB(grid)

Bx,By,Bz = np.moveaxis(B, 2, 0)*10000 + B_VALUE_DISPLAY_OFFSET


Babs=np.sqrt(Bx*Bx+By*By+Bz*Bz) # To guass
B_plot = Babs
#B_plot = Bx 
#B_plot = By
B_plot = Bz 

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, B_plot, cmap='viridis', rstride=5, cstride=5)


plot_magpylib_obj(ax, B_Object, color='red', alpha=0.5)

set_axes_equal(ax)




# Downsample grid for cursor interaction
step = 10  # pick every 10th point
X_small = X[::step, ::step]
Y_small = Y[::step, ::step]
B_small = B_plot[::step, ::step]

scatter = ax.scatter(X_small.flatten(), Y_small.flatten(), B_small.flatten(), alpha=0)

cursor = mplcursors.cursor(scatter, hover=True)


@cursor.connect("add")
def on_add(sel):
    i = sel.index
    x_val = X_small.flatten()[i]
    y_val = Y_small.flatten()[i]
    b_val = B_small.flatten()[i]
    sel.annotation.set_text(f"x={x_val:.2f} mm\ny={y_val:.2f} mm\nB={b_val - B_VALUE_DISPLAY_OFFSET:.2f} G")



plt.show()


