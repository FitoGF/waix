import importlib.util
spec=importlib.util.spec_from_file_location('maximo','maximo.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ok=m.maximo([1,9,3])==9 and m.maximo([-2,-8])==-2 and m.maximo([]) is None
print('OK' if ok else 'FALLA')
