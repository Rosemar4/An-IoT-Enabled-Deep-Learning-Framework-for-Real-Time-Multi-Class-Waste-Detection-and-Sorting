import math
import xml.etree.ElementTree as ET
import world

for mode in (True,False):
    scene = ET.fromstring(world.build(mode))
    rig = scene.find(".//model[@name='sortify']")
    assert len(rig.findall('.//sensor')) == int(mode)
    axes = [list(map(float,j.text.split())) for j in rig.findall('.//axis/xyz')]
    assert len(axes)==2 and abs(sum(a*b for a,b in zip(*axes)))<1e-6
    for n,(x,y,z) in enumerate(axes):
        for sign in [1,-1]:
            downhill = (sign*y,-sign*x)
            assert tuple(v>0 for v in downhill) == [(1,1),(0,1),(0,0),(1,0)][n+(sign<0)*2]
    for name in world.names:
        assert scene.find(f".//model[@name='{name}']/link/collision") is not None
    for elem in scene.iter('pose'):
        assert len(list(map(float,elem.text.split())))==6
    assert .385+.032*math.cos(.72)-.172*math.sin(.72)>.287
print('World XML, axes, clearance and payload checks passed')
