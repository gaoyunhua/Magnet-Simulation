import numpy as np
import matplotlib.pyplot as plt
import magpylib as magpy

#define manget parameter
magnet_size = 10
magnet_thickness = 2
CylinderDiameter = magnet_size
CylinderHeight  = magnet_thickness

#Magnet Type

magnet_B = 1.32 #1.320 # N42
#magnet_B = 1.45 #1.320 # N52

# Define a grid of points at a distance above the magnet
distance = 16.8 # mm above the magnet

# Create a cuboid magnet with N42 magnetization
Rectangle_object = magpy.magnet.Cuboid(
    #magnetization=(0, 0, magnet_B),  # in mT, aligned along z-axis
    polarization=(0, 0, magnet_B),
    dimension=(magnet_size, magnet_size, magnet_thickness),       # in mm
    position = (0,0,-magnet_thickness/2)
)

Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0, 0, magnet_B),
    dimension=(CylinderDiameter, CylinderHeight),
    position=(0, 0, -CylinderHeight/2)
    )



magnet = Rectangle_object
magnet = Cylinder_Object
# Create calculation grid

x = np.linspace(-30, 30, 400)
y = np.linspace(-30, 30, 400)
X, Y = np.meshgrid(x, y)
Z = np.full_like(X, distance)
positions = np.stack((X, Y, Z), axis=-1).reshape(-1, 3)

# Compute magnetic field at each point
B = magnet.getB(positions)*10000 # to Guass
B_magnitude = np.linalg.norm(B, axis=1).reshape(X.shape)


Bz = B[:, 2]  # Extract the Bz component (3rd column)
Bz_reshaped = Bz.reshape(X.shape)  # Reshape to match the grid for visualization

B_show = Bz_reshaped

# Plotting
fig, ax = plt.subplots(figsize=(8, 6))
contour = ax.contourf(X, Y, B_show, levels=100, cmap='viridis')
cbar = plt.colorbar(contour, ax=ax)
cbar.set_label('Magnetic Field Magnitude (Guass)')

# Draw the magnet as a red rectangle (top view)

magnet_rect = plt.Rectangle((-magnet_size/2, -magnet_size/2), magnet_size, magnet_size,
                            linewidth=1.5, edgecolor='red', facecolor='none', label='Magnet')
ax.add_patch(magnet_rect)

# Draw the SOT-23 sensor as a blue rectangle at the observation plane
sensor_size = (1.6, 1.2)  # mm (approximate size of SOT-23)
sensor_rect = plt.Rectangle((-sensor_size[0]/2, -sensor_size[1]/2), sensor_size[0], sensor_size[1],
                            linewidth=1.5, edgecolor='blue', facecolor='none', label='SOT-23 Sensor')
ax.add_patch(sensor_rect)

# Add interactive annotation for mouse-over
annot = ax.annotate("", xy=(0,0), xytext=(20,20), textcoords="offset points",
                    bbox=dict(boxstyle="round", fc="w"),
                    arrowprops=dict(arrowstyle="->"))
annot.set_visible(False)

def update_annot(event):
    if event.inaxes == ax:
        x_mouse, y_mouse = event.xdata, event.ydata
        # Find the closest index in the grid
        ix = np.abs(x - x_mouse).argmin()
        iy = np.abs(y - y_mouse).argmin()
        field_value = B_show[iy, ix]
        annot.xy = (x_mouse, y_mouse)
        text = f"x={x_mouse:.2f} mm\ny={y_mouse:.2f} mm\nB={field_value:.2f} Guass"
        annot.set_text(text)
        annot.set_visible(True)
        fig.canvas.draw_idle()
    else:
        annot.set_visible(False)
        fig.canvas.draw_idle()

fig.canvas.mpl_connect("motion_notify_event", update_annot)

ax.set_title(f'Magnetic Field Distribution {distance}mm Above N42 Cuboid Magnet')
ax.set_xlabel('x (mm)')
ax.set_ylabel('y (mm)')
ax.legend()
ax.set_aspect('equal')
plt.tight_layout()
plt.show()

