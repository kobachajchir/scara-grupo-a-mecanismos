"""Associative envelopes from visible drawing segments, including trimmed arcs."""
import math


def _curve_intent(app, sheet, view, selection):
    """Resolve one visible curve from its sheet projection, in millimeters."""
    def matches(point, xy):
        return math.hypot(point.X * 10 - xy[0], point.Y * 10 - xy[1]) <= 0.02

    if "center_model_mm" in selection:
        model_point = app.TransientGeometry.CreatePoint(*(p/10 for p in selection["center_model_mm"]))
        sheet_point = view.ModelToSheetSpace(model_point)
        selection = dict(selection, center_mm=[sheet_point.X*10, sheet_point.Y*10],
                         radius_mm=selection["diameter_model_mm"] * view.Scale / 2)
    candidates = []
    curves = view.DrawingCurves
    for index in range(1, curves.Count + 1):
        curve = curves.Item(index)
        for segment_index in range(1, curve.Segments.Count + 1):
            segment = curve.Segments.Item(segment_index)
            if not segment.Visible or segment.HiddenLine:
                continue
            if "center_mm" in selection:
                if segment.GeometryType not in (5252, 5253):
                    continue
                geometry = segment.Geometry
                if not matches(geometry.Center, selection["center_mm"]):
                    continue
                if abs(geometry.Radius * 10 - selection["radius_mm"]) > 0.02:
                    continue
                if selection.get("point") == "center" and segment.GeometryType != 5252:
                    continue
                intent = 57860 if selection.get("point") == "center" else None
            else:
                if segment.GeometryType not in (5250, 5251):
                    continue
                start, end = segment.StartPoint, segment.EndPoint
                first, second = selection["ends_mm"]
                if matches(start, first) and matches(end, second):
                    points = (start, end)
                elif matches(end, first) and matches(start, second):
                    points = (end, start)
                else:
                    continue
                intent = points[selection["end"]]
            candidates.append((curve, intent))
            break

    if len(candidates) != 1:
        raise ValueError(f"{view.Name}: expected one visible curve, found {len(candidates)} for {selection}")
    curve, intent = candidates[0]
    if intent is None:
        return sheet.CreateGeometryIntent(curve)
    return sheet.CreateGeometryIntent(curve, intent)


def add_functional_dimensions(app, sheet, view, specs):
    """Create or retrieve native dimensions. Return metadata and text bounds."""
    dimensions = sheet.DrawingDimensions.GeneralDimensions
    linear_types = {"aligned": 60161, "horizontal": 60162, "vertical": 60163}
    retrievable = {}
    if any(spec["kind"] == "parameter" for spec in specs):
        items = dimensions.GetRetrievableDimensions(view)
        for index in range(1, items.Count + 1):
            item = items.Item(index)
            retrievable.setdefault(item.Parameter.Name, []).append(item)

    records, boxes = [], []
    for spec in specs:
        kind = spec["kind"]
        x, y = spec["position_mm"]
        origin = app.TransientGeometry.CreatePoint2d(x / 10, y / 10)
        record = {"id": spec["id"], "kind": kind}
        if kind == "parameter":
            name = spec["name"]
            candidates = retrievable.get(name, [])
            if len(candidates) != 1:
                raise ValueError(f"{view.Name}: expected one retrievable dimension named {name}, found {len(candidates)}")
            selection = app.TransientObjects.CreateObjectCollection()
            selection.Add(candidates[0])
            dimension = dimensions.Retrieve(view, selection).Item(1)
            dimension.Text.Origin = origin
            record["parameter"] = name
            record["model_value_cm_or_rad"] = dimension.ModelValue
        else:
            intents = [_curve_intent(app, sheet, view, selection) for selection in spec["geometry"]]
            if kind in linear_types:
                first, second = intents
                dimension = dimensions.AddLinear(origin, first, second, linear_types[kind])
            elif kind == "diameter":
                (intent,) = intents
                dimension = dimensions.AddDiameter(origin, intent)
            elif kind == "radius":
                (intent,) = intents
                dimension = dimensions.AddRadius(origin, intent)
            else:
                raise ValueError(f"{view.Name}: unsupported dimension kind {kind}")
            record["model_mm"] = dimension.ModelValue * 10
        box = dimension.Text.RangeBox
        boxes.append([box.MinPoint.X * 10, box.MinPoint.Y * 10, box.MaxPoint.X * 10, box.MaxPoint.Y * 10])
        records.append(record)
    return records, boxes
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
