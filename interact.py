import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import seaborn as sns

# Set seaborn style for better aesthetics
sns.set(style='whitegrid')

# Define cylinder parameters
radius = 1.0
height = 2.0
num_points = 100

# Define rotation angle (in radians)
theta = np.pi / 4  # 45 degrees

# Create cylinder coordinates
z = np.linspace(-height / 2, height / 2, num_points)
theta_cyl = np.linspace(0, 2 * np.pi, num_points)
Z, Theta = np.meshgrid(z, theta_cyl)
X = radius * np.cos(Theta)
Y = radius * np.sin(Theta)

# Rotate cylinder around y-axis
X_rot = X * np.cos(theta) + Z * np.sin(theta)
Z_rot = -X * np.sin(theta) + Z * np.cos(theta)

# Simulate magnetic field vectors (simplified dipole field)
Bx = -X_rot / (X_rot**2 + Y**2 + Z_rot**2 + 1e-6)**1.5
By = -Y / (X_rot**2 + Y**2 + Z_rot**2 + 1e-6)**1.5
Bz = 2 * Z_rot / (X_rot**2 + Y**2 + Z_rot**2 + 1e-6)**1.5

# Plot the rotated cylinder and magnetic field vectors
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X_rot, Y, Z_rot, color='lightblue', alpha=0.6, rstride=5, cstride=5, edgecolor='gray')

# Subsample for vector field visualization
step = 10
ax.quiver(X_rot[::step, ::step], Y[::step, ::step], Z_rot[::step, ::step],
          Bx[::step, ::step], By[::step, ::step], Bz[::step, ::step], length=0.5, normalize=True, color='darkred')

ax.set_title('Rotated Cylindrical Magnet and Magnetic Field', fontsize=14)
ax.set_xlabel('X-axis')
ax.set_ylabel('Y-axis')
ax.set_zlabel('Z-axis')
plt.tight_layout()
plt.savefig('/mnt/data/rotated_cylinder_magnetic_field.png')
plt.show()
