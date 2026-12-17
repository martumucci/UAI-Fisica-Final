"""Método de Euler explícito para sistemas de ecuaciones diferenciales ordinarias.

La variable independiente `s` es genérica: representa el tiempo en las etapas
1, 3 y 4, y la altura en la etapa 2.
"""

import numpy as np


def euler_step(derivatives, s, state, step):
    """Avanza un paso: Y[n+1] = Y[n] + f(s[n], Y[n]) * step.

    Todas las componentes se actualizan a la vez a partir del estado anterior.
    """
    return state + derivatives(s, state) * step


def integrate_euler(derivatives, initial_state, step, event, max_steps=1_000_000):
    """Integra desde s = 0 hasta que `event(s, state)` se anula o cambia de signo.

    Parámetros
    ----------
    derivatives : función f(s, Y) que devuelve dY/ds como arreglo de NumPy.
    initial_state : estado inicial Y[0].
    step : paso de integración, en las unidades de s.
    event : función g(s, Y) que vale cero en la condición de finalización.
    max_steps : límite de seguridad por si el evento nunca ocurre.

    Si el último paso sobrepasa el evento, se lo recorta por interpolación
    lineal. Como Euler supone derivadas constantes dentro de cada paso, esto
    equivale a dar un último paso de Euler más corto, de tamaño fraction * step.

    Devuelve los valores de s (n,) y los estados (n, número de variables).
    """
    s_values = [0.0]
    states = [np.array(initial_state, dtype=float)]

    for n in range(max_steps):
        # s = n * step evita acumular el error de redondeo de sumas sucesivas
        s, state = n * step, states[-1]
        next_s = (n + 1) * step
        next_state = euler_step(derivatives, s, state, step)

        # Un cambio de signo indica que la condición final se cumple dentro de este paso
        event_before, event_after = event(s, state), event(next_s, next_state)
        if event_before * event_after <= 0:
            fraction = event_before / (event_before - event_after)
            s_values.append(s + fraction * step)
            states.append(state + fraction * (next_state - state))
            return np.array(s_values), np.array(states)

        s_values.append(next_s)
        states.append(next_state)

    raise RuntimeError(
        f"La simulación no alcanzó la condición de finalización en {max_steps} pasos."
    )
