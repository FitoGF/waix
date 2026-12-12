function guardarPartida() {
    // Crear un objeto JSON para guardarse en el local storage
    const partida = {companero: 'Juan', jugador: 'Ana', equipo: 'Pokémon + Sims'};
    
    try {
        // Guarda la partida en localStorage con el formato JSON.stringify()
        localStorage.setItem('bioguilds', JSON.stringify(partida));
        
        console.log(`Partida guardada correctamente.`);
    } catch (error) {
        console.error(`Error al guardar la partida: ${error}`);
    }
}

// Cargar partidas desde local storage
function cargarPartida() {
    try {
        // Lee el objeto JSON guardado en localStorage y lo parsea como JSON.parse()
        const partida = JSON.parse(localStorage.getItem('bioguilds'));
        
        console.log(`Partida cargada correctamente.`);
        
        return partida;
    } catch (error) {
        console.error(`Error al cargar la partida: ${error}`);
    }
}
