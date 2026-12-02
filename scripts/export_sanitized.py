"""Sanitize a private API/CLI workflow JSON export. Never reads credentials.
Usage: python3 scripts/export_sanitized.py /private/workflows.json /output
No n8n import, activation, network call or automatic Git push.
"""
import argparse,json,re
from pathlib import Path
PATTERNS=[re.compile(p) for p in [r'\b(?:sk_live_|sk_test_|sk-proj-|whsec_|gh[pousr]_)[A-Za-z0-9_-]{20,}',r'\bgithub_pat_[A-Za-z0-9_]{40,}',r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}',r'\b[0-9]{6,12}:[A-Za-z0-9_-]{30,}']]
LITERAL=re.compile(r'''(?i)(?:api[_-]?key|authorization|access[_-]?token|password|secret|x-media-token)\s*['"`]?\s*[:=]\s*(['"`])([^\r\n]*?)\1''')
def literals(value):
 if isinstance(value,dict):return set().union(*(literals(v) for v in value.values()))
 if isinstance(value,list):return set().union(*(literals(v) for v in value))
 if isinstance(value,str):return {m[2] for m in LITERAL.finditer(value) if len(m[2])>12 and '$' not in m[2] and not m[2].startswith('http')}
 return set()
def clean(value,secrets):
 if isinstance(value,dict):
  result={k:clean(v,secrets) for k,v in value.items()}
  for k,v in list(result.items()):
   sensitive=re.search(r'password|secret|access.?token|refresh.?token|api.?key|authorization',k,re.I)
   header=k=='value' and isinstance(result.get('name'),str) and re.search(r'authorization|token|secret|api.?key',result['name'],re.I)
   if (sensitive or header) and isinstance(v,str) and v and not v.startswith('='):result[k]='CONFIGURE_PRIVATELY'
  return result
 if isinstance(value,list):return [clean(v,secrets) for v in value]
 if isinstance(value,str):
  for secret in secrets:value=value.replace(secret,'CONFIGURE_PRIVATELY')
  for pattern in PATTERNS:value=pattern.sub('CONFIGURE_PRIVATELY',value)
  return re.sub(r'([?&](?:access_token|token|api_key|key|secret)=)[^&\s\'"<>]+',r'\1CONFIGURE_PRIVATELY',value,flags=re.I)
 return value
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('private_input',type=Path);parser.add_argument('output',type=Path);args=parser.parse_args();rows=json.loads(args.private_input.read_text());rows=rows.get('data',[]) if isinstance(rows,dict) else rows
 secrets=literals(rows);dest=args.output/'workflows';dest.mkdir(parents=True,exist_ok=True);manifest=[]
 for row in rows:
  assert re.fullmatch('[A-Za-z0-9_-]+',row['id'])
  nodes=[];refs=[]
  for node in row['nodes']:
   if node.get('credentials'):refs.append({'node':node['name'],'types':sorted(node['credentials'])})
   nodes.append(clean({k:v for k,v in node.items() if k not in ['credentials','webhookId']},secrets))
  data={'id':row['id'],'name':row['name'],'active':False,'nodes':nodes,'connections':row['connections'],'settings':row.get('settings',{})}
  (dest/(row['id']+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');manifest.append({'id':row['id'],'name':row['name'],'source_active':bool(row.get('active')),'required_credentials':refs,'node_count':len(nodes)})
 (args.output/'manifest.json').write_text(json.dumps({'workflows':manifest,'imported_workflows_inactive':True},ensure_ascii=False,indent=2)+'\n')
 print(f'{len(rows)} workflows sanitized. Review before Git push; do not commit the private input.')
