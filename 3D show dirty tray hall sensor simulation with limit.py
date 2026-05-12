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

# Magnet parameters
CylinderHeight = 0.004  # in SI Units (m)
CylinderDiameter = 0.005  # in SI Units (m)
#MagNetPolarization = 1.32 # Tesla N42T
MagNetPolarization = 1.45 # Tesla N52

Magnet_X_pos = 0.013
Magnet_y_pos = 0
Magnet_z_pos = -0.0012

Hall_x_pos = Magnet_X_pos+13.79/1000+CylinderHeight/2
Hall_y_pos = Magnet_y_pos
Hall_z_pos = Magnet_z_pos-5.91/1000


# Corrected: Hall_z_pos is now squared
TestPlaneDistance = math.sqrt(Hall_x_pos*Hall_x_pos + Hall_z_pos*Hall_z_pos)

# Create the magnet object
Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0,0,MagNetPolarization),
    dimension=(CylinderDiameter, CylinderHeight),
)
Cylinder_Object.rotate_from_angax(angle=90, axis='y')
Cylinder_Object.move((Magnet_X_pos, Magnet_y_pos, Magnet_z_pos))

#magpy.show(Cylinder_Object)

# Plot semi-sphere and cylinder
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

# Cylinder parameters for drawing
cyl_height = CylinderHeight * 1000  # mm
cyl_radius = (CylinderDiameter / 2) * 1000  # mm


#draw_yz_3d_cylinder(ax, cyl_radius,cyl_height,Magnet_X_pos*1000, Magnet_y_pos*1000,Magnet_y_pos*1000 ,color='black')

# Parameters for semi-sphere visualization
sphere_radius = TestPlaneDistance
num_theta = 250  # latitude divisions (semi-sphere)
num_phi = 30     # longitude divisions

theta = np.linspace(np.pi*(1/8), np.pi*(1-1/8), num_theta)      # polar angle (upper hemisphere)
phi = np.linspace(-np.pi/6, np.pi/6, num_phi)      # azimuthal angle
theta, phi = np.meshgrid(theta, phi)

# Semi-sphere coordinates
x_sphere = sphere_radius * np.sin(theta) * np.cos(phi)
y_sphere = sphere_radius * np.sin(theta) * np.sin(phi)
z_sphere = sphere_radius * np.cos(theta)

# Flatten for field calculation
sphere_points = np.stack(
    [x_sphere.ravel(), y_sphere.ravel(), z_sphere.ravel()], axis=1
)

# Calculate B field at each semi-sphere point
B_sphere = Cylinder_Object.getB(sphere_points)

# === MODIFICATION: Extract the Z-component (B_z) and convert to Gauss ===
Bx_sphere = B_sphere[:, 0] * 10000
#Bz_sphere = B_sphere[:, 2] * 10000
#By_sphere = B_sphere[:, 1] * 10000
#Bplot_sphere = B_sphere[:, 0] * 10000
#Bplot_sphere = np.linalg.norm(B_sphere, axis=1) * 10000
Bplot_sphere = Bx_sphere
# === END MODIFICATION ===

# Reshape to semi-sphere grid
Bplot_sphere_grid = Bplot_sphere.reshape(x_sphere.shape)

# Semi-sphere
surf = ax.plot_surface(
    x_sphere * 1000, y_sphere * 1000, z_sphere * 1000 ,  # convert to mm and shift
    facecolors=plt.cm.viridis(Bplot_sphere_grid / Bplot_sphere_grid.max()),
    rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, alpha=0.8
)



#Draw sensor
hall_sensor_width = 0.5  # mm
hall_sensor_height = 1.0 # mm
hall_sensor_depth = 2.0  # mm
hall_sensor_z_pos = Hall_z_pos*1000 # mm
hall_sensor_y_pos = 0 # mm
hall_sensor_x_pos = Hall_x_pos * 1000 # mm
#draw_a_rectangle(ax,hall_sensor_width,hall_sensor_height,hall_sensor_depth,hall_sensor_x_pos,hall_sensor_y_pos,hall_sensor_z_pos,'red')

normal_pos_sensor_obj = magpy.Sensor(position=(hall_sensor_x_pos/1000, hall_sensor_y_pos/1000, hall_sensor_z_pos/1000))
normal_pos_sensor_obj.rotate_from_angax(angle=90,axis='x')
normal_pos_sensor_obj.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)


lift_pos_sensor_obj = magpy.Sensor(position=(hall_sensor_x_pos/1000, hall_sensor_y_pos/1000, hall_sensor_z_pos/1000))
lift_pos_sensor_obj.rotate_from_angax(angle=90,axis='x')
rotation = R.from_euler('y', 30, degrees=True)
lift_pos_sensor_obj.rotate(rotation,anchor=(0,0,0))
lift_pos_sensor_obj.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)

plot_magpylib_cylinder(ax, Cylinder_Object, color='green', alpha=0.5)
plot_hall_sensor(ax, normal_pos_sensor_obj, color='red')
plot_hall_sensor(ax, lift_pos_sensor_obj, color='red')
#Draw housing
ROTATE_HOLE_OFFSET_TO_HOUSING = 2
house_magnet_length = 20  # mm
house_thick_height = 10 # mm
house_magnet_width = 36  # mm
house_magnet_x_pos = house_magnet_length/2-ROTATE_HOLE_OFFSET_TO_HOUSING # mm
house_magnet_y_pos = 0 # mm
house_magnet_z_pos = -house_thick_height/2+ROTATE_HOLE_OFFSET_TO_HOUSING# mm

Housing_obj = magpy.Sensor(
    position=(house_magnet_x_pos/1000, house_magnet_y_pos/1000, house_magnet_z_pos/1000),
    )
Housing_obj.dimension = (house_magnet_length/1000,house_magnet_width/1000,house_thick_height/1000)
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
m.set_array(Bplot_sphere.ravel())
plt.colorbar(m, ax=ax, shrink=0.5, label='Magnetic Flux Density B (Gauss)')

ax.set_xlabel('X (mm)')
ax.set_ylabel('Y (mm)')
ax.set_zlabel('Z (mm)')
ax.set_title(f'Magnetic Flux Density $B$ (Sphere) & Cylinder Magnet B_normal = {fields[0][0]:.1f} Guass B_lift = {fields[1][0]:.1f}Guass ')

set_axes_equal(ax)

# Plot sampled points as scatter for interactivity
scatter = ax.scatter(
    x_sphere.ravel() * 1000,
    y_sphere.ravel() * 1000,
    z_sphere.ravel() * 1000 ,
    c=Bplot_sphere, cmap='viridis', alpha=0.0  # invisible points for hover
)
# Add interactive cursor
cursor = mplcursors.cursor(scatter, hover=True)
@cursor.connect("add")
def on_add(sel):
    idx = sel.index
    sel.annotation.set_text(
        f"B_plot = {Bplot_sphere[idx]:.2f} Gauss\n"
        f"X = {x_sphere.ravel()[idx] * 1000:.2f} mm\n"
        f"Y = {y_sphere.ravel()[idx] * 1000:.2f} mm\n"
        f"Z = {z_sphere.ravel()[idx] * 1000:.2f} mm"
    )

plt.show()