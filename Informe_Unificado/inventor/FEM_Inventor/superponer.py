# -*- coding: utf-8 -*-
"""sigma(Pa) = sigma nativa(500 kgf) + sigma del incremento (superposicion.py). Guarda R3_precarga_<Pa>.json."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import precarga as P
z = np.load(sys.argv[1]); C = os.path.join(HERE, 'Respaldo_precarga500')
def guardar(n, o): json.dump(o, open(os.path.join(HERE, n), 'w'), indent=1, default=float)
nat = P.analisis(C); val = P.analisis(C, z['S5'])
v = {'area_traccionada_pct': [nat['area_traccionada_pct'], val['area_traccionada_pct']], 'sz_max': [nat['sz_max'], val['sz_max']], 'compresion_total': [nat['compresion_total'], val['compresion_total']]}
for i in range(1, 7):
    a, b = nat[f'perno_{i}'], val[f'perno_{i}']
    v[f'N{i}'], v[f'V{i}'] = [a['N'], b['N']], [a['V'], b['V']]
for k, (a, b) in v.items(): print('%-22s nativa %.3f  reproduccion %.3f  %+.2f %%' % (k, a, b, 100 * (b / a - 1)))
guardar('R3_validacion_superposicion.json', v)
for pa in (700, 1000, 1300):
    o = P.analisis(C, z['S'] + (pa - 500) * 9.80665 / 1000 * z['S1']); o['Pa'] = float(pa); o['origen'] = 'superposicion'
    guardar('R3_precarga_%d.json' % pa, o)
    print(pa, round(o['area_traccionada_pct'], 2), round(o['sz_max'], 3), round(o['compresion_total']), [(round(o[f'perno_{i}']['N']), round(o[f'perno_{i}']['V'], 1), round(o[f'perno_{i}']['factor_desliz'], 2)) for i in range(1, 7)])
S = z['S'] + 500 * 9.80665 / 1000 * z['S1']
np.savez_compressed(os.path.join(os.environ['TEMP'], 'S1000.npz'), S=S)
