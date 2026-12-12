// combate.js
let turno = 'jugador';
let vidaCompanero = 100;
let vidaSalvaje = 100;

function dibujarCombate(ctx) {
    ctx.fillStyle = '#222';
    ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);

    // Compañero
    ctx.fillStyle = '#fff';
    ctx.font = '20px Arial';
    ctx.fillText('Compañero', 20, 50);
    ctx.fillStyle = 'red';
    ctx.fillRect(20, 60, 100, 20);
    ctx.fillStyle = 'green';
    ctx.fillRect(20, 60, vidaCompanero, 20);

    // Salvaje
    ctx.fillStyle = '#fff';
    ctx.fillText('Salvaje', 20, 150);
    ctx.fillStyle = 'red';
    ctx.fillRect(20, 160, 100, 20);
    ctx.fillStyle = 'green';
    ctx.fillRect(20, 160, vidaSalvaje, 20);

    // Botones
    ctx.fillStyle = '#444';
    ctx.fillRect(20, 300, 100, 40);
    ctx.fillStyle = '#fff';
    ctx.fillText('Atacar', 40, 325);

    ctx.fillStyle = '#444';
    ctx.fillRect(20, 360, 100, 40);
    ctx.fillStyle = '#fff';
    ctx.fillText('Capturar', 30, 385);

    ctx.fillStyle = '#444';
    ctx.fillRect(20, 420, 100, 40);
    ctx.fillStyle = '#fff';
    ctx.fillText('Huir', 50, 445);
}

function dibujarCombate(ctx) {
    // Fondo
    ctx.fillStyle = '#222';
    ctx.fillRect(0, 0, 400, 500);

    // Compañero (izquierda abajo)
    dibujarCriatura(ctx, 50, 300, 'companero', vidaCompanero);

    // Salvaje (derecha arriba)
    dibujarCriatura(ctx, 250, 100, 'salvaje', vidaSalvaje);

    // Texto del turno con viñeta
    const textoTurno = (turno === 'jugador') ? 'Tu turno' : 'Turno del salvaje';
    dibujarVineta(ctx, 100, 450, textoTurno);

    // Botones
    ctx.fillStyle = '#444';
    ctx.fillRect(20, 360, 100, 40);
    ctx.fillStyle = '#fff';
    ctx.fillText('Atacar', 30, 385);

    ctx.fillStyle = '#444';
    ctx.fillRect(20, 420, 100, 40);
    ctx.fillStyle = '#fff';
    ctx.fillText('Huir', 50, 445);
}

function atacar() {
    if (turno !== 'jugador') return;
    
    vidaSalvaje -= 20;
    if (vidaSalvaje <= 0) {
        vidaSalvaje = 0;
        terminarCombate();
        return;
    }
    
    turno = 'salvaje';
    setTimeout(() => {
        vidaCompanero -= 15;
        if (vidaCompanero <= 0) {
            vidaCompanero = 0;
            terminarCombate();
            return;
        }
        turno = 'jugador';
    }, 500);
}

function terminarCombate() {
    if (typeof escena !== 'undefined') {
        escena = 'mapa';
    }
}
