
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from numpy.linalg import norm
import magpylib as magpy
import math
import matplotlib.units as munits
import matplotlib.ticker as mticker
from units import mTUnit,mmUnit


munits.registry['mTUnit'] = mTUnit()
munits.registry['mmUnit'] = mmUnit()

CylinderHeight = 0.003 # in SI Units (m)
CylinderDiameter = 0.006 # in SI Units (m)

CalXRange =0.1  # in SI Units (m)

YSections = [0,0.002,0.004,0.006] # in SI Units (m)
TestPlaneDistance = 0.008 # in SI Units (m)

Calcount = 801
MagNetPolarization = 1.45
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


Cylinder_Object = magpy.magnet.Cylinder(polarization=(0, 0, MagNetPolarization), dimension=(CylinderDiameter, CylinderHeight),position=(0, 0, 0))
Cylinder_Object.rotate_from_angax(angle=90, axis="y")
Cylinder_Object.move((0, 0, TestPlaneDistance+CylinderDiameter/2))

#magpy.show(Cylinder_Object,  backend="plotly", style_magnetization_show=False)

B = Cylinder_Object.getB(grid)

Bx,By,Bz = np.moveaxis(B, 2, 0)

Babs=np.sqrt(Bx*Bx+By*By+Bz*Bz) # To guass

Bplot = Bz*10000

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


Limit_Line_width = CylinderDiameter*1000*2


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
ax.plot_surface(X, Y, Bz, cmap='viridis')
plt.show()


#print (Bx[400][400])
#print (By[400][400])
#print (Bz[400][400])
#print (Babs[400][400])

#print (Yvalue.shape)
#print (Xpostion.shape)
#print (Yvalue)
#print (Xpostion)

