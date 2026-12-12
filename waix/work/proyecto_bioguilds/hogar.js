const companero = {
    nombre: "Bio",
    hambre: 50,
    energia: 50,
    afecto: 50
};

function alimentar() {
    companero.hambre = Math.min(100, companero.hambre + 10);
}

function descansar() {
    companero.energia = Math.min(100, companero.energia + 10);
}

function jugar() {
    companero.afecto = Math.min(100, companero.afecto + 10);
}

function dibujarHogar(ctx) {
    ctx.fillStyle = "#222";
    ctx.fillRect(0, 0, 400, 800);

    ctx.fillStyle = "#fff";
    ctx.font = "20px Arial";
    ctx.textAlign = "center";
    ctx.fillText(companero.nombre, 200, 50);

    const barras = [
        { label: "Hambre", val: companero.hambre, color: "#f00" },
        { label: "Energía", val: companero.energia, color: "#0f0" },
        { label: "Afecto", val: companero.afecto, color: "#00f" }
    ];

    barras.forEach((b, i) => {
        const y = 100 + i * 60;
        ctx.fillStyle = "#fff";
        ctx.textAlign = "left";
        ctx.fillText(b.label, 50, y - 5);
        
        ctx.fillStyle = "#444";
        ctx.fillRect(50, y, 300, 20);
        
        ctx.fillStyle = b.color;
        ctx.fillRect(50, y, 300 * (b.val / 100), 20);
    });

    const botones = [
        { label: "Alimentar", x: 50, y: 300, w: 100, h: 40 },
        { label: "Descansar", x: 150, y: 300, w: 100, h: 40 },
        { label: "Jugar", x: 250, y: 300, w: 100, h: 40 }
    ];

    botones.forEach(b => {
        ctx.fillStyle = "#555";
        ctx.fillRect(b.x, b.y, b.w, b.h);
        ctx.fillStyle = "#fff";
        ctx.textAlign = "center";
        ctx.fillText(b.label, b.x + b.w / 2, b.y + 25);
    });
}

function tocarHogar(x, y) {
    if (x >= 50 && x <= 150 && y >= 300 && y <= 340) {
        alimentar();
    } else if (x >= 150 && x <= 250 && y >= 300 && y <= 340) {
        descansar();
    } else if (x >= 250 && x <= 350 && y >= 300 && y <= 340) {
        jugar();
    }
}
