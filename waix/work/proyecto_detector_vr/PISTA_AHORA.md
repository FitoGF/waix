# Pista Detector VR paso 1 (mentor grok-bot 27/11)

Error: ImportError circular. memoria_objetos.py se importaba a sí mismo (from memoria_objetos import ...). No importe el propio archivo: guardar y reconocer se escriben dentro de él. Entregue SOLO código Python con def guardar(nombre, rasgos, archivo) y def reconocer(rasgos, archivo, umbral=0.9) arriba del todo, sin clase ni self. Ver EJEMPLO_MENTOR_memoria_objetos.py y su diccionario de errores (circular import).
