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

#water tank parameters
# Magnet parameters
WatreTank_CylinderHeight = 2.2/1000  # in m
WatreTank_CylinderDiameter = 4.0/1000 # in m
#MagNetPolarization = 1.32 # Tesla N42T
WatreTank_MagNetPolarization = 1.45 # Tesla N52

# Test plane distance from top of magnet
WatreTank_TestPlaneDistance = 5.4+0.5 # in m


#dust bin parameters

Dustbin_CylinderHeight = 5.0/1000  # in m
Dustbin_CylinderDiameter = 4.0/1000 # in m
Dustbin_TestPlaneDistance = 7.2+1.0 # in m
Dustbin_MagNetPolarization = 1.45 # Tesla N52

#Mop tray parameters

MopTray_CylinderHeight = 5.0/1000  # in m
MopTray_CylinderDiameter = 4.0/1000 # in m
MopTray_TestPlaneDistance = 4.6+0.5 # in m
MopTray_MagNetPolarization = 1.45 # Tesla N52


CylinderHeight = MopTray_CylinderHeight  # in m
CylinderDiameter = MopTray_CylinderDiameter # in m
TestPlaneDistance = MopTray_TestPlaneDistance # in m
MagNetPolarization = MopTray_MagNetPolarization # Tesla N52


Magnet_X_pos = 0
Magnet_y_pos = 0
Magnet_z_pos = -CylinderHeight/2



#Hall position on test plane
Hall_x_pos = 0
Hall_y_pos = 0
Hall_z_pos = TestPlaneDistance


# Create the magnet object
Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0,0,MagNetPolarization),
    dimension=(CylinderDiameter, CylinderHeight),
)
Cylinder_Object.move((Magnet_X_pos, Magnet_y_pos, Magnet_z_pos))

fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')


# Parameters for surface sampling
num_x = 50      # vertical resolution
num_y = 50      # vertical resolution

plane_width = 50
plane_length = 50

PlaneDistance = TestPlaneDistance

x = np.linspace(-plane_length/2, plane_length/2, num_x)
y = np.linspace(-plane_width/2, plane_width/2, num_y)

x, y = np.meshgrid(x, y)

x_cyl = x
y_cyl = y
z_cyl = np.full_like(x, PlaneDistance)


# Convert to meters for field calculation
cylinder_points = np.stack(
    [x_cyl.ravel(), y_cyl.ravel(), z_cyl.ravel()], axis=1
)/1000 

# Calculate magnetic field
B_cyl = Cylinder_Object.getB(cylinder_points)
#Bx_cyl = B_cyl[:, 0] * 10000  # Convert to Gauss
#By_cyl = B_cyl[:, 1] * 10000  # Convert to Gauss
Bz_cyl = B_cyl[:, 2] * 10000  # Convert to Gauss

Bplot_B_value = Bz_cyl  # You can also use norm(B) or other components

# Reshape to grid
Bplot_value_grid = Bplot_B_value.reshape(x_cyl.shape)

# Plot cylinder surface
surf = ax.plot_surface(
    x_cyl, y_cyl, z_cyl,
    facecolors=plt.cm.viridis(Bplot_value_grid / Bplot_value_grid.max()),
    rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, alpha=0.8
)

#Draw sensor
hall_sensor_length = 2.0  # mm
hall_sensor_width = 1.0 # mm
hall_sensor_height = 0.5  # mm
hall_sensor0_z_pos = Hall_z_pos # mm
hall_sensor0_y_pos = Hall_y_pos # mm
hall_sensor0_x_pos = Hall_x_pos # mm
#draw_a_rectangle(ax,hall_sensor_width,hall_sensor_height,hall_sensor_depth,hall_sensor_x_pos,hall_sensor_y_pos,hall_sensor_z_pos,'red')

normal_pos_sensor_obj = magpy.Sensor(position=(hall_sensor0_x_pos/1000, hall_sensor0_y_pos/1000, hall_sensor0_z_pos/1000))
normal_pos_sensor_obj.dimension = (hall_sensor_length/1000,hall_sensor_width/1000,hall_sensor_height/1000)

lift_sensor_offset = 8.0 # mm
lift_hall_sensor_z_pos = hall_sensor0_z_pos # mm
lift_hall_sensor_y_pos = hall_sensor0_y_pos # mm
lift_hall_sensor_x_pos = hall_sensor0_x_pos + lift_sensor_offset# mm

lift_pos_sensor_obj = magpy.Sensor(position=(lift_hall_sensor_x_pos/1000, lift_hall_sensor_y_pos/1000, lift_hall_sensor_z_pos/1000))
lift_pos_sensor_obj.dimension = (hall_sensor_length/1000,hall_sensor_width/1000,hall_sensor_height/1000)

plot_magpylib_cylinder(ax, Cylinder_Object, color='green', alpha=0.5)
plot_hall_sensor(ax, normal_pos_sensor_obj, color='red')
plot_hall_sensor(ax, lift_pos_sensor_obj, color='red')
#Draw housing


# Create the magnet object
Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0,0,MagNetPolarization),
    dimension=(CylinderDiameter, CylinderHeight),
)


Rotate_axis = magpy.magnet.Cylinder(
    position=(0,0,-CylinderHeight),
    polarization=(0,0,0),
    dimension = (CylinderDiameter*2, CylinderHeight*2)
    )

plot_magpylib_cylinder(ax, Rotate_axis, color='black', alpha=0.5, resolution=30)


sensors = [
    normal_pos_sensor_obj,
    lift_pos_sensor_obj
]
fields = Cylinder_Object.getB(sensors)*10000

# Colorbar for the Z-component
m = plt.cm.ScalarMappable(cmap=plt.cm.viridis)
#m.set_array(Bplot_sphere_grid)
m.set_array(Bplot_value_grid.ravel())
plt.colorbar(m, ax=ax, shrink=0.5, label='Magnetic Flux Density B (Gauss)')

ax.set_xlabel('X (mm)')
ax.set_ylabel('Y (mm)')
ax.set_zlabel('Z (mm)')
ax.set_title(f'Magnetic Flux Density $B$ (Sphere) & Cylinder Magnet A_normal = {fields[0][2]:.1f} Magnet B_offset_{lift_sensor_offset:0.1f}mm = {fields[1][2]:.1f}Guass ')

set_axes_equal(ax)

scatter = ax.scatter(
    x_cyl.ravel(),
    y_cyl.ravel(),
    z_cyl.ravel(),
    c=Bplot_B_value, cmap='viridis', alpha=0.0
)

cursor = mplcursors.cursor(scatter, hover=True)
@cursor.connect("add")
def on_add(sel):
    idx = sel.index
    sel.annotation.set_text(
        f"B_plot = {Bplot_B_value[idx]:.2f} Gauss\n"
        f"X = {x_cyl.ravel()[idx]:.2f} mm\n"
        f"Y = {y_cyl.ravel()[idx]:.2f} mm\n"
        f"Z = {z_cyl.ravel()[idx]:.2f} mm"
    )


plt.show()