// ventana.js
function cargarVentana() {
    fetch('/api/entreno')
        .then(response => response.json())
        .then(data => {
            vHechos = data.hechos;
            vEnCurso = data.en_curso;
            vProximos = data.proximos;

            // Aquí puedes hacer algo con los datos
            console.log('vHechos:', vHechos);
            console.log('vEnCurso:', vEnCurso);
            console.log('vProximos:', vProximos);

        })
        .catch(error => {
            console.error('Error al cargar la información de entreno: ', error);
        });
}

// ventana.js
setInterval(cargarVentana, 5000); // Repite cada 5 segundos
