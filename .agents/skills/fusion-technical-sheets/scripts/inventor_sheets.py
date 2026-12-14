"""Run build_document(app, config) inside an Inventor MCP execute_python call.

All configuration distances are mm. Native view geometry and dimensions are
associative; model documents are opened read-only in practice (never saved here).
"""
from pathlib import Path
from xml.sax.saxutils import escape
import json
from paper import page_config,scale_label
from drawing_dimensions import add_envelope_dimensions, add_functional_dimensions


def capture_active_view(app, output, size_px=(2000, 1600), background_rgb=(255, 255, 255)):
    """Export the current Inventor model view without changing its camera."""
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    if output.suffix.lower() != ".png":
        raise ValueError("Use a .png output for Inventor renders")
    output.parent.mkdir(parents=True, exist_ok=True)
    background = app.TransientObjects.CreateColor(*background_rgb)
    width, height = size_px
    app.ActiveView.Camera.SaveAsBitmap(str(output), width, height, background, background)
    return output


def _add_section(app, sheet, parent, spec, position):
    tg = app.TransientGeometry
    if spec.get("section_line_mm"):
        start_mm, end_mm = spec["section_line_mm"]
        start, end = (tg.CreatePoint2d(x / 10, y / 10) for x, y in (start_mm, end_mm))
    else:
        anchor = parent.Position
        if "section_through_mm" in spec:
            model_point = tg.CreatePoint(*(value / 10 for value in spec["section_through_mm"]))
            anchor = parent.ModelToSheetSpace(model_point)
        if spec.get("section_axis", "vertical") == "horizontal":
            half_span = parent.Width / 2 + 0.5
            start = tg.CreatePoint2d(parent.Position.X - half_span, anchor.Y)
            end = tg.CreatePoint2d(parent.Position.X + half_span, anchor.Y)
        else:
            half_span = parent.Height / 2 + 0.5
            start = tg.CreatePoint2d(anchor.X, parent.Position.Y - half_span)
            end = tg.CreatePoint2d(anchor.X, parent.Position.Y + half_span)
    sketch = parent.Sketches.Add()
    sketch.Edit()
    try:
        sketch.SketchLines.AddByTwoPoints(
            sketch.SheetToSketchSpace(start), sketch.SheetToSketchSpace(end)
        )
    finally:
        sketch.ExitEdit()

    args = (
        parent, sketch, position, spec.get("style", 32258),
        spec.get("scale", parent.Scale), True, spec.get("section_name", "A"),
    )
    depth = spec.get("section_depth_mm")
    if depth is None:
        section = sheet.DrawingViews.AddSectionView(*args)
    else:
        section = sheet.DrawingViews.AddSectionView(*args, True, False, depth / 10)
    if spec.get("section_reverse", False):
        section.ReverseDirection()
    if spec.get("section_align", True) is False:
        if section.Aligned:
            section.Aligned = False
        section.Position = position
    return section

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
                    parent = views[spec['section_of']]
                    v = _add_section(app, sh, parent, spec, p2(*spec['position_mm']))
                else:
                    model=app.Documents.Open(str(Path(spec['model']).resolve()),False)
                    opts=app.TransientObjects.CreateNameValueMap()
                    if spec.get('design_view'):
                        opts.Add('DesignViewRepresentation',spec['design_view']);opts.Add('DesignViewAssociative',True)
                    v=sh.DrawingViews.AddBaseView(model,p2(*spec['position_mm']),spec['scale'],10763,spec.get('style',32258),'',camera(spec),opts)
                v.Name=spec.get('section_name','A') if 'section_of'in spec else spec['id'];v.ShowLabel=False
                views[spec['id']]=v;drawing.Update2(True)
                axes = spec.get('dimensions', [])
                dims = add_envelope_dimensions(app, sh, v, axes)
                functional = spec.get('functional_dimensions', [])
                text_boxes = []
                if functional:
                    added, text_boxes = add_functional_dimensions(app, sh, v, functional)
                    dims.extend(added)
                bounds=[(v.Position.X-v.Width/2)*10,(v.Position.Y-v.Height/2)*10,(v.Position.X+v.Width/2)*10,(v.Position.Y+v.Height/2)*10]
                if bounds[0]<m+1 or bounds[2]>W-m-1 or bounds[1]<m+f+n+7 or bounds[3]>H-m-17:
                    raise ValueError(f"View outside content: {s['code']} {spec['id']} {bounds}")
                top_caption = bool(axes or functional)
                reserved=[bounds[0]-(9 if 'y' in axes else 1),bounds[1]-(11 if 'x' in axes else 6),bounds[2]+1,bounds[3]+(9 if top_caption else 1)]
                for left, bottom, right, top in text_boxes:
                    reserved = [min(reserved[0], left), min(reserved[1], bottom),
                                max(reserved[2], right), max(reserved[3], top)]
                label=spec.get('label',spec['id'])+'  '+scale_label(v.Scale)
                label_x, label_y = spec.get(
                    'label_position_mm', [bounds[0], bounds[3]+6 if top_caption else bounds[1]-3]
                )
                caption = note(sh, label_x, label_y, label, 2.5)
                include_caption = bool(functional or 'label_position_mm' in spec)
                if include_caption:
                    box = caption.RangeBox
                    reserved = [min(reserved[0], box.MinPoint.X * 10), min(reserved[1], box.MinPoint.Y * 10),
                                max(reserved[2], box.MaxPoint.X * 10), max(reserved[3], box.MaxPoint.Y * 10)]
                if include_caption and (reserved[0] < m or reserved[1] < m+f+n or
                                         reserved[2] > W-m or reserved[3] > H-m-14):
                    raise ValueError(f"Dimensions outside content: {s['code']} {spec['id']}")
                for previous in va:
                    q=previous['reserved_mm']
                    if min(reserved[2],q[2])>max(reserved[0],q[0]) and min(reserved[3],q[3])>max(reserved[1],q[1]):raise ValueError('Overlapping view/dimension boxes: '+s['code']+' '+spec['id']+' / '+previous['id'])
                view_record = {'id':v.Name,'scale':v.Scale,'bounds_mm':bounds,'reserved_mm':reserved,'dimensions':dims,'section':bool('section_of'in spec)}
                if 'section_of' in spec:
                    for key in ('section_of', 'section_axis', 'section_line_mm', 'section_through_mm',
                                'section_reverse', 'section_depth_mm', 'section_align'):
                        if key in spec:
                            view_record[key] = spec[key]
                else:
                    view_record['model'] = str(Path(spec['model']).resolve())
                va.append(view_record)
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
