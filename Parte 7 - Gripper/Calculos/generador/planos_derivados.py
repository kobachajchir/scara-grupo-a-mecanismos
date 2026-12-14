"""Derivados documentales independientes: no guardar ni mover el maestro."""
from pathlib import Path
import json,math,hashlib
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'Parte 7 - Gripper';M=B/'Modelo 3D';O=B/'Planos';D=O/'Derivados';D.mkdir(parents=True,exist_ok=True)
closed=M/'Gripper_GrupoA_Compacto.iam';opened=M/'Gripper_GrupoA_Compacto_Abierto.iam'
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in [closed,opened]}
old=app.SilentOperation;app.SilentOperation=True
models={};bom={};allmoves={}
def offset(name,kind):
    if kind=='Abierto_Antes_De_Tomar':return (0,0,0)if name=='Carga_GrupoA'else(0,0,75)
    if kind!='Despiece_Documental':return(0,0,0)
    sign=-1 if ('izquierd'in name or '_-1_'in name)else 1
    if name=='Soporte_Aluminio':return(0,0,0)
    if name=='Tapa_brida':return(0,0,85)
    if name in ['Festo_cuerpo','Festo_vastago','Racor_entrada_aire','Manguera_entrada_aire']:return(-130,0,100)
    if name.startswith('T_Festo_'):return(-130,0,200)
    if name.startswith('N_Festo_'):return(-130,0,90)
    if name.startswith('T_Brida_'):return(0,0,130)
    if name.startswith('N_Brida_'):return(0,0,60)
    if name.startswith('Guia_delantera'):return(sign*85,-45,35)
    if name.startswith('Guia_trasera'):return(sign*85,45,35)
    if name.startswith('T_Guia_'):return((-85 if name.split('_')[2].startswith('-') else 85),(-45 if name.endswith('_-32.7') else 45),85)
    if name.startswith(('Dedo_','Zapata_','Lengueta_')):return(sign*85,0,0)
    if name.startswith(('T_Zapata_','W_Zapata_')):return(sign*115,0,0)
    if name.startswith('T_Lengueta_'):return(sign*85,0,-30)
    return {'Tope_6mm':(0,0,120),'Acople':(0,0,85),'Cono_bloqueo':(0,0,50),'Cono_desbloqueo':(0,0,10),'Tuerca_apoyo_diafragma':(55,0,15),'Contratuerca_apoyo':(55,0,0),'Tirante_M8':(110,0,-45),'Arandela_movil':(0,0,-70),'Guia_resorte':(0,80,-15),'Resorte_compresion':(0,0,-30)}.get(name,(0,0,0))
try:
    for kind,srcpath in [('Carga_Tomada',closed),('Abierto_Antes_De_Tomar',opened),('Despiece_Documental',closed)]:
        file=D/(kind+'.iam')
        if file.exists():raise FileExistsError(str(file))
        src=app.Documents.Open(str(srcpath),False)
        dst=app.Documents.Add(12291,app.FileManager.GetTemplateFile(12291),True);ac=dst.ComponentDefinition;assets={};moves=[]
        for i in range(1,src.ComponentDefinition.Occurrences.Count+1):
            so=src.ComponentDefinition.Occurrences.Item(i)
            if kind=='Despiece_Documental'and so.Name=='Carga_GrupoA':continue
            matrix=so.Transformation;vec=matrix.Translation;ox,oy,oz=offset(so.Name,kind)
            matrix.SetTranslation(tg.CreateVector(vec.X+ox/10,vec.Y+oy/10,vec.Z+oz/10),False)
            oc=ac.Occurrences.Add(so.Definition.Document.FullFileName,matrix);oc.Name=so.Name;oc.Grounded=True
            # La carga pasa a normal solo en este derivado para que el Drawing no la recorte.
            # Ocurrencia nueva: estructura por defecto de la pieza (normal).
            try:
                name=so.Appearance.DisplayName
                if name not in assets:assets[name]=so.Appearance.CopyTo(dst)
                oc.Appearance=assets[name]
            except Exception:pass
            rb=oc.RangeBox;center=[(getattr(rb.MinPoint,k)+getattr(rb.MaxPoint,k))*5 for k in ['X','Y','Z']]
            moves.append({'nombre':so.Name,'archivo':so.Definition.Document.FullFileName,'offset_mm':[ox,oy,oz],'centro_mm':center})
            if kind=='Carga_Tomada'and so.Name!='Carga_GrupoA':
                path=so.Definition.Document.FullFileName
                if path not in bom:
                    definition=so.Definition;rb=definition.RangeBox
                    bom[path]={'archivo':path,'cantidad':0,'masa_unitaria_kg':definition.MassProperties.Mass,'material':so.Definition.Document.ActiveMaterial.DisplayName,'bbox_mm':[(getattr(rb.MaxPoint,k)-getattr(rb.MinPoint,k))*10 for k in ['X','Y','Z']]}
                bom[path]['cantidad']+=1
        for i in range(1,ac.WorkPlanes.Count+1):ac.WorkPlanes.Item(i).Visible=False
        dst.Update2(True);dst.SaveAs(str(file),False);models[kind]=str(file);allmoves[kind]=moves
    # Un identificador por definición real; el AEVUZ se reconoce como dos representaciones de un comercial.
    for i,item in enumerate(bom.values(),1):item['id']=str(i).zfill(2)
    result={'modelos':models,'bom':list(bom.values()),'movimientos':allmoves,'fuentes_sha256':hashes,'nota':'Derivados documentales, no secuencia validada de desmontaje. Cilindro representado por cuerpo y móvil.'}
    (O/'Inventario_y_Derivados.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
    print('DERIVADOS',len(models),'DEFINICIONES',len(bom),'MAESTROS SIN CAMBIOS')
finally:app.SilentOperation=old
