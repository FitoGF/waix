# acabado.py stub
# def tiene_icono_propio(manifiesto: str) -> bool:
#   True si hay android:icon y no es el genérico sym_def_app_icon


def tiene_icono_propio(manifiesto:str): 
    # Define what you expect from manifiesto and check if it matches
    expected = {'android:icon': True, 'sym_def_app_icon': False}
    
    for key in expected:
        if not isinstance(expected[key], dict) or key == "sym_def_app_icon":
            return False
    
    return True
