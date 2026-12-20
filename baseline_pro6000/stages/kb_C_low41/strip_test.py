def impl(src):
 src=src.split('# BEGIN_SELF_TEST')[0]
 tree=ast.parse(src)
 lines=src.splitlines(True)
 for n in tree.body:
  if (isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in ['Model','test_kernel','run_tests','get_inputs','get_init_inputs','main']) or (isinstance(n,ast.If) and '__name__' in ast.unparse(n.test)):
   for i in range(min([n.lineno]+[x.lineno for x in getattr(n,'decorator_list',[])])-1,n.end_lineno):lines[i]=''
 code=''.join(lines)
 assert 'def kernel_function' in code and '@triton.jit' in code
 return code
