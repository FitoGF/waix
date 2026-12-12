const TILE = 32;
const mapa = [
    [0, 0, 0, 1, 1, 0, 0, 0],
    [0, 2, 0, 1, 1, 0, 2, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 0, 0, 0, 0, 1, 1],
    [1, 1, 0, 2, 2, 0, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 2, 0, 0, 0, 0, 2, 0],
    [0, 0, 0, 1, 1, 0, 0, 0]
];
const jugador = { x: 3, y: 3 };

function dibujarMapa(ctx) {
    for (let y = 0; y < mapa.length; y++) {
        for (let x = 0; x < mapa[y].length; x++) {
            const tile = mapa[y][x];
            if (tile === 0) ctx.fillStyle = '#8B4513';
            else if (tile === 1) ctx.fillStyle = '#333333';
            else if (tile === 2) ctx.fillStyle = '#228B22';
            ctx.fillRect(x * TILE, y * TILE, TILE, TILE);
        }
    }
    ctx.fillStyle = '#FFD700';
    ctx.fillRect(jugador.x * TILE, jugador.y * TILE, TILE, TILE);
}

function moverJugador(dx, dy) {
    const nx = jugador.x + dx;
    const ny = jugador.y + dy;
    if (ny >= 0 && ny < mapa.length && nx >= 0 && nx < mapa[0].length) {
        if (mapa[ny][nx] !== 1) {
            jugador.x = nx;
            jugador.y = ny;
        }
    }
}

addEventListener('touchstart', function(e) {
    e.preventDefault();
    const touch = e.touches[0];
    const canvas = document.getElementById('canvas');
    const rect = canvas.getBoundingClientRect();
    const touchX = touch.clientX - rect.left;
    const touchY = touch.clientY - rect.top;
    
    const playerCenterX = jugador.x * TILE + TILE / 2;
    const playerCenterY = jugador.y * TILE + TILE / 2;
    
    const dx = touchX - playerCenterX;
    const dy = touchY - playerCenterY;
    
    if (Math.abs(dx) > Math.abs(dy)) {
        moverJugador(dx > 0 ? 1 : -1, 0);
    } else {
        moverJugador(0, dy > 0 ? 1 : -1);
    }
});
