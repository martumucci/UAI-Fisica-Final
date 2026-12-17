# Operación Impacto Controlado

Modelización computacional del Desafío de Aprendizaje Integrador de **Física I**
(Licenciatura en Matemática).

## Contexto y objetivo

Una cápsula de suministros se lanza por una pista horizontal, asciende por una rampa, vuela
hasta el suelo e impacta contra un vehículo de recuperación en reposo, con el que queda unida
hasta detenerse. El objetivo es describir toda la operación con las leyes de la mecánica: qué
fuerzas actúan en cada etapa, qué magnitudes se conservan y cómo se transforma la energía.

Este repositorio contiene la simulación del problema en Python, con sus tablas y gráficos. La
resolución analítica se desarrolla en el documento escrito.

La primera parte de este documento describe el código y cómo ejecutarlo. El modelo físico se
explica a partir de [Parámetros físicos](#parámetros-físicos).

## Cómo ejecutarlo

```bash
python3 -m venv .venv
source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

El programa muestra los resultados por consola y vuelve a generar las tablas y los gráficos de
`results/`. Los parámetros y los pasos de integración se modifican en `src/parameters.py`.

El video se genera por separado, en menos de dos minutos:

```bash
python -m src.video
```

Se exporta en dos formatos: GIF, que solo necesita las bibliotecas del proyecto, y MP4, que
requiere [ffmpeg](https://ffmpeg.org). Este último se instala aparte: `brew install ffmpeg` en
macOS, `sudo apt install ffmpeg` en Linux o `winget install ffmpeg` en Windows. Si no está
instalado, se genera solo el GIF.

## Tecnologías utilizadas

| Herramienta | Uso en el proyecto |
|---|---|
| Python 3 (probado con la versión 3.13) | Lenguaje de toda la simulación |
| [NumPy](https://numpy.org) | Vectores de estado e integración numérica |
| [Pandas](https://pandas.pydata.org) | Tablas de estados y de resultados, y exportación a CSV |
| [Matplotlib](https://matplotlib.org) | Gráficos y animación (`matplotlib.animation`) |
| [ffmpeg](https://ffmpeg.org) (opcional) | Exportación del video en MP4 |

El método de Euler está programado en el proyecto (`src/numerical.py`), sin usar bibliotecas de
resolución de ecuaciones diferenciales.

## Organización del código

```
main.py               ejecuta la operación y genera todas las tablas y los gráficos
requirements.txt      dependencias
src/
  parameters.py       parámetros físicos y pasos de integración
  numerical.py        método de Euler explícito, común a todas las etapas
  stage_1.py          modelo del lanzamiento
  stage_2.py          modelo del ascenso
  stage_3.py          modelo del vuelo
  stage_4.py          modelo del choque y del frenado
  simulation.py       encadena las cuatro etapas
  tables.py           tablas de resultados y exportación de los estados
  plots.py            gráficos
  video.py            animación de la operación
results/
  tables/             resultados por etapa y tabla consolidada (main_results.csv)
  states/             estados de la simulación
  figures/            gráficos
  video/              animación en MP4 y GIF
```

## Archivos de resultados

Los estados de las etapas integradas en el tiempo se incluyen en tablas reducidas
(`*_sampled.csv`), con una de cada 100 iteraciones, es decir, un estado cada 0,01 s, más el
estado final; la columna `step` indica el número de iteración. El muestreo no modifica el paso
de integración, y los gráficos usan todos los estados. Las tablas completas se generan en
`results/full_states/` al ejecutar el programa y no se incluyen en el repositorio por su tamaño.

Los archivos CSV conservan los valores sin redondear, con punto decimal.

## Video

El video recorre las cuatro etapas en poco más de un minuto, animado con los estados de la
simulación. Está en dos formatos:

- [MP4](results/video/operacion_impacto_controlado.mp4): versión principal, en alta definición.
- [GIF](results/video/operacion_impacto_controlado.gif): versión liviana, que se ve directamente
  en el navegador.

Para interpretarlo:

- El vuelo se muestra en tiempo real. El lanzamiento, el choque y el frenado están en cámara
  lenta, y el ascenso avanza en función de la altura.
- Los puntos que deja la cápsula sobre la pista marcan intervalos iguales de 0,15 s.
- Las distancias están a escala, pero la cápsula y el vehículo se dibujan más grandes. Las formas
  de la rampa y del cañadón son ilustrativas, porque la consigna no las define.

## Parámetros físicos

| Parámetro | Símbolo | Valor |
|---|---|---|
| Masa de la cápsula | $m_1$ | 39 kg |
| Masa del vehículo de recuperación | $m_2$ | 798 kg |
| Fuerza de propulsión | $F$ | 1997 N |
| Longitud de la pista de lanzamiento | $L$ | 45 m |
| Coeficiente de rozamiento cinético | $\mu$ | 0,2 |
| Altura de salida de la rampa | $h$ | 4,5 m |
| Ángulo de salida de la rampa | $\theta$ | 45° |
| Aceleración de la gravedad | $g$ | 9,8 m/s² |

**Notación.** $E_c$: energía cinética; $E_{pg}$: energía potencial gravitatoria; $EMT$: energía
mecánica total; $F_r$: fuerza de rozamiento; $p$: cantidad de movimiento. El trabajo de una
fuerza se indica con $L$ y el nombre de la fuerza como subíndice: $L_F$, $L_{F_r}$. Sin
subíndice, $L$ es la longitud de la pista. Las velocidades al pie de la rampa, en el despegue y
después del choque son $v_A$, $v_B$ y $v_C$.

## Las cuatro etapas y sus leyes físicas

### Etapa 1. La base de lanzamiento

La cápsula parte del reposo, impulsada por $F$ y frenada por el rozamiento con la pista. En la
dirección vertical no hay aceleración, así que la normal compensa el peso. En la horizontal se
aplica la segunda ley de Newton:

```math
N = m_1 g \qquad F_r = \mu N \qquad a = \frac{F - F_r}{m_1}
```

Como las fuerzas son constantes, la aceleración también lo es y el movimiento es rectilíneo
uniformemente variado: la velocidad crece linealmente con el tiempo y la posición, en forma
cuadrática. La etapa termina cuando $x = L$, con velocidad $v_A$.

![Velocidad en la etapa 1](results/figures/stage_1_velocity.png)

### Etapa 2. El ascenso

En la rampa no actúa la propulsión y se desprecia el rozamiento. La normal es perpendicular al
desplazamiento y no realiza trabajo, de modo que solo trabaja el peso, que es una fuerza
conservativa. Por lo tanto, la energía mecánica se conserva:

```math
EMT = E_c + E_{pg} = \frac{1}{2} m_1 v^2 + m_1 g y = \text{constante}
```

Con cada incremento de altura, la energía cinética que se pierde es la potencial que se gana:

```math
\frac{dE_c}{dy} = -m_1 g \qquad \frac{dE_{pg}}{dy} = m_1 g
```

El ascenso se describe en función de la altura y no del tiempo, porque la consigna no da la
forma de la rampa. No hace falta suponerla: la velocidad de despegue $v_B$ depende solo de
$v_A$ y de $h$.

![Energías en la etapa 2](results/figures/stage_2_energy.png)

Los dos paneles abarcan el mismo rango de energía. El eje vertical del superior no comienza en
cero, porque $E_c$ es unas 50 veces mayor que $E_{pg}$.

### Etapa 3. El vuelo

Se desprecia la resistencia del aire, así que la única fuerza es el peso. Es un tiro oblicuo, en
el que los movimientos de cada eje son independientes: rectilíneo uniforme en la horizontal y
uniformemente variado en la vertical.

```math
\frac{dx}{dt} = v_x \qquad \frac{dy}{dt} = v_y \qquad \frac{dv_x}{dt} = 0 \qquad \frac{dv_y}{dt} = -g
```

La cápsula despega desde $y = h$ con $v_x = v_B \cos\theta$ y $v_y = v_B \,\mathrm{sen}\,\theta$.
El origen horizontal es la proyección vertical del punto de despegue, y el tiempo se mide desde
ese instante. La etapa termina en el suelo, $y = 0$, a una distancia $D$.

Durante el vuelo $E_c$ disminuye hasta la altura máxima y luego aumenta, mientras que $E_{pg}$
hace lo contrario. La cápsula llega al suelo con el módulo de velocidad que tenía al pie de la
rampa, porque entre ambos puntos, a igual altura, solo trabajó el peso.

![Trayectoria en la etapa 3](results/figures/stage_3_trajectory.png)

### Etapa 4. La intercepción y el frenado

**Choque.** La cápsula queda unida al vehículo, que estaba en reposo: es una colisión
perfectamente inelástica. Como el choque es muy breve, el impulso horizontal de las fuerzas
externas es despreciable y se conserva la cantidad de movimiento horizontal:

```math
m_1 v_x = (m_1 + m_2)\, v_C
```

La componente vertical no se conserva: el impulso de la fuerza normal del suelo la anula. La
energía mecánica tampoco: la mayor parte se transforma en deformación, calor y sonido. El choque
se trata como un cambio instantáneo de estado, porque se desconocen su duración y las fuerzas
que intervienen.

**Frenado.** El conjunto desliza hasta detenerse por la acción del rozamiento:

```math
F_r = \mu (m_1 + m_2) g \qquad a = -\mu g
```

La desaceleración no depende de la masa. Por el teorema del trabajo y la energía cinética, el
trabajo del rozamiento a lo largo de la distancia de frenado $\Delta x$ es igual a la variación
de energía cinética del conjunto:

```math
L_{F_r} = -F_r \, \Delta x = \Delta E_c
```

![Energía mecánica en el choque](results/figures/stage_4_collision_energy.png)

## Metodología de simulación

Cada etapa se plantea como un sistema de ecuaciones diferenciales $dY/ds = f(s, Y)$, donde $Y$
reúne las variables de estado (posición y velocidad, o energías) y $s$ es el tiempo o, en el
ascenso, la altura. El sistema se integra con el método de Euler explícito, que avanza en pasos
pequeños suponiendo que las derivadas son constantes dentro de cada uno:

```math
Y_{n+1} = Y_n + f(s_n, Y_n)\,\Delta s
```

- El paso temporal es $\Delta t$ = 0,0001 s en las etapas 1, 3 y 4, y el paso en altura es
  $\Delta y$ = 0,01 m en la etapa 2.
- Cada etapa recibe como condición inicial el resultado de la anterior.
- Cada etapa termina cuando el propio estado simulado cumple la condición física: $x = L$,
  $y = h$, $y = 0$ o $v = 0$. El último paso se acorta para terminar justo en ese punto.
- El choque no se integra: se resuelve con la ecuación de conservación.

Los resultados son aproximaciones y no se ajustan para forzar los balances. Por eso aparecen
pequeñas diferencias, sin significado físico, entre magnitudes que en el modelo son iguales: por
ejemplo, $EMT$ pasa de 86431,59 J en el despegue a 86433,39 J antes del choque.

## Principales resultados

| Etapa | Magnitud | Valor |
|---|---|---|
| 1 | Aceleración durante el lanzamiento | 49,245 m/s² |
| 1 | Tiempo de recorrido de la pista | 1,352 s |
| 1 | Velocidad al finalizar la pista, $v_A$ | 66,576 m/s |
| 2 | Velocidad de despegue, $v_B$ | 65,910 m/s |
| 2 | Energía cinética transformada en potencial | 1,990 % |
| 3 | Tiempo de vuelo | 9,607 s |
| 3 | Altura máxima | 115,323 m |
| 3 | Distancia horizontal de vuelo, $D$ | 447,744 m |
| 3 | Módulo de la velocidad de impacto | 66,577 m/s |
| 4 | Velocidad común después del choque, $v_C$ | 2,172 m/s |
| 4 | Energía mecánica perdida en el choque | 84459,82 J |
| 4 | Trabajo del rozamiento en el frenado, $L_{F_r}$ | −1973,75 J |
| 4 | Tiempo de frenado | 1,108 s |
| 4 | Distancia de frenado | 1,203 m |

- El rozamiento apenas limita el lanzamiento: $F_r$ = 76,44 N frente a $F$ = 1997 N.
- El ascenso consume solo el 1,99 % de la energía cinética, por eso $v_B$ es muy cercana a $v_A$.
- En el choque se pierde el 97,72 % de la energía mecánica. El vehículo tiene unas 20 veces la
  masa de la cápsula, así que la velocidad común es mucho menor que la de impacto.
- La energía restante, 1973,57 J, la disipa el rozamiento en poco más de un metro.

## Hipótesis y limitaciones físicas del modelo

- La cápsula y el vehículo se tratan como partículas, y no se considera la resistencia del aire.
- La fuerza de propulsión y el coeficiente de rozamiento son constantes. Se usa el mismo $\mu$ en
  la pista de lanzamiento y en el frenado.
- La rampa no tiene rozamiento. Como no se conoce su forma, no se calculan el tiempo de ascenso
  ni el desplazamiento horizontal sobre ella. Por eso tampoco se informan un tiempo total de la
  operación ni una trayectoria completa.
- $D$ se mide desde la proyección vertical del punto de despegue y no incluye la rampa.
- El vehículo está en reposo en el punto exacto de impacto.
- Del choque solo se conocen los estados inmediatamente anterior y posterior, no su duración ni
  las fuerzas que actúan. Se desprecia el impulso horizontal del rozamiento durante el choque.
- Los resultados corresponden al modelo idealizado de la consigna y no demuestran la seguridad
  real del sistema de recuperación.
