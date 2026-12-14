"""Run build_document(app, config) inside an Inventor MCP execute_python call.

All configuration distances are mm. Native view geometry and dimensions are
associative; model documents are opened read-only in practice (never saved here).
"""
from pathlib import Path
from xml.sax.saxutils import escape
import json,math
from paper import page_config,scale_label,choose_scale
from drawing_dimensions import add_envelope_dimensions

def build_document(app,config):
    tg=app.TransientGeometry;out=Path(config['idw']);out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError('Choose a new revision or explicitly remove the prior generated output: '+str(out))
    prior=app.SilentOperation;app.SilentOperation=True
    audit={'source':config.get('source'),'sheets':[],'status':config.get('status','PRELIMINAR')}
    drawing=None;textstyles={}
    def p2(x,y):return tg.CreatePoint2d(x/10,y/10)
    def note(sh,x,y,txt,size=2.5,bold=False):
        key=(size,bold)
        if key not in textstyles:
            ts=drawing.StylesManager.TextStyles.Item(1).Copy('CAD_'+str(size).replace('.','_')+('_B'if bold else ''))
            ts.Font='Arial';ts.FontSize=size/10;ts.Italic=False
            try:ts.Bold=bold
            except Exception:pass
            textstyles[key]=ts
        return sh.DrawingNotes.GeneralNotes.AddFitted(p2(x,y),escape(str(txt)).replace('\n','<Br/>'),textstyles[key])
    def lines(sh,segments):
        sk=sh.Sketches.Add();sk.Edit()
        for a,b in segments:sk.SketchLines.AddByTwoPoints(p2(*a),p2(*b))
        sk.ExitEdit();return sk
    def camera(view):
        c=app.TransientObjects.CreateCamera()
        eye=view.get('eye',[40,-60,35]);target=view.get('target',[0,0,0]);up=view.get('up',[0,0,1])
        c.Eye=tg.CreatePoint(*eye);c.Target=tg.CreatePoint(*target);c.UpVector=tg.CreateUnitVector(*up)
        return c
    def dimensions(sh,v,axes):
        return add_envelope_dimensions(app,sh,v,axes)
    try:
        template=Path(config.get('template')or app.FileManager.GetTemplateFile(12292))
        if template.suffix.lower()=='.dwg' and template.with_suffix('.idw').exists():template=template.with_suffix('.idw')
        drawing=app.Documents.Add(12292,str(template),True)
        # Control readability without modifying source model styles.
        for i in range(1,drawing.StylesManager.TextStyles.Count+1):
            ts=drawing.StylesManager.TextStyles.Item(i)
            try:ts.Font='Arial';ts.FontSize=.25;ts.Italic=False
            except Exception:pass
        first=drawing.ActiveSheet
        for index,s in enumerate(config['sheets'],1):
            page=page_config(config,s);W,H=page['width'],page['height'];m=float(page['margin_mm']);f=float(page['footer_mm']);n=float(page['notes_mm'])
            sh=drawing.Sheets.Add(9986,10243 if H>W else 10242,s['code'],W/10,H/10)
            if index==1:first.Delete()
            if abs(sh.Width*10-W)>.01 or abs(sh.Height*10-H)>.01:raise ValueError('Inventor paper size mismatch')
            sh.Activate()
            if sh.Border is not None:sh.Border.Delete()
            if sh.TitleBlock is not None:sh.TitleBlock.Delete()
            lines(sh,[((m,m),(W-m,m)),((W-m,m),(W-m,H-m)),((W-m,H-m),(m,H-m)),((m,H-m),(m,m)),((m,m+f),(W-m,m+f)),((m,m+f+n),(W-m,m+f+n))])
            note(sh,m+3,H-m-4,s['code']+'  '+s['title'],3.5,True)
            note(sh,m+3,H-m-11,config.get('source','Geometría nativa Inventor'),2.5)
            views={};va=[]
            for spec in s.get('views',[]):
                if 'section_of'in spec:
                    parent=views[spec['section_of']];sk=parent.Sketches.Add();sk.Edit()
                    cx=parent.Position.X;cy=parent.Position.Y
                    length=parent.Height/2+.5
                    if spec.get('section_line_mm'):
                        start,end=spec['section_line_mm'];pa=sk.SheetToSketchSpace(p2(*start));pb=sk.SheetToSketchSpace(p2(*end))
                    elif spec.get('section_axis','vertical')=='horizontal':
                        length=parent.Width/2+.5;pa=sk.SheetToSketchSpace(tg.CreatePoint2d(cx-length,cy));pb=sk.SheetToSketchSpace(tg.CreatePoint2d(cx+length,cy))
                    else:pa=sk.SheetToSketchSpace(tg.CreatePoint2d(cx,cy-length));pb=sk.SheetToSketchSpace(tg.CreatePoint2d(cx,cy+length))
                    sk.SketchLines.AddByTwoPoints(pa,pb);sk.ExitEdit()
                    v=sh.DrawingViews.AddSectionView(parent,sk,p2(*spec['position_mm']),32258,spec.get('scale',parent.Scale),True,spec.get('section_name','A'))
                else:
                    model=app.Documents.Open(str(Path(spec['model']).resolve()),False)
                    opts=app.TransientObjects.CreateNameValueMap()
                    if spec.get('design_view'):
                        opts.Add('DesignViewRepresentation',spec['design_view']);opts.Add('DesignViewAssociative',True)
                    v=sh.DrawingViews.AddBaseView(model,p2(*spec['position_mm']),spec['scale'],10763,spec.get('style',32258),'',camera(spec),opts)
                v.Name=spec.get('section_name','A') if 'section_of'in spec else spec['id'];v.ShowLabel=False
                views[spec['id']]=v;drawing.Update2(True)
                dims=dimensions(sh,v,spec.get('dimensions',[]))
                bounds=[(v.Position.X-v.Width/2)*10,(v.Position.Y-v.Height/2)*10,(v.Position.X+v.Width/2)*10,(v.Position.Y+v.Height/2)*10]
                if bounds[0]<m+1 or bounds[2]>W-m-1 or bounds[1]<m+f+n+7 or bounds[3]>H-m-17:
                    raise ValueError(f"View outside content: {s['code']} {spec['id']} {bounds}")
                top_caption=bool(spec.get('dimensions'))
                reserved=[bounds[0]-(9 if 'y'in spec.get('dimensions',[])else 1),bounds[1]-(11 if 'x'in spec.get('dimensions',[])else 6),bounds[2]+1,bounds[3]+(9 if top_caption else 1)]
                for previous in va:
                    q=previous['reserved_mm']
                    if min(reserved[2],q[2])>max(reserved[0],q[0]) and min(reserved[3],q[3])>max(reserved[1],q[1]):raise ValueError('Overlapping view/dimension boxes: '+s['code']+' '+spec['id']+' / '+previous['id'])
                label=spec.get('label',spec['id'])+'  '+scale_label(v.Scale)
                note(sh,bounds[0],bounds[3]+6 if top_caption else bounds[1]-3,label,2.5)
                va.append({'id':v.Name,'scale':v.Scale,'bounds_mm':bounds,'reserved_mm':reserved,'dimensions':dims,'section':bool('section_of'in spec)})
            for ns in s.get('annotations',[]):note(sh,*ns['position_mm'],ns['text'],ns.get('size_mm',2.5),ns.get('bold',False))
            if s.get('table'):
                table=s['table'];x,y=table['position_mm'];rowheight=table.get('row_mm',7);width=table.get('width_mm',W-2*m-6)
                for ri,row in enumerate(table['rows']):
                    yy=y-ri*rowheight
                    if yy-rowheight<m+f+n+3:raise ValueError('Table overflows sheet '+s['code'])
                    cols=table.get('columns_mm',[0,13,width-13])
                    for col,txt in zip(cols,row):note(sh,x+col,yy,str(txt),2.5,ri==0)
                    lines(sh,[((x,yy-rowheight+.7),(x+width,yy-rowheight+.7))])
            for b in s.get('balloons',[]):
                v=views[b['view']];target=v.ModelToSheetSpace(tg.CreatePoint(*[z/10 for z in b['model_point_mm']]))
                bx,by=b['position_mm'];sk=lines(sh,[((bx,by),(target.X*10,target.Y*10))]);sk.Edit();sk.SketchCircles.AddByCenterRadius(p2(bx,by),.3);sk.ExitEdit();note(sh,bx-1.6,by+1.4,b['id'],2.5)
            ny=m+f+n-3
            for text in s.get('notes',[]):
                note(sh,m+3,ny,text,2.5);ny-=3.6*(text.count('\n')+1)
            if ny<m+f+.5:raise ValueError('Notes overflow '+s['code'])
            note(sh,m+3,m+f-3,config['project']+' | '+s['code']+' | REV '+config.get('revision','A'),2.7,True)
            note(sh,m+3,m+f-8,s['title'],2.5)
            note(sh,m+3,m+f-13,config['date']+' | '+config.get('author','Autor sin asignar'),2.5)
            note(sh,m+3,m+f-18,'mm | '+config.get('projection','Primer diedro')+' | '+page['format']+' '+page['orientation']+' | '+str(index)+'/'+str(len(config['sheets'])),2.5)
            note(sh,m+3,m+f-23,config.get('status','PRELIMINAR - ACOTADO FUNCIONAL PENDIENTE'),2.5)
            audit['sheets'].append({'code':s['code'],'paper_mm':[sh.Width*10,sh.Height*10],'views':va,'dimensions':sh.DrawingDimensions.GeneralDimensions.Count})
            out.with_suffix('.progress.json').write_text(json.dumps({'terminadas':index,'total':len(config['sheets']),'hoja':s['code']}),encoding='utf-8')
        drawing.Update2(True);drawing.SaveAs(str(out),False)
        if config.get('pdf'):
            pdf=app.ApplicationAddIns.ItemById('{0AC6FD96-2F4D-42CE-8BE0-8AEA580399E4}')
            ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059
            opts=app.TransientObjects.CreateNameValueMap();pdf.HasSaveCopyAsOptions(drawing,ctx,opts)
            for key,value in [('All_Color_AS_Black',0),('Remove_Line_Weights',0),('Vector_Resolution',600),('Sheet_Range',14082)]:
                try:opts.SetValue(key,value)
                except Exception:opts.Add(key,value)
            data=app.TransientObjects.CreateDataMedium();data.FileName=str(Path(config['pdf']).resolve());pdf.SaveCopyAs(drawing,ctx,opts,data)
        out.with_suffix('.audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
        return drawing,audit
    finally:app.SilentOperation=prior
