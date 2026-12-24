import bpy,math,random,sys
from mathutils import Vector as V
R=math.radians
def hexc(h,m=1):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4)*m for x in c)+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True
    try:s.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception as e:print(e)
    s.cycles.max_bounces=7;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_indirect=4
    s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.image_settings.file_format='PNG'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;return s
def world(col,st=.35):
    t=bpy.context.scene.world.node_tree;b=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');se=t.nodes.new('ShaderNodeSeparateXYZ');cr=t.nodes.new('ShaderNodeValToRGB');t.links.new(tc.outputs['Generated'],se.inputs[0]);t.links.new(se.outputs['Z'],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs[0]);b.inputs[1].default_value=.5
    c=hexc(col);e=cr.color_ramp.elements;e[0].position=0;e[0].color=tuple(x*.25 for x in c[:3])+(1,);e[1].position=.62;e[1].color=(1,1,1,1);n=e.new(.10);n.color=tuple(.35+.65*x for x in c[:3])+(1,);n=e.new(.26);n.color=(.16,.15,.2,1)
def mat(col,metal=0,rough=.25,coat=0,emit=0,trans=0,sheen=0,sss=0,aniso=0):
    m=bpy.data.materials.new('m');m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');I=b.inputs
    I['Base Color'].default_value=hexc(col);I['Metallic'].default_value=metal;I['Roughness'].default_value=rough;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.03
    if emit:I['Emission Color'].default_value=hexc(col);I['Emission Strength'].default_value=emit
    I['Transmission Weight'].default_value=trans;I['Sheen Weight'].default_value=sheen;I['Subsurface Weight'].default_value=sss
    return m
def mesh(n,v,f,m,smooth=True,sub=0):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);d.materials.append(m)
    if smooth:
        for p in d.polygons:p.use_smooth=True
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    return o
def lathe(pr,m,seg=96,loc=(0,0,0),rot=(0,0,0),sc=1,sub=1):
    v=[];f=[]
    for r,z in pr:
        for i in range(seg):a=2*math.pi*i/seg;v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(pr)-1):
        for i in range(seg):k=(i+1)%seg;f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    o=mesh('l',v,f,m,sub=sub);o.location=loc;o.rotation_euler=rot;o.scale=(sc,)*3;return o
def tube(pts,r,m,radii=None,cyc=False,loc=(0,0,0),rot=(0,0,0)):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=8;c.resolution_u=24;s=c.splines.new('NURBS');s.points.add(len(pts)-1);s.order_u=4;s.use_endpoint_u=not cyc;s.use_cyclic_u=cyc
    for i,p in enumerate(pts):s.points[i].co=(*p,1);s.points[i].radius=radii[i] if radii else 1
    o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);c.materials.append(m);o.location=loc;o.rotation_euler=rot;c.use_fill_caps=True;return o
def flat(polys,m,ext=.05,bev=.02,loc=(0,0,0),rot=(0,0,0),bez=True):
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=5;c.resolution_u=20
    for P in polys:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(P)-1);s.use_cyclic_u=True
        for i,p in enumerate(P):
            b=s.bezier_points[i];b.co=(p[0],p[1],0);b.handle_left_type=b.handle_right_type='VECTOR' if len(p)>2 else 'AUTO'
    o=bpy.data.objects.new('p',c);bpy.context.collection.objects.link(o);c.materials.append(m);o.location=loc;o.rotation_euler=rot;return o
def ball(loc,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=loc);o=bpy.context.object;o.scale=sc;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def area(loc,to,size,col,e,sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=hexc(col)[:3];l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,to,lens=70,f=None):
    c=bpy.data.cameras.new('c');c.lens=lens*.66;c.sensor_fit='VERTICAL';o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
    if f:c.dof.use_dof=True;c.dof.focus_distance=(V(to)-V(loc)).length;c.dof.aperture_fstop=f
def satin(col,y=3.2,amp=.34,seed=0,floor='#000',w=7):
    rnd=random.Random(seed);ph=[rnd.random()*6 for _ in range(6)];v=[];f=[];nx,nz=260,90
    for j in range(nz+1):
        for i in range(nx+1):
            x=-w+2*w*i/nx;z=-1.2+9.4*j/nz;s=x*2.6+.25*math.sin(z*.8+ph[0]);d=amp*(math.sin(s+ph[1])+.45*math.sin(2.1*s+ph[2]+.3*math.sin(z*.6))+.18*math.sin(4.3*s+ph[3]))
            v.append((x+.12*math.sin(z*.7+x),y+d,z))
    for j in range(nz):
        for i in range(nx):a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
    mesh('sat',v,f,mat(col,.25,.27,.35,sheen=.4))
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,0));bpy.context.object.data.materials.append(mat(floor,0,.06,1))
def rig(key='#ffffff',l='#ffffff',r='#ffffff',b=.5):
    area((-3.6,-3.6,5.2),(0,0,1.3),2.6,key,520*b);area((4.6,-1.4,2.8),(0,.3,1.3),1.2,r,420*b,4);area((-4.8,.6,2.2),(0,.3,1.3),1,l,380*b,4);area((0,-1,7),(0,1.5,.8),3.5,'#ffffff',260*b)
    area((0,1.2,6.6),(0,3.2,2.6),4,key,420*b)
SIL=lambda r=.09:mat('#E9ECF4',1,r);GOLD=lambda r=.13:mat('#FFC24A',1,r)
def pearpr(s=1):return[(0.001,0),(.2,.02),(.42,.13),(.55,.34),(.57,.55),(.5,.78),(.37,1.0),(.27,1.2),(.22,1.38),(.16,1.5),(.07,1.55),(.001,1.54)]
def aladdin():
    satin('#5A16E0',amp=.36,seed=2,floor='#1B0650');world('#7A3CFF',.35);g=GOLD(.1);t=mat('#15D7C6',.1,.08,1)
    lathe([(.001,0),(.5,0),(.52,.05),(.42,.11),(.2,.2),(.14,.32),(.2,.42),(.5,.5),(.86,.66),(.98,.86),(.9,1.06),(.62,1.2),(.4,1.25),(.38,1.3)],g,loc=(-.1,0,0))
    lathe([(.42,0),(.4,.1),(.28,.25),(.12,.36),(.07,.44),(.13,.53),(.1,.63),(.02,.69),(.001,.69)],g,loc=(-.1,0,1.27))
    tube([(-.6,0,.75),(-1.05,0,.72),(-1.4,0,.95),(-1.65,0,1.3),(-1.95,0,1.48),(-2.1,0,1.5)],.3,g,[1,.95,.62,.45,.42,.5])
    tube([(.62,0,1.02),(1.1,0,1.42),(1.6,0,1.35),(1.72,0,.9),(1.35,0,.62),(1.05,0,.72),(1.12,0,.92),(1.28,0,.9)],.075,g)
    for i in range(18):
        a=2*math.pi*i/18;ball((-.1+.975*math.cos(a),.975*math.sin(a),.86),.062,t if i%2 else mat('#FF2E8A',.1,.06,1))
    sm=mat('#45F3FF',0,.12,.6,emit=.55,trans=.35);P=[(-2.1,0,1.5),(-2.35,.1,2.0),(-1.6,.3,2.5),(-.4,.1,2.65),(.5,.3,3.1),(.1,.4,3.7),(-.9,.2,3.95),(-.9,.4,4.5),(.2,.5,4.9)]
    tube(P,.17,sm,[.25,.6,1,1.25,1.3,1.2,1,.7,.05]);tube([(x+.18,y+.3,z+.16) for x,y,z in P],.07,mat('#FF5CC8',0,.1,1,emit=.6),[.1,.7,1,1.2,1.2,1,1,.6,.05])
    rnd=random.Random(4)
    for i in range(26):lathe([(.001,0),(.17,0),(.18,.02),(.17,.04),(.001,.04)],g,seg=40,loc=(rnd.uniform(-2.2,2.2),rnd.uniform(-1.6,-.7),.02+rnd.random()*.05),rot=(rnd.uniform(-.25,.25),rnd.uniform(-.25,.25),0),sub=0)
    rig('#ffffff','#22E0FF','#FF45B5');cam((.0,-9.4,2.5),(-.12,0,2.05),62,5)
def krykhitko():
    satin('#00A9BE',amp=.3,seed=5,floor='#00485E');world('#6FF3FF',.4);g=GOLD(.1);red=mat('#E6001F',0,.09,1);blk=mat('#0A0A0C',0,.06,1)
    lathe([(.001,0),(.55,0),(.57,.04),(.57,1.25),(.55,1.3),(.001,1.3)],blk,loc=(0,0,0));lathe([(.5,0),(.5,.06),(.47,.1),(.47,.62),(.45,.66),(.001,.66)],g,loc=(0,0,1.3))
    lathe([(.575,0),(.59,.03),(.59,.12),(.575,.15)],g,loc=(0,0,1.12))
    # зріз помади
    v=[];f=[];s=64;n=22
    for j in range(n+1):
        for i in range(s):
            a=2*math.pi*i/s;x=.41*math.cos(a);y=.41*math.sin(a);top=1.45+.95*(.5+.5*x/.41)*1.0;z=j/n*(top if j<n else top);k=1-.10*max(0,(j/n-.93)/.07)
            v.append((x*k,y*k,z))
    for j in range(n):
        for i in range(s):k=(i+1)%s;f.append((j*s+i,j*s+k,(j+1)*s+k,(j+1)*s+i))
    f.append([n*s+i for i in range(s)]);o=mesh('lip',v,f,red);o.location=(0,0,1.7);o.rotation_euler=(0,0,R(-35));b=o.modifiers.new('b','BEVEL');b.width=.02;b.segments=3;b.limit_method='ANGLE'
    rnd=random.Random(8);co=[(.001,0),(.27,0),(.29,.02),(.29,.05),(.27,.07),(.24,.055),(.001,.055)]
    for x,y,k in((-1.25,-.1,13),(1.3,.15,19),(.95,-.85,6),(-1.75,-.7,5),(1.95,-.5,9)):
        for i in range(k):lathe(co,g,seg=48,loc=(x+rnd.uniform(-.04,.04),y+rnd.uniform(-.04,.04),i*.074),sub=0)
    for x,y in((-.55,-1.1),(.35,-1.3),(1.6,-1.2)):lathe(co,g,seg=48,loc=(x,y,.02),rot=(rnd.uniform(-.1,.1),0,0),sub=0)
    lathe(co,g,seg=48,loc=(.72,-.75,.72),rot=(R(78),0,R(15)),sub=0)
    lem=mat('#FFE100',0,.28,.8,sss=.15);lp=[(.001,-.72),(.06,-.7),(.1,-.62),(.28,-.5),(.44,-.24),(.48,0),(.44,.24),(.28,.48),(.1,.62),(.07,.7),(.001,.73)]
    lathe(lp,lem,loc=(-1.0,-.95,.46),rot=(0,R(82),R(24)),sc=.95);lathe(lp,lem,loc=(-1.95,.35,.46),rot=(0,R(75),R(-40)),sc=.95);lf=mat('#0A8A22',0,.3,.3)
    for l,r in(((-.35,-1.2,.42),(R(20),R(-15),R(12))),((-1.5,.0,1.0),(R(35),R(20),R(150)))):flat([[(0,0,1),(.35,.2),(.8,.05),(1.0,0,1),(.8,-.12),(.35,-.2)]],lf,.004,.006,l,r)
    rig('#fff4e0','#FFC400','#FF5AA0');cam((0,-9.4,2.7),(0,0,1.95),64,5)
def dulska():
    world('#0FD6A0',.35);d=mat('#00A06B',.15,.12,1);s=SIL(.07);g=GOLD()
    def box(x,y,z,a,b,c,m,bv=.05):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(scale=True);o.data.materials.append(m);q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=5
        bpy.ops.object.shade_smooth();return o
    box(0,.3,2.4,9,.3,9,d)
    for z,h in((4.55,1.7),(.1,1.8)):
        for x in(-2.05,2.05):box(x,.1,z,2.6,.18,h,d,.08);box(x,-.02,z,2.1,.16,h-.5,d,.07)
    for x in(-.62-.0,):pass
    # пластина замка з наскрізною щілиною
    pl=[(-.62,1.55),(-.4,1.9),(0,2.12),(.4,1.9),(.62,1.55),(.66,0),(.62,-1.55),(.4,-1.9),(0,-2.12),(-.4,-1.9),(-.62,-1.55),(-.66,0)]
    a=[R(t) for t in range(-50,231,20)];kh=[(.27*math.cos(t),.3+.27*math.sin(t)) for t in a]+[(-.13,.02,1),(-.25,-.75,1),(.25,-.75,1),(.13,.02,1)]
    flat([[(x*1.02,y*.92) for x,y in pl],[(p[0]*1.35,p[1]*1.35)+tuple(p[2:]) for p in kh]],s,.06,.05,(0,-.02,2.45),(R(90),0,0))
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,.10,2.4),rotation=(R(90),0,0));o=bpy.context.object;o.scale=(1,1.9,1);o.data.materials.append(mat('#FFC54D',emit=3.2))
    sil=mat('#5A0A22',0,.5);flat([[(-.2,-1.0,1),(-.05,-.3),(-.13,-.02),(-.06,.17),(-.07,.3),(0,.42),(.07,.3),(.06,.17),(.13,-.02),(.05,-.3),(.2,-1.0,1)]],sil,.004,.002,(0,.05,2.55),(R(90),0,0))
    for z in(4.3,.6):lathe([(.001,.07),(.05,.07),(.08,.03),(.08,0)],g,seg=32,loc=(0,-.12,z),rot=(R(90),0,0),sub=0)
    # ключ на стрічці
    k=GOLD(.08);bpy.ops.object.empty_add(location=(1.55,-.62,2.2),rotation=(0,R(14),0));e=bpy.context.object;P=[]
    P.append(lathe([(.075,-1.5),(.075,.35)],k,seg=40));
    for z in(.35,.2,-1.05):P.append(lathe([(.08,-.05),(.13,-.02),(.13,.02),(.08,.05)],k,seg=40,loc=(0,0,z)))
    for x,z in((0,.98),(-.27,.62),(.27,.62)):
        bpy.ops.mesh.primitive_torus_add(major_radius=.24,minor_radius=.065,major_segments=64,minor_segments=20,location=(x,0,z),rotation=(R(90),0,0));q=bpy.context.object;q.data.materials.append(k);bpy.ops.object.shade_smooth();P.append(q)
    P.append(box(.24,0,-1.3,.36,.08,.32,k,.02));P.append(box(.3,0,-1.02,.24,.08,.1,k,.02))
    for q in P:q.parent=e
    tube([(1.79,-.62,3.2),(1.9,-.5,3.9),(1.55,-.5,4.8),(1.8,-.4,6.5)],.045,mat('#FF1E56',0,.2,1))
    area((-3.6,-5,5.6),(0,0,2.4),2.4,'#ffffff',420);area((4.8,-3.4,3),(0,0,2.4),1,'#FFE08A',260,5);area((-5,-2.2,1),(0,0,2.2),.8,'#5CFFE0',260,5);area((0,-3,-1.8),(0,0,1.5),2,'#FFB52E',160)
    cam((-.1,-9.6,2.5),(.45,0,2.4),64)
def obman():
    satin('#FF1C8E',amp=.3,seed=9,floor='#B4005E');world('#FF6CC0',.4);s=SIL(.06);g=GOLD(.09)
    bpy.ops.object.empty_add(location=(0,-.15,2.35));e=bpy.context.object
    bl=[(-.07,-.12),(-.15,.4),(-.12,1.2),(.02,2.05,1),(.1,1.2),(.13,.3),(.1,-.12)]
    for sg in(-1,1):
        an=R(15*sg);y=-.05*sg;o=flat([[(p[0]*-sg,p[1])+tuple(p[2:]) for p in bl]],s,.028,.022,(0,y,0),(R(90),0,0));o.parent=e;o.rotation_euler=(R(90),an,0)
        c,sn=math.cos(an),math.sin(an);q=lambda x,z:(x*c+z*sn,y,-x*sn+z*c)
        t=tube([q(0,-.05),q(.02*sg,-.4),q(-.12*sg,-.62),q(-.16*sg,-.8)],.085,g,[1,1,1,1]);t.parent=e
        cx,_,cz=q(-.12*sg,-1.2);bpy.ops.mesh.primitive_torus_add(major_radius=.4,minor_radius=.095,major_segments=80,minor_segments=24,location=(cx,y,cz),rotation=(R(90),0,0));w=bpy.context.object;w.scale=(.82,1.15,1);w.rotation_euler=(R(90),an,0);w.data.materials.append(g);bpy.ops.object.shade_smooth();w.parent=e
    l=lathe([(.001,.1),(.09,.1),(.13,.06),(.13,0)],g,seg=40,loc=(0,-.08,0),rot=(R(90),0,0));l.parent=e;e.rotation_euler=(R(-6),0,R(8));e.location=(.05,-.2,1.95);e.scale=(1.12,)*3
    # серце
    H=[]
    for i in range(48):t=2*math.pi*i/48;H.append((.05*16*math.sin(t)**3,.05*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))))
    flat([H],mat('#E8001E',0,.08,1),.02,.2,(0.02,.35,3.75),(R(84),0,0))
    # котушки
    for x,y,c,hh in((-1.7,-.2,'#FFD400',1.0),(-1.15,-1.05,'#00C2FF',.7),(1.75,.1,'#7A2BFF',1.15)):
        th=mat(c,.1,.3,.5);w=GOLD(.15);lathe([(.001,0),(.42,0),(.44,.04),(.42,.1),(.3,.12)],w,seg=64,loc=(x,y,0));lathe([(.3,.12),(.42,.11),(.42,.1),(.44,.14),(.001,.18)],w,seg=64,loc=(x,y,hh-.1))
        pr=[]; k=int(hh*26)
        for i in range(k):z=.13+(hh-.24)*i/k;pr+=[(.355,z),(.375,z+.014)]
        lathe(pr,th,seg=64,loc=(x,y,0),sub=0)
    # сантиметр
    y0=mat('#FFE600',0,.2,1);v=[];f=[];N=220
    for i in range(N+1):
        t=i/N;x=-2.6+5.2*t;yy=-1.35+.35*math.sin(t*9);z=.05+.32*abs(math.sin(t*8.2))**1.6;d=.10*math.sin(t*8.2)
        v+= [(x,yy-.17,z+d),(x,yy+.17,z-d+.02)]
        if i<N:f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=mesh('tp',v,f,y0);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.015
    bk=mat('#111111',0,.4)
    for i in range(4,N,5):
        a=V(v[2*i]);b=V(v[2*i+1]);L=.62 if (i//5)%5==0 else .34;tube([a+V((0,0,.012)),a+(b-a)*L+V((0,0,.014))],.007,bk)
    rig('#ffffff','#FFD0F0','#7FE0FF');cam((0,-9.4,2.8),(0,0,2.15),62,6)
def ekzamen():
    satin('#0064FF',amp=.34,seed=12,floor='#001A66');world('#1FB6FF',.4);g=GOLD(.1);w=mat('#F7F4FF',.0,.12,1)
    def bend(o,k=.2):
        dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));n=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(n);bpy.data.objects.remove(o)
        r=n.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.022;r.use_smooth_shade=True;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(n.evaluated_get(dg));n.modifiers.clear();n.data=me
        for q in me.vertices:
            x,y,z=q.co;nose=.42*math.exp(-(x/.2)**2-((y+.28)/.42)**2);brow=.1*math.exp(-((abs(x)-.75)/.4)**2-((y-.42)/.18)**2);q.co.z=z-k*x*x*1.15+nose+brow
        sm=n.modifiers.new('sm','SMOOTH');sm.iterations=6;sm.factor=.5;return n
    out=[(0,.42),(.45,.62),(1.0,.68),(1.55,.95),(1.72,.6),(1.5,.0),(1.15,-.48),(.7,-.62),(.36,-.6),(.18,-.78),(0,-.84)];O=out+[(-x,y) for x,y in out[1:-1]][::-1]
    eye=lambda s:[(s*(.72+.42*math.cos(R(t))*(1.05)),.06+.2*math.sin(R(t))+.09*math.cos(R(t))) for t in range(0,360,30)]
    m=mat('#F4F6FF',.0,.14,1);b=bend(flat([O,eye(1),eye(-1)],m,.03,.02));b.data.materials.clear();b.data.materials.append(m)
    bpy.ops.object.empty_add(location=(0,-.25,2.05));e=bpy.context.object;b.parent=e;b.rotation_euler=(R(90),0,0)
    zz=lambda x,y:.055-.2*x*x*1.15+.42*math.exp(-(x/.2)**2-((y+.28)/.42)**2)+.1*math.exp(-((abs(x)-.75)/.4)**2-((y-.42)/.18)**2)
    def on(P,r,mt,cyc=True):
        t=tube([(x,-zz(x,y),y) for x,y in P],r,mt,cyc=cyc);t.parent=e
    on(O,.04,g);on([(p[0]*1.0,p[1]) for p in eye(1)],.03,g);on(eye(-1),.03,g)
    for s in(1,-1):
        on([(s*.12,.3),(s*.4,.42),(s*.8,.46),(s*1.2,.5),(s*1.45,.68),(s*1.3,.8),(s*1.18,.66)],.022,g,False);on([(s*.3,-.35),(s*.6,-.42),(s*.95,-.35),(s*1.25,-.08),(s*1.4,.2)],.02,g,False)
        for i,(x,y) in enumerate(((1.4,.42),(1.24,.1),(1.02,-.2),(.72,-.32))):q=ball((s*x,-zz(x,y)-.03,y),.055,mat(['#FF1470','#00E0D0'][i%2],0,.04,1));q.parent=e
    q=ball((0,-zz(0,.3)-.05,.34),.14,mat('#FF0A5C',0,.03,1),(1,.6,1.3));q.parent=e
    rnd=random.Random(3);cols=['#00E5D0','#FF1E8C','#FFC400','#8A2BFF','#00B7FF']
    for i in range(13):
        t=-1+2*i/12;an=t*62;L=2.0+.7*math.cos(t*1.4)+rnd.uniform(-.15,.2);W=.26;c=mat(cols[i%5],.05,.32,.35,sheen=.6);v=[];f=[];N=46
        for j in range(N+1):
            u=j/N;ww=W*math.sin(math.pi*min(1,u*.93+.07))**.55*(1 if u<.97 else .4);cur=.55*u*u*(1 if t>=0 else -1)*(.3+abs(t))
            for sx in(-1,-.5,0,.5,1):v.append((sx*ww+cur,-.16*(1-abs(sx))-.30*u*u+.05*math.sin(u*70+sx*3)*abs(sx)*.5,u*L))
        for j in range(N):
            for a in range(4):k=j*5+a;f.append((k,k+1,k+6,k+5))
        o=mesh('fe',v,f,c);o.parent=e;o.location=(t*.95,.12+.03*(i%3),.45+.1*abs(t));o.rotation_euler=(0,R(an*.62),0);st=tube([(v[j*5+2][0],v[j*5+2][1]-.02,v[j*5+2][2]) for j in range(0,N+1,4)],.014,g);st.parent=e;st.location=o.location;st.rotation_euler=o.rotation_euler
    e.scale=(1.16,)*3;e.rotation_euler=(R(-4),0,R(-10));e.location=(0,-.3,1.75)
    pe=mat('#FFF3EA',0,.12,1,sss=.2)
    for i in range(30):t=i/29;ball((-2.4+4.8*t,-1.3+.35*math.sin(t*7),.085),.085,pe)
    tube([(1.75,-.25,1.7),(2.1,-.4,1.1),(1.6,-.7,.6),(2.2,-1,.2),(2.6,-1.2,.05)],.05,mat('#FF1E8C',0,.15,1))
    rig('#ffffff','#38F0FF','#FF6AD0');cam((0,-9.6,2.7),(0,0,2.2),60,7)
def kaidash():
    satin('#FF9A00',amp=.3,seed=21,floor='#9A1500');world('#FFD84A',.45)
    def pm(a,b):
        m=mat(a,0,.2,1,sss=.12);n=m.node_tree;bs=next(q for q in n.nodes if q.type=='BSDF_PRINCIPLED');tx=n.nodes.new('ShaderNodeTexCoord');gr=n.nodes.new('ShaderNodeValToRGB');se=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(tx.outputs['Generated'],se.inputs[0]);n.links.new(se.outputs['X'],gr.inputs[0]);gr.color_ramp.elements[0].color=hexc(a);gr.color_ramp.elements[1].color=hexc(b);gr.color_ramp.elements[0].position=.25;gr.color_ramp.elements[1].position=.95;n.links.new(gr.outputs[0],bs.inputs['Base Color']);return m
    st=mat('#5A2A0C',0,.4,.4);lf=mat('#0A8A22',0,.32,.25)
    def pear(loc,rot,sc,a,b,leaf=1):
        bpy.ops.object.empty_add(location=loc,rotation=rot);e=bpy.context.object;e.scale=(sc,)*3;p=lathe(pearpr(),pm(a,b));p.parent=e;t=tube([(0,0,1.48),(.02,0,1.66),(.08,0,1.82),(.18,0,1.95)],.032,st,[1,.9,.9,1.3]);t.parent=e
        if leaf:l=flat([[(0,0,1),(.3,.2),(.72,.1),(.95,0,1),(.72,-.1),(.3,-.2)]],lf,.004,.006,(.1,0,1.75),(R(55),R(-18),R(8)));l.parent=e
        rn=random.Random(int(loc[0]*100)+7);w=mat('#ffffff',0,.0,0,trans=1)
        for i in range(0):
            z=rn.uniform(.15,1.25);pr=pearpr();r=next(pr[k][0]+(pr[k+1][0]-pr[k][0])*(z-pr[k][1])/(pr[k+1][1]-pr[k][1]) for k in range(len(pr)-1) if pr[k][1]<=z<=pr[k+1][1]);an=rn.uniform(-3.0,-.15);d=ball((r*math.cos(an),r*math.sin(an),z),rn.uniform(.012,.034),w);d.parent=e
    pear((-.78,0,0),(0,R(-7),R(15)),1.6,'#F7E200','#FF5A1E');pear((.92,.35,0),(0,R(6),R(60)),1.42,'#9ADB00','#FFD21A');pear((-.02,-1.2,.62),(R(8),R(86),R(18)),1.12,'#FFD400','#FF2E2E',0)
    # глечик-мисочка вишень
    ch=mat('#D4001E',0,.06,1)
    for x,y in((-1.75,-1.15),(-1.45,-1.35),(-1.62,-.9),(1.75,-1.15),(2.0,-.95),(1.55,-1.4)):ball((x,y,.17),.17,ch);tube([(x,y,.32),(x+.05,y,.6),(x+.2,y+.1,.85)],.013,lf)
    rig('#fffaf0','#FFF27A','#FF6A3C');cam((0.1,-9.2,2.6),(0.1,0,1.75),62,6)
def hero():
    w=bpy.context.scene.world.node_tree.nodes['Background'];w.inputs[0].default_value=hexc('#DDE4FF');w.inputs[1].default_value=.55
    # небо
    m=bpy.data.materials.new('sky');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');tc=t.nodes.new('ShaderNodeTexCoord');se=t.nodes.new('ShaderNodeSeparateXYZ');cr=t.nodes.new('ShaderNodeValToRGB')
    t.links.new(tc.outputs['Generated'],se.inputs[0]);t.links.new(se.outputs['Y'],cr.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);el=cr.color_ramp.elements
    mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,13,1);nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.5;nz.inputs['Detail'].default_value=7;nz.inputs['Distortion'].default_value=.7;c2=t.nodes.new('ShaderNodeValToRGB');c2.color_ramp.elements[0].position=.50;c2.color_ramp.elements[1].position=.78;c2.color_ramp.elements[1].color=(.75,.75,.75,1);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA'
    t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],nz.inputs['Vector']);t.links.new(nz.outputs[0],c2.inputs[0]);t.links.new(c2.outputs[0],mx.inputs[0]);t.links.new(cr.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=hexc('#FF9AC6');t.links.new(mx.outputs[2],e.inputs[0])
    el[0].position=0;el[0].color=hexc('#FFC23A');el[1].position=1;el[1].color=hexc('#1A0A6B')
    for p,c in((.10,'#FF7A2F'),(.22,'#FF2E88'),(.42,'#A31BD6'),(.68,'#4A1BD0')):n=el.new(p);n.color=hexc(c)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,40,16),rotation=(R(90),0,0));p=bpy.context.object;p.scale=(120,33,1);p.data.materials.append(m)
    # місяць
    mm=bpy.data.materials.new('mo');mm.use_nodes=True;t=mm.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');tc=t.nodes.new('ShaderNodeTexCoord');nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=8;cr=t.nodes.new('ShaderNodeValToRGB');el=cr.color_ramp.elements;el[0].position=.36;el[0].color=hexc('#FFB347');el[1].position=.62;el[1].color=hexc('#FFF1C4');t.links.new(tc.outputs['Generated'],nz.inputs['Vector']);t.links.new(nz.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);ball((0,38,6.3),5.5,mm)
    # вода
    wm=mat('#0B2CC8',.35,.05,1);t=wm.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');no=t.nodes.new('ShaderNodeTexNoise');mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord');bu=t.nodes.new('ShaderNodeBump')
    mp.inputs['Scale'].default_value=(.7,2.6,1);no.inputs['Scale'].default_value=1.5;no.inputs['Detail'].default_value=3;bu.inputs['Strength'].default_value=.55;bu.inputs['Distance'].default_value=.25
    t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],no.inputs['Vector']);t.links.new(no.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],bs.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,10,0));p=bpy.context.object;p.scale=(160,62,1);p.data.materials.append(wm)
    s=SIL(.1);g=GOLD(.12);rnd=random.Random(6)
    # острів
    v=[];f=[];n=46;k=11
    for j in range(k+1):
        q=j/k
        for i in range(n):
            a=2*math.pi*i/n;rr=1+.10*math.sin(3*a+1)+.06*math.sin(7*a)+.03*math.sin(13*a+2);ra=3.9*rr*q**.8 if j else 0;z=1.35*(1-q**2.1)-.12+.07*math.sin(9*q+3*a)*q;z+=rnd.uniform(-.09,.09)*q*(q<.97);a+=rnd.uniform(-.05,.05);ra*=rnd.uniform(.96,1.04)
            v.append((ra*math.cos(a),ra*.62*math.sin(a),z))
    for j in range(k):
        for i in range(n):b=(i+1)%n;f.append((j*n+i,(j+1)*n+i,(j+1)*n+b,j*n+b))
    mesh('is',v,f,mat('#DCE3F5',1,.13),smooth=False)
    # ротонда-театр
    z0=1.15
    for i,(ra,h) in enumerate(((1.12,.1),(1.02,.1),(.93,.1))):lathe([(.001,h),(ra-.02,h),(ra,h-.02),(ra,0)],s,loc=(0,0,z0+i*.1),sub=0)
    zc=z0+.3
    for i in range(12):
        a=2*math.pi*(i+.5)/12;x,y=.78*math.cos(a),.78*math.sin(a);lathe([(.085,0),(.085,.05),(.06,.08),(.056,.9),(.085,.96),(.085,1.0),(.001,1.0)],s,seg=28,loc=(x,y,zc),sub=0)
    lathe([(.001,0),(.93,0),(.95,.04),(.95,.14),(1.0,.17),(1.0,.22),(.86,.24),(.84,.34),(.8,.52),(.68,.74),(.48,.92),(.24,1.02),(.09,1.05),(.07,1.16),(.12,1.22),(.05,1.3),(.012,1.62),(.001,1.63)],g,loc=(0,0,zc+1.0),sub=1)
    ball((0,0,zc+.45),.34,mat('#FFB02E',emit=5));l=bpy.data.lights.new('p','POINT');l.energy=90;l.color=hexc('#FFB050')[:3];l.shadow_soft_size=.3;o=bpy.data.objects.new('p',l);bpy.context.collection.objects.link(o);o.location=(0,-.45,zc+.5)
    for i in range(7):bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-1.0-.19*i,z0+.02-.17*i));c=bpy.context.object;c.scale=(.8,.6,.34);c.data.materials.append(s)
    em=mat('#00A05A',.1,.2,1);pk=mat('#FF2E88',.05,.15,1)
    for x,y,h in((-1.55,.1,1.75),(-1.95,-.3,1.25),(-2.4,.2,1.45),(-2.8,-.15,.85),(1.6,.15,1.55),(2.0,-.35,1.8),(2.5,.1,1.15),(2.9,-.2,.8),(-1.35,.8,1.2),(1.35,.8,1.3)):
        d=(x/3.9)**2+(y/2.4)**2;z=1.35*(1-min(1,d)**1.3)-.12;lathe([(.001,0),(.05,.0),(.05,.1),(.17,.16),(.2,.34),(.16,.62),(.08,.9),(.001,1.04)],em,seg=40,loc=(x,y,z-.05),sc=h)
    for i in range(16):
        a=rnd.uniform(0,6.28);q=rnd.uniform(.5,.85);x=3.7*q*math.cos(a);y=-abs(2.2*q*math.sin(a));
        if abs(x)<.6:continue
        z=1.35*(1-((x/3.9)**2+(y/2.4)**2)**1.05)-.12
        for d in range(4):ball((x+rnd.uniform(-.13,.13),y+rnd.uniform(-.1,.1),z+.1+rnd.uniform(0,.1)),rnd.uniform(.08,.14),pk)
    L=[area((-7,-7,8),(0,0,1.5),4,'#ffffff',1300),area((8,-3,4),(0,0,1.5),2,'#FF5AB8',900,6),area((-11,5,7),(0,0,1.5),2,'#48C8FF',1100,5)]
    [setattr(q,'visible_camera',False) for q in L]
    for q in bpy.data.objects:
        if q.type=='LIGHT' and q in L:q.location.z+=3.5
    c=bpy.data.cameras.new('c');c.lens=34;c.sensor_width=36;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=(0,-18.5,2.5);o.rotation_euler=(V((0,0,2.9))-V((0,-18.5,2.5))).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
if __name__=='__main__':
    n,w,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);s=reset();globals()[n]();s.render.resolution_x=w;s.render.resolution_y=w*4//3 if n!='hero' else w*10//16;s.cycles.samples=sm;s.render.filepath=f'/home/claude/render/{n}_{w}.png';bpy.ops.render.render(write_still=True)
