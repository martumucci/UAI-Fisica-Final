"""Ejecución encadenada de las cuatro etapas numéricas.

Cada etapa recibe el resultado numérico de la anterior. Este módulo no exporta
archivos ni usa las soluciones analíticas, de modo que la operación completa se
puede repetir con distintos pasos de integración.
"""

from dataclasses import dataclass
from typing import Optional

import pandas as pd

from src.parameters import DT, DY
from src.stage_1 import simulate_stage_1
from src.stage_2 import simulate_stage_2
from src.stage_3 import simulate_stage_3
from src.stage_4 import collide, simulate_braking


@dataclass(frozen=True)
class Operation:
    """Tablas de estados de una ejecución completa y los pasos utilizados.

    Si la cápsula no completa el ascenso, las etapas posteriores quedan en None.
    """

    dt: float
    dy: float
    launch: pd.DataFrame
    ascent: pd.DataFrame
    flight: Optional[pd.DataFrame] = None
    collision: Optional[pd.DataFrame] = None
    braking: Optional[pd.DataFrame] = None

    @property
    def completed(self):
        return self.braking is not None


def run_operation(dt=DT, dy=DY):
    """Simula las cuatro etapas con los pasos de integración indicados."""
    launch = simulate_stage_1(dt)
    ascent, reached_top = simulate_stage_2(launch["velocity_m_s"].iloc[-1], dy)
    if not reached_top:
        return Operation(dt, dy, launch, ascent)

    flight = simulate_stage_3(ascent["velocity_m_s"].iloc[-1], dt)
    impact = flight.iloc[-1]
    collision = collide(impact["vx_m_s"], impact["vy_m_s"])
    braking = simulate_braking(collision["capsule_vx_m_s"].iloc[1], dt)
    return Operation(dt, dy, launch, ascent, flight, collision, braking)


def summarize(operation):
    """Principales magnitudes numéricas de una operación completa."""
    launch_end = operation.launch.iloc[-1]
    ascent_start, ascent_end = operation.ascent.iloc[0], operation.ascent.iloc[-1]
    impact = operation.flight.iloc[-1]
    before, after = operation.collision.iloc[0], operation.collision.iloc[1]
    braking_end = operation.braking.iloc[-1]

    return {
        "launch_acceleration": launch_end["acceleration_m_s2"],
        "launch_time": launch_end["time_s"],
        "ramp_entry_velocity": launch_end["velocity_m_s"],
        "ramp_exit_velocity": ascent_end["velocity_m_s"],
        "energy_conversion_percentage":
            100 * ascent_end["potential_energy_j"] / ascent_start["kinetic_energy_j"],
        "flight_time": impact["time_s"],
        "flight_distance": impact["x_m"],
        "impact_vx": impact["vx_m_s"],
        "impact_vy": impact["vy_m_s"],
        "impact_speed": impact["speed_m_s"],
        "common_velocity": after["capsule_vx_m_s"],
        "energy_lost": before["mechanical_energy_j"] - after["mechanical_energy_j"],
        "braking_time": braking_end["time_s"],
        "braking_distance": braking_end["position_m"],
    }
