#!/usr/bin/env python3
"""Waix · escritorio ligero de la pantalla virtual (Xvnc :7) (09/12, botón «🖥️ Pantalla»).
Dibuja directo con Xlib + Xft + cairo (≈3 MB de RAM, sin SDL ni Chromium): fondo, hora y botones
«Abrir chat de Waix (navegador)», «Cerrar navegador» y «Apagar pantalla».
Sin Chromium (gastaba demasiada RAM y salía en blanco).
Sale solo si Xvnc :7 se apaga."""
import ctypes as C, os, signal, socket, subprocess, sys, time
HOME = os.path.expanduser("~")
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
WORK = f"{HOME}/waix/work"
LOG = f"{WORK}/pantalla_escritorio.log"
LIB = f"{PREFIX}/lib/"
os.environ.setdefault("DISPLAY", ":7")
W, H = 720, 1280
VP = C.c_void_p; UL = C.c_ulong

x = C.CDLL(LIB + "libX11.so"); ft = C.CDLL(LIB + "libXft.so"); cro = C.CDLL(LIB + "libcairo.so")
def F(lib, name, res, *args):
    g = getattr(lib, name); g.restype = res; g.argtypes = list(args); return g

XOpenDisplay = F(x, "XOpenDisplay", VP, C.c_char_p)
XDefaultScreen = F(x, "XDefaultScreen", C.c_int, VP)
XRootWindow = F(x, "XRootWindow", UL, VP, C.c_int)
XCreateSimpleWindow = F(x, "XCreateSimpleWindow", UL, VP, UL, C.c_int, C.c_int, C.c_uint, C.c_uint, C.c_uint, UL, UL)
XSelectInput = F(x, "XSelectInput", C.c_int, VP, UL, C.c_long)
XMapWindow = F(x, "XMapWindow", C.c_int, VP, UL)
XDefaultVisual = F(x, "XDefaultVisual", VP, VP, C.c_int)
XDefaultColormap = F(x, "XDefaultColormap", UL, VP, C.c_int)
XPending = F(x, "XPending", C.c_int, VP)
XNextEvent = F(x, "XNextEvent", C.c_int, VP, VP)
XFlush = F(x, "XFlush", C.c_int, VP)
XClearWindow = F(x, "XClearWindow", C.c_int, VP, UL)
XSetWindowBackground = F(x, "XSetWindowBackground", C.c_int, VP, UL, UL)
XftDrawCreate = F(ft, "XftDrawCreate", VP, VP, UL, VP, UL)
XftFontOpenName = F(ft, "XftFontOpenName", VP, VP, C.c_int, C.c_char_p)
XftColorAllocName = F(ft, "XftColorAllocName", C.c_int, VP, VP, UL, C.c_char_p, VP)
XftDrawStringUtf8 = F(ft, "XftDrawStringUtf8", None, VP, VP, VP, C.c_int, C.c_int, C.c_char_p, C.c_int)
XftTextExtentsUtf8 = F(ft, "XftTextExtentsUtf8", None, VP, VP, C.c_char_p, C.c_int, VP)
cairo_xlib_surface_create = F(cro, "cairo_xlib_surface_create", VP, VP, UL, VP, C.c_int, C.c_int)
cairo_create = F(cro, "cairo_create", VP, VP)
cairo_set_source_rgb = F(cro, "cairo_set_source_rgb", None, VP, C.c_double, C.c_double, C.c_double)
cairo_rectangle = F(cro, "cairo_rectangle", None, VP, C.c_double, C.c_double, C.c_double, C.c_double)
cairo_fill = F(cro, "cairo_fill", None, VP)

class XColor(C.Structure):
    _fields_ = [("pixel", UL), ("red", C.c_ushort), ("green", C.c_ushort), ("blue", C.c_ushort), ("alpha", C.c_ushort)]
class XGlyphInfo(C.Structure):
    _fields_ = [("width", C.c_ushort), ("height", C.c_ushort), ("x", C.c_short), ("y", C.c_short),
                ("xOff", C.c_short), ("yOff", C.c_short)]
class XButtonEvent(C.Structure):
    _fields_ = [("type", C.c_int), ("serial", UL), ("send_event", C.c_int), ("display", VP), ("window", UL),
                ("root", UL), ("subwindow", UL), ("time", UL), ("x", C.c_int), ("y", C.c_int),
                ("x_root", C.c_int), ("y_root", C.c_int), ("state", C.c_uint), ("button", C.c_uint),
                ("same_screen", C.c_int)]

BOTONES = [
    {"id": "apagar", "txt": "Apagar pantalla", "y": 600},
]
BW, BH, BX = 600, 110, 60

def log(*a):
    try:
        with open(LOG, "a") as f: f.write(time.strftime("%F %T ") + " ".join(map(str, a)) + "\n")
    except Exception: pass

def xvnc_vivo():
    try:
        s = socket.create_connection(("127.0.0.1", 5907), 1.0); s.close(); return True
    except Exception: return False

class Pantalla:
    def __init__(self):
        self.d = XOpenDisplay(b":7")
        if not self.d: log("no se pudo abrir DISPLAY :7"); sys.exit(1)
        scr = XDefaultScreen(self.d)
        root = XRootWindow(self.d, scr)
        self.w = XCreateSimpleWindow(self.d, root, 0, 0, W, H, 0, 0, 0x0b1220)
        XSelectInput(self.d, self.w, (1 << 15) | (1 << 2))   # ExposureMask | ButtonPressMask
        XMapWindow(self.d, self.w)
        vis = XDefaultVisual(self.d, scr)
        self.cmap = XDefaultColormap(self.d, scr)
        self.draw = XftDrawCreate(self.d, self.w, vis, self.cmap)
        self.csurf = cairo_xlib_surface_create(self.d, self.w, vis, W, H)
        self.cr = cairo_create(self.csurf)
        self.fonts = {}
        self.cols = {}
        self.scr = scr
        self.vis = vis

    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = XftFontOpenName(self.d, self.scr, f"sans-serif:size={size}".encode())
        return self.fonts[size]

    def color(self, nombre):
        if nombre not in self.cols:
            c = XColor()
            XftColorAllocName(self.d, self.vis, self.cmap, nombre.encode(), C.byref(c))
            self.cols[nombre] = c
        return self.cols[nombre]

    def texto(self, txt, cx, cy, size, color="#ffffff"):
        b = txt.encode(); fo = self.font(size)
        gi = XGlyphInfo()
        XftTextExtentsUtf8(self.d, fo, b, len(b), C.byref(gi))
        XftDrawStringUtf8(self.draw, C.byref(self.color(color)), fo, int(cx - gi.xOff / 2), int(cy + gi.y / 2), b, len(b))

    def rect(self, x0, y0, w, h, rgb):
        cairo_set_source_rgb(self.cr, *rgb)
        cairo_rectangle(self.cr, x0, y0, w, h)
        cairo_fill(self.cr)

    def dibujar(self, estado):
        XClearWindow(self.d, self.w)
        self.texto("Pantalla de Waix", W / 2, 200, 40, "#38bdf8")
        self.texto(time.strftime("%H:%M"), W / 2, 330, 70)
        self.texto(time.strftime("%d/%m/%Y"), W / 2, 420, 22, "#cbd5e1")
        for b in BOTONES:
            self.rect(BX, b["y"], BW, BH, (0.18, 0.25, 0.40))
            self.texto(b["txt"], W / 2, b["y"] + BH / 2, 22)
        if estado: self.texto(estado, W / 2, 960, 20, "#b3bccb")
        self.texto("Se apaga sola tras 15 min sin uso", W / 2, 1180, 16, "#80899a")
        XFlush(self.d)

def boton_en(px, py):
    for b in BOTONES:
        if BX <= px <= BX + BW and b["y"] <= py <= b["y"] + BH: return b["id"]
    return None

def main():
    p = Pantalla()
    ev = (C.c_ubyte * 256)()
    estado = ""; ult = ""; t_check = 0
    while True:
        while XPending(p.d) > 0:
            XNextEvent(p.d, ev)
            tipo = C.cast(ev, C.POINTER(C.c_int))[0]
            if tipo == 4:  # ButtonPress
                be = C.cast(ev, C.POINTER(XButtonEvent)).contents
                b = boton_en(be.x, be.y)
                if b == "apagar":
                    subprocess.Popen(["python", f"{HOME}/waix/bin/pantalla_control.py", "off"],
                                     start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return
                ult = ""
            elif tipo == 12:  # Expose
                ult = ""
        if time.time() - t_check > 5:
            t_check = time.time()
            if not xvnc_vivo(): return
        clave = time.strftime("%H:%M") + estado
        if clave != ult:
            p.dibujar(estado); ult = clave
        time.sleep(0.05)

if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: (sys.exit(0)))
    try: main()
    except SystemExit: raise
    except Exception as e:
        log("error", repr(e))
