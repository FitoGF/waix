// Step 2/8: Crea game.js

const canvas = document.getElementById("juego");
let ctx;

function setup() {
    // Obtener el canvas y contexto 2D
    ctx = (document.getElementById('juego')||document.getElementById('gameCanvas')||{getContext:()=>({})}).getContext('2d');
    
    // Ajustar tamaño a la ventana
    window.innerWidth = canvas.width;
    window.innerHeight = canvas.height;
}

// setup(); // mentor: no auto-run

// Variable global escena ('hogar'|'mapa'|'combate')
let escena;

function bucle(t) {
    if (typeof t === 'number') {
        switch (t) {
            case 0:
                // Limpia y dibuja según escena
                dibujarHogar();
                break;
            
            case 1:
            case 2:
                // Limpieza y dibuja según escena
                dibujarMapa(t);
                break;

            default:
                console.log('Invalid t value');
        }
    } else {
        console.log('Invalid t type');
    }

    requestAnimationFrame(bucle);

}

function dibujarHogar() {
    // Código para dibujar en el escenario hogar
}

function dibujarMapa(t) {
    if (t === 0 || t === 1) { // Cambia según la escena
        // Código para dibujar en el escenario mapa
    }
}
