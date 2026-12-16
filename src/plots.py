"""Generación y exportación de gráficos."""

import matplotlib

matplotlib.use("Agg")  # solo se exportan archivos, no se abren ventanas
import matplotlib.pyplot as plt
import numpy as np

from src.parameters import H, L

ANALYTICAL_COLOR = "#257de0"
NUMERICAL_COLOR = "#f47230"
KINETIC_COLOR = "#6a4ce2"
POTENTIAL_COLOR = "#008a17"
FRICTION_COLOR = "#ec4647"
BEFORE_COLOR = "#a797f2"
AFTER_COLOR = "#6a4ce2"
LOST_COLOR = "#c2c2c2"
PROCESS_COLOR = "#00b894"
TEXT_COLOR = "#191919"
SECONDARY_COLOR = "#666666"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 10,
        "text.color": TEXT_COLOR,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlepad": 12,
        "axes.labelcolor": TEXT_COLOR,
        "axes.edgecolor": "#c2c2c2",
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


def _new_axes(title, y_label, x_label="Tiempo, t [s]"):
    fig, ax = plt.subplots(figsize=(7, 4.5), layout="constrained")
    ax.set_title(title, loc="left")
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    return fig, ax


def _plot_analytical(ax, x, values, label="Solución analítica"):
    ax.plot(x, values, color=ANALYTICAL_COLOR, label=label)


def _plot_numerical(ax, x, values, step_label, marker_step, clip_on=False):
    """Dibuja una de cada `marker_step` iteraciones, incluyendo siempre la última."""
    last = len(x) - 1
    shown = [*range(0, last, marker_step), last]
    ax.plot(
        x.iloc[shown],
        values.iloc[shown],
        linestyle="none",
        marker="o",
        markersize=6.5,
        markerfacecolor=NUMERICAL_COLOR,
        markeredgecolor="white",
        markeredgewidth=1,
        clip_on=clip_on,
        zorder=3,
        label=f"Euler explícito, {step_label} (1 de cada {marker_step} puntos)",
    )


def _marker_step(spacing, step):
    """Cantidad de iteraciones entre puntos dibujados, para una separación dada.

    Así la cantidad de puntos en el gráfico no depende del paso de integración.
    """
    return max(1, round(spacing / step))


def _save(fig, figures_dir, filename):
    figures_dir.mkdir(parents=True, exist_ok=True)
    path = figures_dir / filename
    fig.savefig(path)
    plt.close(fig)
    return path


def plot_stage_1(states, analytical_curves, dt, figures_dir):
    """Exporta x(t), v(t) y a(t) de la etapa 1. Devuelve las rutas generadas."""
    exact_time, exact_position, exact_velocity = analytical_curves
    time = states["time_s"]
    step_label = f"Δt = {dt:g} s"
    paths = []

    fig, ax = _new_axes("Etapa 1: posición en función del tiempo", "Posición, x [m]")
    ax.axhline(L, color=SECONDARY_COLOR, linewidth=1.2, linestyle=(0, (6, 4)),
               label=f"Fin de la pista, L = {L:g} m")
    _plot_analytical(ax, exact_time, exact_position)
    _plot_numerical(ax, time, states["position_m"], step_label, _marker_step(0.1, dt))
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.1 * L)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.9))
    paths.append(_save(fig, figures_dir, "stage_1_position.png"))

    fig, ax = _new_axes("Etapa 1: velocidad en función del tiempo", "Velocidad, v [m/s]")
    _plot_analytical(ax, exact_time, exact_velocity)
    _plot_numerical(ax, time, states["velocity_m_s"], step_label, _marker_step(0.1, dt))
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_1_velocity.png"))

    acceleration = states["acceleration_m_s2"]
    fig, ax = _new_axes("Etapa 1: aceleración en función del tiempo", "Aceleración, a [m/s²]")
    ax.plot(time, acceleration, color=NUMERICAL_COLOR,
            label=f"Simulación numérica, {step_label}")
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1.25 * acceleration.max())
    ax.legend(loc="lower left")
    paths.append(_save(fig, figures_dir, "stage_1_acceleration.png"))

    return paths


def plot_convergence(steps, relative_errors, figures_dir):
    """Exporta el error relativo de la etapa 1 en función del paso temporal."""
    steps, relative_errors = np.asarray(steps), np.asarray(relative_errors)
    finest = steps.argmin()
    reference = relative_errors[finest] * steps / steps[finest]

    fig, ax = _new_axes(
        "Etapa 1: convergencia del método de Euler",
        "Error relativo de tA y vA [%]",
        x_label="Paso temporal, Δt [s]",
    )
    ax.plot(steps, reference, color=SECONDARY_COLOR, linewidth=1.2, linestyle=(0, (6, 4)),
            label="Referencia de primer orden (error ∝ Δt)")
    ax.plot(steps, relative_errors, linestyle="none", marker="o", markersize=8,
            markerfacecolor=NUMERICAL_COLOR, markeredgecolor="white", zorder=3,
            label="Euler explícito (tA y vA tienen el mismo error relativo)")
    for step, error in zip(steps, relative_errors):
        ax.annotate(f"{error:.4f} %", (step, error), xytext=(8, -12),
                    textcoords="offset points", fontsize=9)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(steps, [f"{step:g}" for step in steps])
    ax.set_yticks([0.01, 0.1, 1], ["0.01", "0.1", "1"])
    ax.minorticks_off()
    ax.set_xlim(steps.min() / 1.3, steps.max() * 1.7)
    ax.set_ylim(0.01, 2)
    ax.legend(loc="upper left")
    return _save(fig, figures_dir, "stage_1_convergence.png")


def plot_stage_2(states, exact_velocity, local_velocity, dy, figures_dir):
    """Exporta las energías y la velocidad de la etapa 2 en función de la altura.

    `exact_velocity` y `local_velocity` son las velocidades analíticas en las
    alturas de `states`, calculadas con vA analítica y vA numérica.
    """
    height = states["height_m"]
    kinetic = states["kinetic_energy_j"]
    potential = states["potential_energy_j"]
    mechanical = states["mechanical_energy_j"]
    height_label = "Altura, y [m]"
    step_label = f"Δy = {dy:g} m"
    paths = []

    # Ec y EMT son unas 50 veces mayores que Epg. Se usan dos paneles con el mismo
    # rango vertical: así se ve que lo que pierde Ec es lo que gana Epg.
    span = 1.5 * potential.max()
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(7, 6), sharex=True, layout="constrained"
    )
    top.set_title("Etapa 2: energías en función de la altura", loc="left")
    top.plot(height, mechanical, color=TEXT_COLOR, label="Energía mecánica total, EMT")
    top.plot(height, kinetic, color=KINETIC_COLOR, label="Energía cinética, Ec")
    bottom.plot(height, potential, color=POTENTIAL_COLOR,
                label="Energía potencial gravitatoria, Epg")
    top.set_ylim(mechanical.max() - 0.8 * span, mechanical.max() + 0.2 * span)
    top.ticklabel_format(axis="y", useOffset=False, style="plain")
    top.legend(loc="lower left")
    bottom.set_ylim(0, span)
    bottom.legend(loc="upper left")
    bottom.set_xlim(0, H)
    bottom.set_xlabel(height_label)
    for ax in (top, bottom):
        ax.set_ylabel("Energía [J]")
    fig.supxlabel(
        f"Simulación numérica, {step_label}. Ambos paneles abarcan el mismo rango de energía;\n"
        "el eje vertical del panel superior no comienza en cero.",
        x=0.02, ha="left", multialignment="left", fontsize=8.5, color=SECONDARY_COLOR,
    )
    paths.append(_save(fig, figures_dir, "stage_2_energy.png"))

    fig, ax = _new_axes("Etapa 2: velocidad en función de la altura", "Velocidad, v [m/s]",
                        x_label=height_label)
    _plot_analytical(ax, height, exact_velocity)
    ax.plot(height, local_velocity, color=SECONDARY_COLOR, linewidth=1.2,
            linestyle=(0, (6, 4)), label="Solución analítica con la vA numérica")
    _plot_numerical(ax, height, states["velocity_m_s"], step_label, _marker_step(0.5, dy))
    ax.set_xlim(0, H)
    ax.margins(y=0.35)
    ax.legend(loc="upper right")
    paths.append(_save(fig, figures_dir, "stage_2_velocity.png"))

    return paths


def _new_panels(title, x_label, y_labels, note=None, figsize=(7, 6), sharex=True):
    """Figura con dos paneles apilados y una nota opcional al pie."""
    fig, axes = plt.subplots(2, 1, figsize=figsize, sharex=sharex, layout="constrained")
    axes[0].set_title(title, loc="left")
    axes[1].set_xlabel(x_label)
    for ax, y_label in zip(axes, y_labels):
        ax.set_ylabel(y_label)
    if note:
        fig.supxlabel(note, x=0.02, ha="left", multialignment="left",
                      fontsize=8.5, color=SECONDARY_COLOR)
    return fig, axes


def plot_stage_3(states, global_curves, local_curves, dt, figures_dir):
    """Exporta trayectoria, posición, velocidad y energías de la etapa 3.

    `global_curves` y `local_curves` son las soluciones analíticas calculadas
    con vB analítica y vB numérica, respectivamente.
    """
    time = states["time_s"]
    time_label = "Tiempo desde el despegue, t [s]"
    step_label = f"Δt = {dt:g} s"
    paths = []

    def plot_three(ax, x_key, y_key, x_column, y_column, marker_step=_marker_step(0.5, dt), clip_on=False):
        _plot_analytical(ax, global_curves[x_key], global_curves[y_key],
                         label="Solución analítica global")
        ax.plot(local_curves[x_key], local_curves[y_key], color=SECONDARY_COLOR,
                linewidth=1.2, linestyle=(0, (6, 4)),
                label="Solución analítica local (vB numérica)")
        _plot_numerical(ax, states[x_column], states[y_column], step_label,
                        marker_step, clip_on)

    # Trayectoria completa y detalle de la zona de impacto
    fig, (full, detail) = _new_panels(
        "Etapa 3: trayectoria de la cápsula", "Distancia horizontal, x [m]",
        ["Altura, y [m]", "Altura, y [m]"], sharex=False, figsize=(7, 6.5),
        note="Panel superior: trayectoria completa. Panel inferior: detalle de la zona de impacto.",
    )
    plot_three(full, "x", "y", "x_m", "y_m")
    full.set_xlim(left=0)
    full.set_ylim(0, 1.6 * states["y_m"].max())
    full.legend(loc="upper left")
    # La zona ampliada se achica en proporción a dt: alcanza con una separación fija en pasos
    plot_three(detail, "x", "y", "x_m", "y_m", marker_step=7, clip_on=True)
    first_impact, last_impact = global_curves["x"][-1], states["x_m"].iloc[-1]
    margin = last_impact - first_impact
    detail.set_xlim(first_impact - 2 * margin, last_impact + margin)
    detail.set_ylim(0, 3 * margin)
    detail.legend(loc="upper right")
    paths.append(_save(fig, figures_dir, "stage_3_trajectory.png"))

    fig, (top, bottom) = _new_panels(
        "Etapa 3: posición en función del tiempo", time_label,
        ["Posición horizontal, x [m]", "Altura, y [m]"],
    )
    plot_three(top, "time", "x", "time_s", "x_m")
    plot_three(bottom, "time", "y", "time_s", "y_m")
    top.set_xlim(left=0)
    top.set_ylim(bottom=0)
    bottom.set_ylim(bottom=0)
    top.legend(loc="upper left", fontsize=9)
    paths.append(_save(fig, figures_dir, "stage_3_position.png"))

    fig, (top, bottom) = _new_panels(
        "Etapa 3: componentes de la velocidad en función del tiempo", time_label,
        ["Velocidad horizontal, vx [m/s]", "Velocidad vertical, vy [m/s]"],
        note="Los paneles tienen escalas verticales distintas; la de vx está ampliada "
             "y no comienza en cero.",
    )
    plot_three(top, "time", "vx", "time_s", "vx_m_s")
    plot_three(bottom, "time", "vy", "time_s", "vy_m_s")
    top.set_xlim(left=0)
    top.margins(y=0.8)
    top.ticklabel_format(axis="y", useOffset=False)
    bottom.axhline(0, color="#c2c2c2", linewidth=0.8, zorder=1)
    bottom.legend(loc="lower left", fontsize=9)
    paths.append(_save(fig, figures_dir, "stage_3_velocity.png"))

    mechanical = states["mechanical_energy_j"]
    fig, (top, bottom) = _new_panels(
        "Etapa 3: energías en función del tiempo", time_label,
        ["Energía [J]", "Variación de EMT [J]"],
        note=f"Simulación numérica, {step_label}. La variación de EMT es un error del "
             "método de Euler, no un efecto físico.",
    )
    top.plot(time, mechanical, color=TEXT_COLOR, label="Energía mecánica total, EMT")
    top.plot(time, states["kinetic_energy_j"], color=KINETIC_COLOR, label="Energía cinética, Ec")
    top.plot(time, states["potential_energy_j"], color=POTENTIAL_COLOR,
             label="Energía potencial gravitatoria, Epg")
    top.set_xlim(left=0)
    top.set_ylim(0, 1.6 * mechanical.max())
    top.legend(loc="upper left")
    bottom.axhline(0, color=SECONDARY_COLOR, linewidth=1.2, linestyle=(0, (6, 4)),
                   label="Conservación física (variación nula)")
    bottom.plot(time, mechanical - mechanical.iloc[0], color=TEXT_COLOR,
                label="EMT(t) − EMT(0) con Euler explícito")
    bottom.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_3_energy.png"))

    return paths


def plot_stage_4_collision(collision, figures_dir):
    """Exporta los gráficos de barras anteriores y posteriores al choque."""
    before, after = collision.iloc[0], collision.iloc[1]
    paths = []

    fig, ax = _new_axes("Etapa 4: cantidad de movimiento horizontal en el choque",
                        "Cantidad de movimiento, px [kg·m/s]", x_label="")
    columns = ["capsule_px_kg_m_s", "vehicle_px_kg_m_s", "total_px_kg_m_s"]
    positions, width = np.arange(len(columns)), 0.3
    for state, offset, color, label in [
        (before, -width / 2, BEFORE_COLOR, "Inmediatamente antes del choque"),
        (after, width / 2, AFTER_COLOR, "Inmediatamente después del choque"),
    ]:
        bars = ax.bar(positions + offset, [state[column] for column in columns], width,
                      color=color, edgecolor="white", linewidth=1, label=label)
        ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9, color=TEXT_COLOR)
    ax.set_xticks(positions, ["Cápsula (m1)", "Vehículo (m2)", "Total"])
    ax.tick_params(axis="x", length=0, labelcolor=TEXT_COLOR)
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, 1.35 * before["total_px_kg_m_s"])
    ax.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_4_momentum.png"))

    # La barra posterior se completa con la energía perdida, para ver el balance
    initial, final = before["mechanical_energy_j"], after["mechanical_energy_j"]
    lost = initial - final
    fig, ax = _new_axes("Etapa 4: energía mecánica en el choque", "Energía [J]", x_label="")
    ax.bar([0, 1], [initial, final], 0.35, color=KINETIC_COLOR, edgecolor="white",
           linewidth=1, label="Energía mecánica (toda cinética, Epg = 0)")
    ax.bar([1], [lost], 0.35, bottom=[final], color=LOST_COLOR, edgecolor="white",
           linewidth=1, label="Energía perdida en el choque")
    for x, y, text in [
        (0, initial / 2, f"{initial:.2f} J"),
        (1, final / 2, f"{final:.2f} J\n({100 * final / initial:.2f} %)"),
        (1, final + lost / 2, f"{lost:.2f} J\n({100 * lost / initial:.2f} %)"),
    ]:
        ax.annotate(text, (x + 0.2, y), va="bottom" if y < 0.05 * initial else "center",
                    fontsize=9)
    ax.set_xticks([0, 1], ["Inmediatamente antes", "Inmediatamente después"])
    ax.tick_params(axis="x", length=0, labelcolor=TEXT_COLOR)
    ax.grid(axis="x", visible=False)
    ax.set_xlim(-0.5, 1.6)
    ax.set_ylim(0, 1.3 * initial)
    ax.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_4_collision_energy.png"))

    return paths


def plot_stage_4_braking(states, global_curves, local_curves, dt, figures_dir):
    """Exporta posición, velocidad y balance energético del frenado.

    `global_curves` y `local_curves` son las soluciones analíticas calculadas
    con vC analítica y vC numérica, respectivamente.
    """
    time = states["time_s"]
    time_label = "Tiempo desde el impacto, t [s]"
    step_label = f"Δt = {dt:g} s"
    paths = []

    for key, column, title, y_label, legend_location, filename in [
        ("x", "position_m", "posición", "Posición desde el impacto, x [m]",
         "lower right", "stage_4_braking_position.png"),
        ("v", "velocity_m_s", "velocidad", "Velocidad, v [m/s]",
         "upper right", "stage_4_braking_velocity.png"),
    ]:
        fig, ax = _new_axes(f"Etapa 4: {title} durante el frenado", y_label, time_label)
        _plot_analytical(ax, global_curves["time"], global_curves[key],
                         label="Solución analítica global")
        ax.plot(local_curves["time"], local_curves[key], color=SECONDARY_COLOR,
                linewidth=1.2, linestyle=(0, (6, 4)),
                label="Solución analítica local (vC numérica)")
        _plot_numerical(ax, time, states[column], step_label, _marker_step(0.08, dt))
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        ax.legend(loc=legend_location)
        paths.append(_save(fig, figures_dir, filename))

    fig, (top, bottom) = _new_panels(
        "Etapa 4: balance energético del frenado", time_label,
        ["Energía y trabajo [J]", "Residuo energético [J]"],
        note=f"Simulación numérica, {step_label}. Residuo = (Ec − Ec inicial) − L_Fr. "
             "Es un error del método de Euler,\nno una disipación física.",
    )
    top.axhline(0, color="#c2c2c2", linewidth=0.8, zorder=1)
    top.plot(time, states["kinetic_energy_j"], color=KINETIC_COLOR, label="Energía cinética, Ec")
    top.plot(time, states["friction_work_j"], color=FRICTION_COLOR,
             label="Trabajo del rozamiento acumulado, L_Fr")
    top.set_xlim(left=0)
    top.legend(loc="upper right")
    bottom.axhline(0, color=SECONDARY_COLOR, linewidth=1.2, linestyle=(0, (6, 4)),
                   label="Teorema del trabajo y la energía (residuo nulo)")
    bottom.plot(time, states["energy_residual_j"], color=TEXT_COLOR,
                label="Residuo con Euler explícito")
    bottom.legend(loc="upper left")
    paths.append(_save(fig, figures_dir, "stage_4_braking_energy.png"))

    return paths


# Magnitudes que se muestran en el gráfico de propagación del error
PROPAGATION_LABELS = {
    "ramp_entry_velocity": "Velocidad de entrada\na la rampa, vA",
    "ramp_exit_velocity": "Velocidad de salida\nde la rampa, vB",
    "flight_distance": "Distancia de vuelo, D",
    "common_velocity": "Velocidad posterior\nal choque, vC",
    "braking_distance": "Distancia de frenado",
}


def plot_error_propagation(table, dt, figures_dir):
    """Barras apiladas con el error propagado y el introducido en cada etapa."""
    rows = table.loc[list(PROPAGATION_LABELS)]
    propagated, introduced = rows["Error propagado (%)"], rows["Error introducido (%)"]
    total = rows["Error global (%)"]
    positions = np.arange(len(rows))
    # Si los signos son opuestos, las barras se dibujan a cada lado del cero
    start = propagated.where(propagated * introduced > 0, 0.0)

    fig, ax = _new_axes(
        "Propagación del error entre etapas", "",
        x_label=f"Error con signo, relativo al valor analítico global [%] (Δt = {dt:g} s)",
    )
    ax.barh(positions, propagated, 0.45, color=LOST_COLOR, edgecolor="white", linewidth=1,
            label="Propagado desde etapas anteriores")
    ax.barh(positions, introduced, 0.45, left=start, color=NUMERICAL_COLOR, edgecolor="white",
            linewidth=1, label="Introducido en la etapa")
    for position, key in zip(positions, rows.index):
        ax.annotate(f"{total[key]:+.4f} %", (max(propagated[key] + introduced[key], 0), position),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
    ax.axvline(0, color="#c2c2c2", linewidth=0.8)
    ax.set_yticks(positions, list(PROPAGATION_LABELS.values()))
    ax.tick_params(axis="y", length=0, labelcolor=TEXT_COLOR)
    ax.grid(axis="y", visible=False)
    ax.invert_yaxis()
    ax.set_xlim(right=1.2 * total.max())
    ax.legend(loc="upper right")
    return _save(fig, figures_dir, "error_propagation.png")


def plot_energy_balance(balance, dt, figures_dir):
    """Cascada de la energía mecánica total, ordenada por etapas y sin eje temporal."""
    physical, numerical = "Proceso físico", "Residuo numérico"
    state_labels = {
        "1. Lanzamiento": "EMT al pie de la rampa",
        "2. Ascenso": "EMT en el despegue",
        "3. Vuelo": "EMT antes del choque",
        "4.1. Colisión": "EMT después del choque",
        "4.2. Frenado": "EMT final",
    }
    colors = {physical: PROCESS_COLOR, numerical: NUMERICAL_COLOR, "EMT": TEXT_COLOR}

    # Cada barra: (texto, inicio, fin, tipo). Al cerrar cada etapa se agrega su EMT
    bars = []
    for stage, rows in balance.groupby("Etapa", sort=False):
        for _, row in rows.iterrows():
            if row["Naturaleza"] in (physical, numerical):
                end = row["EMT acumulada [J]"]
                bars.append((f"{stage}: {row['Concepto'].lower().replace('l_f', 'L_F')}",
                             end - row["Aporte a EMT [J]"], end, row["Naturaleza"]))
        bars.append((state_labels[stage], 0.0, rows["EMT acumulada [J]"].iloc[-1], "EMT"))

    fig, ax = plt.subplots(figsize=(8.5, 6.5), layout="constrained")
    ax.set_title("Balance de la energía mecánica por etapas", loc="left")
    for position, (_, start, end, kind) in enumerate(bars):
        # El borde deja visible un trazo mínimo en los residuos más chicos
        ax.barh(position, end - start, 0.6, left=start, color=colors[kind],
                edgecolor=colors[kind], linewidth=0.8 if kind == numerical else 0)
        value = end if kind == "EMT" else end - start
        text = f"{_format_energy(value, signed=kind != 'EMT')} J"
        ax.annotate(text, (max(start, end, 0), position), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=9,
                    fontweight="bold" if kind == "EMT" else "normal")
    for kind, label in [("EMT", "Energía mecánica total (EMT) al cierre de la etapa"),
                        (physical, "Proceso físico"),
                        (numerical, "Residuo numérico (error de Euler, no es energía física)")]:
        ax.barh(0, 0, color=colors[kind], label=label)
    ax.set_yticks(range(len(bars)), [bar[0] for bar in bars])
    ax.tick_params(axis="y", length=0, labelcolor=TEXT_COLOR)
    ax.grid(axis="y", visible=False)
    ax.set_ylim(len(bars) - 0.4, -0.6)
    ax.set_xlabel("Energía [J]")
    ax.axvline(0, color="#c2c2c2", linewidth=0.8)
    ax.set_xlim(right=1.25 * max(bar[2] for bar in bars))
    ax.legend(loc="lower right", fontsize=9)
    transformed = balance.loc[
        (balance["Etapa"] == "2. Ascenso") & (balance["Concepto"].str.contains("potencial")),
        "Numérico [J]",
    ].iloc[0]
    fig.supxlabel(
        f"Simulación numérica, Δt = {dt:g} s. En el ascenso, {transformed:.2f} J pasan de energía "
        "cinética a potencial\ny en el vuelo se recuperan: son transformaciones internas que no "
        "modifican la EMT.",
        x=0.02, ha="left", multialignment="left", fontsize=8.5, color=SECONDARY_COLOR,
    )
    return _save(fig, figures_dir, "energy_balance.png")


def _format_energy(value, signed=True):
    """Dos decimales, o '≈ 0' si un aporte es solo error de redondeo."""
    if abs(value) < 1e-6:
        return "≈ 0" if signed else "0.00"
    return f"{value:{'+' if signed else ''}.2f}".replace("-", "−")


def plot_energy_residuals(residuals, dt, figures_dir):
    """Barras con el residuo energético de cada etapa integrada con Euler."""
    labels = {
        "launch_residual": "1. Lanzamiento",
        "ascent_residual": "2. Ascenso",
        "flight_residual": "3. Vuelo",
        "braking_residual": "4.2. Frenado",
    }
    values = [residuals[key] for key in labels]
    fig, ax = _new_axes("Residuos energéticos numéricos por etapa", "Residuo energético [J]",
                        x_label="")
    ax.bar(list(labels.values()), values, 0.4, color=NUMERICAL_COLOR,
           label=f"Error del método de Euler, Δt = {dt:g} s")
    for position, value in enumerate(values):
        ax.annotate(f"{_format_energy(value)} J", (position, max(value, 0)), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=9)
    ax.axhline(0, color="#c2c2c2", linewidth=0.8)
    ax.tick_params(axis="x", length=0, labelcolor=TEXT_COLOR)
    ax.grid(axis="x", visible=False)
    ax.set_ylim(top=1.2 * max(values))
    ax.legend(loc="upper right")
    fig.supxlabel(
        "El choque no figura porque se resuelve con una actualización algebraica, sin integración.\n"
        "Los residuos no son energía física: tienden a cero al reducir Δt.",
        x=0.02, ha="left", multialignment="left", fontsize=8.5, color=SECONDARY_COLOR,
    )
    return _save(fig, figures_dir, "numerical_energy_residuals.png")


def plot_global_convergence(table, figures_dir):
    """Error absoluto frente a dt, en escala logarítmica y agrupado por unidad."""
    panels = [
        ("Velocidades", "Error absoluto [m/s]", {
            "ramp_entry_velocity": "vA", "ramp_exit_velocity": "vB", "common_velocity": "vC"}),
        ("Distancias", "Error absoluto [m]", {
            "flight_distance": "Distancia de vuelo, D", "braking_distance": "Distancia de frenado"}),
        ("Tiempo de vuelo", "Error absoluto [s]", {"flight_time": "Tiempo de vuelo"}),
        ("Energías", "Error absoluto [J]", {
            "energy_lost": "Pérdida en el choque", "launch_residual": "Residuo del lanzamiento",
            "flight_residual": "Residuo del vuelo", "braking_residual": "Residuo del frenado"}),
    ]
    styles = [("#6a4ce2", "o", 9), ("#00b894", "s", 5.5), ("#ec4647", "^", 7), (TEXT_COLOR, "D", 5)]

    fig, axes = plt.subplots(2, 2, figsize=(9, 8), layout="constrained")
    fig.suptitle("Convergencia global del método de Euler", x=0.02, ha="left",
                 fontsize=12, fontweight="bold")
    for ax, (title, y_label, series) in zip(axes.flat, panels):
        largest = 0.0
        smallest = np.inf
        for (key, label), (color, marker, size) in zip(series.items(), styles):
            rows = table.loc[key]
            steps, errors = rows["dt [s]"].to_numpy(), rows["Error absoluto"].to_numpy()
            finest = steps.argmin()
            ax.plot(steps, errors[finest] * steps / steps[finest], color=SECONDARY_COLOR,
                    linewidth=1, linestyle=(0, (6, 4)), zorder=2)
            ax.plot(steps, errors, linestyle="none", marker=marker, markersize=size,
                    markerfacecolor=color, markeredgecolor="white", markeredgewidth=0.8, zorder=3,
                    label=f"{label} (p = {rows['Orden observado'].iloc[0]:.3f})")
            largest, smallest = max(largest, errors.max()), min(smallest, errors.min())
        ax.set_xscale("log")
        ax.set_yscale("log")
        # Espacio superior para la leyenda, en proporción a las décadas que ocupan los datos
        legend_fraction = 0.08 + 0.06 * len(series)
        headroom = np.log10(largest / smallest) * legend_fraction / (1 - legend_fraction)
        ax.set_ylim(smallest / 2, largest * 10**headroom)
        ax.set_title(title, loc="left", fontsize=10.5, pad=6)
        ax.set_xlabel("Paso temporal, Δt [s]")
        ax.set_ylabel(y_label)
        ax.set_xticks(steps, [f"{step:g}" for step in steps], fontsize=8)
        ax.minorticks_off()
        ax.legend(loc="upper left", fontsize=8.5)
    fig.supxlabel(
        "Error respecto de la solución analítica global. Línea de trazos: referencia de primer "
        "orden (error ∝ Δt).\np: orden de convergencia observado (ajuste log-log). El residuo del "
        "ascenso se omite porque es solo redondeo.",
        x=0.02, ha="left", multialignment="left", fontsize=8.5, color=SECONDARY_COLOR,
    )
    return _save(fig, figures_dir, "global_convergence.png")
