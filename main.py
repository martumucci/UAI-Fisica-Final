"""Operación Impacto Controlado: punto de entrada de la simulación."""

from src import analysis, export, report
from src.parameters import (
    DT,
    GLOBAL_CONVERGENCE_STEPS,
    HIGH_PRECISION_DIR,
    HIGH_PRECISION_DT,
    RESULTS_DIR,
)
from src.simulation import run_operation


def main():
    # Escenario de referencia: todas las etapas con dt = DT
    reference = run_operation(DT)
    stage_1_table, stage_1_order = analysis.stage_1_convergence()
    paths = [
        *export.export_stages(reference, RESULTS_DIR),
        *export.export_stage_1_convergence(stage_1_table, RESULTS_DIR),
    ]

    report.report_launch(reference)
    report.report_stage_1_convergence(stage_1_table, stage_1_order)
    report.report_ascent(reference)
    if not reference.completed:
        report.print_files(paths)
        return
    report.report_flight(reference)
    report.report_collision(reference)
    report.report_braking(reference)

    # Análisis de la operación completa
    paths += export.export_operation_analysis(reference, RESULTS_DIR)
    report.report_operation_analysis(reference)

    # Convergencia: se repite la simulación sin exportar los estados intermedios
    operations = [run_operation(dt) for dt in GLOBAL_CONVERGENCE_STEPS]
    convergence = analysis.global_convergence(operations)
    paths += export.export_global_convergence(convergence, RESULTS_DIR)
    report.report_global_convergence(convergence)

    # Simulación de mayor precisión, en un directorio separado
    high_precision = run_operation(HIGH_PRECISION_DT)
    precision = analysis.precision_comparison([reference, high_precision])
    paths += [
        export.save_table(precision, RESULTS_DIR, "precision_comparison.csv"),
        *export.export_stages(high_precision, HIGH_PRECISION_DIR),
        *export.export_operation_analysis(high_precision, HIGH_PRECISION_DIR),
    ]
    report.report_precision_comparison(precision)

    report.print_files(paths)


if __name__ == "__main__":
    main()
