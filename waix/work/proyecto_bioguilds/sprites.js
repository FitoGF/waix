function dibujarCriatura(ctx, tipo, x, y, tam) {
    let color;
    if (tipo === 'fuego') {
        color = '#ff4500';
    } else if (tipo === 'agua') {
        color = '#1e90ff';
    } else if (tipo === 'planta') {
        color = '#32cd32';
    } else {
        color = '#808080';
    }

    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, tam, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(x - tam * 0.3, y - tam * 0.2, tam * 0.15, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(x + tam * 0.3, y - tam * 0.2, tam * 0.15, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#000000';
    ctx.beginPath();
    ctx.arc(x - tam * 0.3, y - tam * 0.2, tam * 0.07, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(x + tam * 0.3, y - tam * 0.2, tam * 0.07, 0, Math.PI * 2);
    ctx.fill();
}
