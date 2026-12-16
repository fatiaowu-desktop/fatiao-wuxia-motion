"""按编号或名称读取本库 BVH。返回厘米、Z 向上、朝 -Y 的世界坐标。"""
from pathlib import Path
import io, json
import numpy as np
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parent
def groups():
    return json.loads((ROOT/'动作分组.json').read_text())
def index(group=1):
    paths={g['id']:g['index'] for g in groups()}
    return json.loads((ROOT/paths[str(group).zfill(2)]).read_text())['clips']
def load(key='00',rots=False,group=1,side='A'):
    """默认读柱廊起落。group=3 读四人组，可用 side='A'、'B'、'C'、'D'。"""
    key=str(key)
    clip=next((c for c in index(group) if key.zfill(2)==c['id'] or key==c['name']),None)
    if clip is None:raise KeyError(key)
    files=dict(zip('ABCD',[clip['file'],clip.get('fileB'),*clip.get('otherFiles',[])]))
    if not files.get(side):raise ValueError('该组没有此角色')
    head,data=(ROOT/files[side]).read_text().split('MOTION\n')
    ns,dt,text=data.split('\n',2)
    rows=np.loadtxt(io.StringIO(text),ndmin=2)
    assert len(rows)==int(ns.split(':')[1]) and abs(float(dt.split(':')[1])-1/24)<1e-8
    to_z=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]])
    parent={};stack=[];pos={};mat={};i=3
    for line in head.splitlines():
        v=line.strip().split()
        if v[0] in ('ROOT','JOINT','End'):
            name=stack[-1]+'End' if v[0]=='End' else v[1]
            par=parent[name]=stack[-1] if stack else None
            stack.append(name)
        elif v[0]=='OFFSET':
            if par:pos[name]=pos[par]+mat[par]@(to_z@np.array(v[1:],float))
            else:pos[name]=rows[:,:3]@to_z.T
        elif v[0]=='CHANNELS':
            assert v[-3:]==['Zrotation','Xrotation','Yrotation']
            local=Rotation.from_euler('ZXY',rows[:,i:i+3],degrees=True).as_matrix()
            mat[name]=mat.get(par,np.eye(3))@to_z@local@to_z.T
            i+=3
        elif v[0]=='}':stack.pop()
    assert i==rows.shape[1] and not stack
    return pos,mat if rots else parent
