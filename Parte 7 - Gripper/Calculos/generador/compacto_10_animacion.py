exec(compile(open(__import__('pathlib').Path(__file__).with_name('compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
a=app.Documents.ItemByName(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'));ac=a.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
reps=ac.RepresentationsManager.DesignViewRepresentations
def rep(name):
    try:r=reps.Item(name)
    except:r=reps.Add(name)
    r.Activate();r.AutoSaveCamera=True
    return r
def stroke(s):
    ac.Parameters.Item('Carrera_Apertura').Expression=str(s)+' mm';auto.RunRule(a,'Movimiento_Compacto');a.Update2(True)
def camera(eye,target=(0,0,10),fit=True):
    c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(*eye);c.Target=tg.CreatePoint(*target);c.UpVector=tg.CreateUnitVector(0,0,1);c.Perspective=False
    if fit:c.Fit()
    c.Apply()
stroke(0);a.Activate()
for name,eye in [('Isometrica',(42,-55,30)),('Lateral',(65,0,12)),('Frontal',(0,-65,12))]:
    rep(name);ac.Occurrences.ItemByName('Carga_GrupoA').Visible=True;camera(eye)
    app.ActiveView.SaveAsBitmap(str(CAP/('Compacto_'+name+'.png')),1200,1350)
r=rep('Corte_A_A');r.SetSectionView(110850,tg.CreatePlane(tg.CreatePoint(0,0,0),tg.CreateVector(0,1,0)));camera((26,-65,22))
app.ActiveView.SaveAsBitmap(str(CAP/'Compacto_Corte_Cerrado.png'),1200,1350)
stroke(6);app.ActiveView.SaveAsBitmap(str(CAP/'Compacto_Corte_Abierto.png'),1200,1350)
stroke(0)
rep('Animacion_SinCarga');ac.Occurrences.ItemByName('Carga_GrupoA').Visible=False;a.Save2(True)
newpart('Mesa_Demostracion','aluminium');box(-70,70,-65,65,-P['h_carga']-10,10,'Mesa');finish('Mesa_Demostracion',desc='Mesa de demostración, no pertenece al gripper')
scene=app.Documents.Add(12291,app.FileManager.GetTemplateFile(12291),True);sc=scene.ComponentDefinition
pinza=sc.Occurrences.Add(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'),tg.CreateMatrix());pinza.Name='Pinza';pinza.Grounded=True
pinza.SetDesignViewRepresentation('Animacion_SinCarga','',True)
load=sc.Occurrences.Add(str(OUT/'Carga_GrupoA.ipt'),tg.CreateMatrix());load.Name='Carga_Demostracion';load.Grounded=True
mesa=sc.Occurrences.Add(str(OUT/'Mesa_Demostracion.ipt'),tg.CreateMatrix());mesa.Name='Mesa_Demostracion';mesa.Grounded=True;mesa.BOMStructure=51972
for o,color in [(load,(224,164,55)),(mesa,(106,122,132))]:
    asset=scene.Assets.Add(99073,'Generic',o.Name,o.Name);asset.Item('generic_diffuse').Value=app.TransientObjects.CreateColor(*color);o.Appearance=asset
for i in range(1,sc.WorkPlanes.Count+1):sc.WorkPlanes.Item(i).Visible=False
def zpos(o,z):
    m=o.Transformation;m.SetTranslation(tg.CreateVector(0,0,z/10),False);o.Transformation=m
zpos(pinza,75);scene.Update2(True);camera((50,-70,45),(0,-1,13));scene.SaveAs(str(MODELROOT/'Animacion_Agarre_GrupoA.iam'),False)
ANIM=OUT/'Animacion';FR=ANIM/'Frames';FR.mkdir(parents=True,exist_ok=True)
def ease(t):
    lo,hi=0.,1.
    for _ in range(24):
        u=(lo+hi)/2;x=3*(1-u)**2*u*.77+3*(1-u)*u*u*.175+u**3
        if x<t:lo=u
        else:hi=u
    return 3*(1-u)*u*u+u**3
timeline=[]
def segment(label,start,end,n,air,hold=0):
    for i in range(n):
        f=ease((i+1)/n);s,g,l=[v+(w-v)*f for v,w in zip(start,end)]
        timeline.append(dict(fase=label,carrera_mm=s,altura_pinza_mm=g,altura_carga_mm=l,aire=air,duracion_ms=(hold if i==n-1 and hold else 85)))
segment('Inicio: pinza normalmente cerrada',(0,75,0),(0,75,0),1,False,700)
segment('Entrada de aire: abre la pinza',(0,75,0),(6,75,0),7,True)
segment('Descenso alrededor de la carga',(6,75,0),(6,0,0),13,True)
segment('Escape de aire: el resorte aprieta',(6,0,0),(0,0,0),8,False,500)
segment('Elevacion de la carga sujetada',(0,0,0),(0,35,35),12,False,1100)
segment('Descenso hasta la mesa',(0,35,35),(0,0,0),10,False)
segment('Entrada de aire: libera la carga',(0,0,0),(6,0,0),8,True,500)
segment('Retiro de la pinza abierta',(6,0,0),(6,75,0),13,True)
segment('Escape y retorno al inicio',(6,75,0),(0,75,0),7,False,700)
prev=None
for i,row in enumerate(timeline):
    s=round(row['carrera_mm'],5)
    if s!=prev:stroke(s);prev=s
    zpos(pinza,row['altura_pinza_mm']);zpos(load,row['altura_carga_mm']);scene.Update2(True);app.ActiveView.Update()
    file=FR/('frame_%03d.png'%i);app.ActiveView.SaveAsBitmap(str(file),820,1000);row['archivo']=file.name
    (ANIM/'progreso.json').write_text(json.dumps({'terminados':i+1,'total':len(timeline),'fase':row['fase']}),encoding='utf-8')
(ANIM/'timeline.json').write_text(json.dumps(timeline,indent=2,ensure_ascii=False),encoding='utf-8')
stroke(0);zpos(pinza,35);zpos(load,35);scene.Update2(True);scene.Save2(True)
rep('Isometrica');ac.Occurrences.ItemByName('Carga_GrupoA').Visible=True;a.Save2(True);a.Activate();camera((42,-55,30));a.Save2(True)
print('ANIMACION',len(timeline),'fotogramas; escena nativa guardada')
