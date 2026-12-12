def puede_acelerar(precision, tiene_vulkan):
    return tiene_vulkan and precision == 'float32'
