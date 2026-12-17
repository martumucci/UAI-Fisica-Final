"""Etapa 1: lanzamiento horizontal con propulsión y rozamiento.

La cápsula parte del reposo en x = 0 y recorre la pista hasta x = L. Como las
fuerzas son constantes, el movimiento es rectilíneo uniformemente variado.
"""

import numpy as np
import pandas as pd

from src.numerical import integrate_euler
from src.parameters import DT, F, G, L, M1, MU


def normal_force():
    """Fuerza normal, N = m1*g: en la pista horizontal compensa el peso."""
    return M1 * G


def friction_force():
    """Módulo de la fuerza de rozamiento cinético, Fr = mu*N."""
    return MU * normal_force()


def compute_acceleration():
    """Segunda ley de Newton en la dirección del movimiento: a = (F - Fr) / m1."""
    return (F - friction_force()) / M1


def derivatives(time, state):
    """Sistema de EDO con estado [x, vx]: dx/dt = vx, dvx/dt = a."""
    _, velocity = state
    return np.array([velocity, compute_acceleration()])


def track_end(time, state):
    """Distancia al final de la pista: se anula cuando x = L."""
    return state[0] - L


def simulate_stage_1(dt=DT):
    """Simula la etapa 1 y devuelve una tabla con un estado por iteración."""
    times, states = integrate_euler(
        derivatives, initial_state=[0.0, 0.0], step=dt, event=track_end
    )
    accelerations = [derivatives(t, state)[1] for t, state in zip(times, states)]

    return pd.DataFrame(
        {
            "time_s": times,
            "position_m": states[:, 0],
            "velocity_m_s": states[:, 1],
            "acceleration_m_s2": accelerations,
        }
    )
