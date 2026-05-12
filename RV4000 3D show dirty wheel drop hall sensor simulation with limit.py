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


# Assuming 'units' module is available
# from units import mTUnit, mmUnit
# munits.registry['mTUnit'] = mTUnit()
# munits.registry['mmUnit'] = mmUnit()

house_magnet_length = 20  # mm
house_magnet_height = 10 # mm
house_magnet_width = 15  # mm
ROTATE_HOLE_OFFSET_TO_HOUSING = house_magnet_height/2
house_magnet_x_pos = house_magnet_length/2-ROTATE_HOLE_OFFSET_TO_HOUSING # mm
house_magnet_y_pos = 0 # mm
house_magnet_z_pos = -house_magnet_height/2+ROTATE_HOLE_OFFSET_TO_HOUSING# mm

# Magnet parameters
CylinderHeight = 0.0022  # in SI Units (m)
CylinderDiameter = 0.004  # in SI Units (m)
#MagNetPolarization = 1.32 # Tesla N42T
MagNetPolarization = 1.45 # Tesla N52

Magnet_X_pos = house_magnet_width*2/3/1000
Magnet_y_pos = house_magnet_width/2/1000-CylinderHeight/2
Magnet_z_pos = 0

# Test plane distance from top of magnet
TestPlaneDistance = Magnet_y_pos+5.0/1000

#Hall position on test plane
Hall_x_pos = Magnet_X_pos
Hall_y_pos = TestPlaneDistance
Hall_z_pos = Magnet_z_pos


# Create the magnet object
Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0,0,MagNetPolarization),
    dimension=(CylinderDiameter, CylinderHeight),
)
Cylinder_Object.rotate_from_angax(angle=90, axis='x')
Cylinder_Object.move((Magnet_X_pos, Magnet_y_pos, Magnet_z_pos))

#magpy.show(Cylinder_Object)
# Plot semi-sphere and cylinder
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')


# Parameters for surface sampling
num_y = 50      # vertical resolution
num_z = 50      # vertical resolution
plane_width = 50
plane_height = 50
PlaneDistance = TestPlaneDistance * 1000  # mm

x = np.linspace(-plane_width/2, plane_width/2, num_y)
z = np.linspace(-plane_height/2, plane_height/2, num_z)
x, z = np.meshgrid(x, z)

x_cyl = x
z_cyl = z
y_cyl = np.full_like(x, PlaneDistance)


# Convert to meters for field calculation
cylinder_points = np.stack(
    [x_cyl.ravel(), y_cyl.ravel(), z_cyl.ravel()], axis=1
) / 1000

# Calculate magnetic field
B_cyl = Cylinder_Object.getB(cylinder_points)
#Bx_cyl = B_cyl[:, 0] * 10000  # Convert to Gauss
By_cyl = B_cyl[:, 1] * 10000  # Convert to Gauss

Bplot_cyl = By_cyl  # You can also use norm(B) or other components

# Reshape to grid
Bplot_cyl_grid = Bplot_cyl.reshape(x_cyl.shape)

# Plot cylinder surface
surf = ax.plot_surface(
    x_cyl, y_cyl, z_cyl,
    facecolors=plt.cm.viridis(Bplot_cyl_grid / Bplot_cyl_grid.max()),
    rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, alpha=0.8
)

#Draw sensor
hall_sensor_width = 0.5  # mm
hall_sensor_height = 1.0 # mm
hall_sensor_depth = 2.0  # mm
hall_sensor_z_pos = Hall_z_pos*1000 # mm
hall_sensor_y_pos = Hall_y_pos*1000 # mm
hall_sensor_x_pos = Hall_x_pos*1000 # mm
#draw_a_rectangle(ax,hall_sensor_width,hall_sensor_height,hall_sensor_depth,hall_sensor_x_pos,hall_sensor_y_pos,hall_sensor_z_pos,'red')

normal_pos_sensor_obj = magpy.Sensor(position=(hall_sensor_x_pos/1000, hall_sensor_y_pos/1000, hall_sensor_z_pos/1000))
normal_pos_sensor_obj.rotate_from_angax(angle=90,axis='x')
normal_pos_sensor_obj.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)

lift_sensor_offset = 10.0 # mm
lift_hall_sensor_z_pos = hall_sensor_z_pos + lift_sensor_offset # mm
lift_hall_sensor_y_pos = hall_sensor_y_pos # mm
lift_hall_sensor_x_pos = hall_sensor_x_pos # mm

lift_pos_sensor_obj = magpy.Sensor(position=(lift_hall_sensor_x_pos/1000, lift_hall_sensor_y_pos/1000, lift_hall_sensor_z_pos/1000))
lift_pos_sensor_obj.rotate_from_angax(angle=90,axis='x')
lift_pos_sensor_obj.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)

plot_magpylib_cylinder(ax, Cylinder_Object, color='green', alpha=0.5)
plot_hall_sensor(ax, normal_pos_sensor_obj, color='red')
plot_hall_sensor(ax, lift_pos_sensor_obj, color='red')
#Draw housing

Housing_obj = magpy.Sensor(
    position=(house_magnet_x_pos/1000, house_magnet_y_pos/1000, house_magnet_z_pos/1000),
    )
Housing_obj.dimension = (house_magnet_length/1000,house_magnet_width/1000,house_magnet_height/1000)
plot_hall_sensor(ax, Housing_obj, color='black')

#draw_a_rectangle(ax,house_magnet_length,house_thick_height,house_magnet_width,house_magnet_x_pos,house_magnet_y_pos,house_magnet_z_pos,'black')

Rotate_axis = magpy.magnet.Cylinder(
    position=(0,0,0),
    polarization=(0,0,0),
    dimension = (2/1000, house_magnet_width/1000)
    )

Rotate_axis.rotate_from_angax(angle=90, axis='x')
plot_magpylib_cylinder(ax, Rotate_axis, color='black', alpha=0.5, resolution=30)

#draw_xz_3d_circle(ax,1,0,house_magnet_width/2,0)
#draw_xz_3d_circle(ax,1,0,-house_magnet_width/2,0)

sensors = [
    normal_pos_sensor_obj,
    lift_pos_sensor_obj
]
fields = Cylinder_Object.getB(sensors)*10000

# Colorbar for the Z-component
m = plt.cm.ScalarMappable(cmap=plt.cm.viridis)
#m.set_array(Bplot_sphere_grid)
m.set_array(Bplot_cyl_grid.ravel())
plt.colorbar(m, ax=ax, shrink=0.5, label='Magnetic Flux Density B (Gauss)')

ax.set_xlabel('X (mm)')
ax.set_ylabel('Y (mm)')
ax.set_zlabel('Z (mm)')
ax.set_title(f'Magnetic Flux Density $B$ (Sphere) & Cylinder Magnet B_normal = {fields[0][2]:.1f} Guass B_lift = {fields[1][2]:.1f}Guass ')

set_axes_equal(ax)

scatter = ax.scatter(
    x_cyl.ravel(),
    y_cyl.ravel(),
    z_cyl.ravel(),
    c=Bplot_cyl, cmap='viridis', alpha=0.0
)

cursor = mplcursors.cursor(scatter, hover=True)
@cursor.connect("add")
def on_add(sel):
    idx = sel.index
    sel.annotation.set_text(
        f"B_plot = {Bplot_cyl[idx]:.2f} Gauss\n"
        f"X = {x_cyl.ravel()[idx]:.2f} mm\n"
        f"Y = {y_cyl.ravel()[idx]:.2f} mm\n"
        f"Z = {z_cyl.ravel()[idx]:.2f} mm"
    )


plt.show()