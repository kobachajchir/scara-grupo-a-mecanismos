exec(compile(open(__file__.replace('cad_17_parametros_publicados.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
silent=app.SilentOperation
app.SilentOperation=True
try:
    for path in OUT.glob('*.ipt'):
        d=app.Documents.Open(str(path),False)
        for name in ['arco_contacto','L_brazo','L0_resorte']:
            unit='deg' if name=='arco_contacto' else 'mm'
            d.ComponentDefinition.Parameters.Item(name).Expression=str(P[name])+' '+unit
        d.Save();d.Close(True)
    main=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
    main.Activate()
    main.Update2(True)
    main.Save2(True)
    print('PARAMETROS_PUBLICADOS',P['arco_contacto'],P['L_brazo'],P['L0_resorte'])
finally:app.SilentOperation=silent
