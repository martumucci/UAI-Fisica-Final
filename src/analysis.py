"""Comparación de la simulación con la solución analítica y análisis del error.

Las funciones reciben simulaciones ya ejecutadas y devuelven tablas, sin
redondear y sin exportar archivos.
"""

import numpy as np
import pandas as pd

from src.analytical import solve_operation, solve_stage_1
from src.parameters import CONVERGENCE_STEPS, F, G, L, M1, MU
from src.simulation import summarize
from src.stage_1 import simulate_stage_1

# (etapa, clave, magnitud, unidad) de la tabla consolidada
MAGNITUDES = [
    ("1. Lanzamiento", "launch_acceleration", "Aceleración de lanzamiento", "m/s²"),
    ("1. Lanzamiento", "launch_time", "Tiempo de lanzamiento tA", "s"),
    ("1. Lanzamiento", "ramp_entry_velocity", "Velocidad de entrada a la rampa vA", "m/s"),
    ("2. Ascenso", "ramp_exit_velocity", "Velocidad de salida de la rampa vB", "m/s"),
    ("2. Ascenso", "energy_conversion_percentage", "Energía cinética transformada", "%"),
    ("3. Vuelo", "flight_time", "Tiempo de vuelo", "s"),
    ("3. Vuelo", "flight_distance", "Distancia horizontal de vuelo D", "m"),
    ("3. Vuelo", "impact_vx", "Velocidad horizontal de impacto", "m/s"),
    ("3. Vuelo", "impact_vy", "Velocidad vertical de impacto", "m/s"),
    ("3. Vuelo", "impact_speed", "Módulo de la velocidad de impacto", "m/s"),
    ("4.1. Colisión", "common_velocity", "Velocidad posterior al choque vC", "m/s"),
    ("4.1. Colisión", "energy_lost", "Energía perdida en el choque", "J"),
    ("4.2. Frenado", "braking_time", "Tiempo de frenado", "s"),
    ("4.2. Frenado", "braking_distance", "Distancia de frenado", "m"),
]

# (clave, magnitud, unidad, ¿error de primer orden?) del estudio de convergencia.
# El residuo del ascenso es solo redondeo, así que no tiene sentido ajustarle un orden.
CONVERGENCE_MAGNITUDES = [
    ("ramp_entry_velocity", "Velocidad de lanzamiento vA", "m/s", True),
    ("ramp_exit_velocity", "Velocidad de despegue vB", "m/s", True),
    ("flight_time", "Tiempo de vuelo", "s", True),
    ("flight_distance", "Distancia de vuelo D", "m", True),
    ("common_velocity", "Velocidad posterior al choque vC", "m/s", True),
    ("energy_lost", "Energía perdida en el choque", "J", True),
    ("braking_distance", "Distancia de frenado", "m", True),
    ("launch_residual", "Residuo energético del lanzamiento", "J", True),
    ("ascent_residual", "Residuo energético del ascenso", "J", False),
    ("flight_residual", "Residuo energético del vuelo", "J", True),
    ("braking_residual", "Residuo energético del frenado", "J", True),
]

PHYSICAL = "Proceso físico"
INTERNAL = "Transformación interna"
STATE = "Estado del sistema"
NUMERICAL = "Residuo numérico"


def exact_summary(solution):
    """Principales magnitudes de una solución analítica, con las claves de `summarize`."""
    return {
        "launch_acceleration": solution["launch"]["acceleration"],
        "launch_time": solution["launch"]["final_time"],
        "ramp_entry_velocity": solution["launch"]["final_velocity"],
        "ramp_exit_velocity": solution["ascent"]["final_velocity"],
        "energy_conversion_percentage": solution["ascent"]["energy_conversion_percentage"],
        "flight_time": solution["flight"]["flight_time"],
        "flight_distance": solution["flight"]["distance"],
        "impact_vx": solution["flight"]["impact_vx"],
        "impact_vy": solution["flight"]["impact_vy"],
        "impact_speed": solution["flight"]["impact_speed"],
        "common_velocity": solution["collision"]["common_velocity"],
        "energy_lost": solution["collision"]["energy_lost"],
        "braking_time": solution["braking"]["braking_time"],
        "braking_distance": solution["braking"]["braking_distance"],
    }


# --- Validación de cada etapa -------------------------------------------------

def build_comparison(rows):
    """Arma la tabla comparativa a partir de (magnitud, analítico, numérico)."""
    table = pd.DataFrame(rows, columns=["Magnitud", "Analítico", "Numérico"])
    table["Error absoluto"] = (table["Numérico"] - table["Analítico"]).abs()
    table["Error relativo (%)"] = 100 * table["Error absoluto"] / table["Analítico"].abs()
    return table


def compare_launch(operation):
    """La etapa 1 no hereda resultados: tiene una única referencia analítica."""
    exact, final_state = solve_stage_1(), operation.launch.iloc[-1]
    return build_comparison(
        [
            ("Tiempo de recorrido tA [s]", exact["final_time"], final_state["time_s"]),
            ("Velocidad final vA [m/s]", exact["final_velocity"], final_state["velocity_m_s"]),
        ]
    )


def compare_ascent(operation, solution):
    exact, states = solution["ascent"], operation.ascent
    final_state = states.iloc[-1]
    conversion = 100 * final_state["potential_energy_j"] / states["kinetic_energy_j"].iloc[0]
    return build_comparison(
        [
            ("Velocidad de salida vB [m/s]", exact["final_velocity"],
             final_state["velocity_m_s"]),
            ("Energía cinética final [J]", exact["final_kinetic_energy"],
             final_state["kinetic_energy_j"]),
            ("Energía potencial final [J]", exact["final_potential_energy"],
             final_state["potential_energy_j"]),
            ("Energía cinética convertida [%]", exact["energy_conversion_percentage"],
             conversion),
        ]
    )


def compare_flight(operation, solution):
    exact, final_state = solution["flight"], operation.flight.iloc[-1]
    return build_comparison(
        [
            ("Tiempo de vuelo [s]", exact["flight_time"], final_state["time_s"]),
            ("Distancia horizontal D [m]", exact["distance"], final_state["x_m"]),
            ("Velocidad horizontal de impacto [m/s]", exact["impact_vx"], final_state["vx_m_s"]),
            ("Velocidad vertical de impacto [m/s]", exact["impact_vy"], final_state["vy_m_s"]),
            ("Módulo de la velocidad de impacto [m/s]", exact["impact_speed"],
             final_state["speed_m_s"]),
            ("Energía mecánica en el impacto [J]", exact["mechanical_energy"],
             final_state["mechanical_energy_j"]),
        ]
    )


def compare_collision(operation, solution):
    exact = solution["collision"]
    before, after = operation.collision.iloc[0], operation.collision.iloc[1]
    return build_comparison(
        [
            ("Velocidad común vC [m/s]", exact["common_velocity"], after["capsule_vx_m_s"]),
            ("px total antes del choque [kg·m/s]", exact["momentum"], before["total_px_kg_m_s"]),
            ("px total después del choque [kg·m/s]", exact["momentum"], after["total_px_kg_m_s"]),
            ("Energía antes del choque [J]", exact["initial_energy"],
             before["mechanical_energy_j"]),
            ("Energía después del choque [J]", exact["final_energy"],
             after["mechanical_energy_j"]),
            ("Energía perdida [J]", exact["energy_lost"],
             before["mechanical_energy_j"] - after["mechanical_energy_j"]),
        ]
    )


def compare_braking(operation, solution):
    exact, final_state = solution["braking"], operation.braking.iloc[-1]
    return build_comparison(
        [
            ("Tiempo de frenado [s]", exact["braking_time"], final_state["time_s"]),
            ("Distancia de frenado [m]", exact["braking_distance"], final_state["position_m"]),
            ("Trabajo del rozamiento L_Fr [J]", exact["friction_work"],
             final_state["friction_work_j"]),
        ]
    )


def validate(compare, operation):
    """Aplica una comparación de etapa con las referencias global y local."""
    return {
        "Global": compare(operation, solve_operation()),
        "Local": compare(operation, solve_operation(summarize(operation))),
    }


def stage_1_convergence():
    """Error de la etapa 1 para cada paso temporal y orden de convergencia observado."""
    exact = solve_stage_1()
    rows = []
    for dt in CONVERGENCE_STEPS:
        final_state = simulate_stage_1(dt).iloc[-1]
        time_error = abs(final_state["time_s"] - exact["final_time"])
        velocity_error = abs(final_state["velocity_m_s"] - exact["final_velocity"])
        rows.append(
            {
                "dt [s]": dt,
                "Error abs. tA [s]": time_error,
                "Error rel. tA (%)": 100 * time_error / exact["final_time"],
                "Error abs. vA [m/s]": velocity_error,
                "Error rel. vA (%)": 100 * velocity_error / exact["final_velocity"],
            }
        )
    table = pd.DataFrame(rows)
    return table, observed_order(table["dt [s]"], table["Error rel. tA (%)"])


def observed_order(steps, errors):
    """Si error ≈ C * dt^p, el orden p es la pendiente en escala logarítmica."""
    return np.polyfit(np.log(steps), np.log(errors), 1)[0]


# --- Análisis de la operación completa ----------------------------------------

def global_comparison(operation):
    """Tabla consolidada. La etapa 1 no tiene referencia local: no hereda errores."""
    numerical = summarize(operation)
    exact_global = exact_summary(solve_operation())
    exact_local = exact_summary(solve_operation(numerical))

    rows = []
    for stage, key, magnitude, unit in MAGNITUDES:
        value, reference = numerical[key], exact_global[key]
        local = np.nan if stage.startswith("1.") else exact_local[key]
        rows.append(
            {
                "Etapa": stage,
                "Magnitud": magnitude,
                "Unidad": unit,
                "Analítico global": reference,
                "Analítico local": local,
                "Numérico": value,
                "Error abs. global": abs(value - reference),
                "Error rel. global (%)": 100 * abs((value - reference) / reference),
                "Error abs. local": abs(value - local),
                "Error rel. local (%)": 100 * abs((value - local) / local),
            }
        )
    return pd.DataFrame(rows)


def error_propagation(operation):
    """Descompone el error global, con signo, en propagado e introducido en la etapa.

    En la etapa 1 las referencias local y global coinciden y el error propagado
    es nulo. Los porcentajes se refieren al valor analítico global.
    """
    numerical = summarize(operation)
    exact_global = exact_summary(solve_operation())
    exact_local = exact_summary(solve_operation(numerical))

    rows = []
    for stage, key, magnitude, unit in MAGNITUDES:
        reference, local, value = exact_global[key], exact_local[key], numerical[key]
        propagated, introduced, total = local - reference, value - local, value - reference
        rows.append(
            {
                "Etapa": stage,
                "Magnitud": magnitude,
                "Unidad": unit,
                "Error propagado": propagated,
                "Error introducido": introduced,
                "Error global": total,
                "Error propagado (%)": 100 * propagated / abs(reference),
                "Error introducido (%)": 100 * introduced / abs(reference),
                "Error global (%)": 100 * total / abs(reference),
            }
        )
    return pd.DataFrame(rows, index=[key for _, key, _, _ in MAGNITUDES])


def launch_works():
    """Trabajos de la propulsión y del rozamiento sobre la pista de lanzamiento."""
    return F * L, -MU * M1 * G * L


def energy_residuals(operation):
    """Discrepancias energéticas numéricas de cada etapa integrada con Euler."""
    propulsion_work, friction_work = launch_works()
    launch_velocity = operation.launch["velocity_m_s"]
    launch_kinetic_change = 0.5 * M1 * (launch_velocity.iloc[-1]**2 - launch_velocity.iloc[0]**2)
    ascent_energy = operation.ascent["mechanical_energy_j"]
    flight_energy = operation.flight["mechanical_energy_j"]

    return {
        "launch_residual": launch_kinetic_change - (propulsion_work + friction_work),
        "ascent_residual": ascent_energy.iloc[-1] - ascent_energy.iloc[0],
        "flight_residual": flight_energy.iloc[-1] - flight_energy.iloc[0],
        "braking_residual": operation.braking["energy_residual_j"].iloc[-1],
    }


def energy_balance(operation):
    """Balance de la energía mecánica total (EMT) de toda la operación.

    Solo los procesos físicos y los residuos numéricos aportan a EMT. Las
    transformaciones internas y los estados se incluyen como información.
    """
    propulsion_work, launch_friction = launch_works()
    residuals = energy_residuals(operation)
    ascent, flight, braking = operation.ascent, operation.flight, operation.braking
    before, after = operation.collision["mechanical_energy_j"]
    braking_friction = braking["friction_work_j"].iloc[-1]

    def change(states, column):
        return states[column].iloc[-1] - states[column].iloc[0]

    exact = solve_operation()
    exact_potential = exact["ascent"]["final_potential_energy"]
    exact_before = exact["collision"]["initial_energy"]
    exact_after = exact["collision"]["final_energy"]

    rows = [
        ("1. Lanzamiento", "Trabajo de la propulsión L_F", PHYSICAL,
         propulsion_work, propulsion_work),
        ("1. Lanzamiento", "Trabajo del rozamiento L_Fr", PHYSICAL,
         launch_friction, launch_friction),
        ("1. Lanzamiento", "Residuo energético", NUMERICAL, 0.0, residuals["launch_residual"]),
        ("2. Ascenso", "Variación de energía cinética", INTERNAL,
         -exact_potential, change(ascent, "kinetic_energy_j")),
        ("2. Ascenso", "Variación de energía potencial", INTERNAL,
         exact_potential, change(ascent, "potential_energy_j")),
        ("2. Ascenso", "Residuo energético", NUMERICAL, 0.0, residuals["ascent_residual"]),
        ("3. Vuelo", "Variación de energía cinética", INTERNAL,
         exact_potential, change(flight, "kinetic_energy_j")),
        ("3. Vuelo", "Variación de energía potencial", INTERNAL,
         -exact_potential, change(flight, "potential_energy_j")),
        ("3. Vuelo", "Residuo energético", NUMERICAL, 0.0, residuals["flight_residual"]),
        ("4.1. Colisión", "Energía mecánica anterior al choque", STATE, exact_before, before),
        ("4.1. Colisión", "Energía perdida en el choque", PHYSICAL,
         -exact["collision"]["energy_lost"], after - before),
        ("4.1. Colisión", "Energía mecánica posterior al choque", STATE, exact_after, after),
        ("4.2. Frenado", "Variación de energía cinética", STATE,
         -exact_after, change(braking, "kinetic_energy_j")),
        ("4.2. Frenado", "Trabajo del rozamiento L_Fr", PHYSICAL,
         exact["braking"]["friction_work"], braking_friction),
        ("4.2. Frenado", "Residuo energético", NUMERICAL, 0.0, residuals["braking_residual"]),
    ]
    table = pd.DataFrame(
        rows, columns=["Etapa", "Concepto", "Naturaleza", "Analítico [J]", "Numérico [J]"]
    )
    contributes = table["Naturaleza"].isin([PHYSICAL, NUMERICAL])
    table["Aporte a EMT [J]"] = table["Numérico [J]"].where(contributes, 0.0)
    table["EMT acumulada [J]"] = table["Aporte a EMT [J]"].cumsum()
    return table


def energy_closure_error(operation, balance):
    """Máxima diferencia entre la EMT acumulada en el balance y la simulada.

    Se evalúa al final de cada etapa, y verifica que no falte ningún término y
    que cada etapa comience con la energía con la que terminó la anterior.
    """
    accumulated = balance.groupby("Etapa", sort=False)["EMT acumulada [J]"].last()
    simulated = [
        0.5 * M1 * operation.launch["velocity_m_s"].iloc[-1]**2,
        operation.ascent["mechanical_energy_j"].iloc[-1],
        operation.flight["mechanical_energy_j"].iloc[-1],
        operation.collision["mechanical_energy_j"].iloc[-1],
        operation.braking["kinetic_energy_j"].iloc[-1],
    ]
    return np.abs(accumulated.to_numpy() - np.array(simulated)).max()


def global_convergence(operations):
    """Error global de cada magnitud para cada ejecución y orden observado.

    Los residuos energéticos se comparan con cero, su valor exacto, y por eso no
    tienen error relativo.
    """
    exact = exact_summary(solve_operation())
    results = [(op.dt, {**summarize(op), **energy_residuals(op)}) for op in operations]

    tables = []
    for key, magnitude, unit, first_order in CONVERGENCE_MAGNITUDES:
        reference = exact.get(key, 0.0)
        table = pd.DataFrame(
            {
                "Magnitud": magnitude,
                "Unidad": unit,
                "dt [s]": [dt for dt, _ in results],
                "Analítico global": reference,
                "Numérico": [values[key] for _, values in results],
            },
            index=[key] * len(results),
        )
        errors = (table["Numérico"] - reference).abs()
        table["Error absoluto"] = errors
        table["Error relativo (%)"] = 100 * errors / abs(reference) if reference else np.nan
        table["Orden observado"] = (
            observed_order(table["dt [s]"], errors) if first_order else np.nan
        )
        tables.append(table)
    return pd.concat(tables)


def precision_comparison(operations):
    """Compara la solución analítica con ejecuciones de distinto paso temporal."""
    exact = exact_summary(solve_operation())
    table = pd.DataFrame(
        [(stage, magnitude, unit, exact[key]) for stage, key, magnitude, unit in MAGNITUDES],
        columns=["Etapa", "Magnitud", "Unidad", "Analítico"],
    )
    for operation in operations:
        numerical = summarize(operation)
        label = f"dt = {operation.dt:g} s"
        table[f"Numérico, {label}"] = [numerical[key] for _, key, _, _ in MAGNITUDES]
        error = (table[f"Numérico, {label}"] - table["Analítico"]).abs()
        table[f"Error absoluto, {label}"] = error
        table[f"Error relativo (%), {label}"] = 100 * error / table["Analítico"].abs()
    return table
