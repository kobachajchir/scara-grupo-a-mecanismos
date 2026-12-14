lib=app._oleobj_.GetTypeInfo().GetContainingTypeLib()[0]
for i in range(lib.GetTypeInfoCount()):
    if lib.GetDocumentation(i)[0]=='PointIntentEnum':
        ti=lib.GetTypeInfo(i);ta=ti.GetTypeAttr()
        print('CVARS',ta.cVars)
        for j in range(ta.cVars):
            vd=ti.GetVarDesc(j);print(ti.GetNames(vd[0]),vd)
        break
