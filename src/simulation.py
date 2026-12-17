"""Ejecución encadenada de las cuatro etapas.

Cada etapa recibe como condición inicial el resultado de la anterior.
"""

from dataclasses import dataclass

import pandas as pd

from src.parameters import DT, DY
from src.stage_1 import simulate_stage_1
from src.stage_2 import simulate_stage_2
from src.stage_3 import simulate_stage_3
from src.stage_4 import collide, simulate_braking


@dataclass(frozen=True)
class Operation:
    """Tablas de estados de la operación completa, una por proceso."""

    launch: pd.DataFrame
    ascent: pd.DataFrame
    flight: pd.DataFrame
    collision: pd.DataFrame
    braking: pd.DataFrame


def run_operation(dt=DT, dy=DY):
    """Simula las cuatro etapas con los pasos de integración indicados.

    Si la cápsula no llega al final de la rampa, interrumpe la ejecución con un error
    que informa la altura alcanzada.
    """
    launch = simulate_stage_1(dt)

    ascent, reached_top = simulate_stage_2(launch["velocity_m_s"].iloc[-1], dy)
    if not reached_top:
        height = f"{ascent['height_m'].iloc[-1]:.3f}".replace(".", ",")
        raise RuntimeError(
            "La cápsula no tiene energía suficiente para completar el ascenso: "
            f"se detiene a {height} m de altura, antes del final de la rampa."
        )

    flight = simulate_stage_3(ascent["velocity_m_s"].iloc[-1], dt)
    impact = flight.iloc[-1]
    collision = collide(impact["vx_m_s"], impact["vy_m_s"])
    braking = simulate_braking(collision["capsule_vx_m_s"].iloc[1], dt)
    return Operation(launch, ascent, flight, collision, braking)
