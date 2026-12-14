"""Revisión de distribución y auditoría nativa, sin cambios en piezas."""
from pathlib import Path
import json,sys
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'Parte 7 - Gripper/Planos';sys.path.insert(0,str(ROOT/'.agents/skills/fusion-technical-sheets/scripts'))
from paper import scale_label
from drawing_dimensions import add_envelope_dimensions
old=app.SilentOperation;app.SilentOperation=True
def pt(x,y):return tg.CreatePoint2d(x/10,y/10)
def export(d,path):
    tr=app.ApplicationAddIns.ItemById('{0AC6FD96-2F4D-42CE-8BE0-8AEA580399E4}');ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059;opts=app.TransientObjects.CreateNameValueMap();tr.HasSaveCopyAsOptions(d,ctx,opts)
    for key,val in [('All_Color_AS_Black',0),('Remove_Line_Weights',0),('Vector_Resolution',600),('Sheet_Range',14082)]:opts.SetValue(key,val)
    data=app.TransientObjects.CreateDataMedium();data.FileName=str(path);tr.SaveCopyAs(d,ctx,opts,data)
try:
    for name in ['libro_piezas.json']:
        cfg=json.loads((O/name).read_text(encoding='utf-8'));d=app.Documents.ItemByName(cfg['idw']);audit=[]
        for idx,s in enumerate(cfg['sheets'],1):
            sh=d.Sheets.Item(idx);sh.Activate();vrows=[]
            gd=sh.DrawingDimensions.GeneralDimensions
            while gd.Count:gd.Item(gd.Count).Delete()
            for vi,spec in enumerate(s.get('views',[]),1):
                v=sh.DrawingViews.Item(vi)
                changed=False
                if abs(v.Scale-spec['scale'])>1e-8:v.Scale=spec['scale'];changed=True
                if 'section_of'not in spec:
                    desired=pt(*spec['position_mm'])
                    if v.Position.DistanceTo(desired)>1e-7:v.Position=desired;changed=True
                elif v.Name!=spec.get('section_name','A'):v.Name=spec.get('section_name','A');changed=True
                if changed:d.Update2(True)
                add_envelope_dimensions(app,sh,v,spec.get('dimensions',[]))
                bounds=[(v.Position.X-v.Width/2)*10,(v.Position.Y-v.Height/2)*10,(v.Position.X+v.Width/2)*10,(v.Position.Y+v.Height/2)*10]
                for ni in range(1,sh.DrawingNotes.GeneralNotes.Count+1):
                    n=sh.DrawingNotes.GeneralNotes.Item(ni)
                    if n.Text.startswith(spec.get('label',spec['id'])+' ') and ':'in n.Text.split()[-1]:
                        n.FormattedText=escape(spec.get('label',spec['id'])+'  '+scale_label(v.Scale));n.Position=pt(bounds[0],bounds[3]+6 if spec.get('dimensions')else bounds[1]-3)
                reserve=[bounds[0]-(9 if 'y'in spec.get('dimensions',[])else 1),bounds[1]-(11 if 'x'in spec.get('dimensions',[])else 6),bounds[2]+1,bounds[3]+(9 if spec.get('dimensions')else 1)]
                for r in vrows:
                    q=r['reserved_mm'];assert not(min(reserve[2],q[2])>max(reserve[0],q[0])and min(reserve[3],q[3])>max(reserve[1],q[1])),(s['code'],spec['id'],'cruce',r['id'])
                assert bounds[0]>10 and bounds[2]<200 and bounds[1]>69 and bounds[3]<270,(s['code'],bounds)
                vrows.append({'id':spec['id'],'scale':v.Scale,'bounds_mm':bounds,'reserved_mm':reserve,'native_section':'section_of'in spec})
            if s['code']=='GA-01':
                gd=sh.DrawingDimensions.GeneralDimensions
                gd.Item(1).Text.Origin=pt(57,131);gd.Item(2).Text.Origin=pt(23,200)
            if s['code'].startswith('GP-'):
                for ni in range(1,sh.DrawingNotes.GeneralNotes.Count+1):
                    nn=sh.DrawingNotes.GeneralNotes.Item(ni)
                    if 76<nn.Position.Y*10<83 and nn.Position.X*10<23:nn.Position=pt(21,75)
            dims=[]
            for di in range(1,sh.DrawingDimensions.GeneralDimensions.Count+1):
                dim=sh.DrawingDimensions.GeneralDimensions.Item(di);dims.append({'model_mm':dim.ModelValue*10,'attached':dim.Attached})
            assert all(x['attached']for x in dims),(s['code'],'cota sin vínculo')
            audit.append({'code':s['code'],'paper_mm':[sh.Width*10,sh.Height*10],'views':vrows,'dimensions':dims})
            (O/'Revision_Grafica.progress.json').write_text(json.dumps({'terminadas':idx,'total':len(cfg['sheets']),'hoja':s['code']}),encoding='utf-8')
        d.Update2(True);d.Save2(False);export(d,Path(cfg['pdf']))
        Path(cfg['idw']).with_suffix('.audit.json').write_text(json.dumps({'sheets':audit,'revision_grafica':'Cajas de geometría/cotas separadas; cotas vinculadas','source':cfg['source']},indent=2,ensure_ascii=False),encoding='utf-8')
        print('REVISADO',len(audit),'HOJAS',name)
finally:app.SilentOperation=old
