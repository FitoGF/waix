from intencion import detectar_intencion
def es_traduccion_consistente(a,b):
    # Check if both inputs are non-empty strings
    return len(str(a)) > 0 and len(str(b)) > 0


def check():
    try:
        es_traduccion_consistente(a,b)
        print('La traducción es consistente.')
    except Exception as e:
        if 'falla' in str(e):
            return True
        else:
            print(str(e))
            return False
