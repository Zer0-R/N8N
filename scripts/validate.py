"""Offline structural validation; does not execute or import a workflow."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'manifest.json').read_text());count=0
patterns=[r'\b(?:sk_live_|sk_test_|sk-proj-|whsec_|gh[pousr]_)[A-Za-z0-9_-]{20,}',r'\bgithub_pat_[A-Za-z0-9_]{40,}',r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}',r'\b[0-9]{6,12}:[A-Za-z0-9_-]{30,}']
for entry in manifest['workflows']:
 raw=(root/'workflows'/(entry['id']+'.json')).read_text();data=json.loads(raw)
 assert data['active'] is False
 assert not any(key in data for key in ['pinData','staticData','shared','credentials'])
 assert not any('credentials' in node or 'webhookId' in node for node in data['nodes'])
 assert not any(re.search(pat,raw) for pat in patterns),'Possible secret; inspect privately'
 names={node['name'] for node in data['nodes']}
 for source,ports in data['connections'].items():
  assert source in names
  for outputs in ports.values():
   for edges in outputs or []:
    for edge in edges or []:assert edge['node'] in names
 count+=len(names)
print(f'Validated {len(manifest["workflows"])} workflows / {count} nodes. No import or execution.')
