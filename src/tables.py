"""Tablas de resultados físicos y exportación de los estados de la simulación."""

import pandas as pd

from src import stage_1, stage_4
from src.parameters import SAMPLE_EVERY

# Magnitudes que se incluyen en la tabla consolidada, main_results.csv
MAIN_RESULTS = [
    "Aceleración durante el lanzamiento",
    "Tiempo de recorrido de la pista",
    "Velocidad al finalizar la pista, vA",
    "Velocidad de despegue, vB",
    "Energía cinética transformada en potencial",
    "Tiempo de vuelo",
    "Altura máxima",
    "Distancia horizontal de vuelo, D",
    "Módulo de la velocidad de impacto",
    "Velocidad común después del choque, vC",
    "Energía mecánica perdida en el choque",
    "Trabajo del rozamiento en el frenado, L_Fr",
    "Tiempo de frenado",
    "Distancia de frenado",
]


def _results_table(rows):
    """Tabla de resultados a partir de filas (magnitud, valor, unidad)."""
    return pd.DataFrame(rows, columns=["Magnitud", "Valor", "Unidad"])


def launch_results(launch):
    """Resultados de la etapa 1."""
    end = launch.iloc[-1]
    return _results_table(
        [
            ("Fuerza normal, N", stage_1.normal_force(), "N"),
            ("Fuerza de rozamiento, Fr", stage_1.friction_force(), "N"),
            ("Aceleración durante el lanzamiento", end["acceleration_m_s2"], "m/s²"),
            ("Tiempo de recorrido de la pista", end["time_s"], "s"),
            ("Velocidad al finalizar la pista, vA", end["velocity_m_s"], "m/s"),
        ]
    )


def ascent_results(ascent):
    """Resultados de la etapa 2."""
    start, end = ascent.iloc[0], ascent.iloc[-1]
    converted = 100 * end["potential_energy_j"] / start["kinetic_energy_j"]
    return _results_table(
        [
            ("Velocidad al ingresar a la rampa, vA", start["velocity_m_s"], "m/s"),
            ("Energía cinética inicial, Ec", start["kinetic_energy_j"], "J"),
            ("Energía cinética final, Ec", end["kinetic_energy_j"], "J"),
            ("Energía potencial gravitatoria inicial, Epg", start["potential_energy_j"], "J"),
            ("Energía potencial gravitatoria final, Epg", end["potential_energy_j"], "J"),
            ("Energía mecánica total, EMT", end["mechanical_energy_j"], "J"),
            ("Velocidad de despegue, vB", end["velocity_m_s"], "m/s"),
            ("Energía cinética transformada en potencial", converted, "%"),
        ]
    )


def flight_results(flight):
    """Resultados de la etapa 3."""
    start, impact = flight.iloc[0], flight.iloc[-1]
    return _results_table(
        [
            ("Velocidad horizontal inicial, vx", start["vx_m_s"], "m/s"),
            ("Velocidad vertical inicial, vy", start["vy_m_s"], "m/s"),
            ("Tiempo de vuelo", impact["time_s"], "s"),
            ("Distancia horizontal de vuelo, D", impact["x_m"], "m"),
            ("Altura máxima", flight["y_m"].max(), "m"),
            ("Velocidad horizontal de impacto, vx", impact["vx_m_s"], "m/s"),
            ("Velocidad vertical de impacto, vy", impact["vy_m_s"], "m/s"),
            ("Módulo de la velocidad de impacto", impact["speed_m_s"], "m/s"),
        ]
    )


def interception_results(collision, braking):
    """Resultados de la etapa 4: choque y frenado."""
    before, after = collision.iloc[0], collision.iloc[1]
    energy_lost = before["mechanical_energy_j"] - after["mechanical_energy_j"]
    end = braking.iloc[-1]
    return _results_table(
        [
            ("Cantidad de movimiento horizontal antes del choque, px",
             before["total_px_kg_m_s"], "kg·m/s"),
            ("Cantidad de movimiento horizontal después del choque, px",
             after["total_px_kg_m_s"], "kg·m/s"),
            ("Velocidad común después del choque, vC", after["capsule_vx_m_s"], "m/s"),
            ("Energía mecánica antes del choque, EMT", before["mechanical_energy_j"], "J"),
            ("Energía mecánica después del choque, EMT", after["mechanical_energy_j"], "J"),
            ("Energía mecánica perdida en el choque", energy_lost, "J"),
            ("Fuerza de rozamiento en el frenado, Fr", stage_4.friction_force(), "N"),
            ("Aceleración durante el frenado", end["acceleration_m_s2"], "m/s²"),
            ("Trabajo del rozamiento en el frenado, L_Fr", end["friction_work_j"], "J"),
            ("Tiempo de frenado", end["time_s"], "s"),
            ("Distancia de frenado", end["position_m"], "m"),
        ]
    )


def operation_results(operation):
    """Tablas de resultados de las cuatro etapas, identificadas por su nombre."""
    return {
        "1. La base de lanzamiento": launch_results(operation.launch),
        "2. El ascenso": ascent_results(operation.ascent),
        "3. El vuelo": flight_results(operation.flight),
        "4. La intercepción y el frenado": interception_results(
            operation.collision, operation.braking
        ),
    }


def main_results(results):
    """Tabla consolidada con los principales resultados de toda la operación."""
    table = pd.concat(results, names=["Etapa"]).reset_index(level="Etapa")
    table = table.set_index("Magnitud").loc[MAIN_RESULTS].reset_index()
    return table[["Etapa", "Magnitud", "Valor", "Unidad"]]


def sample_states(states):
    """Un estado de cada SAMPLE_EVERY iteraciones, más el final.

    La columna `step` conserva el número de iteración de cada estado.
    """
    last = len(states) - 1
    rows = [*range(0, last, SAMPLE_EVERY), last]
    return states.iloc[rows].reset_index(names="step")


def _save(table, path):
    """Guarda una tabla en CSV, sin redondear. `utf-8-sig` permite que Excel lea las tildes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def export_results(results, results_dir):
    """Exporta una tabla por etapa y la tabla consolidada."""
    tables_dir = results_dir / "tables"
    paths = [
        _save(table, tables_dir / f"stage_{number}_results.csv")
        for number, table in enumerate(results.values(), start=1)
    ]
    return [*paths, _save(main_results(results), tables_dir / "main_results.csv")]


def export_states(operation, results_dir):
    """Exporta los estados simulados.

    Las etapas integradas en el tiempo tienen miles de iteraciones: se guarda una
    tabla reducida en `states` y la completa en `full_states`, que no se incluye en
    el repositorio por su tamaño.
    """
    states_dir, full_dir = results_dir / "states", results_dir / "full_states"
    paths = [
        _save(operation.ascent, states_dir / "stage_2_states.csv"),
        _save(operation.collision, states_dir / "stage_4_collision_states.csv"),
    ]
    for name, states in [
        ("stage_1_states", operation.launch),
        ("stage_3_states", operation.flight),
        ("stage_4_braking_states", operation.braking),
    ]:
        paths.append(_save(sample_states(states), states_dir / f"{name}_sampled.csv"))
        paths.append(_save(states, full_dir / f"{name}.csv"))
    return paths
