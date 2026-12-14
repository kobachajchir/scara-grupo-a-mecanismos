exec(compile(open(__import__('pathlib').Path(__file__).with_name('compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
a=app.Documents.ItemByName(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'));ac=a.ComponentDefinition
rows=[]
for i in range(1,ac.Constraints.Count+1):
    c=ac.Constraints.Item(i);rows.append({'nombre':c.Name,'estado':c.HealthStatus})
refs=[]
for i in range(1,a.ReferencedDocumentDescriptors.Count+1):
    d=a.ReferencedDocumentDescriptors.Item(i);refs.append({'archivo':d.FullDocumentName,'faltante':d.ReferenceMissing})
load=ac.Occurrences.ItemByName('Carga_GrupoA');mp=load.Definition.MassProperties
result={'restricciones':rows,'referencias':refs,'masa_carga_kg':mp.Mass,'masa_carga_forzada':mp.MassOverridden,'ocurrencias':ac.Occurrences.Count,'carrera_mm':ac.Parameters.Item('Carrera_Apertura').Value*10}
(OUT/'Auditoria_Final_Compacto.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
assert all(c['estado']==11778 for c in rows)
assert not any(r['faltante'] for r in refs)
assert abs(mp.Mass-3)<1e-5 and not mp.MassOverridden
assert abs(ac.Parameters.Item('Carrera_Apertura').Value)<1e-8
a.Activate();ac.RepresentationsManager.DesignViewRepresentations.Item('Isometrica').Activate();a.Save2(True);app.SilentOperation=False
print('AUDITORIA_OK',len(rows),'restricciones sanas;',len(refs),'referencias resueltas; carga',mp.Mass,'kg')
