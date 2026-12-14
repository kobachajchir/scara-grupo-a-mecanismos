"""Format-independent compositor using the original vector/render primitives."""
import copy,math
from paper import page_config,choose_scale,scale_label
def compose_configurable(book,out,helpers):
    cmod=helpers['canvas'];mm=helpers['mm'];text=helpers['text'];rule=helpers['rule'];wrapped=helpers['wrapped'];imagebox=helpers['imagebox'];view=helpers['view']
    accent=book.get('accent','#203f5c')
    sheets=[]
    # BOM continuations are explicit pages, retaining every row and identifier.
    for original in book['sheets']:
        s=copy.deepcopy(original);p=page_config(book,s);x,y,w,h=p['content']
        if s.get('views') and (s.get('bom')or s.get('general_rows')):raise ValueError('Place views and BOM on separate sheets')
        capacity=max(1,int((h-16)/9))
        rows=s.get('bom',s.get('general_rows',[]))
        if len(rows)>capacity and not s.get('views'):
            for start in range(0,len(rows),capacity):
                t=copy.deepcopy(s);t['bom']=rows[start:start+capacity];t.pop('general_rows',None)
                if start:t['title']+=' - continuación';t.pop('render',None);t['kind']='bom'
                sheets.append(t)
        else:sheets.append(s)
    c=cmod.Canvas(str(out),pageCompression=1);c.setTitle(book['project']);c.setAuthor(book.get('author',''))
    for index,s in enumerate(sheets,1):
        p=page_config(book,s);W,H=p['width'],p['height'];m=p['margin_mm'];x,y,w,h=p['content']
        c.setPageSize((W*mm,H*mm));c.setStrokeColorRGB(0,0,0);c.setLineWidth(.25*mm);c.rect(m*mm,m*mm,(W-2*m)*mm,(H-2*m)*mm)
        wrapped(c,s['code']+' / '+s['title'],m+3,H-m-6,W-2*m-6,10,4.5,2)
        wrapped(c,book.get('source','CAD nativo')+' | '+book.get('projection','Primer diedro'),m+3,H-m-17,W-2*m-6,7.2,3.2,1)
        scales=[]
        vertical=H>W
        has_render=bool(s.get('render'));has_left=bool(s.get('views') or s.get('bom') or s.get('general_rows') or s.get('render_cards'))
        if has_render and has_left:
            if vertical:main=(x,y+h*.46+5,w,h*.54-5);renderbox=(x,y,w,h*.46-5)
            else:main=(x,y,w*.49-4,h);renderbox=(x+w*.49+4,y,w*.51-4,h)
        else:main=renderbox=(x,y,w,h)
        if 'panels' in s:
            for panel in s['panels']:
                box=panel['box_mm']
                if box[0]<x or box[1]<y or box[0]+box[2]>x+w or box[1]+box[3]>y+h:raise ValueError('Panel outside content area')
        if s.get('views'):
            count=len(s['views']);cols=2 if count>1 else 1;rows=math.ceil(count/cols);bx,by,bw,bh=main
            boxes=[(bx+(i%cols)*bw/cols+5,by+(rows-1-i//cols)*bh/rows+7,bw/cols-9,bh/rows-17)for i in range(count)]
            factors=[choose_scale(v['bounds'][2]-v['bounds'][0],v['bounds'][3]-v['bounds'][1],b,book.get('scales',[4,2,1,.5,.25,.2,.1,.05]),v.get('scale'))for v,b in zip(s['views'],boxes)]
            common=min(factors)
            for v,b in zip(s['views'],boxes):
                sf=v.get('scale',common);view(c,v,b,sf);scales.append(scale_label(sf))
        rows=s.get('bom',s.get('general_rows',[]))
        if rows:
            bx,by,bw,bh=main;ty=by+bh-7;text(c,bx,ty,'POS. / DESCRIPCIÓN / CANT.',8,True,accent);ty-=8
            for r in rows:
                if ty<by+4:raise ValueError('BOM overflow: split sheets')
                text(c,bx,ty,r['id'],7.2);wrapped(c,r['label'],bx+14,ty,bw-31,7.2,3.1,2);text(c,bx+bw-8,ty,r.get('qty',1),7.2);rule(c,bx,ty-4,bx+bw,ty-4,.1,'#cccccc');ty-=9
        cards=s.get('render_cards',[])
        if cards:
            bx,by,bw,bh=main;cols=2;nr=math.ceil(len(cards)/cols)
            if bh/nr<35:raise ValueError('Too many render cards; add a sheet')
            for i,card in enumerate(cards):
                cx=bx+(i%2)*bw/2;cy=by+(nr-1-i//2)*bh/nr
                wrapped(c,card['code']+' '+card['title'],cx,cy+bh/nr-2,bw/2-4,7.2,3.1,2);imagebox(c,card['render'],cx,cy,bw/2-4,bh/nr-12)
        if has_render:
            ix,iy,iw,ih=imagebox(c,s['render'],*renderbox)
            for i,(label,anchor)in enumerate(s.get('balloons',{}).items()):
                if label in s.get('local_balloons',{}):
                    b=s['local_balloons'][label];tx,ty=b['anchor_mm'];bx,by=b['badge_mm']
                else:
                    tx,ty=ix+anchor[0]*iw,iy+anchor[1]*ih;bx=renderbox[0]+3 if i%2==0 else renderbox[0]+renderbox[2]-3;by=renderbox[1]+renderbox[3]-6-(i//2)*9
                rule(c,bx,by,tx,ty,.12);c.setFillColorRGB(1,1,1);c.circle(bx*mm,by*mm,2.7*mm,fill=1,stroke=1);text(c,bx-1.7,by-.9,str(label),7.2)
        fy=m+p['footer_mm'];rule(c,m,fy,W-m,fy)
        if p['notes_mm']:
            rule(c,m,fy+p['notes_mm'],W-m,fy+p['notes_mm']);ny=fy+p['notes_mm']-4
            allnotes=s.get('notes',[])+([s['mass_note']] if s.get('mass_note') else [])+(['Material: '+s['material']]if s.get('material')else[])
            if s.get('diameters'):allnotes.append('Diámetros geométricos: '+', '.join('Ø '+str(d)for d in s['diameters']))
            for n in allnotes:ny=wrapped(c,n,m+3,ny,W-2*m-6,7.2,3.5,20)
            if ny<fy+1:raise ValueError('Notes overflow; increase notes_mm or split sheet')
        wrapped(c,book['project']+' | '+s['code']+' | REV '+s.get('revision','A'),m+3,fy-5,W-2*m-6,8.5,3.7,1)
        wrapped(c,s['title'],m+3,fy-11,W-2*m-6,8,3.7,1)
        text(c,m+3,fy-17,book['date']+' | '+book.get('author','Autor sin asignar'),7.2)
        text(c,m+3,fy-22,'mm | Escalas: '+', '.join(dict.fromkeys(scales or ['sin escala']))+' | '+p['format']+' '+p['orientation']+' | '+str(index)+'/'+str(len(sheets)),7.2)
        text(c,m+3,fy-27,s.get('status','DOCUMENTACIÓN PRELIMINAR'),7.2,True,accent)
        c.showPage()
    c.save()
