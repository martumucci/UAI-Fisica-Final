"""Soluciones analíticas de referencia.

Se usan exclusivamente para validar la simulación: ningún módulo numérico
importa este archivo.
"""

import numpy as np

from src.parameters import F, G, H, L, M1, M2, MU, THETA_DEG


def solve_stage_1():
    """Etapa 1: movimiento rectilíneo uniformemente acelerado desde el reposo."""
    normal_force = M1 * G
    friction_force = MU * normal_force
    acceleration = (F - friction_force) / M1
    final_time = np.sqrt(2 * L / acceleration)
    final_velocity = acceleration * final_time

    return {
        "normal_force": normal_force,
        "friction_force": friction_force,
        "acceleration": acceleration,
        "final_time": final_time,
        "final_velocity": final_velocity,
    }


def stage_1_curves(n_points=300):
    """Curvas exactas x(t) y v(t) de la etapa 1, para los gráficos."""
    solution = solve_stage_1()
    time = np.linspace(0.0, solution["final_time"], n_points)
    position = 0.5 * solution["acceleration"] * time**2
    velocity = solution["acceleration"] * time
    return time, position, velocity


def stage_2_curves(initial_velocity, height):
    """Expresiones exactas de Ec(y), Epg(y) y v(y) en la etapa 2."""
    potential_energy = M1 * G * height
    kinetic_energy = 0.5 * M1 * initial_velocity**2 - potential_energy
    velocity = np.sqrt(initial_velocity**2 - 2 * G * height)
    return kinetic_energy, potential_energy, velocity


def solve_stage_2(initial_velocity):
    """Etapa 2: conservación de la energía mecánica entre y = 0 e y = h.

    La velocidad al pie de la rampa es un argumento para poder comparar con la
    simulación de forma global (vA analítica) y local (misma vA numérica).
    """
    kinetic_energy, potential_energy, velocity = stage_2_curves(initial_velocity, H)
    return {
        "final_velocity": velocity,
        "final_kinetic_energy": kinetic_energy,
        "final_potential_energy": potential_energy,
        "energy_conversion_percentage": (2 * G * H / initial_velocity**2) * 100,
    }


def solve_stage_3(initial_velocity):
    """Etapa 3: tiro oblicuo desde la altura h hasta el suelo.

    Igual que en la etapa 2, la velocidad de salida es un argumento para poder
    hacer la validación global (vB analítica) y la local (misma vB numérica).
    """
    theta = np.radians(THETA_DEG)
    vx0 = initial_velocity * np.cos(theta)
    vy0 = initial_velocity * np.sin(theta)
    flight_time = (vy0 + np.sqrt(vy0**2 + 2 * G * H)) / G
    impact_vy = vy0 - G * flight_time

    return {
        "vx0": vx0,
        "vy0": vy0,
        "flight_time": flight_time,
        "distance": vx0 * flight_time,
        "impact_vx": vx0,
        "impact_vy": impact_vy,
        "impact_speed": np.sqrt(vx0**2 + impact_vy**2),
        "mechanical_energy": 0.5 * M1 * initial_velocity**2 + M1 * G * H,
    }


def stage_3_curves(initial_velocity, n_points=300):
    """Curvas exactas de la etapa 3 entre el despegue y el impacto."""
    solution = solve_stage_3(initial_velocity)
    time = np.linspace(0.0, solution["flight_time"], n_points)
    return {
        "time": time,
        "x": solution["vx0"] * time,
        "y": H + solution["vy0"] * time - 0.5 * G * time**2,
        "vx": np.full(n_points, solution["vx0"]),
        "vy": solution["vy0"] - G * time,
    }


def solve_stage_4_collision(vx_impact, vy_impact):
    """Etapa 4.1: choque perfectamente inelástico con el vehículo en reposo.

    Las energías se calculan con expresiones equivalentes a las de la simulación
    pero distintas, para que la comparación sea una verificación independiente:
    la energía final como px² / (2 M), y la perdida como la energía del movimiento
    vertical más la del movimiento relativo horizontal (con la masa reducida).
    """
    total_mass = M1 + M2
    reduced_mass = M1 * M2 / total_mass
    momentum = M1 * vx_impact

    return {
        "common_velocity": momentum / total_mass,
        "momentum": momentum,
        "initial_energy": 0.5 * M1 * (vx_impact**2 + vy_impact**2),
        "final_energy": momentum**2 / (2 * total_mass),
        "energy_lost": 0.5 * M1 * vy_impact**2 + 0.5 * reduced_mass * vx_impact**2,
    }


def solve_stage_4_braking(initial_velocity):
    """Etapa 4.2: frenado uniforme hasta el reposo."""
    return {
        "braking_time": initial_velocity / (MU * G),
        "braking_distance": initial_velocity**2 / (2 * MU * G),
        "friction_work": -0.5 * (M1 + M2) * initial_velocity**2,
    }


def stage_4_braking_curves(initial_velocity, n_points=300):
    """Curvas exactas x(t) y v(t) del frenado."""
    braking_time = solve_stage_4_braking(initial_velocity)["braking_time"]
    time = np.linspace(0.0, braking_time, n_points)
    return {
        "time": time,
        "x": initial_velocity * time - 0.5 * MU * G * time**2,
        "v": initial_velocity - MU * G * time,
    }


def solve_operation(stage_inputs=None):
    """Encadena las soluciones exactas de las cuatro etapas.

    Sin argumentos devuelve la solución global: cada etapa parte del resultado
    analítico de la anterior. Con `stage_inputs` (condiciones iniciales de cada
    etapa tomadas de una simulación) devuelve la solución local.
    """
    inputs = stage_inputs or {}

    launch = solve_stage_1()
    ascent = solve_stage_2(inputs.get("ramp_entry_velocity", launch["final_velocity"]))
    flight = solve_stage_3(inputs.get("ramp_exit_velocity", ascent["final_velocity"]))
    collision = solve_stage_4_collision(
        inputs.get("impact_vx", flight["impact_vx"]),
        inputs.get("impact_vy", flight["impact_vy"]),
    )
    braking = solve_stage_4_braking(
        inputs.get("common_velocity", collision["common_velocity"])
    )
    return {
        "launch": launch,
        "ascent": ascent,
        "flight": flight,
        "collision": collision,
        "braking": braking,
    }
