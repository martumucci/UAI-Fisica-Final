"""Video esquemático de la operación, animado con los estados de la simulación.

Se ejecuta con `python -m src.video`. La animación se arma con matplotlib.animation
y se exporta en dos formatos: MP4, que requiere ffmpeg, y GIF, que no lo necesita.

Las posiciones, las velocidades y las energías que se muestran son las simuladas. Las
distancias están a escala; la cápsula y el vehículo se dibujan más grandes para que
se vean.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation, PillowWriter
from matplotlib.patches import Circle, Polygon

from src.parameters import H, L, PROJECT_DIR, RESULTS_DIR
from src.plots import BLUE, LIGHT_BLUE, SLATE, TERRACOTTA
from src.simulation import run_operation

OUTPUT = RESULTS_DIR / "video" / "operacion_impacto_controlado"  # sin extensión
WIDTH, HEIGHT = 1920, 1080  # tamaño en píxeles con 100 dpi
MP4_FPS, MP4_DPI = 30, 100
GIF_FPS, GIF_DPI = 10, 40  # 768 x 432 píxeles, para que el archivo no sea pesado
SKY, GROUND, GROUND_LINE = "#f8fafd", "#efe3dc", "#b9a397"

plt.rcParams.update({
    "font.family": "Arial",
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic",
    "mathtext.bf": "Arial:bold",
    "mathtext.cal": "Arial",
})

# --- Simulación ---
OPERATION = run_operation()
LAUNCH, ASCENT = OPERATION.launch, OPERATION.ascent
FLIGHT, BRAKING = OPERATION.flight, OPERATION.braking
BEFORE, AFTER = OPERATION.collision.iloc[0], OPERATION.collision.iloc[1]

LAUNCH_TIME = LAUNCH["time_s"].iloc[-1]
FLIGHT_TIME = FLIGHT["time_s"].iloc[-1]
DISTANCE = FLIGHT["x_m"].iloc[-1]
HIGHEST = FLIGHT.loc[FLIGHT["y_m"].idxmax()]
BRAKING_TIME = BRAKING["time_s"].iloc[-1]
BRAKING_DISTANCE = BRAKING["position_m"].iloc[-1]
COMMON_VELOCITY = BRAKING["velocity_m_s"].iloc[0]


def at(table, key, column, value):
    """Valor de una columna interpolado en los estados simulados."""
    return float(np.interp(value, table[key].to_numpy(), table[column].to_numpy()))


# --- Geometría [m] ---
# x = 0 es la vertical del despegue. La consigna no da la forma de la rampa: el arco
# de circunferencia (tangente a la pista y a 45° en la salida) es solo ilustrativo.
RAMP_RADIUS = H / (1 - np.cos(np.pi / 4))
RAMP_FOOT = -RAMP_RADIUS * np.sin(np.pi / 4)
TRACK_START = RAMP_FOOT - L
CANYON = np.array([[62, 0], [70, -9], [80, -14], [88, -33], [104, -41], [128, -55], [165, -60],
                   [196, -57], [222, -44], [240, -38], [252, -17], [264, -11], [272, 0]])
# Se multiplican por el tamaño que fija cada cámara
CAPSULE_LENGTH, CAPSULE_HEIGHT, BED_HEIGHT = 2.4, 1.1, 1.1

# Cámaras: centro (x, y), ancho visible y tamaño de la cápsula y el vehículo
GENERAL_VIEW = (205, 66, 590, 3.0)
TRACK_VIEW = (-31, 8.4, 70, 2.0)
RAMP_VIEW = (-4.2, 3.35, 24, 0.8)
FLIGHT_VIEW = (230, 85, 540, 3.2)
IMPACT_VIEW = (DISTANCE + 0.1, 2.15, 16, 0.7)
BRAKING_VIEW = (DISTANCE + 0.9, 1.36, 11, 0.7)

# --- Guion [s] ---
# STAGE_n es el comienzo de cada escena. Dentro de ella, el movimiento empieza en _AT y
# dura _LENGTH segundos de video, que solo en el vuelo coinciden con el tiempo real.
STAGE_1 = 8.0
LAUNCH_AT, LAUNCH_LENGTH = STAGE_1 + 3.4, 5.4
STAGE_2 = LAUNCH_AT + LAUNCH_LENGTH + 4.2
ASCENT_AT, ASCENT_LENGTH = STAGE_2 + 1.0, 6.0
STAGE_3 = ASCENT_AT + ASCENT_LENGTH + 4.2
FLIGHT_AT, FLIGHT_LENGTH = STAGE_3 + 0.6, FLIGHT_TIME
STAGE_4_1 = FLIGHT_AT + FLIGHT_LENGTH + 4.2
FALL_AT, FALL_LENGTH = STAGE_4_1 + 1.0, 1.8
FALL_TIME = 0.15  # tramo final del vuelo que se repite antes del choque
IMPACT_AT = FALL_AT + FALL_LENGTH
STAGE_4_2 = IMPACT_AT + 8.0
BRAKING_AT, BRAKING_LENGTH = STAGE_4_2 + 1.6, 5.2
CLOSING = BRAKING_AT + BRAKING_LENGTH + 5.0
END = CLOSING + 3.0
ZOOM = 1.6  # duración del zoom entre escenas


def ease(t, start, length):
    """Avance suave de 0 a 1 entre start y start + length."""
    u = np.clip((t - start) / length, 0, 1)
    return u * u * (3 - 2 * u)


def window(t, start, stop, fade=0.5):
    """Opacidad de un elemento visible entre start y stop."""
    return float(min(ease(t, start, fade), 1 - ease(t, stop - fade, fade)))


def blend(a, b, u):
    """Zoom de velocidad aparente constante entre dos cámaras."""
    width = a[2]**(1 - u) * b[2]**u
    f = (width - a[2]) / (b[2] - a[2])
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, width, a[3] + (b[3] - a[3]) * f)


def camera(t):
    """Cámara del instante t: fija en cada escena y con zoom entre ellas."""
    if t >= CLOSING - 2.2:
        return blend(BRAKING_VIEW, GENERAL_VIEW, ease(t, CLOSING - 2.2, 2.2))
    if t >= STAGE_4_2 - ZOOM:
        return blend(IMPACT_VIEW, BRAKING_VIEW, ease(t, STAGE_4_2 - ZOOM, ZOOM))
    if t >= STAGE_4_1:
        return IMPACT_VIEW
    for start, a, b in [(STAGE_3, RAMP_VIEW, FLIGHT_VIEW), (STAGE_2, TRACK_VIEW, RAMP_VIEW),
                        (STAGE_1, GENERAL_VIEW, TRACK_VIEW)]:
        if t >= start - ZOOM:
            return blend(a, b, ease(t, start - ZOOM, ZOOM))
    return GENERAL_VIEW


# --- Dibujo ---
def num(value, decimals=3):
    """Número redondeado, con coma decimal."""
    return f"{value:.{decimals}f}".replace(".", ",").replace("-", "−")


def kj(value):
    """Energía en joules expresada en kilojoules."""
    return f"{num(value / 1000, 2)} kJ"


class Frame:
    """Un fotograma: convierte metros a píxeles y dibuja sobre un único eje."""

    def __init__(self, fig, t):
        self.t = t
        self.cx, self.cy, self.width, self.size = camera(t)
        self.scale = WIDTH / self.width
        fig.clear()
        self.ax = fig.add_axes((0, 0, 1, 1))
        self.ax.set(xlim=(0, WIDTH), ylim=(0, HEIGHT))
        self.ax.axis("off")

    def to_pixels(self, x, y):
        """Convierte metros en píxeles."""
        return (np.asarray(x) - self.cx) * self.scale + WIDTH / 2, (
            np.asarray(y) - self.cy) * self.scale + HEIGHT / 2

    def shape(self, points, color, z=2, **kw):
        """Polígono relleno, con los vértices en metros."""
        points = np.asarray(points, float)
        self.ax.add_patch(
            Polygon(np.column_stack(self.to_pixels(points[:, 0], points[:, 1])),
                    facecolor=color,
                    zorder=z,
                    **kw))

    def line(self, x, y, color, width, z=3, **kw):
        """Línea con los puntos en metros y el grosor en píxeles."""
        self.ax.plot(*self.to_pixels(x, y), color=color, lw=width * 0.72, zorder=z, **kw)

    def text(self, x, y, text, size=30, color=SLATE, alpha=1.0, ha="left", **kw):
        """Texto ubicado en píxeles."""
        if alpha > 0.01:
            self.ax.text(x,
                         y,
                         text,
                         fontsize=size * 0.72,
                         color=color,
                         alpha=alpha,
                         ha=ha,
                         va=kw.pop("va", "center"),
                         zorder=20,
                         **kw)

    def arrow(self, start, delta, color, label=None, alpha=1.0, offset=(0, 0), width=6):
        """Flecha desde un punto en metros; delta y offset están en píxeles."""
        if alpha <= 0.01 or np.hypot(*delta) < 8:
            return
        x, y = self.to_pixels(*start)
        self.ax.annotate("", (x + delta[0], y + delta[1]), (x, y),
                         zorder=12,
                         annotation_clip=False,
                         arrowprops=dict(arrowstyle="-|>",
                                         color=color,
                                         lw=width * 0.72,
                                         alpha=alpha,
                                         mutation_scale=26,
                                         shrinkA=0,
                                         shrinkB=0))
        if label:
            self.text(x + delta[0] + offset[0],
                      y + delta[1] + offset[1],
                      label,
                      38,
                      color,
                      alpha,
                      ha="center")

    def dimension(self, x0, x1, y, label, alpha, vertical=False, size=30):
        """Cota entre dos puntos (horizontal a la altura y, o vertical en la abscisa y)."""
        if alpha <= 0.01:
            return
        a, b = (self.to_pixels(y, x0),
                self.to_pixels(y, x1)) if vertical else (self.to_pixels(x0, y),
                                                         self.to_pixels(x1, y))
        self.ax.annotate("",
                         b,
                         a,
                         zorder=11,
                         annotation_clip=False,
                         arrowprops=dict(arrowstyle="<|-|>",
                                         color=SLATE,
                                         lw=1.6,
                                         alpha=alpha,
                                         mutation_scale=15,
                                         shrinkA=0,
                                         shrinkB=0))
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if vertical:
            self.text(mx + 16, my, label, size, alpha=alpha)
        else:
            self.text(mx, my - 26, label, size, alpha=alpha, ha="center")

    # --- Objetos ---
    def scenery(self):
        """Suelo, cañadón, pista y rampa."""
        left, right, bottom = self.cx - self.width, self.cx + self.width, self.cy - self.width
        self.shape([(left, 0), *CANYON, (right, 0), (right, bottom), (left, bottom)], GROUND, 1)
        self.line([left, *CANYON[:, 0], right], [0, *CANYON[:, 1], 0], GROUND_LINE, 3, 2)
        phi = np.linspace(0, np.pi / 4, 60)
        x, y = RAMP_FOOT + RAMP_RADIUS * np.sin(phi), RAMP_RADIUS * (1 - np.cos(phi))
        self.shape([*zip(x, y), (0, 0)], "#dfe9f5", 2)
        self.line([0, 0], [0, H], LIGHT_BLUE, 3, 3)
        self.line([TRACK_START - 0.06 * L, RAMP_FOOT], [0, 0], BLUE, 8, 4, solid_capstyle="butt")
        self.line(x, y, BLUE, 8, 4, solid_capstyle="round")

    def capsule(self, x, y, angle=0.0):
        """Cápsula centrada en (x, y) e inclinada `angle` radianes."""
        a, b = CAPSULE_LENGTH * self.size / 2, CAPSULE_HEIGHT * self.size / 2
        nose = 0.55 * self.size
        body = np.array([(-a, -b), (a - nose, -b), (a, -0.3 * b), (a, 0.3 * b), (a - nose, b),
                         (-a, b)])
        c, s = np.cos(angle), np.sin(angle)
        points = body @ np.array([[c, s], [-s, c]]) + (x, y)
        self.shape(points, BLUE, 8, edgecolor="white", lw=1.5, joinstyle="round")

    def vehicle(self, x):
        """Vehículo con el centro de la plataforma en la abscisa x."""
        s, x0 = self.size, x + 0.55 * self.size

        def box(a, b, c, d, color, z):
            self.shape([(x0 + a * s, b * s), (x0 + c * s, b * s), (x0 + c * s, d * s),
                        (x0 + a * s, d * s)], color, z)

        box(-2.8, 0.5, 3.4, 0.8, SLATE, 6)
        box(-2.8, 0.8, 1.7, BED_HEIGHT, TERRACOTTA, 6)
        self.shape([(x0 + a * s, b * s)
                    for a, b in [(1.75, 0.5), (3.4, 0.5), (3.4, 1.45), (2.95, 2.4), (1.75, 2.4)]],
                   TERRACOTTA, 6)
        self.shape([(x0 + a * s, b * s)
                    for a, b in [(2.25, 1.45), (3.15, 1.45), (2.8, 2.15), (2.25, 2.15)]], "#f4e3dc",
                   7)
        for wheel in (-2.1, -1.15, 2.65):
            for radius, color, z in [(0.42, SLATE, 7), (0.17, "#cfd6df", 8)]:
                self.ax.add_patch(
                    Circle(self.to_pixels(x0 + wheel * s, 0.42 * s),
                           radius * s * self.scale,
                           facecolor=color,
                           zorder=z))

    def flight_center(self, x, y, tau):
        """Centro dibujado de la cápsula: pasa de apoyarse en la rampa a la plataforma."""
        u, b = tau / FLIGHT_TIME, CAPSULE_HEIGHT * self.size / 2
        q = np.sqrt(0.5) * b
        return x - (1 - u) * q, y + (1 - u) * q + u * (BED_HEIGHT * self.size + b)

    def trajectory(self, until=FLIGHT_TIME, alpha=1.0, **kw):
        """Trayectoria simulada desde el despegue hasta el instante `until`."""
        rows = FLIGHT.iloc[np.linspace(0, len(FLIGHT) - 1, 700).astype(int)]
        rows = rows[rows["time_s"] <= until + 1e-9]
        x, y = self.flight_center(rows["x_m"].to_numpy(), rows["y_m"].to_numpy(),
                                  rows["time_s"].to_numpy())
        self.line(x, y, kw.pop("color", LIGHT_BLUE), kw.pop("width", 4), 3, alpha=alpha, **kw)

    # --- Textos ---
    def header(self, number, name, start, stop):
        """Número y nombre de la etapa."""
        alpha = window(self.t, start, stop)
        self.text(90, 985, f"Etapa {number}", 46, BLUE, alpha, weight="bold")
        self.text(90, 930, name, 38, SLATE, alpha)

    def caption(self, text, start, stop, size=34):
        """Frase al pie de la imagen."""
        self.text(WIDTH / 2, 62, text, size, SLATE, window(self.t, start, stop), ha="center")

    def readout(self, x, y, rows, step=66, size=46):
        """Filas (símbolo, valor, opacidad[, destacado]) alineadas en el signo igual."""
        for i, (symbol, value, alpha, *strong) in enumerate(rows):
            color = BLUE if strong and strong[0] else SLATE
            self.text(x, y - i * step, symbol, size, color, alpha, ha="right")
            self.text(x + 14, y - i * step, f"=  {value}", size, color, alpha)

    def bar(self, x, y, width, fraction, color, alpha, height=26):
        """Barra horizontal completa hasta `fraction`."""
        for w, c in [(width, "#e6ebf2"), (width * fraction, color)]:
            if w > 0.5 and alpha > 0.01:
                self.ax.add_patch(
                    Polygon([(x, y - height / 2), (x + w, y - height / 2), (x + w, y + height / 2),
                             (x, y + height / 2)],
                            facecolor=c,
                            alpha=alpha,
                            zorder=15))

    def energies(self, x, y, kinetic, potential, alpha, width=430):
        """Barras de energía cinética, potencial gravitatoria y mecánica total."""
        total = ASCENT["mechanical_energy_j"].iloc[0]
        for i, (label, value, color) in enumerate([
            ("$E_c$", kinetic, BLUE),
            ("$E_{pg}$", potential, TERRACOTTA),
            ("$EMT$", kinetic + potential, SLATE),
        ]):
            row = y - 58 * i
            self.text(x - 20, row, label, 36, color, alpha, ha="right")
            self.bar(x, row, width, min(value / total, 1), color, alpha)
            self.text(x + width + 20, row, kj(value), 34, SLATE, alpha)

    def veil(self, alpha):
        """Velo blanco para los fundidos."""
        if alpha > 0.003:
            self.ax.add_patch(
                Polygon([(0, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT)],
                        facecolor="white",
                        alpha=float(alpha),
                        zorder=50))


# --- Escenas ---
def scene_overview(frame):
    """Vista general del sistema."""
    t = frame.t
    alpha = window(t, 0.6, STAGE_1 - ZOOM + 0.3)
    frame.text(WIDTH / 2,
               930,
               "Operación Impacto Controlado",
               76,
               SLATE,
               alpha,
               ha="center",
               weight="bold")
    alpha = window(t, 2.0, STAGE_1 - ZOOM + 0.3)
    for x, y, text in [((TRACK_START + RAMP_FOOT) / 2 - 4, -13, "Pista"), (-14, 19, "Rampa"),
                       (CANYON[:, 0].mean() - 6, -75, "Cañadón"), (DISTANCE, -13, "Vehículo")]:
        px, py = frame.to_pixels(x, y)
        frame.text(px, py, text, 30, SLATE, alpha, ha="center")
    frame.trajectory(alpha=0.9 * (1 - ease(t, STAGE_1 - ZOOM, 0.8)), linestyle=(0, (4, 3)), width=3)


def scene_launch(frame):
    """Etapa 1: fuerzas y aceleración sobre la pista."""
    t, stop = frame.t, STAGE_2 - ZOOM + 0.2
    tau = LAUNCH_TIME * np.clip((t - LAUNCH_AT) / LAUNCH_LENGTH, 0, 1)
    x, v = TRACK_START + at(LAUNCH, "time_s", "position_m", tau), at(LAUNCH, "time_s",
                                                                     "velocity_m_s", tau)
    frame.header("1", "Lanzamiento", STAGE_1 - 0.2, stop)
    frame.caption("Con una fuerza neta constante, la velocidad aumenta de manera uniforme.",
                  LAUNCH_AT - 0.3, stop)
    frame.dimension(TRACK_START, RAMP_FOOT, -5.5, f"$L$ = {L:g} m", window(t, STAGE_1, stop))

    # Posiciones a intervalos iguales de tiempo: se separan porque la cápsula acelera
    marks = window(t, LAUNCH_AT, stop)
    for mark in np.arange(0, LAUNCH_TIME, 0.15):
        if mark <= tau and t > LAUNCH_AT - 0.1:
            px, py = frame.to_pixels(TRACK_START + at(LAUNCH, "time_s", "position_m", mark), -1.1)
            frame.ax.plot(px, py, "o", ms=9, color=TERRACOTTA, alpha=marks, zorder=5)

    # Al final de la pista se apaga la propulsión
    off = 1 - ease(t, LAUNCH_AT + LAUNCH_LENGTH, 0.3)
    a, b = CAPSULE_LENGTH * frame.size / 2, CAPSULE_HEIGHT * frame.size
    for i, (start, delta, color, label, offset) in enumerate([
        ((x + a, b / 2), (200, 0), BLUE, "$F$", (28, 0)),
        ((x - a, b / 2), (-75, 0), TERRACOTTA, "$F_r$", (-32, 0)),
        ((x, b), (0, 120), SLATE, "$N$", (30, -8)),
        ((x, -0.1), (0, -120), SLATE, "$P$", (30, 8)),
    ]):
        frame.arrow(start, delta, color, label, ease(t, STAGE_1 + 0.5 + 0.5 * i, 0.4) * off, offset)
    frame.capsule(x, b / 2)

    done = t >= LAUNCH_AT + LAUNCH_LENGTH
    shown = window(t, LAUNCH_AT - 0.5, stop)
    frame.readout(1330, 820, [
        ("$a$", f"{num(LAUNCH['acceleration_m_s2'].iloc[0])} m/s²", window(t, STAGE_1 + 2.5, stop)),
        ("$t_1$" if done else "$t$", f"{num(tau)} s", shown, done),
        ("$v_A$" if done else "$v$", f"{num(v)} m/s", shown, done),
    ])


def scene_ascent(frame):
    """Etapa 2: conversión de energía cinética en potencial gravitatoria."""
    t, stop = frame.t, STAGE_3 - ZOOM + 0.2
    phi = np.pi / 4 * np.clip((t - ASCENT_AT) / ASCENT_LENGTH, 0, 1)
    b = CAPSULE_HEIGHT * frame.size / 2
    x, height = RAMP_FOOT + RAMP_RADIUS * np.sin(phi), RAMP_RADIUS * (1 - np.cos(phi))
    frame.capsule(x - b * np.sin(phi), height + b * np.cos(phi), phi)
    frame.header("2", "Ascenso", STAGE_2 - 0.2, stop)
    alpha = window(t, STAGE_2, stop)
    frame.energies(230, 800, at(ASCENT, "height_m", "kinetic_energy_j", height),
                   at(ASCENT, "height_m", "potential_energy_j", height), alpha)
    frame.dimension(0, H, 0.7, f"$h$ = {num(H, 1)} m", alpha, vertical=True, size=32)
    done = t >= ASCENT_AT + ASCENT_LENGTH
    frame.readout(1440, 800, [
        ("$y$", f"{num(height)} m", alpha),
        ("$v_B$" if done else "$v$", f"{num(at(ASCENT, 'height_m', 'velocity_m_s', height))} m/s",
         alpha, done),
    ])
    frame.caption(
        "Durante el ascenso, parte de la energía cinética se transforma en "
        "potencial gravitatoria.", STAGE_2 + 0.3, stop)


def scene_flight(frame):
    """Etapa 3: tiro oblicuo, en tiempo real."""
    t, stop = frame.t, STAGE_4_1
    tau = float(np.clip(t - FLIGHT_AT, 0, FLIGHT_TIME))

    def value(column):
        return at(FLIGHT, "time_s", column, tau)

    x, y, vx, vy = value("x_m"), value("y_m"), value("vx_m_s"), value("vy_m_s")
    cx, cy = frame.flight_center(x, y, tau)
    flying, landed = t >= FLIGHT_AT, t >= FLIGHT_AT + FLIGHT_LENGTH
    frame.header("3", "Vuelo", STAGE_3 - 0.2, stop)
    if flying:
        frame.trajectory(tau, color=BLUE, width=4, alpha=0.55)
    arrows = window(t, STAGE_3, FLIGHT_AT + FLIGHT_LENGTH + 0.1, 0.4)
    frame.arrow((cx, cy), (3.0 * vx, 0), BLUE, "$v_x$", arrows, (32, 0), 5)
    frame.arrow((cx, cy), (0, 3.0 * vy), TERRACOTTA, "$v_y$", arrows * min(1,
                                                                           abs(vy) / 6),
                (0, 24 * np.sign(vy)), 5)
    frame.capsule(cx, cy, np.arctan2(vy, vx))

    peak = window(t, FLIGHT_AT + HIGHEST["time_s"], stop)
    px, py = frame.to_pixels(
        *frame.flight_center(HIGHEST["x_m"], HIGHEST["y_m"], HIGHEST["time_s"]))
    if peak > 0.01:
        frame.ax.plot(px, py, "o", ms=11, color=BLUE, mec="white", mew=1.5, alpha=peak, zorder=9)
        frame.text(px,
                   py + 44,
                   r"$y_{\mathrm{máx}}$" + f" = {num(HIGHEST['y_m'])} m",
                   34,
                   BLUE,
                   peak,
                   ha="center")
    frame.dimension(0, DISTANCE, -17, "", window(t, FLIGHT_AT + FLIGHT_LENGTH, stop))
    frame.text(*frame.to_pixels(370, -28),
               f"$D$ = {num(DISTANCE)} m",
               36,
               BLUE,
               window(t, FLIGHT_AT + FLIGHT_LENGTH, stop),
               ha="center")

    shown = window(t, STAGE_3, stop)
    frame.readout(560, 960, [
        ("$t_{\\mathrm{vuelo}}$" if landed else "$t$", f"{num(tau)} s", shown, landed),
        ("$v_x$", f"{num(vx)} m/s", shown),
        ("$v_y$", f"{num(vy)} m/s", shown),
    ], 58, 40)
    frame.energies(1180, 900, value("kinetic_energy_j"), value("potential_energy_j"), shown)


def scene_impact(frame):
    """Etapa 4.1: choque perfectamente inelástico."""
    t, stop = frame.t, STAGE_4_2 - ZOOM + 0.2
    tau = FLIGHT_TIME - FALL_TIME * (1 - np.clip((t - FALL_AT) / FALL_LENGTH, 0, 1))

    def value(column):
        return at(FLIGHT, "time_s", column, tau)

    frame.header("4.1", "Intercepción", STAGE_4_1 + 0.3, stop)
    frame.trajectory(tau, color=BLUE, width=4, alpha=0.45 * window(t, STAGE_4_1, stop))
    cx, cy = frame.flight_center(value("x_m"), value("y_m"), tau)
    tilt = np.arctan2(value("vy_m_s"), value("vx_m_s")) * (1 - ease(t, IMPACT_AT, 0.25))
    frame.capsule(cx, cy, tilt)
    flash = window(t, IMPACT_AT - 0.02, IMPACT_AT + 0.7, 0.3) if t < IMPACT_AT + 0.7 else 0
    if flash > 0.01:
        px, py = frame.to_pixels(DISTANCE, BED_HEIGHT * frame.size)
        for angle in np.radians([20, 55, 90, 125, 160]):
            c, s = np.cos(angle), np.sin(angle)
            frame.ax.plot([px + 120 * c, px + 175 * c], [py + 120 * s, py + 175 * s],
                          color=TERRACOTTA,
                          lw=4,
                          alpha=flash,
                          zorder=9,
                          solid_capstyle="round")

    frame.caption("Choque perfectamente inelástico: la cápsula y el vehículo quedan unidos.",
                  IMPACT_AT + 0.2, IMPACT_AT + 3.0)
    lost = 100 * (1 - AFTER["mechanical_energy_j"] / BEFORE["mechanical_energy_j"])
    frame.caption(
        "La cantidad de movimiento horizontal se conserva. "
        f"La energía mecánica, no: se pierde el {num(lost, 2)} %.", IMPACT_AT + 3.0, stop)
    x0, x1, first, then = 1180, 1560, window(t, IMPACT_AT + 0.6,
                                             stop), window(t, IMPACT_AT + 1.6, stop)
    frame.text(x0, 890, "Inicial", 36, SLATE, first, weight="bold")
    frame.text(x1, 890, "Final", 36, SLATE, then, weight="bold")
    for i, (symbol, color, a, b, unit_a, unit_b) in enumerate([
        ("$v_x$", BLUE, BEFORE["capsule_vx_m_s"], COMMON_VELOCITY,
         f"{num(BEFORE['capsule_vx_m_s'])} m/s", f"$v_C$ = {num(COMMON_VELOCITY)} m/s"),
        ("$p_x$", BLUE, BEFORE["total_px_kg_m_s"], AFTER["total_px_kg_m_s"],
         f"{num(BEFORE['total_px_kg_m_s'], 2)} kg·m/s",
         f"{num(AFTER['total_px_kg_m_s'], 2)} kg·m/s"),
        ("$EMT$", SLATE, BEFORE["mechanical_energy_j"], AFTER["mechanical_energy_j"],
         kj(BEFORE["mechanical_energy_j"]), kj(AFTER["mechanical_energy_j"])),
    ]):
        y = 820 - 112 * i
        frame.text(x0 - 24, y, symbol, 36, color, first, ha="right")
        frame.bar(x0, y, 300, 1, color, first)
        frame.bar(x1, y, 300, b / a, color, then)
        if color == SLATE:  # energía perdida
            frame.bar(x1 + 300 * b / a, y, 300 * (1 - b / a), 1, TERRACOTTA, then)
        frame.text(x0, y - 38, unit_a, 30, SLATE, first)
        frame.text(x1, y - 38, unit_b, 30, SLATE, then)


def scene_braking(frame):
    """Etapa 4.2: frenado del conjunto por rozamiento."""
    t, stop = frame.t, CLOSING - 2.0
    tau = BRAKING_TIME * np.clip((t - BRAKING_AT) / BRAKING_LENGTH, 0, 1)
    x, v = at(BRAKING, "time_s", "position_m", tau), at(BRAKING, "time_s", "velocity_m_s", tau)
    s = frame.size
    frame.capsule(DISTANCE + x, (BED_HEIGHT + CAPSULE_HEIGHT / 2) * s)
    frame.header("4.2", "Frenado", STAGE_4_2 - 0.2, stop)
    done = t >= BRAKING_AT + BRAKING_LENGTH
    rear = -2.25 * s
    forces = window(t, STAGE_4_2, stop)
    frame.arrow((DISTANCE + x, (BED_HEIGHT + CAPSULE_HEIGHT) * s), (0, 130), SLATE, "$N$", forces,
                (32, -8))
    frame.arrow((DISTANCE + x, -0.03), (0, -130), SLATE, "$P$", forces, (32, 8))
    frame.arrow((DISTANCE + x + rear, 0.12 * s), (-170, 0), TERRACOTTA, "$F_r$",
                forces * (1 - ease(t, BRAKING_AT + BRAKING_LENGTH, 0.4)), (-34, 0))
    # Distancia recorrida, medida en la parte trasera del vehículo
    alpha = window(t, BRAKING_AT, stop)
    for edge in (0, x):
        frame.line([DISTANCE + rear + edge] * 2, [0, -0.55], SLATE, 2, 5, alpha=alpha)
    frame.line([DISTANCE + rear, DISTANCE + rear + x], [-0.4, -0.4],
               BLUE,
               7,
               5,
               alpha=alpha,
               solid_capstyle="butt")
    shown = window(t, STAGE_4_2, stop)
    frame.readout(1440, 860, [
        ("$v$", f"{num(v)} m/s", shown) if t >= BRAKING_AT else
        ("$v_C$", f"{num(COMMON_VELOCITY)} m/s", shown, True),
        ("$t$", f"{num(tau)} s", shown, done),
        (r"$\Delta x$", f"{num(x)} m", shown, done),
    ])
    frame.caption("El rozamiento frena al conjunto hasta detenerlo.", STAGE_4_2 + 0.2, stop)


def scene_closing(frame):
    """Vista general con la trayectoria completa."""
    frame.capsule(DISTANCE + BRAKING_DISTANCE, (BED_HEIGHT + CAPSULE_HEIGHT / 2) * frame.size)
    frame.trajectory(alpha=0.9 * ease(frame.t, CLOSING - 0.8, 0.8), color=BLUE, width=4)


def draw(t, fig):
    """Dibuja en la figura la escena que corresponde al instante t."""
    frame = Frame(fig, t)
    frame.scenery()
    braked = at(BRAKING, "time_s", "position_m",
                BRAKING_TIME * np.clip((t - BRAKING_AT) / BRAKING_LENGTH, 0, 1))
    frame.vehicle(DISTANCE + braked)
    if t < STAGE_1 - ZOOM + 0.8:
        scene_overview(frame)
    if t < STAGE_2 - ZOOM + 0.8:
        scene_launch(frame)
    elif t < STAGE_3 - ZOOM + 0.8:
        scene_ascent(frame)
    elif t < STAGE_4_1:
        scene_flight(frame)
    elif t < STAGE_4_2 - ZOOM + 0.8:
        scene_impact(frame)
    elif t < CLOSING - 2.0:
        scene_braking(frame)
    else:
        scene_closing(frame)
    # Fundidos de apertura, de cierre y en el corte previo al impacto
    frame.veil(
        max(1 - ease(t, 0, 0.6), ease(t, END - 0.6, 0.6), 1 - ease(abs(t - STAGE_4_1), 0.02, 0.45)))


# --- Exportación ---
def export(writer, extension, dpi):
    """Recorre la animación completa y la guarda con el formato del writer."""
    path = OUTPUT.with_suffix(extension)
    print(f"Generando {path.relative_to(PROJECT_DIR)}...")
    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor=SKY)
    times = np.arange(round(END * writer.fps)) / writer.fps
    FuncAnimation(fig, draw, frames=times, fargs=(fig,)).save(path, writer=writer, dpi=dpi)
    plt.close(fig)


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    export(PillowWriter(fps=GIF_FPS), ".gif", GIF_DPI)
    if not FFMpegWriter.isAvailable():
        print("No se generó el MP4: hay que instalar ffmpeg (https://ffmpeg.org).")
        return
    # yuv420p y bt709 son el formato y el espacio de color que leen todos los reproductores
    options = ["-crf", "18", "-pix_fmt", "yuv420p",
               "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]
    export(FFMpegWriter(fps=MP4_FPS, codec="libx264", extra_args=options), ".mp4", MP4_DPI)


if __name__ == "__main__":
    main()
