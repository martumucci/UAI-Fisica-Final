"""Operación Impacto Controlado: simula las cuatro etapas y exporta los resultados."""

import sys

from src import plots, tables
from src.parameters import DT, DY, PROJECT_DIR, RESULTS_DIR
from src.simulation import run_operation


def print_results(table):
    """Muestra una tabla por consola. Los valores se redondean solo al mostrarlos."""
    for magnitude, value, unit in table.itertuples(index=False):
        print(f"  {magnitude:<58}{value:>12.3f} {unit}".replace(".", ","))


def main():
    """Ejecuta la simulación, guarda las tablas y los gráficos, y muestra los resultados."""
    try:
        operation = run_operation()
    except RuntimeError as error:
        sys.exit(str(error))

    results = tables.operation_results(operation)
    paths = [
        *tables.export_results(results, RESULTS_DIR),
        *tables.export_states(operation, RESULTS_DIR),
        *plots.export_figures(operation, RESULTS_DIR / "figures"),
    ]

    print(f"OPERACIÓN IMPACTO CONTROLADO (dt = {DT:g} s, dy = {DY:g} m)".replace(".", ","))
    for stage, table in results.items():
        print(f"\nEtapa {stage}")
        print_results(table)

    print("\nArchivos generados")
    for path in paths:
        print(f"  {path.relative_to(PROJECT_DIR)}")


if __name__ == "__main__":
    main()
