def elegir_precision(soporta_16bit: bool) -> str:
    return 'float16' if soporta_16bit else 'float32'
