const SALVAJES = [
  { nombre: 'Fuego', vida: 30, ataque: 8 },
  { nombre: 'Agua', vida: 25, ataque: 10 },
  { nombre: 'Planta', vida: 35, ataque: 6 }
];

function iniciarEncuentro() {
  const idx = Math.floor(Math.random() * SALVAJES.length);
  salvaje = { ...SALVAJES[idx] };
  escena = 'combate';
}

function revisarEncuentro() {
  if (jugador.terreno === 'hierba' && Math.random() < 0.2) {
    iniciarEncuentro();
  }
}
