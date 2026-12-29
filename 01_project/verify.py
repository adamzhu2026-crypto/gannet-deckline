"""Verify the native GANNET timeline. Blender 4.5.18 LTS, no add-ons."""
import bpy, os, sys, json, math, hashlib, csv, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parents[1]
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
alter=argv[0] if len(argv)==1 and argv[0].startswith('test-') else ''
def ok(b,m):
    if not b:raise RuntimeError(m)
    print('PASS',m,flush=True)
if alter=='test-cut':s.timeline_markers.remove(s.timeline_markers[1])
if alter=='test-format':s.render.image_settings.color_depth='8'
if alter=='test-short':s.frame_end=472
if alter=='test-grip':bpy.data.objects['TERN . grip.L'].location.x+=.2
if alter=='test-warp':bpy.data.objects['WARP | heel'].animation_data_clear()
ok(s.name.startswith('GANNET') and bpy.app.version[:2]==(4,5) and s.frame_start==1 and s.frame_end==720 and s.render.fps==24 and s.render.fps_base==1 and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'01 timeline and units')
im=s.render.image_settings
print('SETTINGS',im.file_format,im.color_depth,im.color_mode,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.engine,s.eevee.taa_render_samples,s.view_settings.view_transform,s.render.filepath,flush=True)
ok(im.file_format=='PNG' and im.color_depth=='16' and im.color_mode=='RGB' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100) and s.render.engine=='BLENDER_EEVEE_NEXT' and s.eevee.taa_render_samples==8 and s.view_settings.view_transform=='Standard' and s.render.filepath.replace(chr(92),"/")=='//../04_render/SH01/####','02 RGB16 and EEVEE settings')
ok(not bpy.data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False)) and not any(a.animation_data and len(a.animation_data.drivers) for a in s.objects) and not any(z.type in {'CLOTH','SOFT_BODY','FLUID','NODES','DYNAMIC_PAINT'} for o in s.objects for z in o.modifiers) and not s.rigidbody_world,'03 self contained and keyed')
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
ok(len(shots)==len(markers)==4 and len(bpy.data.cameras)==4 and all(m.frame==i*180+1 and m.camera and m.camera.name==r['camera'] and m.name.startswith(r['shot']) and int(r['frame_in'])==m.frame and int(r['frame_out'])==m.frame+179 and m.camera.animation_data for i,(m,r) in enumerate(zip(markers,shots))),'04 bound cameras vs shotlist')
def byname(n):return s.objects[n]
arms=[byname('RIG_'+n) for n in ['OTTER','TERN','SKUA']]
ok(len(bpy.data.armatures)==3 and all(len(a.pose.bones)==15 and a.animation_data and sum(1 for b in a.pose.bones if b.parent)==14 for a in arms) and all(sum(1 for x in s.objects if x.parent==a and x.parent_type=='BONE')==15 for a in arms),'05 three 15-bone rigs with bound geometry')
def matrix(tag,n):return byname(tag+' . '+n).matrix_world
def point(tag,n):return matrix(tag,n).translation
actors=['OTTER','TERN','SKUA']
deck=byname('GANNET | deck');headline=byname('TOP LINE');warp=byname('WARP | heel')
brail=byname('BRAILED NET');swell=byname('SWELL_11_04')
if alter=='test-roll':deck.animation_data_clear()
if alter=='test-net':brail.data.shape_keys.animation_data_clear()
camTurn=[];previous=None;paths=[];spans=[];roll=[];sea=[];swing=[];net=[]
contacts=[];split=[];rot=[];visible=[];take=[];feet=[];marks=[];qprev=None;dprev=None;steps=[];pprint=[];armspace=[];shoes=[];gap=[]
names=[a.name+" "+b.name for a in arms for b in a.pose.bones]
for f in range(1,721):
    s.frame_set(f)
    i=(f-1)//180;cam=s.camera
    if cam!=markers[i].camera:raise RuntimeError('Camera mismatch at '+str(f))
    if f in [i*180+1,(i+1)*180]:take.append(cam.matrix_world.translation.copy())
    inv=deck.matrix_world.inverted()
    def relative(t,n):return inv@point(t,n)
    roll.append(math.degrees(deck.matrix_world.to_euler().x))
    swing.append(deck.matrix_world.translation.z)
    sea.append(swell.matrix_world.translation.z)
    net.append((inv@headline.matrix_world.translation).y)
    cm=cam.matrix_world.to_quaternion()
    if previous and f%180!=1:
        r=math.degrees(previous.rotation_difference(cm).angle);camTurn.append((min(r,360-r),f))
    previous=cm.copy()
    for j,t in enumerate(actors):
        p=world_to_camera_view(s,cam,point(t,'head'))
        visible.append((f,t,p.z>0 and .02<p.x<.98 and .025<p.y<.975,p.x,p.y))
        for i,k in [(-1,'R'),(1,'L')]:
            low=min((inv@matrix(t,'shoe.'+k)@Vector((x,y,-.101))).z for x in [-.0945,.1625]for y in [-.078,.078])
            feet.append((low,t,f,k))
            xy=relative(t,'shoe.'+k);paths.append((min(4.8-abs(xy.x),2.4-abs(xy.y)),f,t,k))
            if j!=1 or f<=311 or f>=552:
                target=headline.matrix_world@Vector(((j-1)*1.324+i*.227,0,0))
                contacts.append(((point(t,'grip.'+k)-target).length,f,t,k))
            for a,b,L in [('thigh','calf',.389),('calf','shoe',.395),('upper_arm','forearm',.317),('forearm','grip',.342)]:
                spans.append((abs((point(t,a+'.'+k)-point(t,b+'.'+k)).length-L),t,k,f,a))
        for u in actors[:j]:
            gap.append(((point(u,'head')-point(t,'head')).length,t,u,f))
            for l in 'RL':
                for r in 'RL':
                    shoes.append(((point(u,'shoe.'+l)-point(t,'shoe.'+r)).length,t,u,f))
                    armspace.append(((point(u,'forearm.'+l)-point(t,'forearm.'+r)).length,t,u,f))
    a=relative('TERN','hips');b=relative('TERN','shoe.R');c=relative('TERN','shoe.L')
    w=inv@warp.matrix_world.translation
    marks.append((net[-1],a.z,a.y,b.y,c.z,w.z,(relative('TERN','grip.R')-relative('TERN','hips')).y))
    if 327<=f<=360:split.append((abs(b.y+.129-w.y),abs(b.x-w.x),f))
    mats=[bone.matrix.to_quaternion() for a in arms for bone in a.pose.bones]
    if qprev:rot.extend((min(360-deg,deg),f,names[k]) for k,deg in enumerate(math.degrees(v.rotation_difference(w).angle) for v,w in zip(qprev,mats)))
    vloc=[a.matrix_world@b.head for a in arms for b in a.pose.bones]
    if dprev:steps.extend(((v-w).length,f,names[k]) for k,(v,w) in enumerate(zip(vloc,dprev)))
    dprev=vloc;qprev=mats
    if f in [1,140,180,286,311,329,345,369,391,438,495,552,653,720]:pprint.append((f,cam.name,[round(x,4) for x in marks[-1]]))
print('META',len(bpy.data.objects),len(bpy.data.materials),len(bpy.data.actions),len(visible),[a for a in visible if not a[2]][:4],min(feet),min(gap),min(shoes),min(armspace),flush=True)
print('READ',pprint,flush=True)
print('EXTREMES',sorted(rot,reverse=True)[:6],sorted(steps,reverse=True)[:4],flush=True)
print('DECK',min(paths),max(camTurn),min(roll),max(roll),max(swing)-min(swing),max(sea)-min(sea),flush=True)
print('CATCH',max(contacts),len(contacts),'HEEL',max(split),len(split),'BONES',max(spans),flush=True)
ok(len(contacts)==3840 and max(contacts)[0]<.0001,'06 crew hands on headline before and after spill')
ok(len(split)==34 and all(a<.0001 and b<.0001 for a,b,f in split) and marks[328][5]>.13,'07 taut orange warp on right heel f327-360')
ok(marks[328][1]>.7 and marks[368][1]<.16 and marks[368][4]>.32 and marks[368][2]-marks[328][2]>.48 and marks[554][1]>.6 and net[-1]-net[0]>2.8,'08 trip, fall, get up and finish hauling')
ok(all(r[2] for r in visible) and all((take[j]-take[j+1]).length>.03 for j in range(0,8,2)),'09 projected head centres and four camera tracks')
ok(min(feet)[0]>.002 and min(gap)[0]>.59 and min(armspace)[0]>.31 and min(shoes)[0]>.38 and max(rot)[0]<46 and max(steps)[0]<.17 and max(spans)[0]<.0001,'10 boots on deck, spacing, continuity and limb lengths')
ok(brail.data.shape_keys and len(brail.data.shape_keys.key_blocks)>110 and brail.data.shape_keys.animation_data and any(m.type=='WIREFRAME' for m in brail.modifiers),'11 animated diamond net')
ok(max(roll)-min(roll)>15 and max(swing)-min(swing)>.28 and max(sea)-min(sea)>.34 and max(camTurn)[0]<3.2 and min(paths)[0]>.18,'12 vessel roll and heave, waves, camera continuity')
if argv==['images']:
    images=sorted((root/'04_render').glob('SH*/*.png'))
    ok(len(images)==720 and all(p.relative_to(root).as_posix()=='04_render/SH%02d/%04d.png'%((i-1)//180+1,i) and p.open('rb').read(26)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)for i,p in enumerate(images,1)),'13 720 numbered RGB16 PNG frames')
s.frame_set(1)
print('VERIFIED GANNET')
