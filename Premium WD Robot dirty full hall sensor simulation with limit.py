
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from numpy.linalg import norm
import magpylib as magpy
import math
import matplotlib.units as munits
import matplotlib.ticker as mticker
from units import mTUnit,mmUnit
from objectplot import *
import mplcursors

munits.registry['mTUnit'] = mTUnit()
munits.registry['mmUnit'] = mmUnit()

Magnet_Height = 0.002
Magnet_length = 0.010
Magnet_Width = 0.010


CylinderHeight = Magnet_Height # in SI Units (m)
CylinderDiameter = Magnet_Width # in SI Units (m)


CalXRange =0.04 # in SI Units (m)

YSections = [0,0.002,0.004,0.006] # in SI Units (m)
TestPlaneDistance = 0.0165 # in SI Units (m) Z height

Calcount = 201
#MagNetPolarization = 1.45 # Tesla N52
MagNetPolarization = 1.32 # Tesla N42
#MagNetPolarization = 0.0145
 #units of T N52

CalDensity = math.floor((Calcount-1)/CalXRange/2)

BOSP_High_limit = 20 # 23 Guass
BOSP_Low_limit = 2 # 10 Guass

BRSP_High_limit = -20 # 23 Guass
BRSP_Low_limit = -2 # 10 Guass

fig, [[ax1,ax2], [ax3,ax4]] = plt.subplots(2, 2, figsize=(10, 10))

fig.canvas.manager.set_window_title("Test X Distance "+str(TestPlaneDistance*1000) +"mm")

#fig, Ax = plt.subplots(1, 1, figsize=(20, 20))

# Create an observer grid in the xy-symmetry plane


grid = np.mgrid[-CalXRange:CalXRange:Calcount*1j, -CalXRange:CalXRange:Calcount*1j, 0:0:1j].T[0]

#grid = np.mgrid[-0.05:0.05:101j, -0.05:0.05:101j, 0:0:1j].T[0]

X, Y, Z = np.moveaxis(grid, 2, 0)*1000 # To mm

# Compute BHJM-fields of a cylinder magnet on the grid


Cylinder_Object = magpy.magnet.Cylinder(
    polarization=(0, 0, MagNetPolarization), 
    dimension=(CylinderDiameter, CylinderHeight),
    position = (0, 0, -Magnet_Height/2) 
    )
#Cylinder_Object.rotate_from_angax(angle=90, axis="y")
#Cylinder_Object.move((0, 0, TestPlaneDistance+CylinderDiameter/2))


# Create a rectangular bar magnet using Cuboid
Rectangle_Magnet_Object = magpy.magnet.Cuboid(
    polarization=(0, 0, MagNetPolarization),         # Magnetization in Tesla along z-axis
    dimension=(Magnet_length, Magnet_Width, Magnet_Height),    # Dimensions in meters (length, width, height)
    position = (0, 0, -Magnet_Height/2) # the surface to zero Z plane
)



# Define a Hall sensor 3 cm above the magnet
hall_sensor_width = 3.0  # mm
hall_sensor_height = 1.5 # mm
hall_sensor_depth = 1.0  # mm
sensor_position = (0, 0, 0)  # 3 cm above in z-direction
sensor = magpy.Sensor(position=sensor_position)
sensor.dimension = (hall_sensor_width/1000,hall_sensor_height/1000,hall_sensor_depth/1000)

Cal_Magnet_Object = Cylinder_Object

#Magnet_Object.rotate_from_angax(angle=90, axis="z")
Cal_Magnet_Object.move((0, 0, -TestPlaneDistance))

#magpy.show(Magnet_Object,  backend="plotly", style_magnetization_show=False)

B = Cal_Magnet_Object.getB(grid)

Bx,By,Bz = np.moveaxis(B, 2, 0)
#Bz = B[:, 2] * 10000
#Babs=np.sqrt(Bx*Bx+By*By+Bz*Bz) 

Bplot = Bz*10000 # To guass

YSectionId = 0

for ax in [ax1,ax2,ax3,ax4]:
    i=math.floor((Calcount-1)/2-(YSections[YSectionId])*CalDensity)
    ax.set(
        xlabel="High-position<mm>",
        ylabel="B-Value on section Offset " + "{:.1f}".format((YSections[YSectionId])*1000) +"mm<->Gauss",   
    )
    ax.xaxis.set_units('mmUnit')
    ax.yaxis.set_units('mTUnit')
    ax.plot(X[i], Bplot[i], marker='.')
    YSectionId+=1
#    print (YSections)


Limit_Line_width = CylinderDiameter*1000*3


line = patches.FancyArrowPatch((-Limit_Line_width/2, BOSP_Low_limit), (-Limit_Line_width/2, BOSP_High_limit), mutation_scale=10, color='red',linewidth=2,arrowstyle='->')
line_bottom = patches.FancyArrowPatch((-Limit_Line_width, BOSP_High_limit), (Limit_Line_width, BOSP_High_limit), mutation_scale=10, color='red',linewidth=2,arrowstyle='-')
line_top = patches.FancyArrowPatch((-Limit_Line_width, BOSP_Low_limit), (Limit_Line_width, BOSP_Low_limit), mutation_scale=10, color='red',linewidth=2,arrowstyle='-')


ax1.add_patch(line)
ax1.add_patch(line_bottom)
ax1.add_patch(line_top)

line = patches.FancyArrowPatch((Limit_Line_width/2, BRSP_Low_limit), (Limit_Line_width/2, BRSP_High_limit), mutation_scale=10, color='blue',linewidth=2,arrowstyle='<-')
line_bottom = patches.FancyArrowPatch((-Limit_Line_width, BRSP_High_limit), (Limit_Line_width, BRSP_High_limit), mutation_scale=10, color='blue',linewidth=2,arrowstyle='-')
line_top = patches.FancyArrowPatch((-Limit_Line_width, BRSP_Low_limit), (Limit_Line_width, BRSP_Low_limit), mutation_scale=10, color='blue',linewidth=2,arrowstyle='-')

ax1.add_patch(line)
ax1.add_patch(line_bottom)
ax1.add_patch(line_top)

#ax1.set_ylim(BOSP_Low_limit, BOSP_High_limit)
# Show the plot
#plt.show()

fig3D = plt.figure()
ax = fig3D.add_subplot(111, projection='3d')
#ax.plot_surface(X, Y, Bplot, cmap='viridis')

plot_magpylib_rectangle(ax, Rectangle_Magnet_Object, color='blue', alpha=0.6)
plot_magpylib_cylinder(ax, Cylinder_Object, color='green', alpha=0.5)
plot_hall_sensor(ax, sensor, color='red')
set_axes_equal(ax)

# Plot sampled points as scatter for interactivity
scatter = ax.scatter(
    X.ravel() * 1000,
    Y.ravel() * 1000,
    0 * 1000 ,
    c=Bplot, cmap='viridis', alpha=0.0  # invisible points for hover
)

cursor = mplcursors.cursor(scatter, hover=True)
@cursor.connect("add")
def on_add(sel):
    idx = sel.index
    sel.annotation.set_text(
        f"B_plot = {Bplot[idx]:.2f} Gauss\n"
        f"X = {X.ravel()[idx] * 1000:.2f} mm\n"
        f"Y = {Y.ravel()[idx] * 1000:.2f} mm\n"
        f"Z = {0 * 1000:.2f} mm"
    )


plt.show()


#print (Bx[400][400])
#print (By[400][400])
#print (Bz[400][400])
#print (Babs[400][400])

#print (Yvalue.shape)
#print (Xpostion.shape)
#print (Yvalue)
#print (Xpostion)

