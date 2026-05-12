import matplotlib.pyplot as plt
import numpy as np
from matplotlib.transforms import Transform
from matplotlib.ticker import FuncFormatter

class ScaleTransform(Transform):
    input_dims = 1
    output_dims = 1
    is_separable = True

    def transform_non_affine(self, values):
        return values * 10  # Scale by a factor of 10

    def inverted(self):
        return InvertedScaleTransform()

class InvertedScaleTransform(Transform):
    input_dims = 1
    output_dims = 1
    is_separable = True

    def transform_non_affine(self, values):
        return values / 10  # Inverse of the scaling

    def inverted(self):
        return ScaleTransform()

# Create a new figure and axis
fig, ax = plt.subplots()

# Apply the custom transformation to the x-axis
ax.set_xscale('function', functions=(ScaleTransform().transform_non_affine, ScaleTransform().inverted().transform_non_affine))

# Format the x-axis labels
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'{x:.1f} units'))

# Plot some data
x = np.array([1, 2, 3, 4])
y = np.array([10, 20, 25, 30])
ax.plot(x, y)

ax.set_xlabel('X axis (scaled)')
ax.set_ylabel('Y axis')

plt.show()