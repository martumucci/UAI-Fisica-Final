"""Parámetros físicos y configuración numérica del proyecto.

Único lugar donde se definen los datos del problema. Unidades del SI, salvo el
ángulo de la rampa, que se expresa en grados como en el enunciado.
"""

from pathlib import Path

# Parámetros físicos
M1 = 39.0          # masa de la cápsula [kg]
M2 = 798.0         # masa del vehículo de recuperación [kg]
F = 1997.0         # fuerza de propulsión [N]
L = 45.0           # longitud de la pista de lanzamiento [m]
MU = 0.2           # coeficiente de rozamiento cinético [-]
H = 4.5            # altura de salida de la rampa [m]
THETA_DEG = 45.0   # ángulo de salida de la rampa [grados]
G = 9.8            # aceleración de la gravedad [m/s²]

# Configuración numérica
DT = 0.01          # paso temporal de las etapas 1, 3 y 4 [s]
DY = 0.01          # paso espacial (altura) de la etapa 2 [m]
HIGH_PRECISION_DT = 0.0001  # paso temporal de la simulación de mayor precisión [s]
CONVERGENCE_STEPS = (0.02, 0.01, 0.005, 0.001)  # convergencia de la etapa 1 [s]
GLOBAL_CONVERGENCE_STEPS = (0.02, 0.01, 0.005, 0.001, 0.0001)  # operación completa [s]

# Carpetas de salida
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "results"
HIGH_PRECISION_DIR = RESULTS_DIR / "high_precision"
