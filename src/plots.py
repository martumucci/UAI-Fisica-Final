"""Gráficos de los resultados de la simulación.

Los símbolos se escriben en notación matemática ($v_A$) y los números con coma
decimal. Los números van fuera de los signos $ porque dentro de ellos Matplotlib
agrega un espacio después de la coma.
"""

import matplotlib

matplotlib.use("Agg")  # solo se exportan archivos, no se abren ventanas
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import ScalarFormatter

from src.parameters import H, L

# Paleta: azul y terracota, más un gris pizarra para la energía mecánica total
BLUE = "#2f6fbd"
LIGHT_BLUE = "#a9c5e8"
TERRACOTTA = "#c4613f"
SLATE = "#3a4250"

# Cada magnitud física usa el mismo color en todas las figuras
POSITION_COLOR = BLUE
VELOCITY_COLOR = TERRACOTTA
ACCELERATION_COLOR = BLUE
KINETIC_COLOR = BLUE
POTENTIAL_COLOR = TERRACOTTA
MECHANICAL_COLOR = SLATE
LOST_COLOR = TERRACOTTA
WORK_COLOR = TERRACOTTA
MOMENTUM_BEFORE_COLOR = LIGHT_BLUE
MOMENTUM_AFTER_COLOR = BLUE

# Textos, ejes y líneas auxiliares
TEXT_COLOR = "#191919"
SECONDARY_COLOR = "#666666"
AXIS_COLOR = "#c2c2c2"
DASHED = (0, (6, 4))

KINETIC_LABEL = "$E_c$"
POTENTIAL_LABEL = "$E_{pg}$"
MECHANICAL_LABEL = "$EMT$"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 10,
        "text.color": TEXT_COLOR,
        "axes.labelcolor": TEXT_COLOR,
        "axes.edgecolor": AXIS_COLOR,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#e7e7e7",
        "grid.linewidth": 0.8,
        "xtick.color": SECONDARY_COLOR,
        "ytick.color": SECONDARY_COLOR,
        "legend.edgecolor": "none",
        "legend.framealpha": 1.0,
        "lines.linewidth": 2,
        "savefig.dpi": 300,
    }
)


class _DecimalCommaFormatter(ScalarFormatter):
    """Formato habitual de los ejes, con coma decimal y sin abreviar los valores."""

    def __init__(self):
        super().__init__(useOffset=False)

    def __call__(self, x, pos=None):
        return super().__call__(x, pos).replace(".", ",")


def _number(value, decimals=3):
    """Número redondeado para mostrar, con coma decimal."""
    return f"{value:.{decimals}f}".replace(".", ",").replace("-", "−")


def _new_axes(x_label, y_label, figsize=(7, 4.5)):
    """Figura con un solo gráfico."""
    fig, ax = plt.subplots(figsize=figsize, layout="constrained")
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    return fig, ax


def _new_panels(x_label, y_labels, sharey=False):
    """Figura con dos paneles apilados que comparten el eje horizontal."""
    fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True, sharey=sharey,
                             layout="constrained")
    axes[1].set_xlabel(x_label)
    for ax, y_label in zip(axes, y_labels):
        ax.set_ylabel(y_label)
    return fig, axes


def _mark(ax, x, y, text, color, offset=(-8, 8), ha="right"):
    """Destaca un estado de la simulación y lo rotula. `offset` está en puntos."""
    ax.plot(x, y, marker="o", markersize=7, markerfacecolor=color, markeredgecolor="white",
            clip_on=False, zorder=3)
    ax.annotate(text, (x, y), xytext=offset, textcoords="offset points", ha=ha, va="center",
                fontsize=9)


def _category_axis(ax, labels):
    """Eje horizontal con categorías en lugar de una escala numérica."""
    ax.set_xticks(range(len(labels)), labels)
    ax.tick_params(axis="x", length=0, labelcolor=TEXT_COLOR)
    ax.grid(axis="x", visible=False)


def _save(fig, figures_dir, filename):
    """Aplica la coma decimal a los ejes, guarda la figura y devuelve su ruta."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    path = figures_dir / filename
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if type(axis.get_major_formatter()) is ScalarFormatter:
                axis.set_major_formatter(_DecimalCommaFormatter())
    fig.savefig(path)
    plt.close(fig)
    return path


def plot_launch(states, figures_dir):
    """Etapa 1: posición, velocidad y aceleración en función del tiempo."""
    time, end = states["time_s"], states.iloc[-1]
    time_label = "$t$ [s]"
    paths = []

    fig, ax = _new_axes(time_label, "$x$ [m]")
    ax.axhline(L, color=SECONDARY_COLOR, linewidth=1.2, linestyle=DASHED)
    ax.annotate(f"$L$ = {L:g} m", (0, L), xytext=(6, -11),
                textcoords="offset points", va="center", fontsize=9)
    ax.plot(time, states["position_m"], color=POSITION_COLOR)
    _mark(ax, end["time_s"], end["position_m"], f"$t$ = {_number(end['time_s'])} s",
          POSITION_COLOR, offset=(6, 13))
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.15 * L)
    paths.append(_save(fig, figures_dir, "stage_1_position.png"))

    fig, ax = _new_axes(time_label, "$v$ [m/s]")
    ax.plot(time, states["velocity_m_s"], color=VELOCITY_COLOR)
    _mark(ax, end["time_s"], end["velocity_m_s"],
          f"$v_A$ = {_number(end['velocity_m_s'])} m/s", VELOCITY_COLOR)
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.15 * end["velocity_m_s"])
    paths.append(_save(fig, figures_dir, "stage_1_velocity.png"))

    acceleration = end["acceleration_m_s2"]
    fig, ax = _new_axes(time_label, "$a$ [m/s²]")
    ax.plot(time, states["acceleration_m_s2"], color=ACCELERATION_COLOR)
    ax.annotate(f"$a$ = {_number(acceleration)} m/s²", (0, acceleration),
                xytext=(6, 11), textcoords="offset points", va="center", fontsize=9)
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.25 * acceleration)
    paths.append(_save(fig, figures_dir, "stage_1_acceleration.png"))

    return paths


def plot_ascent(states, figures_dir):
    """Etapa 2: energías y velocidad en función de la altura."""
    height = states["height_m"]
    potential, mechanical = states["potential_energy_j"], states["mechanical_energy_j"]
    start, end = states.iloc[0], states.iloc[-1]
    height_label = "$y$ [m]"
    paths = []

    # Ec y EMT son unas 50 veces mayores que Epg. Los dos paneles abarcan el mismo rango
    # de energía, para que se vea que lo que pierde Ec es lo que gana Epg.
    span = 1.5 * potential.max()
    fig, (top, bottom) = _new_panels(height_label, ["$E$ [J]", "$E$ [J]"])
    top.plot(height, mechanical, color=MECHANICAL_COLOR, label=MECHANICAL_LABEL)
    top.plot(height, states["kinetic_energy_j"], color=KINETIC_COLOR, label=KINETIC_LABEL)
    top.set_ylim(mechanical.max() - 0.8 * span, mechanical.max() + 0.2 * span)
    top.legend(loc="lower left")
    bottom.plot(height, potential, color=POTENTIAL_COLOR, label=POTENTIAL_LABEL)
    bottom.set_xlim(0, H)
    bottom.set_ylim(0, span)
    bottom.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_2_energy.png"))

    fig, ax = _new_axes(height_label, "$v$ [m/s]")
    ax.plot(height, states["velocity_m_s"], color=VELOCITY_COLOR)
    _mark(ax, start["height_m"], start["velocity_m_s"],
          f"$v_A$ = {_number(start['velocity_m_s'])} m/s", VELOCITY_COLOR, offset=(10, 8),
          ha="left")
    _mark(ax, end["height_m"], end["velocity_m_s"],
          f"$v_B$ = {_number(end['velocity_m_s'])} m/s", VELOCITY_COLOR, offset=(-10, -8))
    ax.set_xlim(0, H)
    ax.margins(y=0.2)
    paths.append(_save(fig, figures_dir, "stage_2_velocity.png"))

    return paths


def plot_flight(states, figures_dir):
    """Etapa 3: trayectoria, posiciones, velocidades y energías del vuelo."""
    time = states["time_s"]
    start, impact = states.iloc[0], states.iloc[-1]
    highest = states.loc[states["y_m"].idxmax()]
    time_label = "$t$ [s]"
    top_label = rf"$y_{{\mathrm{{máx}}}}$ = {_number(highest['y_m'])} m"
    paths = []

    # Con la misma escala en ambos ejes se aprecia la forma real de la parábola
    fig, ax = _new_axes("$x$ [m]", "$y$ [m]", figsize=(8, 2.8))
    ax.plot(states["x_m"], states["y_m"], color=POSITION_COLOR)
    _mark(ax, start["x_m"], start["y_m"], f"$h$ = {_number(H, 1)} m",
          POSITION_COLOR, offset=(14, 0), ha="left")
    _mark(ax, highest["x_m"], highest["y_m"], top_label, POSITION_COLOR, offset=(0, 12),
          ha="center")
    _mark(ax, impact["x_m"], impact["y_m"], f"$D$ = {_number(impact['x_m'])} m",
          POSITION_COLOR, offset=(-14, 9))
    ax.set_aspect("equal")
    ax.set_xlim(0, 1.04 * impact["x_m"])
    ax.set_ylim(0, 1.25 * highest["y_m"])
    paths.append(_save(fig, figures_dir, "stage_3_trajectory.png"))

    fig, (top, bottom) = _new_panels(time_label, ["$x$ [m]", "$y$ [m]"])
    top.plot(time, states["x_m"], color=POSITION_COLOR)
    _mark(top, impact["time_s"], impact["x_m"], f"$D$ = {_number(impact['x_m'])} m",
          POSITION_COLOR)
    bottom.plot(time, states["y_m"], color=POSITION_COLOR)
    _mark(bottom, highest["time_s"], highest["y_m"], top_label, POSITION_COLOR, offset=(0, 12),
          ha="center")
    _mark(bottom, impact["time_s"], impact["y_m"], f"$t$ = {_number(impact['time_s'])} s",
          POSITION_COLOR, offset=(-14, 9))
    bottom.set_xlim(left=0)
    top.set_ylim(0, 1.15 * impact["x_m"])
    bottom.set_ylim(0, 1.25 * highest["y_m"])
    paths.append(_save(fig, figures_dir, "stage_3_position.png"))

    fig, (top, bottom) = _new_panels(time_label, ["$v_x$ [m/s]", "$v_y$ [m/s]"], sharey=True)
    top.plot(time, states["vx_m_s"], color=VELOCITY_COLOR)
    top.annotate(f"$v_x$ = {_number(start['vx_m_s'])} m/s", (0, start["vx_m_s"]),
                 xytext=(6, -11), textcoords="offset points", va="center", fontsize=9)
    bottom.plot(time, states["vy_m_s"], color=VELOCITY_COLOR)
    _mark(bottom, highest["time_s"], highest["vy_m_s"], "$v_y$ = 0",
          VELOCITY_COLOR, offset=(10, 10), ha="left")
    _mark(bottom, impact["time_s"], impact["vy_m_s"], f"$v_y$ = {_number(impact['vy_m_s'])} m/s",
          VELOCITY_COLOR, offset=(-12, -4))
    for ax in (top, bottom):
        ax.axhline(0, color=AXIS_COLOR, linewidth=0.8, zorder=1)
    bottom.set_xlim(left=0)
    bottom.set_ylim(-60, 60)
    paths.append(_save(fig, figures_dir, "stage_3_velocity.png"))

    mechanical = states["mechanical_energy_j"]
    fig, ax = _new_axes(time_label, "$E$ [J]")
    ax.plot(time, mechanical, color=MECHANICAL_COLOR, label=MECHANICAL_LABEL)
    ax.plot(time, states["kinetic_energy_j"], color=KINETIC_COLOR, label=KINETIC_LABEL)
    ax.plot(time, states["potential_energy_j"], color=POTENTIAL_COLOR, label=POTENTIAL_LABEL)
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.45 * mechanical.max())
    ax.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_3_energy.png"))

    return paths


def plot_collision(collision, figures_dir):
    """Etapa 4: cantidad de movimiento y energía, antes y después del choque."""
    before, after = collision.iloc[0], collision.iloc[1]
    paths = []

    fig, ax = _new_axes("", "$p_x$ [kg·m/s]")
    columns = ["capsule_px_kg_m_s", "vehicle_px_kg_m_s", "total_px_kg_m_s"]
    positions, width = np.arange(len(columns)), 0.3
    for state, offset, color, label in [
        (before, -width / 2, MOMENTUM_BEFORE_COLOR, "Antes"),
        (after, width / 2, MOMENTUM_AFTER_COLOR, "Después"),
    ]:
        bars = ax.bar(positions + offset, [state[column] for column in columns], width,
                      color=color, edgecolor="white", linewidth=1, label=label)
        ax.bar_label(bars, fmt=lambda value: _number(value, 2), padding=3,
                     fontsize=9, color=TEXT_COLOR)
    _category_axis(ax, ["$m_1$", "$m_2$", "Total"])
    ax.set_ylim(0, 1.35 * before["total_px_kg_m_s"])
    ax.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_4_momentum.png"))

    # La barra posterior se completa con la energía perdida. A nivel del suelo Epg = 0:
    # la energía mecánica es toda cinética y lleva su color.
    initial, final = before["mechanical_energy_j"], after["mechanical_energy_j"]
    lost = initial - final

    def share(energy):
        """Porcentaje respecto de la energía anterior al choque."""
        return f"({_number(100 * energy / initial, 2)} %)"

    fig, ax = _new_axes("", "$E$ [J]")
    ax.bar([0, 1], [initial, final], 0.35, color=KINETIC_COLOR, edgecolor="white",
           linewidth=1, label="$EMT$")
    ax.bar([1], [lost], 0.35, bottom=[final], color=LOST_COLOR, edgecolor="white",
           linewidth=1, label="$EMT$ perdida")
    for x, y, va, text in [
        (0, initial / 2, "center", f"{_number(initial, 2)} J"),
        (1, 0, "bottom", f"{_number(final, 2)} J\n{share(final)}"),
        (1, final + lost / 2, "center", f"{_number(lost, 2)} J\n{share(lost)}"),
    ]:
        ax.annotate(text, (x + 0.2, y), xytext=(0, 3 if va == "bottom" else 0),
                    textcoords="offset points", va=va, fontsize=9)
    _category_axis(ax, ["Antes", "Después"])
    ax.set_xlim(-0.5, 1.6)
    ax.set_ylim(0, 1.3 * initial)
    ax.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_4_collision_energy.png"))

    return paths


def plot_braking(states, figures_dir):
    """Etapa 4: posición, velocidad, energía cinética y trabajo en el frenado."""
    time, start, end = states["time_s"], states.iloc[0], states.iloc[-1]
    time_label = "$t$ [s]"
    paths = []

    fig, ax = _new_axes(time_label, "$x$ [m]")
    ax.plot(time, states["position_m"], color=POSITION_COLOR)
    _mark(ax, end["time_s"], end["position_m"],
          rf"$\Delta x$ = {_number(end['position_m'])} m", POSITION_COLOR, offset=(0, 13))
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.15 * end["position_m"])
    paths.append(_save(fig, figures_dir, "stage_4_braking_position.png"))

    fig, ax = _new_axes(time_label, "$v$ [m/s]")
    ax.plot(time, states["velocity_m_s"], color=VELOCITY_COLOR)
    _mark(ax, start["time_s"], start["velocity_m_s"],
          f"$v_C$ = {_number(start['velocity_m_s'])} m/s", VELOCITY_COLOR, offset=(12, 4),
          ha="left")
    _mark(ax, end["time_s"], end["velocity_m_s"],
          f"$t$ = {_number(end['time_s'])} s", VELOCITY_COLOR, offset=(-38, 9))
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.15 * start["velocity_m_s"])
    paths.append(_save(fig, figures_dir, "stage_4_braking_velocity.png"))

    fig, ax = _new_axes(time_label, "$E_c$, $L_{F_r}$ [J]")
    ax.axhline(0, color=AXIS_COLOR, linewidth=0.8, zorder=1)
    ax.plot(time, states["kinetic_energy_j"], color=KINETIC_COLOR, label=KINETIC_LABEL)
    ax.plot(time, states["friction_work_j"], color=WORK_COLOR, label="$L_{F_r}$")
    ax.set_xlim(left=0)
    ax.legend(loc="upper right")
    paths.append(_save(fig, figures_dir, "stage_4_braking_energy.png"))

    return paths


def export_figures(operation, figures_dir):
    """Genera todos los gráficos de la operación. Devuelve sus rutas."""
    return [
        *plot_launch(operation.launch, figures_dir),
        *plot_ascent(operation.ascent, figures_dir),
        *plot_flight(operation.flight, figures_dir),
        *plot_collision(operation.collision, figures_dir),
        *plot_braking(operation.braking, figures_dir),
    ]
