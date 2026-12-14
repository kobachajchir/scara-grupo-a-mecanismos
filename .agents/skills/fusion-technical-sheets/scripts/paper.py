"""Paper dimensions and content rectangles, in millimetres."""
FORMATS={'A0':(841,1189),'A1':(594,841),'A2':(420,594),'A3':(297,420),'A4':(210,297),'A5':(148,210),'LETTER':(215.9,279.4),'LEGAL':(215.9,355.6)}
def page_config(book,sheet=None):
    p={'format':'A3','orientation':'landscape','margin_mm':10,'footer_mm':30,'notes_mm':22}
    p.update(book.get('page',{}));p.update((sheet or {}).get('page',{}))
    name=p['format'].upper()
    if name=='CUSTOM':w,h=float(p['width_mm']),float(p['height_mm'])
    else:w,h=FORMATS[name]
    if p['orientation'] in ['portrait','vertical']:w,h=min(w,h),max(w,h)
    elif p['orientation'] in ['landscape','horizontal']:w,h=max(w,h),min(w,h)
    else:raise ValueError('orientation must be portrait or landscape')
    m=float(p['margin_mm']);f=float(p['footer_mm']);n=float(p['notes_mm'])
    if min(w,h)<80 or m<3 or f<30 or n<0 or w<=2*m+30 or h<=2*m+f+n+40:raise ValueError('Paper/content too small; footer requires at least 30 mm')
    return dict(p,width=w,height=h,content=(m+7,m+f+n+8,w-2*m-14,h-2*m-f-n-29))
def scale_label(s):return f'{s:g}:1' if s>=1 else f'1:{1/s:g}'
def choose_scale(width,height,box,scales,requested=None,padding=14):
    limit=min((box[2]-padding)/max(width,1e-9),(box[3]-padding)/max(height,1e-9))
    if requested is not None:
        if requested>limit:raise ValueError(f'Requested scale {requested} exceeds usable box: {limit:.3f}')
        return requested
    for s in sorted(scales,reverse=True):
        if s<=limit:return s
    raise ValueError('No readable configured scale fits. Add a sheet or a suitable scale.')
