function dibujarVineta(ctx, x, y, w, h, texto) {
    ctx.save();
    ctx.strokeStyle = 'black';
    ctx.lineWidth = 4;
    ctx.strokeRect(x, y, w, h);
    
    const fontSize = 16;
    ctx.font = `${fontSize}px Arial`;
    const maxWidth = w - 40;
    const words = texto.split(' ');
    let lines = [];
    let currentLine = '';
    
    for (let word of words) {
        let testLine = currentLine ? currentLine + ' ' + word : word;
        if (ctx.measureText(testLine).width > maxWidth && currentLine) {
            lines.push(currentLine);
            currentLine = word;
        } else {
            currentLine = testLine;
        }
    }
    if (currentLine) lines.push(currentLine);
    
    const lineHeight = fontSize * 1.2;
    const bubbleHeight = lines.length * lineHeight + 20;
    const bubbleWidth = Math.min(maxWidth + 20, w - 20);
    const bubbleX = x + (w - bubbleWidth) / 2;
    const bubbleY = y + 10;
    
    ctx.fillStyle = 'white';
    ctx.beginPath();
    ctx.moveTo(bubbleX + 10, bubbleY);
    ctx.lineTo(bubbleX + bubbleWidth - 10, bubbleY);
    ctx.quadraticCurveTo(bubbleX + bubbleWidth, bubbleY, bubbleX + bubbleWidth, bubbleY + 10);
    ctx.lineTo(bubbleX + bubbleWidth, bubbleY + bubbleHeight - 10);
    ctx.quadraticCurveTo(bubbleX + bubbleWidth, bubbleY + bubbleHeight, bubbleX + bubbleWidth - 10, bubbleY + bubbleHeight);
    ctx.lineTo(bubbleX + 10, bubbleY + bubbleHeight);
    ctx.quadraticCurveTo(bubbleX, bubbleY + bubbleHeight, bubbleX, bubbleY + bubbleHeight - 10);
    ctx.lineTo(bubbleX, bubbleY + 10);
    ctx.quadraticCurveTo(bubbleX, bubbleY, bubbleX + 10, bubbleY);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    
    ctx.fillStyle = 'black';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let i = 0; i < lines.length; i++) {
        ctx.fillText(lines[i], bubbleX + bubbleWidth / 2, bubbleY + 10 + i * lineHeight);
    }
    
    ctx.restore();
}
