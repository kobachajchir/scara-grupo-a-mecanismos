from pathlib import Path
import sys,json
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'Parte 7 - Gripper/Planos';sys.path.insert(0,str(ROOT/'.agents/skills/fusion-technical-sheets/scripts'))
from drawing_dimensions import add_envelope_dimensions
from paper import scale_label
cfg=json.loads((O/'libro_piezas.json').read_text(encoding='utf-8'));d=app.Documents.ItemByName(cfg['idw']);old=app.SilentOperation;app.SilentOperation=True
audit=[]
try:
    for idx,s in enumerate(cfg['sheets'],1):
        sh=d.Sheets.Item(idx);sh.Activate();views=[]
        if idx==16:
            gd=sh.DrawingDimensions.GeneralDimensions
            while gd.Count:gd.Item(gd.Count).Delete()
        for vi,spec in enumerate(s['views'],1):
            v=sh.DrawingViews.Item(vi);b=[(v.Position.X-v.Width/2)*10,(v.Position.Y-v.Height/2)*10,(v.Position.X+v.Width/2)*10,(v.Position.Y+v.Height/2)*10]
            assert b[0]>10 and b[2]<200 and b[1]>69 and b[3]<270,(s['code'],b)
            for ni in range(1,sh.DrawingNotes.GeneralNotes.Count+1)if idx==16 else []:
                n=sh.DrawingNotes.GeneralNotes.Item(ni)
                if n.Text.startswith(spec['id']+' ')and':'in n.Text.split()[-1]:
                    n.FormattedText=escape(spec['id']+'  '+scale_label(v.Scale));n.Position=tg.CreatePoint2d(b[0]/10,(b[3]+6 if spec.get('dimensions')else b[1]-3)/10)
                if idx==16 and n.Text.startswith('d7 / D60'):
                    n.FormattedText=escape(s['annotations'][0]['text']).replace('\n','<Br/>');n.Position=tg.CreatePoint2d(2.1,7.5)
            views.append({'id':spec['id'],'scale':v.Scale,'bounds_mm':b,'native_section':False})
        dims=[]
        for j in range(1,sh.DrawingDimensions.GeneralDimensions.Count+1):
            dim=sh.DrawingDimensions.GeneralDimensions.Item(j);dims.append({'model_mm':dim.ModelValue*10,'attached':dim.Attached})
        assert all(x['attached']for x in dims)
        v=sh.DrawingViews.Item(1)
        if idx!=16:
            assert abs(dims[0]['model_mm']-v.Width/v.Scale*10)<.11,(s['code'],'ancho',dims[0],v.Width/v.Scale*10)
            assert abs(dims[1]['model_mm']-v.Height/v.Scale*10)<.11,(s['code'],'alto',dims[1],v.Height/v.Scale*10)
        audit.append({'code':s['code'],'paper_mm':[sh.Width*10,sh.Height*10],'views':views,'dimensions':dims})
        (O/'Finalizar.progress.json').write_text(json.dumps({'terminadas':idx,'total':16,'hoja':s['code']}),encoding='utf-8')
    d.Update2(True);d.Save2(False)
    tr=app.ApplicationAddIns.ItemById('{0AC6FD96-2F4D-42CE-8BE0-8AEA580399E4}');ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059;opts=app.TransientObjects.CreateNameValueMap();tr.HasSaveCopyAsOptions(d,ctx,opts)
    for k,v in [('All_Color_AS_Black',0),('Remove_Line_Weights',0),('Vector_Resolution',600),('Sheet_Range',14082)]:opts.SetValue(k,v)
    data=app.TransientObjects.CreateDataMedium();data.FileName=cfg['pdf'];tr.SaveCopyAs(d,ctx,opts,data)
    Path(cfg['idw']).with_suffix('.audit.json').write_text(json.dumps({'sheets':audit,'source':cfg['source'],'revision_grafica':'Cotas nativas vinculadas; dimensiones comparadas con envolventes proyectadas; resorte spline documentado con datos funcionales.'},indent=2,ensure_ascii=False),encoding='utf-8')
    print('PIEZAS_FINALIZADAS',len(audit),'COTAS',sum(len(s['dimensions'])for s in audit))
finally:app.SilentOperation=old
