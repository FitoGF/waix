function dibujarHUD(ctx, equipo) {
    const ancho = ctx.canvas.width;
    const alto = ctx.canvas.height;
    const margen = 10;
    const altoBarra = 10;
    const anchoBarra = 100;
    const separacion = 25;

    ctx.font = "10px Arial";
    ctx.fillStyle = "#ffffff";

    equipo.forEach((criatura, i) => {
        const y = margen + i * separacion;
        const x = margen;

        // Nombre
        ctx.fillText(criatura.nombre, x, y + 10);

        // Fondo de la barra
        ctx.fillStyle = "#333333";
        ctx.fillRect(x, y + 15, anchoBarra, altoBarra);

        // Cálculo de vida
        const vidaActual = criatura.vida;
        const vidaMax = criatura.vidaMax || 100;
        const proporcion = vidaActual / vidaMax;
        const anchoVida = anchoBarra * proporcion;

        // Color según proporción
        let colorBarra = "#00ff00"; // Verde por defecto
        if (proporcion < 0.25) {
            colorBarra = "#ff0000"; // Rojo
        } else if (proporcion < 0.5) {
            colorBarra = "#ffff00"; // Amarillo
        }

        // Barra de vida
        ctx.fillStyle = colorBarra;
        ctx.fillRect(x, y + 15, anchoVida, altoBarra);
    });
}
