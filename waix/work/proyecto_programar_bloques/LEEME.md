# Programar con bloques
Tu modelo escribe poco (unos 600 bytes). En vez de escribir código largo, armas una lista corta de bloques en JSON y el teléfono la traduce a código correcto.
Bloques: leer(ruta), buscar(texto), reemplazar(viejo, nuevo), insertar_despues(ancla, texto), guardar(ruta).
Ejemplo: [{"b":"leer","ruta":"practica.txt"},{"b":"reemplazar","viejo":"gato","nuevo":"perro"},{"b":"guardar","ruta":"practica.txt"}]
Los bloques son rueditas: cada par bloques→código se guarda en pares.jsonl, y cuando un bloque te sale bien 3 veces seguidas, practicas escribir ese pedazo directo.
