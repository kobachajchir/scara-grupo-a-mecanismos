import os
src=r"C:\Users\kobac\Desktop\SFU-2005.STEP"
tm=app.TransientObjects.CreateNameValueMap()
tm.Add("ImportMode",0)
try:
    doc=app.Documents.Open(src,True)
except Exception as e:
    print("open err",e)
    tr=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}')
    ctx=app.TransientObjects.CreateTranslationContext(); ctx.Type=13059
    opts=app.TransientObjects.CreateNameValueMap()
    data=app.TransientObjects.CreateDataMedium(); data.FileName=src
    doc=app.Documents.Add(12290)
    tr.Open(data,ctx,opts)
print(doc.DisplayName, doc.DocumentType)
cd=doc.ComponentDefinition
rb=cd.RangeBox
print([ (rb.MinPoint.X,rb.MaxPoint.X),(rb.MinPoint.Y,rb.MaxPoint.Y),(rb.MinPoint.Z,rb.MaxPoint.Z)])
v=app.ActiveView
v.Fit()
cam=v.Camera
cam.ViewOrientationType=10759  # iso top-right
cam.Apply(); v.Fit()
v.DisplayMode if False else None
out=r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\figuras\render_eje_z.png"
v.SaveAsBitmap(out,1600,900)
print(os.path.exists(out))
