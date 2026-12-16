"""Etapa 2: ascenso por la rampa sin rozamiento (modelo numérico).

La variable independiente es la altura, no el tiempo: el enunciado no define la
forma de la rampa y la evolución de la energía con la altura no depende de ella.
"""

import numpy as np
import pandas as pd

from src.numerical import integrate_euler
from src.parameters import DY, G, H, M1


def derivatives(height, state):
    """Sistema de EDO con estado [Ec, Epg]: dEc/dy = -m1*g, dEpg/dy = m1*g."""
    weight = M1 * G
    return np.array([-weight, weight])


def ramp_top(height, state):
    """Distancia vertical al borde de la rampa: se anula cuando y = h."""
    return height - H


def kinetic_energy_exhausted(height, state):
    """Energía cinética disponible: se anula cuando la cápsula se detiene."""
    return state[0]


def simulate_stage_2(initial_velocity, dy=DY):
    """Simula el ascenso a partir de la velocidad al pie de la rampa.

    Devuelve una tabla con un estado por iteración y un booleano que indica si
    la cápsula alcanzó la altura h. Si la energía no alcanza, la tabla termina
    en la altura donde la energía cinética se anula.
    """
    initial_state = [0.5 * M1 * initial_velocity**2, 0.0]

    heights, states = integrate_euler(derivatives, initial_state, dy, ramp_top)
    reached_top = bool(states[-1, 0] >= 0)
    if not reached_top:
        heights, states = integrate_euler(
            derivatives, initial_state, dy, kinetic_energy_exhausted
        )

    kinetic_energy, potential_energy = states[:, 0], states[:, 1]
    # Si la cápsula se detiene, el redondeo puede dejar Ec apenas por debajo de 0
    velocity = np.sqrt(2 * np.maximum(kinetic_energy, 0.0) / M1)

    table = pd.DataFrame(
        {
            "height_m": heights,
            "velocity_m_s": velocity,
            "kinetic_energy_j": kinetic_energy,
            "potential_energy_j": potential_energy,
            "mechanical_energy_j": kinetic_energy + potential_energy,
        }
    )
    return table, reached_top
