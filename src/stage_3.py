"""Etapa 3: vuelo de la cápsula (tiro oblicuo).

Se desprecia la resistencia del aire: el movimiento es uniforme en la horizontal y
uniformemente variado en la vertical.

El origen horizontal es la proyección sobre el suelo del punto de salida de la
rampa, y el tiempo se mide desde el instante del despegue.
"""

import numpy as np
import pandas as pd

from src.numerical import integrate_euler
from src.parameters import DT, G, H, M1, THETA_DEG


def derivatives(time, state):
    """Sistema de EDO con estado [x, y, vx, vy]. La única fuerza es el peso.

    dx/dt = vx, dy/dt = vy, dvx/dt = 0, dvy/dt = -g.
    """
    _, _, vx, vy = state
    return np.array([vx, vy, 0.0, -G])


def ground_level(time, state):
    """Altura sobre el suelo: se anula en el impacto.

    Como la cápsula parte de y = h > 0, el primer cambio de signo de la altura
    ocurre necesariamente durante el descenso.
    """
    return state[1]


def simulate_stage_3(initial_velocity, dt=DT):
    """Simula el vuelo a partir del módulo de la velocidad de salida de la rampa.

    Devuelve una tabla con un estado por iteración. Las energías se calculan a
    partir de cada estado, sin imponer la conservación de la energía mecánica.
    """
    theta = np.radians(THETA_DEG)
    initial_state = [
        0.0,
        H,
        initial_velocity * np.cos(theta),
        initial_velocity * np.sin(theta),
    ]
    times, states = integrate_euler(derivatives, initial_state, dt, ground_level)

    x, y, vx, vy = states.T
    kinetic_energy = 0.5 * M1 * (vx**2 + vy**2)
    potential_energy = M1 * G * y

    return pd.DataFrame(
        {
            "time_s": times,
            "x_m": x,
            "y_m": y,
            "vx_m_s": vx,
            "vy_m_s": vy,
            "speed_m_s": np.sqrt(vx**2 + vy**2),
            "kinetic_energy_j": kinetic_energy,
            "potential_energy_j": potential_energy,
            "mechanical_energy_j": kinetic_energy + potential_energy,
        }
    )
