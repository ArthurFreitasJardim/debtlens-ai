import ast, math, re, tokenize, io
from collections import Counter, defaultdict
from pathlib import PurePosixPath
# Corpus didático, sintético e rotulado manualmente; não é benchmark industrial.
TRAIN={
'Implementação':['TODO remove duplicated calculation and simplify code','FIXME temporary workaround hardcoded value','hack duplicated logic refactor later','complex function too many responsibilities','temporary patch replace magic numbers','duplicated validation copied code','gambiarra provisoria remover duplicacao','refatorar codigo complexo'],
'Arquitetura':['TODO remove circular dependency between modules','FIXME decouple service from database','temporary coupling between layers','module depends directly on infrastructure','break dependency cycle separate layers','architecture tightly coupled modules','desacoplar modulo dependencia circular','separar camadas arquitetura'],
'Testes':['TODO add regression tests for discount','FIXME missing unit tests for edge cases','test coverage missing for billing','untested behavior needs characterization tests','add integration tests before migration','missing assertions and test cases','adicionar testes regressao cobertura','comportamento sem teste'],
'Documentação':['TODO document business rule and assumptions','FIXME outdated documentation explain parameters','missing documentation for public API','document legacy behavior and decisions','update readme usage instructions','unclear contract needs documentation','documentar regra negocio contrato','atualizar documentacao'],
'Infraestrutura':['TODO migrate deprecated runtime version','FIXME upgrade unsupported dependency','old deployment pipeline needs automation','replace obsolete library and runtime','outdated server configuration upgrade','manual deployment automate pipeline','atualizar biblioteca obsoleta','automatizar implantacao'],
'Conhecimento':['TODO only one engineer knows this rule','FIXME ask original author about behavior','tribal knowledge undocumented decision owner','business rule known only by specialist','knowledge transfer needed from maintainer','unknown rationale ask team expert','regra conhecida apenas especialista','transferir conhecimento equipe'],
'Não dívida':['TODO add new feature requested by customer','TODO implement export next sprint','TODO create new report for users','planned feature add search filter','add new product capability','future enhancement support new payment option','implementar nova funcionalidade','adicionar relatorio novo']}
def words(s): return re.findall(r'[^\W\d_]+',s.lower())
class Bayes:
 def __init__(self):
  self.count={k:Counter(w for s in v for w in words(s)) for k,v in TRAIN.items()}; self.vocab=set().union(*(set(c) for c in self.count.values()))
 def predict(self,s):
  tokens=[w for w in words(s) if w in self.vocab]; scores={k:sum(math.log((c[w]+1)/(sum(c.values())+len(self.vocab))) for w in tokens) for k,c in self.count.items()}; m=max(scores.values()); p={k:math.exp(v-m) for k,v in scores.items()}; total=sum(p.values()); k=max(p,key=p.get); return k,round(p[k]/total,3),len(tokens)
MODEL=Bayes()
ACTIONS={'Implementação':'Criar testes de caracterização e refatorar em pequenos passos.','Arquitetura':'Mapear contratos e reduzir acoplamento preservando interfaces.','Testes':'Registrar comportamento atual e adicionar testes de regressão.','Documentação':'Documentar contrato, exemplos e decisões com revisão da equipe.','Infraestrutura':'Verificar compatibilidade e planejar atualização incremental com rollback.','Conhecimento':'Validar regras com especialistas e registrar decisões e exemplos.'}
SEVERITY={'Implementação':3,'Arquitetura':4,'Testes':4,'Documentação':2,'Infraestrutura':3,'Conhecimento':3}
def analyze(files, target='', criticality=None):
 criticality=criticality or {}; graph={p:set() for p in files}; findings=[]; errors=[]; trees={}; names=defaultdict(list)
 for p in files:
  path=PurePosixPath(p); name='.'.join(path.with_suffix('').parts); names[name].append(p)
 def add(p,line,kind,evidence,source,confidence=None):
  findings.append(dict(file=p,line=line,category=kind,evidence=evidence,source=source,confidence=confidence,action=ACTIONS.get(kind,'Revisar manualmente a intenção do comentário.')))
 for p,s in files.items():
  try: trees[p]=ast.parse(s)
  except SyntaxError as e: errors.append(f'{p}:{e.lineno}: {e.msg}'); continue
  for t in tokenize.generate_tokens(io.StringIO(s).readline):
   if t.type==tokenize.COMMENT and re.search(r'\b(TODO|FIXME|HACK|XXX)\b',t.string,re.I):
    k,c,n=MODEL.predict(t.string); kind=k if c>=.40 and n>=2 else 'Incerto'; add(p,t.start[0],kind,t.string,'IA • Naive Bayes',c)
  for node in ast.walk(trees[p]):
   if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
    complexity=1+sum(isinstance(x,(ast.If,ast.For,ast.AsyncFor,ast.While,ast.ExceptHandler,ast.IfExp)) for x in ast.walk(node))
    if complexity>=6: add(p,node.lineno,'Implementação',f'{node.name}: complexidade aproximada {complexity} (limiar 6)','AST • regra')
   if isinstance(node,ast.Import): imports=[a.name for a in node.names]
   elif isinstance(node,ast.ImportFrom) and not node.level: imports=[node.module or '']+[f'{node.module}.{a.name}' for a in node.names]
   else: continue
   for name in imports:
    if len(names[name])==1 and names[name][0]!=p: graph[p].add(names[name][0])
 def affected(p):
  seen={p}; stack=[p]
  while stack:
   x=stack.pop()
   for q,deps in graph.items():
    if x in deps and q not in seen: seen.add(q); stack.append(q)
  return sorted(seen-{p})
 for p in graph:
  for q in sorted(graph[p]):
   if q in affected(p): add(p,1,'Arquitetura',f'Ciclo de dependência envolvendo {p} e {q} (linha 1 indica módulo)','Grafo • regra')
 for f in findings:
  p=f['file']; f['affected']=affected(p); c=int(criticality.get(p,3)); c=max(1,min(5,c)); reach=min(5,len(f['affected'])); match=int(bool(target) and (target==p or target in f['affected'])); severity=SEVERITY.get(f['category'],0)
  f.update(criticality=c,reach=reach,target_match=bool(match),severity=severity,score=(4*severity+3*c+2*reach+5*match) if severity else 0)
 return {'findings':sorted(findings,key=lambda f:(-f['score'],f['file'],f['line'])),'graph':{p:sorted(v) for p,v in graph.items()},'errors':errors,'files':len(files)}
