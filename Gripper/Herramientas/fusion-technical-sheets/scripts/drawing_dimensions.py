"""Associative envelopes from visible drawing segments, including trimmed arcs."""
import math
def add_envelope_dimensions(app,sh,v,axes):
    if not axes:return []
    tg=app.TransientGeometry;points=[];curves=v.DrawingCurves
    for i in range(1,curves.Count+1):
        cr=curves.Item(i)
        for j in range(1,cr.Segments.Count+1):
            seg=cr.Segments.Item(j)
            if not seg.Visible:continue
            for attr in ['StartPoint','EndPoint']:
                pt=getattr(seg,attr)
                if pt is not None:points.append((pt.X,pt.Y,cr,pt))
            typ=seg.GeometryType
            if typ in [5252,5253]:
                geo=seg.Geometry;center=geo.Center;radius=geo.Radius
                for angle,intent_code in [(0,57862),(math.pi/2,57863),(math.pi,57861),(math.pi*1.5,57864)]:
                    if typ==5253:
                        start,sweep=geo.StartAngle,geo.SweepAngle
                        delta=(angle-start)%(2*math.pi) if sweep>=0 else(start-angle)%(2*math.pi)
                        if delta>abs(sweep)+1e-7:continue
                    pt=tg.CreatePoint2d(center.X+math.cos(angle)*radius,center.Y+math.sin(angle)*radius)
                    points.append((pt.X,pt.Y,cr,pt,intent_code))
    result=[];diameter_curves=[]
    for axis in axes:
        idx=0 if axis=='x'else 1
        if not points:raise ValueError('No visible geometry for dimension')
        lo=min(p[idx]for p in points);hi=max(p[idx]for p in points)
        # Prefer linear silhouette/edge endpoints over a closed 3D circle
        # projected as a line; that circle can infer an arc-length dimension.
        priority=lambda p:0 if p[2].CurveType in [5122,5123]else 1
        low=min((p for p in points if abs(p[idx]-lo)<1e-7),key=priority)
        high=min((p for p in points if abs(p[idx]-hi)<1e-7),key=priority);span=high[idx]-low[idx]
        if span<1e-6:continue
        expected=v.Width if axis=='x'else v.Height
        if abs(span-expected)>.01:raise ValueError('Analytical endpoints do not span the visible envelope; use explicit functional dimensions for splines: '+v.Name)
        if low[2]is high[2]and low[2].ProjectedCurveType==5252:
            if any(low[2]is c for c in diameter_curves):continue
            origin=tg.CreatePoint2d(v.Position.X+v.Width/2+.6,v.Position.Y+v.Height/2+.6)
            d=sh.DrawingDimensions.GeneralDimensions.AddDiameter(origin,sh.CreateGeometryIntent(low[2]))
            diameter_curves.append(low[2])
        else:
            i1=sh.CreateGeometryIntent(low[2],low[4]if len(low)>4 else low[3]);i2=sh.CreateGeometryIntent(high[2],high[4]if len(high)>4 else high[3])
            if axis=='x':origin=tg.CreatePoint2d(v.Position.X,min(p[1]for p in points)-.7);typ=60162
            else:origin=tg.CreatePoint2d(min(p[0]for p in points)-.7,v.Position.Y);typ=60163
            d=sh.DrawingDimensions.GeneralDimensions.AddLinear(origin,i1,i2,typ)
        assert abs(d.ModelValue*v.Scale-span)<1e-4,f'ModelValue disagrees: {v.Name} {axis} expected_mm={span/v.Scale*10}, actual_mm={d.ModelValue*10}, scale={v.Scale}'
        result.append({'axis':axis,'model_mm':d.ModelValue*10})
    return result
