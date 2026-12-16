"""Exportación de las tablas y los gráficos de una operación ya simulada."""

import pandas as pd

from src import analysis, plots
from src.analytical import (
    solve_operation,
    stage_1_curves,
    stage_2_curves,
    stage_3_curves,
    stage_4_braking_curves,
)


def save_table(table, results_dir, filename):
    """Exporta en CSV sin redondear (con BOM, para que Excel lea bien las tildes)."""
    tables_dir = results_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    path = tables_dir / filename
    table.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def save_validation(compare, operation, results_dir, filename):
    """Exporta en una sola tabla las comparaciones global y local de una etapa."""
    comparison = pd.concat(
        analysis.validate(compare, operation), names=["Validación"]
    ).reset_index(level="Validación")
    return save_table(comparison, results_dir, filename)


def export_stages(operation, results_dir):
    """Exporta los estados, las comparaciones y los gráficos de cada etapa."""
    figures_dir = results_dir / "figures"
    paths = [
        save_table(operation.launch, results_dir, "stage_1_states.csv"),
        save_table(analysis.compare_launch(operation), results_dir,
                   "stage_1_comparison.csv"),
        *plots.plot_stage_1(operation.launch, stage_1_curves(), operation.dt, figures_dir),
        save_table(operation.ascent, results_dir, "stage_2_states.csv"),
    ]
    if not operation.completed:
        return paths

    # Condiciones iniciales de cada etapa: analíticas (global) y numéricas (local)
    exact = solve_operation()
    vA_exact, vA = exact["launch"]["final_velocity"], operation.launch["velocity_m_s"].iloc[-1]
    vB_exact, vB = exact["ascent"]["final_velocity"], operation.ascent["velocity_m_s"].iloc[-1]
    vC_exact, vC = (exact["collision"]["common_velocity"],
                    operation.collision["capsule_vx_m_s"].iloc[-1])
    heights = operation.ascent["height_m"]

    return paths + [
        save_validation(analysis.compare_ascent, operation, results_dir,
                        "stage_2_comparison.csv"),
        *plots.plot_stage_2(
            operation.ascent,
            exact_velocity=stage_2_curves(vA_exact, heights)[2],
            local_velocity=stage_2_curves(vA, heights)[2],
            dy=operation.dy,
            figures_dir=figures_dir,
        ),
        save_table(operation.flight, results_dir, "stage_3_states.csv"),
        save_validation(analysis.compare_flight, operation, results_dir,
                        "stage_3_comparison.csv"),
        *plots.plot_stage_3(operation.flight, stage_3_curves(vB_exact), stage_3_curves(vB),
                            operation.dt, figures_dir),
        save_table(operation.collision, results_dir, "stage_4_collision_states.csv"),
        save_validation(analysis.compare_collision, operation, results_dir,
                        "stage_4_collision_comparison.csv"),
        *plots.plot_stage_4_collision(operation.collision, figures_dir),
        save_table(operation.braking, results_dir, "stage_4_braking_states.csv"),
        save_validation(analysis.compare_braking, operation, results_dir,
                        "stage_4_braking_comparison.csv"),
        *plots.plot_stage_4_braking(
            operation.braking, stage_4_braking_curves(vC_exact), stage_4_braking_curves(vC),
            operation.dt, figures_dir,
        ),
    ]


def export_operation_analysis(operation, results_dir):
    """Exporta la tabla consolidada, la propagación del error y el balance energético."""
    figures_dir = results_dir / "figures"
    propagation = analysis.error_propagation(operation)
    balance = analysis.energy_balance(operation)
    return [
        save_table(analysis.global_comparison(operation), results_dir, "global_comparison.csv"),
        save_table(propagation, results_dir, "error_propagation.csv"),
        plots.plot_error_propagation(propagation, operation.dt, figures_dir),
        save_table(balance, results_dir, "energy_balance.csv"),
        plots.plot_energy_balance(balance, operation.dt, figures_dir),
        plots.plot_energy_residuals(analysis.energy_residuals(operation), operation.dt,
                                    figures_dir),
    ]


def export_stage_1_convergence(table, results_dir):
    return [
        save_table(table, results_dir, "stage_1_convergence.csv"),
        plots.plot_convergence(table["dt [s]"], table["Error rel. tA (%)"],
                               results_dir / "figures"),
    ]


def export_global_convergence(table, results_dir):
    return [
        save_table(table, results_dir, "global_convergence.csv"),
        plots.plot_global_convergence(table, results_dir / "figures"),
    ]
