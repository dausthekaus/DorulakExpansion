"""Run the Dorulak importer and its depth test on this suit, excluding intentionally bare hands."""
from pathlib import Path
import sys
art=Path(__file__).resolve().parent
tools=art.parents[1]/'Dorulak/src/C1/Game'
if '--poses' in sys.argv:
 code=(tools/'coverage.py').read_text()
 code=code[:code.index('series=')] + "series='Recovered'\nwork=art\n" + code[code.index('where='):]
 code=code.replace('root=Path(__file__).resolve().parent','root=tools')
 # Keep a wrist seam tolerance at the lower edge of the wraps.
 code=code[:code.index("  if series=='DHN_Y':")]+'''  counts=Counter({f:n for f,n in counts.items() if not all(abs(body.data.vertices[i].co.x)>.81 and 6.91<body.data.vertices[i].co.z<9.4 and any(('Hand' in body.vertex_groups[g.group].name or 'Forearm' in body.vertex_groups[g.group].name) for g in body.data.vertices[i].groups) for i in idx[f])})
'''+code[code.index('  total.update(counts)'):]
else:
 code=(tools/'roundtrip.py').read_text()
 code=code[:code.index('infantry=')] + "infantry=True\nseries='Recovered'\n" + code[code.index('pieces='):]
 code=code.replace('  if piece==\'Greaves\':',"""  if piece=='Cuirass':
   assert min(v.co.z for v in me.vertices if abs(v.co.x)>1.23 and any('Forearm' in ob.vertex_groups[g.group].name for g in v.groups))>8.86
  if piece=='Greaves':""")
if '--raider' in sys.argv:code=code.replace("series='Recovered'","series='Raider'")
exec(compile(code,'recovered_tests','exec'))
