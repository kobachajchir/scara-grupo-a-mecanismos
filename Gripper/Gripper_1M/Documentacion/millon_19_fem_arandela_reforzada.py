"""Elasticidad 3D sobre STEP de Inventor. Unidades N, mm, MPa.
Gmsh 4.15 + tetraedros cuadráticos P2 + scikit-fem 12 + scipy.
No sustituye contacto no lineal ni atribuye resultados al solver de Inventor.
"""
from pathlib import Path
import sys,json,math,time,hashlib
sys.path.insert(0,r'C:\Users\kobac\AppData\Local\Temp\codex-gripper-fem')
import numpy as np,gmsh,meshio
from skfem import MeshTet,Basis,FacetBasis,ElementTetP2,ElementVector,LinearForm,asm
from skfem.helpers import sym_grad,trace
from skfem.models.elasticity import linear_elasticity,lame_parameters
from scipy.sparse.linalg import spsolve
ROOT=Path(__file__).resolve().parents[3];G=ROOT/'gripper';O=G/'Gripper_1M/Verificaciones/FEM_Arandela_Refuerzo'
R=json.loads((G/'Parte 7 - Gripper/Calculos/Resultados_Compacto_GrupoA.json').read_text(encoding='utf-8'))
source={r['pieza']:r for r in json.loads((O/'Procedencia_STEP.json').read_text(encoding='utf-8'))}
CASES={
 'Mordaza_Aluminio_6061':dict(E=69000,nu=.33,Sy=240,h=4.,F=[R['normal_instalada_por_mordaza_N'],R['fuerza_horizontal_N']/2,-R['fuerza_vertical_N']/2],support='Cara superior del carro, Z=73,2; empotramiento idealizado',load='Asiento curvo de zapata R47,75, más cortantes equivalentes por mordaza'),
 'Lengueta_Acero':dict(E=210000,nu=.30,Sy=310,h=1.4,F=[-R['normal_instalada_por_mordaza_N'],0,-R['precarga_resorte_N']/2],support='Cara inferior del pie Z=67,2; unión rígida idealizada al carro',load='Superficie cónica exterior; resultante radial y axial del cierre'),
 'Arandela_1L51090_Refuerzo':dict(E=210000,nu=.3,Sy=310,h=1.8,F=[0,0,-1026.186],support='Apoyo inferior central R<=7,5 mm, Z=-25,693',load='Banda de asiento supuesta R12,5..25 mm, Z=-22,693, carga máxima 1026,186 N'),
}
def mesh_step(name,h):
    step=O/(name+'.step');stem=O/(name+'_h'+str(h).replace('.','p'))
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0)
    try:
        gmsh.option.setString('Geometry.OCCTargetUnit','MM');gmsh.open(str(step))
        volumes=gmsh.model.getEntities(3);assert len(volumes)==1,(name,volumes)
        exact=gmsh.model.occ.getMass(3,volumes[0][1]);assert abs(exact/source[name]['volumen_mm3']-1)<1e-4,(name,'Volumen STEP/CAD',exact,source[name]['volumen_mm3'])
        gmsh.option.setNumber('Mesh.MeshSizeMax',h);gmsh.option.setNumber('Mesh.MeshSizeMin',h*.35)
        gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',16)
        gmsh.option.setNumber('Mesh.MeshSizeFromPoints',1)
        if name.startswith('Arandela'):
            field=gmsh.model.mesh.field.add('Box');
            for k,v in {'VIn':h*.4,'VOut':h,'XMin':-12,'XMax':12,'YMin':-12,'YMax':12,'ZMin':-30,'ZMax':-20}.items():gmsh.model.mesh.field.setNumber(field,k,v)
            gmsh.model.mesh.field.setAsBackgroundMesh(field)
        gmsh.model.mesh.generate(3);gmsh.write(str(stem.with_suffix('.msh')))
        tags,xyz,_=gmsh.model.mesh.getNodes();points=np.array(xyz).reshape(-1,3)
        index={int(t):i for i,t in enumerate(tags)}
        _,tetra=gmsh.model.mesh.getElementsByType(4)
        cells=np.fromiter((index[int(t)] for t in tetra),dtype=np.int32).reshape(-1,4)
        faces=[]
        for _,tag in gmsh.model.getEntities(2):
            bounds=gmsh.model.getBoundingBox(2,tag);kind=gmsh.model.getType(2,tag)
            pu,pv=gmsh.model.getParametrizationBounds(2,tag)
            mid=gmsh.model.getValue(2,tag,((np.array(pu)+np.array(pv))/2).tolist())
            _,tri=gmsh.model.mesh.getElementsByType(2,tag)
            triangles=np.fromiter((index[int(t)] for t in tri),dtype=np.int32).reshape(-1,3)
            faces.append(dict(tag=int(tag),kind=kind,bounds=list(bounds),point=list(mid),triangles=triangles))
        return points,cells,faces,exact,stem
    finally:gmsh.finalize()

def run(name,h):
    t0=time.time();case=CASES[name];points,cells,surfaces,exact,stem=mesh_step(name,h)
    mesh=MeshTet(points.T,cells.T);centers=mesh.p[:,mesh.facets].mean(axis=1)
    fmap={tuple(sorted(f)):i for i,f in enumerate(mesh.facets.T)}
    surfmeta=[];fixed=[];loaded=[]
    for f in surfaces:
        x,y,z=f['point'];b=f['bounds'];kind=f['kind'];fix=load=False
        if name.startswith('Mordaza'):
            fix=abs(b[2]-73.2)<1e-4 and abs(b[5]-73.2)<1e-4
            load=('Cylinder' in kind and b[5]<.01 and abs(math.hypot(x,y)-47.75)<.01)
        elif name.startswith('Lengueta'):
            fix=abs(b[2]-67.2)<1e-4 and abs(b[5]-67.2)<1e-4
            load=('Cone' in kind and abs(math.hypot(x,y)-(25-(z-73.2)*math.tan(math.radians(12))))<.01)
        elif name.startswith('Arandela'):
            fix=abs(b[2]--25.692579505)<1e-4 and abs(b[5]--25.692579505)<1e-4
            load=abs(b[2]--22.692579505)<1e-4 and abs(b[5]--22.692579505)<1e-4
        inds=np.array([fmap[tuple(sorted(tri))] for tri in f['triangles']],dtype=int)
        if name.startswith('Arandela'):
            rr=np.hypot(centers[0,inds],centers[1,inds])
            fi=inds[rr<=7.5] if fix else np.array([],dtype=int)
            lo=inds[(rr>=12.5)&(rr<=25)] if load else np.array([],dtype=int)
        else:fi=inds if fix else np.array([],dtype=int);lo=inds if load else np.array([],dtype=int)
        fixed.extend(fi);loaded.extend(lo)
        surfmeta.append({k:v for k,v in f.items() if k!='triangles'}|{'fixed_facets':len(fi),'load_facets':len(lo)})
    assert fixed and loaded,(name,'No se identificaron caras de carga o apoyo',surfmeta)
    fixed=np.unique(fixed);loaded=np.unique(loaded)
    element=ElementVector(ElementTetP2());basis=Basis(mesh,element,intorder=4)
    fb=FacetBasis(mesh,element,facets=loaded,intorder=4)
    L,M=lame_parameters(case['E'],case['nu']);K=asm(linear_elasticity(L,M),basis)
    F=np.array(case['F'],dtype=float);parts=basis.split_indices()
    @LinearForm
    def unit(v,w):return v[0]+v[1]+v[2]
    # Unit component integrals = loaded area by partition of unity.
    unitf=asm(unit,fb);area=float(unitf[parts[0]].sum())
    assert area>0
    @LinearForm
    def traction(v,w):
        if name.startswith('Mordaza'):
            rr=np.sqrt(w.x[0]**2+w.x[1]**2)
            return v[0]*w.x[0]/rr + v[1]*w.x[1]/rr
        return v[0]*F[0]/area+v[1]*F[1]/area+v[2]*F[2]/area
    force=asm(traction,fb)
    if name.startswith('Mordaza'):
        force*=F[0]/force[parts[0]].sum()
        @LinearForm
        def shear(v,w):return (F[1]*v[1]+F[2]*v[2])/area
        force+=asm(shear,fb)
    dofs=basis.get_dofs(facets=fixed).all();free=np.setdiff1d(np.arange(basis.N),dofs)
    u=np.zeros(basis.N);u[free]=spsolve(K[free][:,free].tocsc(),force[free])
    assert np.all(np.isfinite(u))
    resid=K@u-force
    relative=float(np.linalg.norm(resid[free])/max(1,np.linalg.norm(force)))
    assert relative<1e-6,(name,relative)
    applied=np.array([force[p].sum() for p in parts]);reaction=np.array([resid[p].sum() for p in parts])
    assert np.linalg.norm(applied+reaction)<1e-4
    eps=sym_grad(basis.interpolate(u));tr=trace(eps)
    stress=2*M*eps+L*np.eye(3)[:,:,None,None]*tr[None,None,:,:]
    dev=stress-np.eye(3)[:,:,None,None]*trace(stress)[None,None,:,:]/3
    vm=np.sqrt(1.5*np.einsum('ijab,ijab->ab',dev,dev))
    vol=basis.dx.sum(axis=1);vm_mean=(vm*basis.dx).sum(axis=1)/vol
    uv=u[basis.nodal_dofs].T;dis=np.linalg.norm(uv,axis=1)
    assert abs(vol.sum()/exact-1)<.015,(name,'Volumen de malla',vol.sum(),exact)
    centroid=mesh.p[:,mesh.t].mean(axis=1)
    if name.startswith('Mordaza'):region=(centroid[2]>48)&(centroid[2]<65)&(centroid[0]>40)
    elif name.startswith('Lengueta'):region=(centroid[2]>74)&(centroid[2]<85)
    else:region=np.hypot(centroid[0],centroid[1])>10
    vm_region=float(vm_mean[region].max())
    result={'pieza':name,'h_mm':h,'nodos_lineales':mesh.nvertices,'tetraedros':mesh.nelements,'grados_libertad_P2':basis.N,'volumen_CAD_mm3':exact,'volumen_malla_mm3':float(vol.sum()),'error_volumen_pct':float((vol.sum()/exact-1)*100),'area_cargada_mm2':area,'fuerza_aplicada_N':applied.tolist(),'reaccion_N':reaction.tolist(),'residuo_relativo':relative,'desplazamiento_max_mm':float(dis.max()),'energia_N_mm':float(u@K@u/2),'von_mises_max_cuadratura_MPa':float(vm.max()),'von_mises_max_media_elemento_MPa':float(vm_mean.max()),'von_mises_region_MPa':vm_region,'seguridad_region_fluencia':case['Sy']/vm_region,'material':{k:case[k] for k in ('E','nu','Sy')},'apoyo':case['support'],'carga':case['load'],'duracion_s':time.time()-t0,'nota':'Elasticidad lineal; apoyo rígido idealizado. Picos en aristas/apoyos deben analizarse por convergencia, sin asumir su aprobación.'}
    result=json.loads(json.dumps(result,default=lambda x:x.item()))
    stem.with_suffix('.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    meshio.write(str(stem.with_suffix('.vtu')),meshio.Mesh(mesh.p.T,[('tetra',mesh.t.T)],point_data={'Desplazamiento_mm':uv,'Modulo_desplazamiento_mm':dis},cell_data={'Von_Mises_MPa':[vm_mean]}))
    np.savez_compressed(str(stem)+'.npz',points=mesh.p.T,cells=mesh.t.T,facets=mesh.facets[:,mesh.boundary_facets()].T,vm=vm_mean,displacement=uv,fixed=mesh.facets[:,fixed].T,loaded=mesh.facets[:,loaded].T)
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return result

if __name__=='__main__':
    name=sys.argv[1] if len(sys.argv)>1 else 'Lengueta_Acero'
    h=float(sys.argv[2]) if len(sys.argv)>2 else CASES[name]['h']
    run(name,h)



