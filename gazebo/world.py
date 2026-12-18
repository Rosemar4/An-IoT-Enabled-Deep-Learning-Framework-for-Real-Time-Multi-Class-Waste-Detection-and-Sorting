"""Generate a self-contained Gazebo Classic SDF in metres."""
from math import pi
import sys

wood = '.75 .46 .26'
dark = '.10 .13 .17'
silver = '.74 .80 .83'
colors = ['.05 .54 .91', '.96 .30 .16', '.62 .42 .91', '.35 .78 .23']
names = ['bottle', 'can', 'nylon', 'organic']
serial = 0


def part(pos, size, color, solid=False, alpha=0):
    global serial
    serial += 1
    if len(size) == 3:
        shape = f'<box><size>{" ".join(map(str,size))}</size></box>'
    elif len(size) == 2:
        shape = f'<cylinder><radius>{size[0]}</radius><length>{size[1]}</length></cylinder>'
    else:
        shape = f'<sphere><radius>{size[0]}</radius></sphere>'
    body = f'<pose>{pos}</pose><geometry>{shape}</geometry>'
    out = ''
    if color:
        out = f"""<visual name="v{serial}">{body}<transparency>{alpha}</transparency>
        <material><ambient>{color} 1</ambient><diffuse>{color} 1</diffuse></material></visual>"""
    if solid:
        out += f"""<collision name="c{serial}">{body}<surface><friction><ode>
        <mu>0.22</mu><mu2>0.22</mu2></ode></friction></surface></collision>"""
    return out


def inertia(m, i, iz=None):
    return f"""<inertial><mass>{m}</mass><inertia><ixx>{i}</ixx><iyy>{i}</iyy>
    <izz>{iz or i}</izz></inertia></inertial>"""


def hinge(n, parent, child, axis):
    return f"""<joint name="servo{n}" type="revolute"><parent>{parent}</parent>
    <child>{child}</child><axis><xyz>{axis} 0</xyz><limit><lower>-0.9</lower>
    <upper>0.9</upper></limit></axis></joint>"""


def build(camera=False):
    tub = part('0 0 0 0 0 0', (.64,.54,.014),dark,True)
    for s in (-1,1):
        for x,y,w,d in [(s*.316,0,.008,.54),(0,s*.266,.624,.008)]:
            tub += part(f'{x} {y} .14 0 0 0',(w,d,.28),silver,True,.72)
            tub += part(f'{x} {y} .28 0 0 0',(w+.005,d+.005,.012),silver,False,.24)
        tub += part(f'{s*.328} 0 .255 0 0 0',(.025,.14,.018),colors[0])
    for size in [(.624,.005,.28),(.005,.524,.28)]:
        tub += part('0 0 .147 0 0 0',size,wood,True)
    for c,(x,y) in zip(colors,[(1,1),(-1,1),(-1,-1),(1,-1)]):
        tub += part(f'{x*.157} {y*.132} .0075 0 0 0',(.30,.25,.001),c)
        tub += part(f'{x*.157} {y*.266} .288 0 0 0',(.29,.012,.005),c)
    tub += part('0 0 .331 0 0 .7854',(.046,.038,.09),dark,True)
    for i,c in enumerate(['.96 .73 .10','.82 .18 .08','.22 .12 .08']):
        tub += part(f'{.034+i*.003} .005 .202 0 0 0',(.002,.002,.253),c)
    if camera:
        tub += """<sensor name="eye" type="camera"><pose>0 -.34 .83 0 .923 1.570796</pose>
        <always_on>true</always_on><update_rate>4</update_rate>
        <camera><horizontal_fov>.64</horizontal_fov><image><width>480</width>
        <height>480</height><format>R8G8B8</format></image>
        <clip><near>.02</near><far>2</far></clip></camera></sensor>"""
    frame = part('0 0 0 0 0 -.7854',(.064,.04,.038),dark)
    for s in (-1,1):
        frame += part(f'{s*.024} {s*.024} 0 0 1.5708 .7854',(.009,.008),silver)
        frame += part(f'{s*.021} {s*.021} .014 0 0 -.7854',(.009,.01,.036),silver)
    tray = part('0 0 .037 0 0 0',(.172,.009),wood,True)
    tray += part('0 0 .032 0 0 0',(.171,.002),'.35 .19 .10')
    tray += part('0 0 .023 0 0 0',(.028,.019),dark)
    rig = f"""<model name="sortify"><link name="base">{tub}</link>
    <joint name="anchor" type="fixed"><parent>world</parent><child>base</child></joint>
    <link name="yoke"><pose>0 0 .385 0 0 0</pose>{inertia(.05,.000035)}{frame}</link>
    <link name="plate"><pose>0 0 .385 0 0 0</pose>{inertia(.18,.0016,.0028)}{tray}</link>
    {hinge(1,'base','yoke','-.70710678 .70710678')}
    {hinge(2,'yoke','plate','-.70710678 -.70710678')}</model>"""
    items = [
        part('0 0 0 0 0 0',(.025,.091),'.34 .77 .96',False,.16)
        +part('0 0 .052 0 0 0',(.014,.022),silver)
        +part('0 0 .067 0 0 0',(.015,.013),colors[0])
        +part('0 0 0 0 0 0',(.026,.037),colors[0]),
        part('0 0 0 0 0 0',(.032,.088),colors[1])
        +''.join(part(f'0 0 {z} 0 0 0',(.033,.005),silver) for z in [-.043,.043]),
        part('0 0 0 .1 .12 .2',(.075,.055,.044),colors[2])
        +part('0 0 .025 0 .25 -.31',(.039,.033,.025),'.88 .79 .98'),
        part('0 0 0 0 0 0',(.036,),colors[3])
        +part('0 0 .036 0 .2 0',(.003,.018),wood)
        +part('.012 0 .04 0 -.35 0',(.022,.015,.004),'.15 .45 .09')]
    for i,name in enumerate(names):
        # Compact contact proxies keep a light load stable before release.
        shape = [(.049,.049,.091),(.061,.061,.091),(.068,.052,.045),(.036,)][i]
        rig += f"""<model name="{name}"><pose>{2+i} 0 0 0 0 0</pose>
        <link name="body"><gravity>false</gravity>{inertia(.05,.000045)}
        {items[i]}{part('0 0 0 0 0 0',shape,None,True)}</link></model>"""
    return f"""<sdf version="1.6"><world name="default">
    <physics type="ode"><max_step_size>0.001</max_step_size><real_time_update_rate>1000</real_time_update_rate></physics>
    <scene><ambient>.58 .58 .58 1</ambient><background>.81 .86 .92 1</background><shadows>false</shadows><grid>false</grid></scene>
    <light type="directional" name="sun"><direction>-.4 .3 -1</direction><diffuse>.68 .66 .62 1</diffuse></light>
    <gui><camera name="overview"><pose>.78 -1.03 .91 0 .466 2.219</pose></camera></gui>
    <model name="bench"><static>true</static><link name="top">{part('0 0 -.023 0 0 0',(1.5,1.15,.03),'.22 .27 .32')}</link></model>
    {rig}<plugin name="controller" filename="libsortify.so"/></world></sdf>"""


if __name__ == '__main__':
    print(build('--camera' in sys.argv))
