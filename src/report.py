"""Presentación de los resultados por consola. El redondeo se aplica solo aquí."""

import numpy as np

from src import analysis
from src.analytical import solve_operation, solve_stage_1
from src.parameters import G, H, MU, PROJECT_DIR


def format_number(value):
    """Seis decimales, o notación científica si el valor es solo error de redondeo."""
    return f"{value:.1e}" if 0 < abs(value) < 1e-6 else f"{value:.6f}"


def print_table(table):
    print(table.to_string(index=False, float_format=format_number, na_rep="-"))


def print_files(paths):
    print("\nArchivos generados")
    for path in paths:
        print(f"  {path.relative_to(PROJECT_DIR)}")


def report_launch(operation):
    launch, final_state = solve_stage_1(), operation.launch.iloc[-1]

    print("ETAPA 1: LANZAMIENTO HORIZONTAL CON PROPULSIÓN Y ROZAMIENTO")
    print("\nSolución analítica de referencia")
    print(f"  Fuerza normal          N  = {launch['normal_force']:.2f} N")
    print(f"  Fuerza de rozamiento   Fr = {launch['friction_force']:.2f} N")
    print(f"  Aceleración            ax = {launch['acceleration']:.6f} m/s²")
    print(f"  Tiempo de recorrido    tA = {launch['final_time']:.6f} s")
    print(f"  Velocidad final        vA = {launch['final_velocity']:.6f} m/s")

    print(f"\nSimulación numérica (Euler explícito, dt = {operation.dt:g} s)")
    print(f"  Pasos de integración: {len(operation.launch) - 1}")
    print(f"  Posición final       x  = {final_state['position_m']:.6f} m")
    print(f"  Tiempo de recorrido  tA = {final_state['time_s']:.6f} s")
    print(f"  Velocidad final      vA = {final_state['velocity_m_s']:.6f} m/s")

    print("\nComparación analítica-numérica")
    print_table(analysis.compare_launch(operation))


def report_stage_1_convergence(table, order):
    print("\n\nETAPA 1: PRUEBA DE CONVERGENCIA\n")
    print_table(table)
    print(f"\n  Orden de convergencia observado: {order:.4f} (teórico para Euler: 1)")


def report_ascent(operation):
    states = operation.ascent
    final_state = states.iloc[-1]

    print("\n\nETAPA 2: ASCENSO POR LA RAMPA SIN ROZAMIENTO")
    if not operation.completed:
        print("\nLa cápsula no dispone de energía suficiente para completar el ascenso:")
        print(f"  se detiene a y = {final_state['height_m']:.6f} m, antes de h = {H:g} m.")
        print("  No se ejecutan las etapas siguientes ni el análisis de la operación completa.")
        return

    validation = analysis.validate(analysis.compare_ascent, operation)
    mechanical_energy = states["mechanical_energy_j"]
    initial_energy = mechanical_energy.iloc[0]
    max_deviation = (mechanical_energy - initial_energy).abs().max()

    print(f"\nSimulación numérica (Euler explícito, dy = {operation.dy:g} m)")
    print(f"  Velocidad inicial (etapa 1 numérica)  vA  = {states['velocity_m_s'].iloc[0]:.6f} m/s")
    print(f"  Pasos de integración: {len(states) - 1}")
    print(f"  Altura final                          y   = {final_state['height_m']:.6f} m")
    print(f"  Velocidad de salida                   vB  = {final_state['velocity_m_s']:.6f} m/s")
    print(f"  Energía cinética inicial              Ec  = {states['kinetic_energy_j'].iloc[0]:.2f} J")
    print(f"  Energía cinética final                Ec  = {final_state['kinetic_energy_j']:.2f} J")
    print(f"  Energía potencial final               Epg = {final_state['potential_energy_j']:.2f} J")

    print("\nValidación global (analítica con vA analítica: incluye el error de la etapa 1)")
    print_table(validation["Global"])
    print("\nValidación local (analítica con la vA numérica: solo el error de la etapa 2)")
    print_table(validation["Local"])

    print("\nConservación de la energía mecánica")
    print(f"  Energía mecánica inicial  EMT = {initial_energy:.6f} J")
    print(f"  Desviación máxima             = {max_deviation:.1e} J "
          f"({100 * max_deviation / initial_energy:.1e} %)")


def report_flight(operation):
    states = operation.flight
    initial_state, final_state = states.iloc[0], states.iloc[-1]
    validation = analysis.validate(analysis.compare_flight, operation)
    vx_deviation = (states["vx_m_s"] - initial_state["vx_m_s"]).abs().max()
    initial_energy = initial_state["mechanical_energy_j"]
    energy_change = final_state["mechanical_energy_j"] - initial_energy

    print("\n\nETAPA 3: VUELO MEDIANTE TIRO OBLICUO")
    print(f"\nSimulación numérica (Euler explícito, dt = {operation.dt:g} s)")
    print(f"  Velocidad de salida (etapa 2 numérica)  vB  = {initial_state['speed_m_s']:.6f} m/s")
    print(f"  Componentes iniciales                   vx0 = {initial_state['vx_m_s']:.6f} m/s, "
          f"vy0 = {initial_state['vy_m_s']:.6f} m/s")
    print(f"  Pasos de integración: {len(states) - 1}")
    print(f"  Tiempo de vuelo                         t   = {final_state['time_s']:.6f} s")
    print(f"  Distancia horizontal                    D   = {final_state['x_m']:.6f} m")
    print(f"  Velocidad de impacto                    vx  = {final_state['vx_m_s']:.6f} m/s, "
          f"vy = {final_state['vy_m_s']:.6f} m/s")
    print(f"  Módulo de la velocidad de impacto       v   = {final_state['speed_m_s']:.6f} m/s")

    print("\nValidación global (analítica con vB analítica: incluye el error de la etapa 1)")
    print_table(validation["Global"])
    print("\nValidación local (analítica con la vB numérica: solo el error de la etapa 3)")
    print_table(validation["Local"])

    print("\nComprobaciones")
    print(f"  Desviación máxima de vx  = {format_number(vx_deviation)} m/s")
    print(f"  Posición vertical final  = {format_number(final_state['y_m'])} m")

    print("\nEnergía mecánica total")
    print(f"  Inicial    = {initial_energy:.6f} J")
    print(f"  Final      = {final_state['mechanical_energy_j']:.6f} J")
    print(f"  Variación  = {energy_change:+.6f} J ({100 * energy_change / initial_energy:+.6f} %)")
    print("  Físicamente se conserva: la variación es error del método de Euler.")


def report_collision(operation):
    before, after = operation.collision.iloc[0], operation.collision.iloc[1]
    validation = analysis.validate(analysis.compare_collision, operation)
    initial_energy = before["mechanical_energy_j"]
    energy_change = after["mechanical_energy_j"] - initial_energy
    momentum_change = after["total_px_kg_m_s"] - before["total_px_kg_m_s"]
    position_error = operation.flight["x_m"].iloc[-1] - solve_operation()["flight"]["distance"]

    print("\n\nETAPA 4.1: COLISIÓN PERFECTAMENTE INELÁSTICA")
    print("\nActualización algebraica del estado (evento instantáneo)")
    print(f"  Velocidad de impacto (etapa 3 numérica)  vx = {before['capsule_vx_m_s']:.6f} m/s, "
          f"vy = {before['capsule_vy_m_s']:.6f} m/s")
    print(f"  Velocidad común después del choque       vC = {after['capsule_vx_m_s']:.6f} m/s")
    print("\n  Cantidad de movimiento horizontal [kg·m/s]   Antes       Después")
    for label, column in [("Cápsula", "capsule_px_kg_m_s"), ("Vehículo", "vehicle_px_kg_m_s"),
                          ("Total", "total_px_kg_m_s")]:
        print(f"    {label:<38}{before[column]:>12.4f}{after[column]:>14.4f}")

    print("\nValidación global (analítica con el impacto analítico)")
    print_table(validation["Global"])
    print("\nValidación local (analítica con el mismo impacto numérico)")
    print_table(validation["Local"])

    print("\nComprobaciones")
    print(f"  Variación de px total              = {format_number(momentum_change)} kg·m/s")
    print(f"  Velocidad vertical tras el choque  = {after['capsule_vy_m_s']:.6f} m/s")
    print(f"  Variación de energía mecánica      = {energy_change:+.6f} J "
          f"({100 * energy_change / initial_energy:+.4f} %)")
    print(f"  Error de posicionamiento del vehículo (D numérica − D analítica) = "
          f"{position_error:+.6f} m")


def report_braking(operation):
    states = operation.braking
    final_state = states.iloc[-1]
    validation = analysis.validate(analysis.compare_braking, operation)
    # Aceleración efectiva de cada paso, a partir de las velocidades simuladas
    step_acceleration = np.diff(states["velocity_m_s"]) / np.diff(states["time_s"])
    acceleration_deviation = np.abs(step_acceleration + MU * G).max()
    initial_energy = states["kinetic_energy_j"].iloc[0]
    residual = final_state["energy_residual_j"]

    print("\n\nETAPA 4.2: FRENADO POR ROZAMIENTO")
    print(f"\nSimulación numérica (Euler explícito, dt = {operation.dt:g} s)")
    print(f"  Velocidad inicial (choque numérico)  vC = {states['velocity_m_s'].iloc[0]:.6f} m/s")
    print(f"  Pasos de integración: {len(states) - 1}")
    print(f"  Tiempo de frenado                    t  = {final_state['time_s']:.6f} s")
    print(f"  Distancia de frenado                 x  = {final_state['position_m']:.6f} m")

    print("\nValidación global (analítica con vC analítica)")
    print_table(validation["Global"])
    print("\nValidación local (analítica con la vC numérica: solo el error del frenado)")
    print_table(validation["Local"])

    print("\nComprobaciones")
    print(f"  Aceleración durante el frenado      = {final_state['acceleration_m_s2']:.6f} m/s² "
          f"(desviación máxima entre pasos: {format_number(acceleration_deviation)} m/s²)")
    print(f"  Velocidad final                     = {format_number(final_state['velocity_m_s'])} m/s")
    print(f"  Velocidad mínima registrada         = "
          f"{format_number(states['velocity_m_s'].min())} m/s")

    print("\nTeorema del trabajo y la energía cinética")
    print(f"  Variación de energía cinética  = "
          f"{final_state['kinetic_energy_j'] - initial_energy:+.6f} J")
    print(f"  Trabajo del rozamiento   L_Fr  = {final_state['friction_work_j']:+.6f} J")
    print(f"  Residuo energético             = {residual:+.6f} J "
          f"({100 * residual / initial_energy:+.4f} % de la energía cinética inicial)")
    print("  En la solución exacta es cero: el residuo es error del método de Euler.")


def report_operation_analysis(operation):
    """Tabla consolidada, propagación del error y balance energético."""
    comparison = analysis.global_comparison(operation)
    print(f"\n\nOPERACIÓN COMPLETA: RESULTADOS CONSOLIDADOS (dt = {operation.dt:g} s)\n")
    print_table(comparison[["Magnitud", "Unidad", "Analítico global", "Analítico local",
                            "Numérico", "Error rel. global (%)", "Error rel. local (%)"]])

    propagation = analysis.error_propagation(operation)
    closure = (propagation["Error propagado"] + propagation["Error introducido"]
               - propagation["Error global"]).abs().max()
    print("\n\nPROPAGACIÓN DEL ERROR (diferencias con signo)\n")
    print_table(propagation[["Magnitud", "Unidad", "Error propagado", "Error introducido",
                             "Error global", "Error global (%)"]])
    print(f"\n  Máxima discrepancia entre la suma y el error global: {closure:.1e}")

    balance = analysis.energy_balance(operation)
    print("\n\nBALANCE ENERGÉTICO INTEGRAL\n")
    print_table(balance)
    print(f"\n  EMT final según el balance: "
          f"{format_number(balance['EMT acumulada [J]'].iloc[-1])} J")
    print(f"  Máxima diferencia con la EMT simulada al final de cada etapa: "
          f"{analysis.energy_closure_error(operation, balance):.1e} J")


def report_global_convergence(table):
    print("\n\nCONVERGENCIA GLOBAL: ERROR ABSOLUTO SEGÚN dt [s]\n")
    errors = table.pivot_table(index=["Magnitud", "Unidad"], columns="dt [s]",
                               values="Error absoluto", sort=False)
    errors = errors.sort_index(axis="columns", ascending=False)
    errors["Orden"] = table.groupby(["Magnitud", "Unidad"], sort=False)["Orden observado"].first()
    errors.columns = [c if isinstance(c, str) else f"{c:g}" for c in errors.columns]
    print_table(errors.reset_index())


def report_precision_comparison(table):
    print("\n\nCOMPARACIÓN DE PRECISIÓN\n")
    print_table(table[[c for c in table.columns if c != "Etapa" and "absoluto" not in c]])
