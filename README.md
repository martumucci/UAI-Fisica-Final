# Operación Impacto Controlado

Simulación numérica para el Desafío de Aprendizaje Integrador de Física I
(Licenciatura en Matemática). Se simula el movimiento de una cápsula de
suministros y se validan los resultados contra la solución analítica.

| Etapa | Contenido | Método numérico |
|---|---|---|
| 1 | Lanzamiento horizontal con propulsión y rozamiento | Euler explícito en el tiempo |
| 2 | Ascenso por una rampa curva sin rozamiento | Euler explícito en la altura |
| 3 | Vuelo (tiro oblicuo) | Euler explícito en el tiempo |
| 4.1 | Colisión perfectamente inelástica | Actualización algebraica |
| 4.2 | Frenado por rozamiento | Euler explícito en el tiempo |

## Ejecución

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Una sola ejecución genera todas las tablas y los gráficos. Los parámetros físicos y los pasos
de integración se modifican en `src/parameters.py`: `DT` (etapas 1, 3 y 4), `DY` (etapa 2),
`HIGH_PRECISION_DT` y los pasos de los estudios de convergencia.

Para repetir la simulación con otros pasos sin exportar archivos:

```python
from src.simulation import run_operation, summarize
summarize(run_operation(dt=0.002, dy=0.01))
```

## Estructura

- `main.py`: punto de entrada; ordena la simulación, el análisis y la exportación.
- `src/parameters.py`: parámetros físicos y configuración numérica.
- `src/numerical.py`: método de Euler explícito, común a todas las etapas.
- `src/stage_1.py` a `src/stage_4.py`: modelo numérico de cada etapa.
- `src/simulation.py`: encadena las cuatro etapas para un dt y un dy dados.
- `src/analytical.py`: soluciones analíticas, usadas solo para validar.
- `src/analysis.py`: comparaciones, propagación del error, balance energético y convergencia.
- `src/plots.py`, `src/export.py`, `src/report.py`: gráficos, archivos y salida por consola.
- `results/tables/` y `results/figures/`: resultados con dt = 0.01 s y análisis globales.
- `results/high_precision/`: resultados con dt = 0.0001 s.

## Metodología

1. **Simulación.** Cada etapa se integra numéricamente y recibe como condición inicial el
   resultado numérico de la anterior. El final de cada etapa se detecta con el propio estado
   simulado (x = L, y = h, y = 0, v = 0), y el último paso se recorta por interpolación lineal.
   Los módulos de simulación no importan las soluciones analíticas.
2. **Validación.** Cada resultado se compara con dos referencias analíticas:
   - *Global*: cada etapa parte del resultado analítico de la anterior. Mide el error total.
   - *Local*: cada etapa parte de las mismas condiciones iniciales que la simulación. Mide solo
     el error introducido en esa etapa.
3. **Análisis del conjunto.** Propagación del error, balance energético y convergencia.

## Resultados principales

| Magnitud | Analítico | Numérico, dt = 0.01 s | Error rel. | Numérico, dt = 0.0001 s | Error rel. |
|---|---|---|---|---|---|
| Aceleración de lanzamiento [m/s²] | 49.245128 | 49.245128 | 0 % | 49.245128 | 0 % |
| Tiempo de lanzamiento tA [s] | 1.351885 | 1.356886 | 0.3700 % | 1.351935 | 0.0037 % |
| Velocidad de entrada a la rampa vA [m/s] | 66.573730 | 66.820021 | 0.3700 % | 66.576192 | 0.0037 % |
| Velocidad de salida de la rampa vB [m/s] | 65.907978 | 66.156747 | 0.3774 % | 65.910465 | 0.0038 % |
| Energía cinética transformada [%] | 1.990045 | 1.975401 | 0.7358 % | 1.989897 | 0.0074 % |
| Tiempo de vuelo [s] | 9.606613 | 9.652061 | 0.4731 % | 9.607068 | 0.0047 % |
| Distancia horizontal de vuelo D [m] | 447.706397 | 451.522284 | 0.8523 % | 447.744469 | 0.0085 % |
| Velocidad horizontal de impacto [m/s] | 46.603978 | 46.779884 | 0.3774 % | 46.605737 | 0.0038 % |
| Velocidad vertical de impacto [m/s] | −47.540833 | −47.810311 | 0.5668 % | −47.543527 | 0.0057 % |
| Módulo de la velocidad de impacto [m/s] | 66.573730 | 66.889337 | 0.4741 % | 66.576885 | 0.0047 % |
| Velocidad posterior al choque vC [m/s] | 2.171512 | 2.179708 | 0.3774 % | 2.171593 | 0.0038 % |
| Energía perdida en el choque [J] | 84451.78 | 85258.23 | 0.9549 % | 84459.82 | 0.0095 % |
| Tiempo de frenado [s] | 1.107914 | 1.112096 | 0.3774 % | 1.107956 | 0.0038 % |
| Distancia de frenado [m] | 1.202924 | 1.222904 | 1.6610 % | 1.203123 | 0.0166 % |

El escenario dt = 0.01 s se conserva para estudiar el comportamiento de Euler; el de
dt = 0.0001 s es el candidato para presentar los resultados finales. Las secciones por etapa
que siguen usan dt = 0.01 s.

## Etapa 1

**Modelo.** Con N = m1·g y Fr = μ·N, la aceleración es ax = (F − Fr)/m1, y el
sistema a resolver es dx/dt = vx, dvx/dt = ax, con x(0) = 0 y vx(0) = 0.

**Método.** Euler explícito; ambas variables se actualizan con el estado anterior:

    x[n+1] = x[n] + v[n]·dt
    v[n+1] = v[n] + ax·dt

La simulación termina cuando x alcanza L. Si el último paso sobrepasa la pista, se
lo recorta con la fracción (L − x[n]) / (x[n+1] − x[n]), lo que equivale a un
último paso de Euler más corto. La solución analítica no interviene.

**Resultados** (dt = 0.01 s):

| Magnitud | Analítico | Numérico | Error absoluto | Error relativo |
|---|---|---|---|---|
| Tiempo de recorrido tA [s] | 1.351885 | 1.356886 | 0.005001 | 0.369951 % |
| Velocidad final vA [m/s] | 66.573730 | 66.820021 | 0.246290 | 0.369951 % |

**Origen del error.** En cada paso, Euler avanza la posición con la velocidad del
comienzo del intervalo, que es menor que la velocidad media. La posición numérica
queda atrasada y la cápsula llega a L aproximadamente dt/2 más tarde. La velocidad
sí se integra de forma exacta, porque ax es constante: vA difiere solo porque se
evalúa en ese tiempo final mayor, y por eso ambos errores relativos coinciden. El
error es de primer orden: al reducir dt a la mitad, se reduce a la mitad.

**Prueba de convergencia.** Se repite la simulación con distintos pasos temporales:

| dt [s] | Error abs. tA [s] | Error abs. vA [m/s] | Error relativo (tA y vA) |
|---|---|---|---|
| 0.02 | 0.010024 | 0.493644 | 0.741499 % |
| 0.01 | 0.005001 | 0.246290 | 0.369951 % |
| 0.005 | 0.002501 | 0.123178 | 0.185024 % |
| 0.001 | 0.000500 | 0.024623 | 0.036986 % |

Si error ≈ C·dt^p, el orden p es la pendiente en escala logarítmica. El ajuste da
p = 1.0006, de acuerdo con el valor teórico 1.

## Etapa 2

**Modelo.** No actúa la propulsión, se desprecia el rozamiento y la normal no realiza
trabajo, por lo que la energía mecánica EMT = Ec + Epg se conserva. Con Epg = m1·g·y:

    dEc/dy = −m1·g        dEpg/dy = m1·g

**Por qué se integra en la altura y no en el tiempo.** El enunciado solo da la altura h
y el ángulo de salida θ, no la forma de la rampa. Integrar en el tiempo exigiría suponer
una curva. La energía, en cambio, depende solo de la altura, de modo que vB es la misma
para cualquier rampa sin rozamiento de altura h.

**Método.** Euler explícito con paso espacial dy, usando el mismo integrador que la
etapa 1:

    Ec[n+1]  = Ec[n]  − m1·g·dy
    Epg[n+1] = Epg[n] + m1·g·dy

En cada iteración se recuperan EMT = Ec + Epg y v = sqrt(2·Ec/m1). La velocidad inicial
es la velocidad final numérica de la etapa 1. La simulación termina en y = h, con el
último paso recortado si hace falta. Si Ec se anula antes, el programa informa la altura
alcanzada y que la energía no es suficiente para completar el ascenso.

**Validación.** Se hacen dos comparaciones:

- *Global*: la referencia usa la vA analítica. Mide el error total acumulado.
- *Local*: la referencia usa la misma vA numérica que la simulación. Mide solo el error
  de integración de la etapa 2.

| Magnitud | Analítico | Numérico | Error relativo global | Error relativo local |
|---|---|---|---|---|
| Velocidad de salida vB [m/s] | 65.907978 | 66.156747 | 0.377449 % | ~10⁻¹⁴ % |
| Energía cinética final [J] | 84705.30 | 85345.95 | 0.756323 % | ~10⁻¹³ % |
| Energía potencial final [J] | 1719.90 | 1719.90 | ~10⁻¹² % | ~10⁻¹² % |
| Energía cinética convertida [%] | 1.990045 | 1.975401 | 0.735817 % | ~10⁻¹² % |

(La columna "Analítico" corresponde a la comparación global.)

**Origen del error.** Las derivadas dEc/dy y dEpg/dy son constantes, y en ese caso Euler
es exacto para cualquier dy: el error local es solo redondeo de punto flotante. Todo el
error de vB proviene de la vA numérica de la etapa 1, y se reduce achicando dt, no dy.

**Conservación de la energía.** La desviación máxima de EMT respecto de su valor inicial
es del orden de 10⁻¹⁰ J sobre 87065.85 J. Como los incrementos de Ec y Epg se cancelan
en cada paso, esta prueba verifica la implementación, pero no es una prueba exigente del
método.

## Etapa 3

**Modelo.** Se desprecia la resistencia del aire y la única fuerza es el peso:

    dx/dt = vx      dy/dt = vy      dvx/dt = 0      dvy/dt = −g

**Condiciones iniciales.** x = 0, y = h, vx = vB·cos(θ), vy = vB·sin(θ), donde vB es la
velocidad de salida numérica de la etapa 2.

**Sistema de referencia.** El origen horizontal es la proyección sobre el suelo del punto
de salida de la rampa (criterio consultado y aceptado por el docente), de modo que D es
solo el desplazamiento durante el vuelo. El tiempo se mide desde el despegue, porque no se
conoce el tiempo de ascenso por la rampa.

**Método.** Euler explícito con el mismo integrador y el mismo dt que la etapa 1. Termina
cuando y se anula; como la cápsula parte de y = h > 0, ese primer cambio de signo ocurre
siempre en el descenso. El último paso se recorta por interpolación lineal, con la misma
fracción para las cuatro variables y para el tiempo.

**Resultados** (dt = 0.01 s):

| Magnitud | Analítico global | Analítico local | Numérico | Error rel. global | Error rel. local |
|---|---|---|---|---|---|
| Tiempo de vuelo [s] | 9.606613 | 9.642160 | 9.652061 | 0.473085 % | 0.102680 % |
| Distancia D [m] | 447.706397 | 451.059135 | 451.522284 | 0.852319 % | 0.102680 % |
| vx de impacto [m/s] | 46.603978 | 46.779884 | 46.779884 | 0.377449 % | 0 % |
| vy de impacto [m/s] | −47.540833 | −47.713285 | −47.810311 | 0.566836 % | 0.203352 % |
| Módulo de v de impacto [m/s] | 66.573730 | 66.820021 | 66.889337 | 0.474071 % | 0.103736 % |
| Energía mecánica en el impacto [J] | 86425.20 | 87065.85 | 87246.58 | 0.950390 % | 0.207580 % |

**Origen del error.** De los 3.816 m de error en D, 3.353 m provienen de la velocidad
heredada de la etapa 1 y 0.463 m de la integración del vuelo. Las velocidades se integran
de forma exacta porque las aceleraciones son constantes. La altura no: cada paso usa la
velocidad vertical del comienzo del intervalo, que es mayor que la media, y la altura
numérica supera a la exacta en g·dt·t/2. Por eso la cápsula llega al suelo aproximadamente
dt después y con mayor velocidad vertical.

**Energía mecánica: conservación física y error numérico.** Físicamente EMT se conserva,
porque el peso es una fuerza conservativa y es la única que actúa. La simulación, en
cambio, muestra un aumento de 180.73 J (0.2076 % de la energía inicial). No es un efecto
físico: lo introduce el método. En un paso de Euler,

    ΔEpg = m1·g·vy·dt
    ΔEc  = ½·m1·[(vy − g·dt)² − vy²] = −m1·g·vy·dt + ½·m1·g²·dt²
    ΔEMT = ΔEc + ΔEpg = ½·m1·g²·dt² > 0

El excedente es siempre positivo y se acumula: tras un tiempo t vale ½·m1·g²·dt·t. Por eso
crece linealmente en el gráfico y es proporcional a dt (con dt = 0.005 s baja a 90.32 J).
No se corrige, para mostrar el comportamiento real del método.

En la etapa 2 esto no ocurre porque allí se integran directamente las energías, cuyas
derivadas respecto de la altura son constantes.

## Etapa 4

### 4.1. Colisión perfectamente inelástica

**Modelo.** El choque se trata como un evento instantáneo: una actualización algebraica del
estado, sin integración temporal, porque el enunciado no da su duración ni las fuerzas que
actúan. Se desprecia el impulso externo horizontal, de modo que se conserva la cantidad de
movimiento en x. La componente vertical de la velocidad se anula por el impulso de la normal.

    M = m1 + m2        vC = m1·vx / M        vy = 0

Las componentes de la velocidad de impacto son las numéricas de la etapa 3. A nivel del
suelo Epg = 0, así que la energía mecánica es toda cinética.

| Magnitud | Analítico global | Analítico local | Numérico | Error rel. global |
|---|---|---|---|---|
| Velocidad común vC [m/s] | 2.171512 | 2.179708 | 2.179708 | 0.377449 % |
| px total [kg·m/s] | 1817.56 | 1824.42 | 1824.42 | 0.377449 % |
| Energía antes del choque [J] | 86425.20 | 87246.58 | 87246.58 | 0.950390 % |
| Energía después del choque [J] | 1973.42 | 1988.35 | 1988.35 | 0.756323 % |
| Energía perdida [J] | 84451.78 | 85258.23 | 85258.23 | 0.954925 % |

El error local es nulo salvo redondeo, porque no hay discretización. Para que esta
comparación sea una verificación real, `analytical.py` calcula las energías con fórmulas
equivalentes pero distintas: la final como px²/(2M), y la perdida como ½·m1·vy² más
½·μr·vx², donde μr = m1·m2/M es la masa reducida.

El error global de vC coincide con el de vx: proviene por completo de la etapa 1, ya que el
vuelo no introduce error en vx.

### 4.2. Frenado por rozamiento

**Modelo.** El conjunto desliza con N = M·g, Fr = μ·N y ax = −Fr/M = −μ·g:

    dx/dt = vx      dvx/dt = −μ·g      x(0) = 0      vx(0) = vC

**Método.** Euler explícito con el mismo integrador. Termina cuando v se anula, con el
último paso recortado por interpolación lineal. La distancia analítica no interviene. El
tiempo y la posición se miden desde el impacto. La aceleración registrada es la del
deslizamiento; una vez detenido el conjunto, pasa a ser cero.

| Magnitud | Analítico global | Analítico local | Numérico | Error rel. global | Error rel. local |
|---|---|---|---|---|---|
| Tiempo de frenado [s] | 1.107914 | 1.112096 | 1.112096 | 0.377449 % | ~10⁻¹³ % |
| Distancia de frenado [m] | 1.202924 | 1.212022 | 1.222904 | 1.660977 % | 0.897864 % |
| Trabajo del rozamiento L_Fr [J] | −1973.42 | −1988.35 | −2006.20 | 1.660977 % | 0.897864 % |

**Origen del error.** La velocidad se integra de forma exacta (aceleración constante), y por
eso el tiempo de frenado no tiene error local. La posición usa en cada paso la velocidad del
comienzo del intervalo, que al frenar es mayor que la media, así que la distancia queda
sobrestimada en aproximadamente vC·dt/2.

**Teorema del trabajo y la energía cinética.** El trabajo del rozamiento (L, según la
notación de la cátedra) se calcula con el desplazamiento numérico, L_Fr = −Fr·x, y se define

    residuo = (Ec − Ec inicial) − L_Fr

En la solución exacta es cero. Con Euler, en cada paso:

    ΔEc   = −M·μ·g·v·dt + ½·M·(μ·g)²·dt²
    ΔL_Fr = −M·μ·g·v·dt
    Δresiduo = ½·M·(μ·g)²·dt² > 0

El residuo final es **+17.85 J** (0.90 % de la energía cinética inicial del frenado). El
signo positivo indica que el trabajo calculado excede, en módulo, la energía cinética
disponible, porque la distancia está sobrestimada. Es proporcional a dt (8.93 J con
dt = 0.005 s) y no se corrige.

## Propagación del error

Para cada magnitud se usan diferencias con signo, de modo que la suma es exacta:

    error propagado   = analítico local − analítico global
    error introducido = numérico − analítico local
    error global      = numérico − analítico global = propagado + introducido

| Magnitud (dt = 0.01 s) | Propagado | Introducido | Global | Global relativo |
|---|---|---|---|---|
| vA [m/s] | 0 | +0.246290 | +0.246290 | +0.3700 % |
| vB [m/s] | +0.248769 | ~0 | +0.248769 | +0.3774 % |
| D [m] | +3.352738 | +0.463149 | +3.815887 | +0.8523 % |
| vC [m/s] | +0.008196 | 0 | +0.008196 | +0.3774 % |
| Distancia de frenado [m] | +0.009098 | +0.010882 | +0.019980 | +1.6610 % |

- El error de vA domina la cadena: el ascenso y el choque lo transmiten sin agregar nada.
- D y la distancia de frenado dependen aproximadamente del cuadrado de la velocidad, y por eso
  el error relativo heredado se duplica.
- El error relativo introducido en D y en la distancia de frenado es cercano a dt/T, donde T es
  la duración de la etapa. El frenado es breve (1.11 s) y por eso su error relativo es el mayor.

El "error introducido en la etapa" no equivale al *error local de truncamiento*. Este último es
el error de un único paso de Euler partiendo de un valor exacto, de orden dt². El introducido en
la etapa es el efecto acumulado de todos sus pasos, incluido el instante final, y es de orden dt.

## Balance energético integral

Contribuciones a la energía mecánica total (EMT) con dt = 0.01 s:

| Etapa | Concepto | Naturaleza | Aporte [J] | EMT acumulada [J] |
|---|---|---|---|---|
| 1 | Trabajo de la propulsión, L_F = F·L | Física | +89865.00 | 89865.00 |
| 1 | Trabajo del rozamiento, L_Fr = −μ·m1·g·L | Física | −3439.80 | 86425.20 |
| 1 | Residuo energético | Numérica | +640.65 | 87065.85 |
| 2 | Residuo energético | Numérica | ~0 | 87065.85 |
| 3 | Residuo energético | Numérica | +180.73 | 87246.58 |
| 4.1 | Energía perdida en el choque | Física | −85258.23 | 1988.35 |
| 4.2 | Trabajo del rozamiento, L_Fr | Física | −2006.20 | −17.85 |
| 4.2 | Residuo energético | Numérica | +17.85 | 0.00 |

- **Procesos físicos.** La propulsión entrega energía, el rozamiento la disipa y el choque la
  transforma en calor, deformación y sonido. No desaparecen al refinar el paso.
- **Transformaciones internas.** En el ascenso, 1719.90 J pasan de energía cinética a potencial,
  y en el vuelo se recuperan. No modifican la EMT y por eso no figuran como aportes.
- **Residuos numéricos.** Son errores de Euler, no fuentes de energía. En cada paso completo
  valen ½·m·a²·dt², donde m es la masa en movimiento y a la aceleración, y tienden a cero con dt.
  En el lanzamiento, la posición numérica se atrasa, la fuerza actúa durante más tiempo y la
  cápsula llega a L con más energía cinética que el trabajo recibido.

Los residuos de las etapas 1 y 3 suman 821.38 J, que es exactamente el error global de la
energía previa al choque (87246.58 − 86425.20 J).

**Alcance del cierre.** El balance termina en cero con una discrepancia del orden de 10⁻¹² J,
y la EMT acumulada coincide con la simulada al final de cada etapa. Como los residuos se definen
por diferencia, el cierre es algebraico: comprueba que no falten términos y que las etapas estén
bien encadenadas, pero no mide la exactitud de la simulación. Esa la miden los residuos.

La cascada se ordena por etapas y no por tiempo, porque se desconocen el tiempo de ascenso y la
duración del choque.

## Convergencia global

Operación completa con dy = 0.01 m. Errores absolutos respecto de la solución analítica global:

| Magnitud | dt = 0.02 | 0.01 | 0.005 | 0.001 | 0.0001 | Orden |
|---|---|---|---|---|---|---|
| vA [m/s] | 0.493644 | 0.246290 | 0.123178 | 0.024623 | 0.002462 | 1.0003 |
| vB [m/s] | 0.498593 | 0.248769 | 0.124420 | 0.024871 | 0.002487 | 1.0003 |
| Tiempo de vuelo [s] | 0.091049 | 0.045447 | 0.022729 | 0.004544 | 0.000454 | 1.0002 |
| D [m] | 7.662232 | 3.815887 | 1.906418 | 0.380794 | 0.038072 | 1.0009 |
| vC [m/s] | 0.016427 | 0.008196 | 0.004099 | 0.000819 | 0.000082 | 1.0003 |
| Energía perdida en el choque [J] | 1619.62 | 806.45 | 402.82 | 80.45 | 8.04 | 1.0010 |
| Distancia de frenado [m] | 0.040089 | 0.019980 | 0.009985 | 0.001994 | 0.000199 | 1.0008 |
| Residuo del lanzamiento [J] | 1286.44 | 640.65 | 320.11 | 63.94 | 6.39 | 1.0009 |
| Residuo del vuelo [J] | 363.15 | 180.73 | 90.16 | 18.00 | 1.80 | 1.0015 |
| Residuo del frenado [J] | 35.80 | 17.85 | 8.92 | 1.78 | 0.18 | 1.0008 |

El orden observado es 1 en todos los casos, como predice la teoría para Euler explícito. El
residuo del ascenso (~10⁻¹⁰ J) no depende de dt: es redondeo, y no se le ajusta un orden. dy se
mantiene fijo porque no influye en el resultado, ya que Euler es exacto en esa etapa.

## Limitaciones del modelo

- No se calculan el tiempo de ascenso ni el desplazamiento horizontal sobre la rampa,
  porque dependen de su forma.
- θ no interviene en la etapa 2: solo fija la dirección de la velocidad de salida, que
  se usa en la etapa 3.
- D no incluye el desplazamiento horizontal sobre la rampa, y el tiempo de la etapa 3 no
  es el tiempo total desde el lanzamiento.
- La cápsula se trata como una partícula y no se considera la resistencia del aire.
- Las fuerzas de propulsión y de rozamiento se suponen constantes, como indica el enunciado.
- No se informan un tiempo total de la operación ni una trayectoria espacial completa: ambos
  exigirían conocer la geometría de la rampa y la duración del choque.
- El método es de primer orden: el error de cada etapa se propaga a las siguientes y solo se
  reduce en proporción a dt, a costa de más pasos.
- Del choque solo se conocen los estados inmediatamente anterior y posterior, no su duración
  ni las fuerzas que actúan.
- Cada cálculo supone que el vehículo está en el punto de impacto de su propio modelo. La
  diferencia entre la D numérica y la analítica (3.816 m con dt = 0.01 s y 0.038 m con dt = 0.0001 s) es un error de
  posicionamiento debido al método numérico. No es una tolerancia demostrada del sistema de
  recuperación: el enunciado no da las dimensiones del vehículo ni una tolerancia, así que
  tampoco puede afirmarse que alguno de esos errores sea aceptable en la práctica.

## Precisión

Los archivos CSV conservan la precisión completa; el redondeo se aplica solo al mostrar
los resultados.
