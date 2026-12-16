"""Etapa 4: colisión perfectamente inelástica y frenado por rozamiento.

La colisión es un evento instantáneo y se resuelve con una actualización
algebraica. El frenado se integra con Euler explícito, con el tiempo y la
posición medidos desde el impacto.
"""

import numpy as np
import pandas as pd

from src.numerical import integrate_euler
from src.parameters import DT, G, M1, M2, MU

TOTAL_MASS = M1 + M2


def collide(vx_impact, vy_impact):
    """Estado del sistema inmediatamente antes y después del choque.

    Se conserva la cantidad de movimiento horizontal; la componente vertical de
    la velocidad se anula por el impulso de la normal. Devuelve una tabla de dos
    filas, 'before' y 'after'. A nivel del suelo Epg = 0, así que la energía
    mecánica coincide con la cinética.
    """
    px_initial = M1 * vx_impact
    common_velocity = px_initial / TOTAL_MASS

    return pd.DataFrame(
        {
            "instant": ["before", "after"],
            "capsule_vx_m_s": [vx_impact, common_velocity],
            "capsule_vy_m_s": [vy_impact, 0.0],
            "vehicle_vx_m_s": [0.0, common_velocity],
            "capsule_px_kg_m_s": [px_initial, M1 * common_velocity],
            "vehicle_px_kg_m_s": [0.0, M2 * common_velocity],
            "total_px_kg_m_s": [px_initial, TOTAL_MASS * common_velocity],
            "mechanical_energy_j": [
                0.5 * M1 * (vx_impact**2 + vy_impact**2),
                0.5 * TOTAL_MASS * common_velocity**2,
            ],
        }
    )


def friction_force():
    """Módulo de la fuerza de rozamiento sobre el conjunto."""
    normal_force = TOTAL_MASS * G
    return MU * normal_force


def derivatives(time, state):
    """Sistema de EDO con estado [x, vx]: dx/dt = vx, dvx/dt = -Fr / masa total."""
    _, velocity = state
    return np.array([velocity, -friction_force() / TOTAL_MASS])


def standstill(time, state):
    """Velocidad del conjunto: se anula cuando se detiene."""
    return state[1]


def simulate_braking(initial_velocity, dt=DT):
    """Simula el frenado y devuelve una tabla con un estado por iteración.

    El trabajo del rozamiento se calcula con el desplazamiento numérico, y el
    residuo energético (Ec - Ec inicial) - L_Fr se informa sin corregirlo.
    """
    times, states = integrate_euler(derivatives, [0.0, initial_velocity], dt, standstill)

    position, velocity = states.T
    accelerations = [derivatives(t, state)[1] for t, state in zip(times, states)]
    kinetic_energy = 0.5 * TOTAL_MASS * velocity**2
    friction_work = -friction_force() * position

    return pd.DataFrame(
        {
            "time_s": times,
            "position_m": position,
            "velocity_m_s": velocity,
            "acceleration_m_s2": accelerations,
            "kinetic_energy_j": kinetic_energy,
            "friction_work_j": friction_work,
            "energy_residual_j": (kinetic_energy - kinetic_energy[0]) - friction_work,
        }
    )
