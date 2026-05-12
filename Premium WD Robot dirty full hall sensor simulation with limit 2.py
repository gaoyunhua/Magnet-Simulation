import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from numpy.linalg import norm
import magpylib as magpy
import math
import matplotlib.units as munits
import matplotlib.ticker as mticker
from mpl_toolkits.mplot3d import Axes3D
import mplcursors
from matplotlib.patches import Circle
import math
from objectplot import *
from scipy.spatial.transform import Rotation as R


munits.registry['mTUnit'] = mTUnit()
munits.registry['mmUnit'] = mmUnit()

Magnet_Height = 0.002
Magnet_length = 0.010
Magnet_Width = 0.010


CylinderHeight = Magnet_Height # in SI Units (m)
CylinderDiameter = Magnet_Width # in SI Units (m)

CalXRange =0.04 # in SI Units (m)

TestPlaneDistance = 0.0165 # in SI Units (m) Z height

Calcount = 201
#MagNetPolarization = 1.45 # Tesla N52
MagNetPolarization = 1.32 # Tesla N42
#MagNetPolarization = 0.0145
 #units of T N52
# Magnet parameters
#MagNetPolarization = 1.32 # Tesla N42T
#MagNetPolarization = 1.45 # Tesla N52


CalDensity = math.floor((Calcount-1)/CalXRange/2)

BOSP_High_limit = 20 # 23 Guass
BOSP_Low_limit = 2 # 10 Guass

BRSP_High_limit = -20 # 23 Guass
BRSP_Low_limit = -2 # 10 Guass

# Assuming 'units' module is available
# from units import mTUnit, mmUnit
# munits.registry['mTUnit'] = mTUnit()
# munits.registry['mmUnit'] = mmUnit()

TestPlaneDistance = 13.79/1000+CylinderHeight/2

Hall_x_pos = TestPlaneDistance
Hall_y_pos = 0
Hall_z_pos = 0

lift_sensor_offset = 17.93/1000

# Corrected: Hall_z_pos is now squared
# TestPlaneDistance = np.linalg.norm([Hall_x_pos, Hall_y_pos, Hall_z_pos])

# Create the magnet object
Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0,0,MagNetPolarization),
    dimension=(CylinderDiameter, CylinderHeight),
)
Cylinder_Object.rotate_from_angax(angle=90, axis='y')
Cylinder_Object.move((-CylinderHeight/2, 0, 0))

#Cylinder_Object.rotate_from_angax(angle=90, axis="y")
#Cylinder_Object.move((0, 0, TestPlaneDistance+CylinderDiameter/2))

# Create a rectangular bar magnet using Cuboid
Rectangle_Magnet_Object = magpy.magnet.Cuboid(
    polarization=(0, 0, MagNetPolarization),         # Magnetization in Tesla along z-axis
    dimension=(Magnet_length, Magnet_Width, Magnet_Height),    # Dimensions in meters (length, width, height)
)
Rectangle_Magnet_Object.rotate_from_angax(angle=90, axis='y')
Rectangle_Magnet_Object.move((-Magnet_Height/2, 0, 0))

B_obj = Cylinder_Object
#B_obj = Rectangle_Magnet_Object
#magpy.show(Cylinder_Object)

# Plot semi-sphere and cylinder
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

# Cylinder parameters for drawing
# Parameters for cylindrical surface sampling
plan_x_pos = TestPlaneDistance * 1000  # mm
# Parameters for flat sampling plane
plane_width = plan_x_pos*4  # mm along X
plane_height = plan_x_pos*4  # mm along Z
num_z = 50
num_y = 50


y = np.linspace(-plane_width/2, plane_width/2, num_y)
z = np.linspace(-plane_height/2, plane_height/2, num_z)
y, z = np.meshgrid(y, z)

# Fixed Y position (height of the plane)
x_plane = plan_x_pos  # mm (adjust as needed)

# Plane coordinates (in mm)
y_plane = y
z_plane = z
x_plane = np.full_like(y, x_plane)

# Convert to meters for field calculation
plane_points = np.stack(
    [x_plane.ravel(), y_plane.ravel(), z_plane.ravel()], axis=1
) / 1000

# Calculate magnetic field
B_plane = B_obj.getB(plane_points)
Bx_plane = B_plane[:, 0] * 10000  # Convert to Gauss
Bplot_plane = Bx_plane  # or use norm(B_plane, axis=1)

# Reshape to grid
Bplot_plane_grid = Bplot_plane.reshape(x_plane.shape)

# Plot flat surface
surf = ax.plot_surface(
    x_plane, y_plane, z_plane,
    facecolors=plt.cm.viridis(Bplot_plane_grid / Bplot_plane_grid.max()),
    rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, alpha=0.8
)

#Draw sensor
hall_sensor_width = 0.5  # mm
hall_sensor_height = 1.0 # mm
hall_sensor_depth = 2.0  # mm

normal_hall_sensor_z_pos = Hall_z_pos*1000 # mm
normal_hall_sensor_y_pos = Hall_y_pos*1000 # mm
normal_hall_sensor_x_pos = Hall_x_pos * 1000 # mm
#draw_a_rectangle(ax,hall_sensor_width,hall_sensor_height,hall_sensor_depth,hall_sensor_x_pos,hall_sensor_y_pos,hall_sensor_z_pos,'red')

normal_pos_sensor_obj = magpy.Sensor(position=(normal_hall_sensor_x_pos/1000, normal_hall_sensor_y_pos/1000, normal_hall_sensor_z_pos/1000))
normal_pos_sensor_obj.rotate_from_angax(angle=90,axis='x')
normal_pos_sensor_obj.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)

lift_pos_sensor_obj = magpy.Sensor(position=(normal_hall_sensor_x_pos/1000, lift_sensor_offset+normal_hall_sensor_y_pos/1000, normal_hall_sensor_z_pos/1000))
lift_pos_sensor_obj.rotate_from_angax(angle=90,axis='x')
lift_pos_sensor_obj.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)



plot_magpylib_obj(ax, B_obj, color='green', alpha=0.5)
plot_magpylib_obj(ax, normal_pos_sensor_obj, color='red')
plot_magpylib_obj(ax, lift_pos_sensor_obj, color='red')


sensors = [
    normal_pos_sensor_obj,
    lift_pos_sensor_obj
]
fields = Cylinder_Object.getB(sensors)*10000

# Colorbar for the X-component (or whichever you're plotting)
m = plt.cm.ScalarMappable(cmap=plt.cm.viridis)
m.set_array(Bplot_plane_grid.ravel())
plt.colorbar(m, ax=ax, shrink=0.5, label='Magnetic Flux Density B (Gauss)')

# Axis labels and title
ax.set_xlabel('X (mm)')
ax.set_ylabel('Y (mm)')
ax.set_zlabel('Z (mm)')
ax.set_title(
    f'Magnetic Flux Density $B$ (Flat Plane) — B_normal = {fields[0][0]:.1f} Gauss, B_lift = {fields[1][0]:.1f} Gauss'
)

# Ensure equal aspect ratio
set_axes_equal(ax)

# Invisible scatter for interactive cursor
scatter = ax.scatter(
    x_plane.ravel(),
    y_plane.ravel(),
    z_plane.ravel(),
    c=Bplot_plane, cmap='viridis', alpha=0.0
)

# Interactive hover annotations
cursor = mplcursors.cursor(scatter, hover=True)
@cursor.connect("add")
def on_add(sel):
    idx = sel.index
    sel.annotation.set_text(
        f"B_plot = {Bplot_plane[idx]:.2f} Gauss\n"
        f"X = {x_plane.ravel()[idx]:.2f} mm\n"
        f"Y = {y_plane.ravel()[idx]:.2f} mm\n"
        f"Z = {z_plane.ravel()[idx]:.2f} mm"
    )

plt.show()
