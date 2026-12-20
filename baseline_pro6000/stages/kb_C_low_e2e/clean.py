import ast
def clean(src):
 t=ast.parse(src)
 used={n.id for n in ast.walk(t) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
 lines=src.splitlines(True)
 for n in t.body:
  if isinstance(n,(ast.Import,ast.ImportFrom)) and all((s.asname or s.name.split('.')[0]) not in used and s.name!='*' for s in n.names) and getattr(n,'module',None)!='__future__':
   lines[n.lineno-1:n.end_lineno]=['']*(n.end_lineno-n.lineno+1)
 return ''.join(lines)
if __name__=='__main__':
 from pathlib import Path
 p=Path('kernel.py')
 p.write_text(clean(p.read_text()))
