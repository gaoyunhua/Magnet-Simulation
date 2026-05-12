
import matplotlib.pyplot as plt
import numpy as np
from numpy.linalg import norm
import magpylib as magpy
import math
import matplotlib.units as munits
import matplotlib.ticker as mticker
from units import mTUnit,mmUnit


munits.registry['mTUnit'] = mTUnit()
munits.registry['mmUnit'] = mmUnit()

CylinderHeight = 0.0025 # in SI Units (m)
CylinderDiameter = 0.012 # in SI Units (m)

CalXRange =0.1  # in SI Units (m)

YSections = [0.0,0.0020,0.012,0.035] # in SI Units (m)
TestPlaneDistance = 0.020 # in SI Units (m)

Calcount = 801
MagNetPolarization = 0.5 #units of T


CalDensity = math.floor((Calcount-1)/CalXRange/2)

BOSP_High_limit = 23/10000 # 23 Guass
BOSP_Low_limit = 10/10000 # 10 Guass


fig, [[ax1,ax2], [ax3,ax4]] = plt.subplots(2, 2, figsize=(10, 10))

fig.canvas.manager.set_window_title("Distance "+str(TestPlaneDistance*1000) +"mm")

#fig, Ax = plt.subplots(1, 1, figsize=(20, 20))

# Create an observer grid in the xy-symmetry plane


grid = np.mgrid[-CalXRange:CalXRange:Calcount*1j, -CalXRange:CalXRange:Calcount*1j, 0:0:1j].T[0]

#grid = np.mgrid[-0.05:0.05:101j, -0.05:0.05:101j, 0:0:1j].T[0]

X, Y, Z = np.moveaxis(grid, 2, 0)*1000

# Compute BHJM-fields of a cylinder magnet on the grid


Cylinder_Object = magpy.magnet.Cylinder(polarization=(0, 0, MagNetPolarization), dimension=(CylinderDiameter, CylinderHeight),position=(0, 0, 0))
Cylinder_Object.move((0, 0, TestPlaneDistance))
#Cylinder_Object.rotate_from_angax(angle=90, axis="y")

#magpy.show(Cylinder_Object,  backend="plotly", style_magnetization_show=False)

B = Cylinder_Object.getB(grid)

Bx,By,Bz = np.moveaxis(B, 2, 0)


Babs=np.sqrt(Bx*Bx+By*By+Bz*Bz)*1000

YSectionId = 0

for ax in [ax1,ax2,ax3,ax4]:
    i=math.floor((Calcount-1)/2-(YSections[YSectionId])*CalDensity)
    ax.set(
        xlabel="X-position",
        ylabel="B-Value on section Offset " + "{:.1f}".format((YSections[YSectionId])*1000) +"mm<->mT",   
    )
    ax.xaxis.set_units('mmUnit')
    ax.yaxis.set_units('mTUnit')
    ax.plot(X[i], Babs[i], marker='.')
    YSectionId+=1
#    print (YSections)


# Show the plot
plt.show()


#print (Yvalue.shape)
#print (Xpostion.shape)
#print (Yvalue)
#print (Xpostion)

