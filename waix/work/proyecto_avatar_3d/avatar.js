// paso 2: complete lo que falta (codigo real, no plan)
function crearAvatar() {
  const escena = new THREE.Scene();
  const camara = new THREE.PerspectiveCamera(50, 1, 0.1, 100);
  // TODO: crear el render con canvas #avatar y antialias
  // TODO: luz hemisferio + luz direccional; agregarlas a la escena

  const grupo = new THREE.Group();
  const piel = new THREE.MeshStandardMaterial({ color: 0xe0b090 });

  // TODO: cabeza (esfera), torso (cilindro o capsula), cuello, brazos, pelo
  // TODO: dos ojos (blanco + pupila) en un arreglo
  // TODO: cejas; boca achatada con scale 1 / 0.2 / 0.5 y nombre boca

  escena.add(grupo);
  // TODO: devolver objeto con escena, camara, render, grupo, cabeza, torso, ojos, boca
}
