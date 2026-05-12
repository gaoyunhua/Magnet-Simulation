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


from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def plot_magpylib_rectangle(ax, rect_obj, color='black', alpha=0.5):
    """
    Draws a magpylib Cuboid in 3D exactly matching its simulated size and position.
    """
    dx, dy, dz = rect_obj.dimension
    pos = np.array(rect_obj.position)
    rot = rect_obj.orientation.as_matrix()

    # Define 8 corners of the cuboid in local coordinates
    local_corners = np.array([
        [-dx/2, -dy/2, -dz/2],
        [ dx/2, -dy/2, -dz/2],
        [ dx/2,  dy/2, -dz/2],
        [-dx/2,  dy/2, -dz/2],
        [-dx/2, -dy/2,  dz/2],
        [ dx/2, -dy/2,  dz/2],
        [ dx/2,  dy/2,  dz/2],
        [-dx/2,  dy/2,  dz/2],
    ])

    # Transform corners to global coordinates
    global_corners = local_corners @ rot.T + pos
    global_corners *= 1000  # Convert to mm

    # Define faces using corner indices
    faces = [
        [0, 1, 2, 3],  # bottom
        [4, 5, 6, 7],  # top
        [0, 1, 5, 4],  # front
        [2, 3, 7, 6],  # back
        [1, 2, 6, 5],  # right
        [0, 3, 7, 4],  # left
    ]

    # Create face polygons
    face_polygons = [[global_corners[i] for i in face] for face in faces]
    poly3d = Poly3DCollection(face_polygons, facecolors=color, alpha=alpha, edgecolors='k')
    ax.add_collection3d(poly3d)


from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def plot_magpylib_obj(ax, cyl_obj, color='black', alpha=0.5, resolution=30):
    if isinstance(cyl_obj,magpy.Sensor):plot_hall_sensor(ax, cyl_obj, color=color)
    if isinstance(cyl_obj,magpy.magnet.Cylinder):plot_magpylib_cylinder(ax, cyl_obj, color=color,resolution=resolution)
    if isinstance(cyl_obj,magpy.magnet.Cuboid):plot_hall_sensor(ax, cyl_obj, color=color)



def plot_magpylib_cylinder(ax, cyl_obj, color='black', alpha=0.5, resolution=30):
    """
    Draws a magpylib Cylinder in 3D using Poly3DCollection for accurate orientation and placement.
    """
    diameter, height = cyl_obj.dimension
    radius = diameter / 2
    pos = np.array(cyl_obj.position)
    rot = cyl_obj.orientation.as_matrix()

    # Create circular profile
    theta = np.linspace(0, 2*np.pi, resolution)
    circle = np.stack([radius * np.cos(theta), radius * np.sin(theta), np.zeros_like(theta)], axis=-1)

    # Top and bottom faces in local coordinates
    top_face_local = circle + np.array([0, 0, height/2])
    bottom_face_local = circle - np.array([0, 0, height/2])

    # Side faces: vertical strips between top and bottom
    side_faces_local = [
        [bottom_face_local[i], bottom_face_local[i+1], top_face_local[i+1], top_face_local[i]]
        for i in range(resolution - 1)
    ]

    # Close the loop
    side_faces_local.append([bottom_face_local[-1], bottom_face_local[0], top_face_local[0], top_face_local[-1]])

    # Transform all faces to global coordinates
    def transform(face):
        return [(rot @ pt + pos) * 1000 for pt in face]

    top_face = transform(top_face_local)
    bottom_face = transform(bottom_face_local)
    side_faces = [transform(face) for face in side_faces_local]

    # Create Poly3DCollection
    poly3d = Poly3DCollection(side_faces + [top_face, bottom_face], facecolors=color, alpha=alpha, edgecolors='k')
    ax.add_collection3d(poly3d)



def plot_hall_sensor(ax, sensor_obj, color='red'):
    """Draws a rectangular prism representing a Hall sensor using a magpylib Box object."""
    if isinstance(sensor_obj.dimension,magpy.Sensor):
        sensor_obj.dimension = (2.25/1000,1.5/1000,1/1000)
    pos = np.array(sensor_obj.position)
    rot = sensor_obj.orientation.as_matrix()
    draw_a_rectangle_frame(ax, pos,sensor_obj.dimension,rot, color=color)


def draw_a_rectangle_frame(ax, pos,shape,rot, color='red'):
    width, depth, height = shape
    half_w, half_d, half_h = width/2, depth/2, height/2
    # Define vertices relative to center
    vertices = np.array([
        [-half_w, -half_d, -half_h],
        [ half_w, -half_d, -half_h],
        [ half_w,  half_d, -half_h],
        [-half_w,  half_d, -half_h],
        [-half_w, -half_d,  half_h],
        [ half_w, -half_d,  half_h],
        [ half_w,  half_d,  half_h],
        [-half_w,  half_d,  half_h],
    ])
    vertices = vertices @ rot.T + pos

    # Convert to mm
    vertices *= 1000

    # Bottom face
    ax.plot(*zip(*(vertices[i] for i in [0, 1, 2, 3, 0])), color=color)
    # Top face
    ax.plot(*zip(*(vertices[i] for i in [4, 5, 6, 7, 4])), color=color)
    # Vertical edges
    for i, j in zip(range(4), range(4, 8)):
        ax.plot(*zip(vertices[i], vertices[j]), color=color)




def draw_xz_3d_circle(ax, radius, center_x, center_y, center_z, color='blue'):
    draw_3d_circle(ax, radius, (center_x, center_y, center_z), (0, 1, 0),color=color)  # Circle in XZ plane

def draw_3d_circle(ax, radius, center, normal, color='blue', num_points=50, linewidth=2):
    """
    Draws a circle in 3D space oriented by a normal vector.
    
    Parameters:
        ax        : Matplotlib 3D axis
        radius    : Circle radius (same units as center)
        center    : (x, y, z) center coordinates
        normal    : (nx, ny, nz) normal vector defining the plane of the circle
        color     : Line color
        num_points: Number of points around the circle
        linewidth : Line width
    """
    # Normalize normal vector
    normal = np.array(normal, dtype=float)
    normal /= np.linalg.norm(normal)

    # Create arbitrary vector not parallel to normal
    if np.allclose(normal, [0, 0, 1]):
        ref_vec = np.array([1, 0, 0])
    else:
        ref_vec = np.array([0, 0, 1])

    # First basis vector
    v1 = np.cross(normal, ref_vec)
    v1 /= np.linalg.norm(v1)
    # Second basis vector
    v2 = np.cross(normal, v1)

    # Circle points in 3D
    theta = np.linspace(0, 2*np.pi, num_points)
    circle_points = [
        center + radius * (np.cos(t) * v1 + np.sin(t) * v2)
        for t in theta
    ]
    circle_points = np.array(circle_points)

    ax.plot(circle_points[:, 0], circle_points[:, 1], circle_points[:, 2],
            color=color, linewidth=linewidth)
    


def draw_a_rectangle(ax, width, height, depth, x, y, z, color):
    # Calculate the coordinates for all 8 vertices of the rectangular prism
    half_width = width / 2
    half_depth = depth / 2
    half_height = height / 2

    # Define the 8 corners relative to the center (x, y, z)
    # Bottom face vertices
    p1 = (x - half_width, y - half_depth, z - half_height)
    p2 = (x + half_width, y - half_depth, z - half_height)
    p3 = (x + half_width, y + half_depth, z - half_height)
    p4 = (x - half_width, y + half_depth, z - half_height)
    # Top face vertices
    p5 = (x - half_width, y - half_depth, z + half_height)
    p6 = (x + half_width, y - half_depth, z + half_height)
    p7 = (x + half_width, y + half_depth, z + half_height)
    p8 = (x - half_width, y + half_depth, z + half_height)

    # Plot the bottom face
    ax.plot([p1[0], p2[0], p3[0], p4[0], p1[0]],
            [p1[1], p2[1], p3[1], p4[1], p1[1]],
            [p1[2], p2[2], p3[2], p4[2], p1[2]],
            color=color, linewidth=2)

    # Plot the top face
    ax.plot([p5[0], p6[0], p7[0], p8[0], p5[0]],
            [p5[1], p6[1], p7[1], p8[1], p5[1]],
            [p5[2], p6[2], p7[2], p8[2], p5[2]],
            color=color, linewidth=2)

    # Plot the four vertical edges
    ax.plot([p1[0], p5[0]], [p1[1], p5[1]], [p1[2], p5[2]], color=color, linewidth=2)
    ax.plot([p2[0], p6[0]], [p2[1], p6[1]], [p2[2], p6[2]], color=color, linewidth=2)
    ax.plot([p3[0], p7[0]], [p3[1], p7[1]], [p3[2], p7[2]], color=color, linewidth=2)
    ax.plot([p4[0], p8[0]], [p4[1], p8[1]], [p4[2], p8[2]], color=color, linewidth=2)

def draw_yz_3d_cylinder(ax, cyl_radius, cyl_height,cyl_center_x,cyl_center_y, cyl_center_z,  color='black'):
    object_color = color

    # Cylinder mesh
    cyl_z = np.linspace(cyl_center_x - cyl_height / 2, cyl_center_x + cyl_height / 2, 30)
    cyl_theta = np.linspace(0, 2 * np.pi, 30)
    cyl_theta, cyl_z = np.meshgrid(cyl_theta, cyl_z)
    cyl_x = cyl_radius * np.cos(cyl_theta)+cyl_center_y
    cyl_y = cyl_radius * np.sin(cyl_theta)+cyl_center_z


    # Cylinder
    ax.plot_surface( cyl_z, cyl_y, cyl_x, color=object_color, alpha=0.5)

    # Cylinder caps
    ax.plot_surface(
        np.full_like(cyl_theta, cyl_center_x - cyl_height / 2),
        cyl_radius * np.sin(cyl_theta),
        cyl_radius * np.cos(cyl_theta),
        color=object_color, alpha=0.5
    )
    ax.plot_surface(
        np.full_like(cyl_theta, cyl_center_x + cyl_height / 2),
        cyl_radius * np.sin(cyl_theta),
        cyl_radius * np.cos(cyl_theta),
        color=object_color, alpha=0.5
    )

# Set equal aspect ratio for 3D plot
def set_axes_equal(ax):
    x_limits = ax.get_xlim3d()
    y_limits = ax.get_ylim3d()
    z_limits = ax.get_zlim3d()
    x_range = abs(x_limits[1] - x_limits[0])
    x_middle = np.mean(x_limits)
    y_range = abs(y_limits[1] - y_limits[0])
    y_middle = np.mean(y_limits)
    z_range = abs(z_limits[1] - z_limits[0])
    z_middle = np.mean(z_limits)
    plot_radius = 0.5 * max([x_range, y_range, z_range])
    ax.set_xlim3d([x_middle - plot_radius, x_middle + plot_radius])
    ax.set_ylim3d([y_middle - plot_radius, y_middle + plot_radius])
    ax.set_zlim3d([z_middle - plot_radius, z_middle + plot_radius])