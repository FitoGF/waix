var equipo = [];

function intentarCaptura() {
    let salvaje = null;
    let vida = 0;
    let vidaMax = 100;

    if (typeof estado !== 'undefined' && estado.salvaje) {
        salvaje = estado.salvaje;
        vida = salvaje.vida;
        vidaMax = salvaje.vidaMax;
    } else if (typeof salvaje !== 'undefined' && salvaje) {
        salvaje = salvaje;
        vida = salvaje.vida;
        vidaMax = salvaje.vidaMax;
    }

    if (!salvaje || vidaMax <= 0) return;

    const probabilidad = 1 - (vida / vidaMax);
    const exito = Math.random() < probabilidad;

    if (exito) {
        equipo.push(salvaje);
        if (typeof guardarPartida === 'function') {
            guardarPartida();
        }
        if (typeof escena !== 'undefined') {
            escena = 'mapa';
        }
    } else {
        if (typeof turno !== 'undefined' && typeof turno === 'function') {
            turno();
        } else if (typeof turno !== 'undefined' && typeof turno !== 'function' && typeof estado !== 'undefined' && estado.turno === 'salvaje') {
            // Lógica de ataque del salvaje si turno es un estado
            if (typeof atacarSalvaje === 'function') {
                atacarSalvaje();
            }
        }
    }
}
