
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from numpy.linalg import norm
import magpylib as magpy
import math
import matplotlib.units as munits
import matplotlib.ticker as mticker
from units import mTUnit, mmUnit
from mpl_toolkits.mplot3d import Axes3D
from objectplot import *
import mplcursors

munits.registry['mTUnit'] = mTUnit()
munits.registry['mmUnit'] = mmUnit()

# =============================================================================
# Configuration Constants
# =============================================================================

# --- Magnet Geometry (SI units: meters) ---
CylinderDiameter   = 0.010         # 10mm diameter
CylinderHeight     = 0.004         # 4mm height
MagNetPolarization = (0, 0, 0.5)   # Polarization vector in Tesla

# --- Observation Grid ---
# TestPlaneDistance = distance from magnet TOP SURFACE to XY observation plane
TestPlaneDistance = 0.020           # 20mm from magnet top surface
CalXRange        = 0.050           # +/-50mm grid extent
Calcount         = 201             # Grid resolution per axis
ACTIVE_PLANES    = ["XY", "XZ"]    # Which planes to plot: ["XY"], ["XZ"], or ["XY", "XZ"]

# --- Hall Sensor Thresholds (Gauss) ---
SHOW_THRESHOLDS  = True
BOSP_High_limit  = 23              # Operate point high limit (Gauss)
BOSP_Low_limit   = 10              # Operate point low limit (Gauss)
BRSP_High_limit  = 20              # Release point high limit (Gauss)
BRSP_Low_limit   = 5               # Release point low limit (Gauss)

# --- Display ---
FIELD_COMPONENT  = "magnitude"     # "magnitude", "Bz", "Bx", "By"
COLORMAP         = "viridis"

# =============================================================================
# Coordinate System
# =============================================================================
# Magnet top surface is at Z = 0, magnet body extends downward (negative Z).
# The XY observation plane is at Z = +TestPlaneDistance (above the magnet).
# The XZ observation plane is at Y = 0 (vertical cross-section through center).

# =============================================================================
# Magnet Creation
# =============================================================================

Cylinder_Object = magpy.magnet.Cylinder(
    polarization=MagNetPolarization,
    dimension=(CylinderDiameter, CylinderHeight),
    position=(0, 0, -CylinderHeight/2)   # top surface at Z=0
)

# =============================================================================
# Field Component Extraction Helper
# =============================================================================

def extract_field(B, component):
    """Extract field component from B-field array and convert to Gauss."""
    Bx, By, Bz = B[..., 0], B[..., 1], B[..., 2]
    if component == "Bx":
        field = Bx
    elif component == "By":
        field = By
    elif component == "Bz":
        field = Bz
    else:  # magnitude
        field = np.sqrt(Bx**2 + By**2 + Bz**2)
    return field * 10000  # Tesla to Gauss

field_label = "|B|" if FIELD_COMPONENT == "magnitude" else FIELD_COMPONENT

# =============================================================================
# Grid Generation & Field Computation
# =============================================================================

x_lin = np.linspace(-CalXRange, CalXRange, Calcount)

# --- XY Plane (horizontal, at Z = TestPlaneDistance above magnet surface) ---
B_xy_grid = None
X_xy_mm = Y_xy_mm = None
if "XY" in ACTIVE_PLANES:
    y_lin = np.linspace(-CalXRange, CalXRange, Calcount)
    X_xy, Y_xy = np.meshgrid(x_lin, y_lin)
    Z_xy = np.full_like(X_xy, TestPlaneDistance)  # observation plane above magnet surface
    grid_xy = np.stack([X_xy, Y_xy, Z_xy], axis=-1)  # shape (Calcount, Calcount, 3) in meters
    B_raw_xy = Cylinder_Object.getB(grid_xy)
    B_xy_grid = extract_field(B_raw_xy, FIELD_COMPONENT)
    # Convert position to mm for display
    X_xy_mm = X_xy * 1000
    Y_xy_mm = Y_xy * 1000

# --- XZ Plane (vertical cross-section, at Y = 0) ---
B_xz_grid = None
X_xz_mm = Z_xz_mm = None
if "XZ" in ACTIVE_PLANES:
    z_lin = np.linspace(-CalXRange, CalXRange, Calcount)
    X_xz, Z_xz = np.meshgrid(x_lin, z_lin)
    Y_xz = np.zeros_like(X_xz)
    grid_xz = np.stack([X_xz, Y_xz, Z_xz], axis=-1)  # shape (Calcount, Calcount, 3) in meters
    B_raw_xz = Cylinder_Object.getB(grid_xz)
    B_xz_grid = extract_field(B_raw_xz, FIELD_COMPONENT)
    # Convert position to mm for display
    X_xz_mm = X_xz * 1000
    Z_xz_mm = Z_xz * 1000

# =============================================================================
# Visualization
# =============================================================================

num_planes = len(ACTIVE_PLANES)
stride = max(1, Calcount // 50)
hover_step = max(1, Calcount // 30)

magnet_info = (f"Cyl \u2300{CylinderDiameter*1000:.0f}\u00d7{CylinderHeight*1000:.0f}mm, "
               f"Pol={MagNetPolarization} T")

if num_planes == 2:
    fig = plt.figure(figsize=(16, 7))
else:
    fig = plt.figure(figsize=(10, 8))

fig.canvas.manager.set_window_title(
    f"Cylindrical Magnet Field Calculator - Surface Distance {TestPlaneDistance*1000:.0f}mm")

plot_index = 1

# --- XY Plane subplot ---
if "XY" in ACTIVE_PLANES:
    ax_xy = fig.add_subplot(1, num_planes, plot_index, projection='3d')
    plot_index += 1

    surf_xy = ax_xy.plot_surface(X_xy_mm, Y_xy_mm, B_xy_grid,
                                  cmap=COLORMAP, rstride=stride, cstride=stride)

    ax_xy.set_xlabel('X (mm)')
    ax_xy.set_ylabel('Y (mm)')
    ax_xy.set_zlabel(f'{field_label} (Gauss)')
    ax_xy.set_title(f'XY Plane at Z={TestPlaneDistance*1000:.0f}mm above surface\n{magnet_info}')

    # Colorbar
    m_xy = plt.cm.ScalarMappable(cmap=matplotlib.colormaps[COLORMAP])
    m_xy.set_array(B_xy_grid)
    m_xy.set_clim(vmin=B_xy_grid.min(), vmax=B_xy_grid.max())
    plt.colorbar(m_xy, ax=ax_xy, shrink=0.6, label=f'{field_label} (Gauss)')

    # Threshold contour lines on the surface
    if SHOW_THRESHOLDS:
        extent_mm = CalXRange * 1000
        thresholds = [
            (BOSP_High_limit, 'red',    'BOSP Hi', '-'),
            (BOSP_Low_limit,  'red',    'BOSP Lo', '--'),
            (BRSP_High_limit, 'blue',   'BRSP Hi', '-'),
            (BRSP_Low_limit,  'blue',   'BRSP Lo', '--'),
        ]
        visible_levels = [t[0] for t in thresholds
                          if B_xy_grid.min() <= t[0] <= B_xy_grid.max()]
        if visible_levels:
            cs = ax_xy.contour(X_xy_mm, Y_xy_mm, B_xy_grid,
                               levels=sorted(visible_levels),
                               colors=['red' if v in (BOSP_High_limit, BOSP_Low_limit) else 'blue'
                                       for v in sorted(visible_levels)],
                               linewidths=1.5, offset=0, zdir='z')
            ax_xy.clabel(cs, inline=True, fontsize=7, fmt='%.0f G')
        # Horizontal reference lines on the Z-axis edge
        for idx, (val, color, label, ls) in enumerate(thresholds):
            if B_xy_grid.min() <= val <= B_xy_grid.max():
                ax_xy.plot([-extent_mm, -extent_mm], [-extent_mm, -extent_mm],
                           [val, val], color=color, linewidth=2, linestyle=ls)
                ax_xy.text(-extent_mm, -extent_mm, val,
                           f' {label}={val}G', color=color, fontsize=7,
                           ha='right', va='bottom')

    # Interactive hover
    X_s = X_xy_mm[::hover_step, ::hover_step]
    Y_s = Y_xy_mm[::hover_step, ::hover_step]
    B_s = B_xy_grid[::hover_step, ::hover_step]
    scatter_xy = ax_xy.scatter(X_s.flatten(), Y_s.flatten(), B_s.flatten(), alpha=0)
    cursor_xy = mplcursors.cursor(scatter_xy, hover=True)

    @cursor_xy.connect("add")
    def on_add_xy(sel):
        i = sel.index
        sel.annotation.set_text(
            f"x={X_s.flatten()[i]:.1f} mm\n"
            f"y={Y_s.flatten()[i]:.1f} mm\n"
            f"{field_label}={B_s.flatten()[i]:.2f} G")

# --- XZ Plane subplot ---
if "XZ" in ACTIVE_PLANES:
    ax_xz = fig.add_subplot(1, num_planes, plot_index, projection='3d')
    plot_index += 1

    surf_xz = ax_xz.plot_surface(X_xz_mm, Z_xz_mm, B_xz_grid,
                                  cmap=COLORMAP, rstride=stride, cstride=stride)

    # Render magnet body for spatial reference
    plot_magpylib_obj(ax_xz, Cylinder_Object, color='red', alpha=0.5)

    ax_xz.set_xlabel('X (mm)')
    ax_xz.set_ylabel('Z (mm)')
    ax_xz.set_zlabel(f'{field_label} (Gauss)')
    ax_xz.set_title(f'XZ Plane at Y=0\n{magnet_info}')

    # Colorbar
    m_xz = plt.cm.ScalarMappable(cmap=matplotlib.colormaps[COLORMAP])
    m_xz.set_array(B_xz_grid)
    m_xz.set_clim(vmin=B_xz_grid.min(), vmax=B_xz_grid.max())
    plt.colorbar(m_xz, ax=ax_xz, shrink=0.6, label=f'{field_label} (Gauss)')

    # Threshold contour lines on the surface
    if SHOW_THRESHOLDS:
        extent_mm = CalXRange * 1000
        thresholds = [
            (BOSP_High_limit, 'red',    'BOSP Hi', '-'),
            (BOSP_Low_limit,  'red',    'BOSP Lo', '--'),
            (BRSP_High_limit, 'blue',   'BRSP Hi', '-'),
            (BRSP_Low_limit,  'blue',   'BRSP Lo', '--'),
        ]
        visible_levels = [t[0] for t in thresholds
                          if B_xz_grid.min() <= t[0] <= B_xz_grid.max()]
        if visible_levels:
            cs = ax_xz.contour(X_xz_mm, Z_xz_mm, B_xz_grid,
                               levels=sorted(visible_levels),
                               colors=['red' if v in (BOSP_High_limit, BOSP_Low_limit) else 'blue'
                                       for v in sorted(visible_levels)],
                               linewidths=1.5, offset=0, zdir='z')
            ax_xz.clabel(cs, inline=True, fontsize=7, fmt='%.0f G')
        for idx, (val, color, label, ls) in enumerate(thresholds):
            if B_xz_grid.min() <= val <= B_xz_grid.max():
                ax_xz.plot([-extent_mm, -extent_mm], [-extent_mm, -extent_mm],
                           [val, val], color=color, linewidth=2, linestyle=ls)
                ax_xz.text(-extent_mm, -extent_mm, val,
                           f' {label}={val}G', color=color, fontsize=7,
                           ha='right', va='bottom')

    # Interactive hover
    X_s2 = X_xz_mm[::hover_step, ::hover_step]
    Z_s2 = Z_xz_mm[::hover_step, ::hover_step]
    B_s2 = B_xz_grid[::hover_step, ::hover_step]
    scatter_xz = ax_xz.scatter(X_s2.flatten(), Z_s2.flatten(), B_s2.flatten(), alpha=0)
    cursor_xz = mplcursors.cursor(scatter_xz, hover=True)

    @cursor_xz.connect("add")
    def on_add_xz(sel):
        i = sel.index
        sel.annotation.set_text(
            f"x={X_s2.flatten()[i]:.1f} mm\n"
            f"z={Z_s2.flatten()[i]:.1f} mm\n"
            f"{field_label}={B_s2.flatten()[i]:.2f} G")

plt.tight_layout()
plt.show()
