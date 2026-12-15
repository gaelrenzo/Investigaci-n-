# Resumen

Las articulaciones de robots de bajo costo suelen moverse con motores DC y controladores PID ajustados por Ziegler–Nichols o por prueba y error, lo que produce sobreimpulsos y oscilaciones. Este estudio es un experimento por simulación: se modeló en Python la articulación (motorreductor de 12 V con retardo, saturación, fricción, resolución del encoder y variación aleatoria de la planta entre corridas) y se aplicó un diseño factorial 2³ (Kp, Ki y Kd) con tres réplicas y cuatro puntos centrales ante un escalón de 90°. Se midieron el sobreimpulso, el tiempo de establecimiento y el IAE, se ajustaron modelos de regresión múltiple y la sintonía resultante se comparó con la de Ziegler–Nichols mediante la prueba t de Welch. Las tres ganancias y sus interacciones dobles resultaron significativas (p < 0,05), con R² ajustado de 0,98 a 0,99. La sintonía Kp = 25, Ki = 0, Kd = 1,2 redujo el IAE en 55 % y el sobreimpulso de 15,5 % a menos de 1 %, y mantuvo el sobreimpulso por debajo de 5 % en 98 de 100 plantas con K y τ variados en ±30 %.

**Palabras clave:** control PID, motor DC, articulación robótica, diseño factorial, Ziegler–Nichols, regresión múltiple.

# 1. Fase lógica

## 1.1 Descripción del problema

Las articulaciones de los brazos robóticos de bajo costo usan motores DC con reductor y encoder, controlados con un PID en un microcontrolador. En la práctica, las ganancias Kp, Ki y Kd se ajustan por prueba y error o con la regla de Ziegler–Nichols. Ese ajuste deja sobreimpulsos altos y tiempos de establecimiento largos (Africa et al., 2023; Suseno y Ma'arif, 2021).

Un sobreimpulso en la articulación mueve el efector final más allá de la posición pedida y puede golpear la pieza. Los trabajos revisados optimizan las ganancias con algoritmos, pero pocos miden cuánto aporta cada ganancia y sus interacciones con un diseño experimental. En los laboratorios de la FIMES no hay un procedimiento documentado para hacerlo.

## 1.2 Formulación del problema

**Problema general:** ¿Cómo influyen las ganancias Kp, Ki y Kd y sus interacciones en la respuesta de posición de un motor DC usado como articulación robótica?

**Problemas específicos:**

1. ¿Qué diferencia hay entre la respuesta con sintonía Ziegler–Nichols y la respuesta con la sintonía obtenida por diseño experimental?
2. ¿Qué ganancias e interacciones afectan de forma significativa al sobreimpulso, al tiempo de establecimiento y al error integral absoluto (IAE)?
3. ¿Qué modelo de regresión múltiple predice esas respuestas a partir de las ganancias?

## 1.3 Justificación

- **Teórica:** cuantifica, con efectos e interacciones, lo que la teoría de control describe de forma cualitativa para cada ganancia.
- **Práctica:** entrega una sintonía de partida y un procedimiento reproducible que luego puede llevarse a los brazos robóticos didácticos de la escuela.
- **Metodológica:** aplica comparación de medias, diseño factorial 2³ y regresión múltiple a un problema de control, como pide el curso.
- **Económica:** no requiere comprar equipos; todo el experimento corre en una computadora personal con software libre (Python).

## 1.4 Objetivos

**Objetivo general:** Determinar el efecto de Kp, Ki y Kd y sus interacciones en la respuesta de posición de un motor DC usado como articulación robótica.

**Objetivos específicos:**

1. Comparar el IAE, el sobreimpulso y el tiempo de establecimiento entre la sintonía Ziegler–Nichols y la sintonía optimizada.
2. Estimar los efectos principales y las interacciones de Kp, Ki y Kd con un diseño factorial 2³ y ANOVA (α = 0,05).
3. Ajustar modelos de regresión múltiple de cada respuesta en función de las ganancias y hallar la combinación que minimiza el IAE sin pasar de 5 % de sobreimpulso.

## 1.5 Hipótesis

**Hipótesis general:** Al menos una de las ganancias Kp, Ki y Kd, o su interacción, tiene un efecto significativo (p < 0,05) en la respuesta de posición del motor.

**Hipótesis específicas:**

1. La sintonía optimizada reduce de forma significativa el IAE frente a la sintonía Ziegler–Nichols.
2. Kd reduce el sobreimpulso y Ki lo aumenta, ambos con p < 0,05.
3. Un modelo de regresión múltiple con interacciones explica al menos el 80 % de la variación de cada respuesta (R² ajustado ≥ 0,80).

# 2. Marco teórico y antecedentes

## 2.1 Antecedentes internacionales

Rahayu et al. (2022) sintonizaron un PID para un motor DC con optimización por enjambre de partículas (PSO). En simulación lograron sobreimpulso nulo y un tiempo de establecimiento de 0,136 s; al pasar al Arduino tuvieron que volver a ajustar las ganancias. Suseno y Ma'arif (2021) usaron algoritmos genéticos en el mismo tipo de planta y obtuvieron menor sobreimpulso y mejor tiempo de establecimiento que con prueba y error.

Africa et al. (2023) partieron de Ziegler–Nichols para un motor DC con reductor. Ninguna variante clásica cumplió el requisito de sobreimpulso ≤ 5 %, y fue necesario un ajuste manual posterior (Mp = 4,81 %, ts = 1,25 s). Widagdo et al. (2023) compararon Ziegler–Nichols con Chien–Hrones–Reswick en un motor DC y describen las ventajas y límites de cada fórmula. Huba et al. (2021) proponen correcciones a Ziegler–Nichols para controladores embebidos tipo Arduino, con filtro de ruido y antiwindup, dos elementos que también usa este proyecto.

En posición angular de articulaciones, Moulahcene et al. (2022) controlaron un motorreductor de 12 V para un brazo robótico con Arduino UNO y puente H L298N, con sobreimpulsos menores a 1,81 % para referencias de 90°. Maung et al. (2018) agregaron compensación de fricción y mejoraron la precisión en los cambios de sentido. Rohman y Saputra (2021) implementaron un PID discreto en la base de un brazo robótico (Kp = 16, Ki = 0,001, Kd = 16) con error de 0,33 %. Matei et al. (2024) y Eswehli y Alsogkier (2026) describen montajes parecidos con Arduino y encoder; el segundo compara simulación y hardware y encuentra respuestas muy similares. Vo et al. (2025) llevan el PID a un brazo articulado de tres grados de libertad.

Otros trabajos obtienen las ganancias con herramientas de software. Htun et al. (2023) usaron el autoajuste de MATLAB y luego un ajuste manual para sincronizar dos brazos robóticos. Saputra et al. (2023) compararon prueba y error con el autoajuste de MATLAB en un motor DC y repitieron cada método cinco veces, como se hace aquí en la comparación con Ziegler–Nichols.

Pocos estudios usan diseño de experimentos para sintonizar. Fadel (2026) aplicó un factorial 2³ con punto central a las ganancias de un PID para un proceso de nivel: partió de Ziegler–Nichols, que daba 87,2 % de sobreimpulso, y siguió la dirección de máxima pendiente del modelo hasta bajarlo a 36,7 %. Acosta Villamil et al. (2020) combinaron un factorial 2ⁿ y un diseño central compuesto centrado en caras para hallar las ganancias que minimizan el IAE en una planta de laboratorio. Aldemir y Anwer (2020) y Camcıoğlu et al. (2017) usaron metodología de superficie de respuesta con IAE e ISE como respuestas. Ninguno aplica el diseño factorial a una articulación robótica de bajo costo, que es el vacío que aborda este proyecto.

## 2.2 Antecedentes nacionales

Valdivia Corzo (2021), en la Universidad Católica de Santa María (Arequipa), modeló un motor DC de imán permanente y controló su velocidad con un PID sintonizado por Ziegler–Nichols en lazo cerrado, implementado en un microcontrolador ATMega328 con un lazo de 10 ms. Obtuvo un período crítico de 0,385 s y validó el prototipo entre 800 y 1400 rpm. Ruiz Daza (2014), en la misma universidad, controló un brazo robótico de cinco grados de libertad con un PID con compensación de gravedad, validado primero en MATLAB y SimMechanics.

En la UNA Puno, Roque Calsin y Tipula Tipula (2018) construyeron para el laboratorio de control de la EPIME un prototipo con Arduino y LabVIEW que regula, con un PID sintonizado, la velocidad de un motor trifásico que mueve una bomba para mantener el nivel de un tanque. Ninguno de estos trabajos compara la sintonía de Ziegler–Nichols con una obtenida por diseño de experimentos, que es el aporte de este proyecto.

## 2.3 Bases teóricas

**Modelo del motor DC.** La articulación se representa con el modelo de un motor DC con reductor, cuya posición responde a la tensión aplicada. El desarrollo completo, desde las ecuaciones físicas hasta la ecuación del lazo cerrado, está en 2.4.

**Controlador PID.** La tensión que se envía al motor es u(t) = Kp·e(t) + Ki·∫e(t)dt + Kd·de(t)/dt, con e(t) el error de posición. Kp acelera la respuesta, Ki elimina el error en régimen permanente frente a cargas, y Kd amortigua las oscilaciones. En la práctica la derivada se filtra y el integrador necesita antiwindup, porque el puente H satura en ±12 V.

**Método de Ziegler–Nichols (lazo cerrado).** Se sube la ganancia proporcional hasta que el lazo oscila de forma sostenida, se anotan la ganancia crítica Ku y el período Tu, y se fija Kp = 0,6 Ku, Ki = 1,2 Ku/Tu y Kd = 0,075 Ku·Tu (Ziegler y Nichols, 1942).

**Indicadores de desempeño.** Se usan tres: el sobreimpulso máximo Mp (%), el tiempo de establecimiento ts al 2 % (s) y la integral del error absoluto IAE = ∫|e(t)|dt (rad·s), que resume en un solo número qué tan rápido y qué tan limpio llega el brazo a la posición pedida (Ogata, 2010).

**Diseño factorial 2^k.** Cada factor se prueba en dos niveles, codificados como −1 y +1, y se corren todas las combinaciones. Con réplicas se estima el error puro, y los puntos centrales permiten probar si hay curvatura. El análisis de varianza (ANOVA) indica qué efectos principales e interacciones son significativos, y la regresión múltiple da una ecuación para predecir la respuesta dentro de la región estudiada (Montgomery, 2017).

## 2.4 Modelo matemático del sistema

El modelo se arma en cuatro pasos: las ecuaciones físicas del motor, su función de transferencia, la ley del controlador y la ecuación del lazo cerrado. El último paso es el que explica con números por qué cada ganancia cambia la respuesta del brazo.

**Paso 1: ecuaciones del motor DC.** El circuito de armadura y el eje cumplen

::: {custom-style="Ecuacion"}
V(t) = R·i(t) + L·di/dt + Kb·ω(t)
:::

::: {custom-style="Ecuacion"}
J·dω/dt + b·ω(t) = Kt·i(t) − Tf
:::

::: {custom-style="Ecuacion"}
dθ/dt = ω(t)
:::

donde V es la tensión aplicada (V), i la corriente (A), ω la velocidad (rad/s), θ la posición (rad), R y L la resistencia y la inductancia de armadura, Kb la constante de fuerza contraelectromotriz, Kt la constante de par, J la inercia del eje con el reductor y el eslabón, b la fricción viscosa y Tf el par de fricción de Coulomb. Todas las magnitudes se refieren al eje de salida del reductor.

**Paso 2: función de transferencia.** En un motorreductor pequeño la constante de tiempo eléctrica L/R es mucho menor que la mecánica, así que se toma L ≈ 0. Al despejar i de la primera ecuación y reemplazarla en la segunda queda τ·dω/dt + ω = K·V, con

::: {custom-style="Ecuacion"}
K = Kt / (R·b + Kt·Kb)   y   τ = R·J / (R·b + Kt·Kb)
:::

Con la transformada de Laplace y condiciones iniciales nulas se obtiene

::: {custom-style="Ecuacion"}
G(s) = θ(s) / V(s) = K / [s (τs + 1)]
:::

con K = 0,90 rad/(V·s) y τ = 0,08 s. En la práctica, K indica que con 12 V el eslabón gira a 0,90 × 12 = 10,8 rad/s (unos 103 rpm), y τ que tarda 0,08 s en alcanzar el 63 % de esa velocidad. El factor 1/s indica que la planta ya integra: mientras haya tensión, la posición sigue avanzando. A este modelo se le agregan un retardo de 10 ms, la saturación de ±12 V, la fricción de Coulomb (equivalente a 0,02 V) y la resolución del encoder (0,27°).

**Paso 3: ley de control.** El controlador discreto calcula, cada Ts = 5 ms,

::: {custom-style="Ecuacion"}
e_k = θref − θ_k
:::

::: {custom-style="Ecuacion"}
u_k = Kp·e_k + Ki·Ts·Σ e_j + Kd·d_k
:::

::: {custom-style="Ecuacion"}
d_k = [d_(k−1) + N·(e_k − e_(k−1))] / (1 + N·Ts),   N = 20
:::

donde d_k es la derivada del error, filtrada para no amplificar el ruido del encoder. Si u_k pasa de ±12 V se recorta, y el integrador deja de acumular mientras dure la saturación (antiwindup).

**Paso 4: lazo cerrado.** Con Ki = 0, y sin el retardo, el filtro ni la saturación, el polinomio característico del lazo es

::: {custom-style="Ecuacion"}
τ·s² + (1 + K·Kd)·s + K·Kp = 0
:::

que corresponde a un sistema de segundo orden con frecuencia natural y factor de amortiguamiento

::: {custom-style="Ecuacion"}
ωn = √(K·Kp / τ)   y   ζ = (1 + K·Kd) / (2·√(τ·K·Kp))
:::

y un sobreimpulso aproximado Mp ≈ 100·e^(−ζπ/√(1−ζ²)) % cuando ζ < 1 (Ogata, 2010). Estas fórmulas explican lo que mide el experimento: Kp aumenta ωn, así que el brazo responde más rápido, pero reduce ζ, así que oscila más; Kd aumenta ζ sin cambiar ωn, así que amortigua. Con Ki distinto de cero el polinomio pasa a tercer orden,

::: {custom-style="Ecuacion"}
τ·s³ + (1 + K·Kd)·s² + K·Kp·s + K·Ki = 0
:::

y, por el criterio de Routh–Hurwitz, el lazo solo es estable si Ki < (1 + K·Kd)·Kp/τ. Cuanto más se acerca Ki a ese límite, más oscila la respuesta; por eso Ki aumenta el sobreimpulso.

La tabla siguiente compara el sobreimpulso que predice la fórmula con el que da la simulación completa con la planta nominal (sin variación entre corridas), para los tratamientos con Ki = 0. Las diferencias vienen del retardo, del filtro de la derivada y de la saturación, que la fórmula no incluye, pero las tendencias coinciden.

::: {custom-style="TablaNumero"}
Tabla 1
:::

::: {custom-style="TablaTitulo"}
Sobreimpulso que predice el modelo de segundo orden frente al simulado con la planta nominal (Ki = 0)
:::

| Kp | Kd | ωn (rad/s) | ζ | Mp con la fórmula (%) | Mp simulado (%) |
| --- | --- | --- | --- | --- | --- |
| 10 | 0,3 | 10,6 | 0,75 | 2,9 | 3,8 |
| 25 | 0,3 | 16,8 | 0,47 | 18,5 | 18,4 |
| 10 | 1,2 | 10,6 | 1,23 | 0 (no oscila) | 0,0 |
| 25 | 1,2 | 16,8 | 0,78 | 2,1 | 1,0 |

# 3. Fase metodológica

## 3.1 Tipo, nivel y enfoque

- **Enfoque:** cuantitativo.
- **Tipo:** aplicada, porque busca una regla de sintonía útil para una articulación robótica.
- **Nivel:** explicativo, porque prueba relaciones de causa y efecto entre las ganancias y la respuesta del motor.
- **Diseño:** experimental por simulación (experimento computacional). Los factores se manipulan en un modelo matemático de la articulación, con aleatorización del orden de corridas, réplicas con variación aleatoria de la planta y puntos centrales.

## 3.2 Variables y operacionalización

::: {custom-style="TablaNumero"}
Tabla 2
:::

::: {custom-style="TablaTitulo"}
Operacionalización de variables
:::

| Variable | Tipo | Indicador | Unidad | Niveles o escala |
| --- | --- | --- | --- | --- |
| Ganancia proporcional Kp | Independiente | Valor asignado al controlador simulado | V/rad | 10 y 25 (centro 17,5) |
| Ganancia integral Ki | Independiente | Valor asignado al controlador simulado | V/(rad·s) | 0 y 20 (centro 10) |
| Ganancia derivativa Kd | Independiente | Valor asignado al controlador simulado | V·s/rad | 0,3 y 1,2 (centro 0,75) |
| Sobreimpulso Mp | Dependiente | (θmáx − θref)/θref × 100 | % | Razón |
| Tiempo de establecimiento ts | Dependiente | Último instante fuera de la banda del 2 % | s | Razón |
| Error integral IAE | Dependiente | Σ abs(e)·Δt | rad·s | Razón |
| Carga del eslabón y fricción | Interviniente | Se mantienen fijas (mismo eslabón, misma posición inicial) | — | Controlada |

## 3.3 Población y muestra

- **Población:** todas las respuestas a escalón de 90° que puede dar el modelo de la articulación con ganancias dentro de la región Kp ∈ \[10, 25\], Ki ∈ \[0, 20\] y Kd ∈ \[0,3; 1,2\].
- **Muestra:** 38 corridas simuladas. Son 24 del factorial 2³ (8 tratamientos × 3 réplicas), 4 puntos centrales y 10 de la comparación con Ziegler–Nichols (5 con cada sintonía). Además, 100 plantas para el análisis de robustez.
- **Muestreo:** no probabilístico por diseño; el orden de las corridas se sortea con semilla fija para que el experimento pueda repetirse.

## 3.4 Procedimiento por objetivo

- **OE1 (comparar ZN con la sintonía optimizada):** se obtienen Ku y Tu simulando el ensayo de oscilación sostenida, se calculan las ganancias de Ziegler–Nichols y se corren 5 escalones con ellas y 5 con las ganancias óptimas. Las medias se comparan con la prueba t de Welch (α = 0,05).
- **OE2 (efecto de Kp, Ki y Kd):** se corre el factorial 2³ con 3 réplicas y 4 puntos centrales, y se analiza cada respuesta con ANOVA de efectos principales e interacciones, más una prueba de curvatura.
- **OE3 (modelo y óptimo):** se ajusta un modelo de regresión con interacciones en unidades codificadas y se busca, en una malla de 21 × 21 × 21 puntos, la combinación que da menor IAE con Mp ≤ 5 %. Como complemento, las dos sintonías se prueban en 100 plantas con K y τ variados en ±30 % para comprobar que la ventaja no depende de que el modelo sea exacto.

## 3.5 Técnicas e instrumentos

::: {custom-style="TablaNumero"}
Tabla 3
:::

::: {custom-style="TablaTitulo"}
Técnicas e instrumentos de recolección de datos
:::

| Técnica | Instrumento | Para qué |
| --- | --- | --- |
| Experimentación por simulación | Modelo de la articulación en Python (NumPy): planta K/\[s(τs + 1)\], PID discreto, retardo, saturación de ±12 V, fricción y encoder de 1320 pulsos/vuelta | Aplicar cada combinación de ganancias y obtener θ(t) cada 5 ms |
| Registro de datos | Scripts pid\_doe.py y robustez.py | Guardar cada corrida en CSV y calcular Mp, ts e IAE |
| Análisis estadístico | Python (pandas, statsmodels, SciPy) | ANOVA, regresión, curvatura, prueba t y robustez |
| Ficha de registro | Tabla de corridas (orden, niveles y semilla) | Dejar constancia de cada corrida para poder repetirla |

# 4. Fase técnica

## 4.1 Montaje virtual y condiciones de simulación

El experimento se realiza por completo en simulación, con el modelo matemático de 2.4. Se modela una articulación de un grado de libertad: un eslabón fijo al eje de un motorreductor de 12 V que gira en un plano horizontal, para que la gravedad no actúe como carga. La planta es G(s) = 0,90 / \[s (0,08 s + 1)\], que corresponde a un motorreductor de unas 100 rpm a 12 V, con 10 ms de retardo de cómputo y PWM, fricción de Coulomb equivalente a 0,02 V y un encoder de 1320 pulsos por vuelta (0,27°). El controlador es un PID discreto con periodo de muestreo Ts = 5 ms, tensión limitada a ±12 V, derivada con filtro de primer orden (N = 20) e integración condicional como antiwindup. Cada corrida parte de 0°, recibe un escalón de 90° y se registra durante 3 s; el modelo se integra con un paso de 0,5 ms.

## 4.2 Diseño factorial 2³ con puntos centrales

::: {custom-style="TablaNumero"}
Tabla 4
:::

::: {custom-style="TablaTitulo"}
Matriz del diseño factorial 2³ con puntos centrales
:::

| Tratamiento | A: Kp (cod.) | B: Ki (cod.) | C: Kd (cod.) | Kp | Ki | Kd |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | −1 | −1 | −1 | 10 | 0 | 0,3 |
| 2 | +1 | −1 | −1 | 25 | 0 | 0,3 |
| 3 | −1 | +1 | −1 | 10 | 20 | 0,3 |
| 4 | +1 | +1 | −1 | 25 | 20 | 0,3 |
| 5 | −1 | −1 | +1 | 10 | 0 | 1,2 |
| 6 | +1 | −1 | +1 | 25 | 0 | 1,2 |
| 7 | −1 | +1 | +1 | 10 | 20 | 1,2 |
| 8 | +1 | +1 | +1 | 25 | 20 | 1,2 |
| Centro | 0 | 0 | 0 | 17,5 | 10 | 0,75 |

Cada tratamiento se repite 3 veces y el centro 4 veces (28 corridas). El orden se sortea con semilla 2026 y cada corrida simulada parte del reposo en 0°.

## 4.3 Modelo estadístico

Para cada respuesta y (Mp, ts o IAE) se ajusta, en variables codificadas,

y = β0 + β1·A + β2·B + β3·C + β12·AB + β13·AC + β23·BC + β123·ABC + ε

Un coeficiente es significativo si su valor p es menor que 0,05. La curvatura se prueba comparando la media de los puntos factoriales con la de los puntos centrales. Se revisan los residuos (normalidad y varianza constante) antes de aceptar el modelo.

## 4.4 Sintonía de Ziegler–Nichols

Con Ki = Kd = 0 se sube Kp en la simulación hasta que la posición oscila con amplitud constante. Esa ganancia es Ku y el período de la oscilación es Tu. En el modelo resultó Ku = 91,1 y Tu = 0,204 s, de donde Kp = 54,7, Ki = 536,4 y Kd = 1,39.

## 4.5 Variabilidad entre corridas y reproducibilidad

Para que las réplicas no salgan idénticas, en cada corrida K se multiplica por un factor aleatorio de media 1 y desviación estándar de 3 %, y τ por otro de 8 %. Así se imita la dispersión que tendría un motor real entre un arranque y otro (temperatura, tensión de la fuente, desgaste). El orden de las corridas y estos sorteos usan la semilla 2026, de modo que cualquiera puede repetir el experimento y obtener los mismos números. Los scripts y los datos están en la carpeta del proyecto (metodologia/proyecto-pid), y el Anexo A explica cómo correrlos.

# 5. Fase concluyente: resultados, análisis y discusión

Todos los resultados de esta sección provienen del experimento por simulación descrito en la fase técnica (4.1 a 4.5).

## 5.1 Respuestas medias por tratamiento

::: {custom-style="TablaNumero"}
Tabla 5
:::

::: {custom-style="TablaTitulo"}
Respuestas medias por tratamiento
:::

| Kp | Ki | Kd | Mp (%) | ts (s) | IAE (rad·s) |
| --- | --- | --- | --- | --- | --- |
| 10 | 0 | 0,3 | 4,87 | 0,507 | 0,267 |
| 25 | 0 | 0,3 | 17,73 | 0,731 | 0,290 |
| 10 | 20 | 0,3 | 16,37 | 1,098 | 0,347 |
| 25 | 20 | 0,3 | 18,71 | 0,767 | 0,291 |
| 10 | 0 | 1,2 | 0,00 | 0,886 | 0,382 |
| 25 | 0 | 1,2 | 3,02 | 0,512 | 0,264 |
| 10 | 20 | 1,2 | 16,31 | 1,662 | 0,496 |
| 25 | 20 | 1,2 | 3,11 | 0,659 | 0,290 |
| 17,5 | 10 | 0,75 (centro) | 3,85 | 0,712 | 0,289 |

## 5.2 Análisis de varianza

Valores F y p de cada efecto (gl = 1 por efecto y 16 para el error).

::: {custom-style="TablaNumero"}
Tabla 6
:::

::: {custom-style="TablaTitulo"}
Análisis de varianza de Mp, ts e IAE
:::

| Efecto | Mp: F (p) | ts: F (p) | IAE: F (p) |
| --- | --- | --- | --- |
| A: Kp | 9,98 (0,006) | 885,4 (< 0,001) | 1039,7 (< 0,001) |
| B: Ki | 330,2 (< 0,001) | 965,9 (< 0,001) | 401,0 (< 0,001) |
| C: Kd | 491,4 (< 0,001) | 152,9 (< 0,001) | 456,5 (< 0,001) |
| AB | 283,2 (< 0,001) | 563,6 (< 0,001) | 228,6 (< 0,001) |
| AC | 255,2 (< 0,001) | 650,5 (< 0,001) | 682,7 (< 0,001) |
| BC | 6,12 (0,025) | 35,1 (< 0,001) | 27,8 (< 0,001) |
| ABC | 12,83 (0,003) | 2,24 (0,154) | 1,01 (0,329) |
| R² ajustado | 0,984 | 0,993 | 0,992 |

Las tres ganancias y sus interacciones dobles afectan de forma significativa a las tres respuestas, así que se rechaza la hipótesis nula general. La interacción triple solo es significativa para Mp. En los tres modelos el R² ajustado supera 0,80, lo que apoya H3.

**Curvatura.** La media de los puntos centrales difiere de la de los puntos factoriales en Mp (3,85 % frente a 10,01 %, p = 0,001) y en IAE (0,289 frente a 0,328, p = 0,019), pero no en ts (p = 0,070). Esto indica que el modelo lineal con interacciones no describe bien el interior de la región para Mp e IAE.

## 5.3 Modelos de regresión (variables codificadas)

- Mp = 10,01 + 0,63A + 3,61B − 4,40C − 3,34AB − 3,17AC + 0,49BC − 0,71ABC
- ts = 0,853 − 0,186A + 0,194B + 0,077C − 0,148AB − 0,159AC + 0,037BC
- IAE = 0,3285 − 0,0447A + 0,0278B + 0,0296C − 0,0210AB − 0,0362AC + 0,0073BC

Kd tiene el mayor efecto para bajar el sobreimpulso (−4,40 puntos por unidad codificada) y Ki el mayor para subirlo (+3,61), como plantea H2. Subir Kp reduce ts e IAE, sobre todo cuando Kd también está alto (interacción AC negativa).

## 5.4 Sintonía optimizada

La búsqueda en malla dentro de la región dio como mejor punto Kp = 25, Ki = 0 y Kd = 1,2 (A = +1, B = −1, C = +1). Para ese punto el modelo predice IAE = 0,264 rad·s, Mp = 3,0 % y ts = 0,51 s. En las ocho corridas simuladas con estas ganancias (tres del factorial y cinco de la comparación) Mp varió entre 0,5 % y 4,5 %, siempre por debajo del límite de 5 %.

## 5.5 Comparación con Ziegler–Nichols

::: {custom-style="TablaNumero"}
Tabla 7
:::

::: {custom-style="TablaTitulo"}
Comparación entre Ziegler–Nichols y la sintonía optimizada
:::

| Indicador | Ziegler–Nichols (n = 5) | Optimizada (n = 5) | p (t de Welch) |
| --- | --- | --- | --- |
| Mp (%) | 15,51 ± 0,52 | 0,82 ± 0,24 | < 0,001 |
| ts (s) | > 3 (no se estabilizó en la ventana) | 0,476 ± 0,021 | < 0,001 |
| IAE (rad·s) | 0,561 ± 0,005 | 0,252 ± 0,007 | < 0,001 |

La sintonía optimizada reduce el IAE en 55 % y el sobreimpulso en unos 15 puntos porcentuales, lo que apoya H1. La media de 0,82 % es menor que la del mismo tratamiento en el factorial (3,02 %) por la variación aleatoria de K y τ entre corridas; con 100 plantas distintas (5.6) la media es 1,8 %. Con Ziegler–Nichols la tensión de mando llega al límite de ±12 V, y el brazo oscila sin asentarse dentro de los 3 s.

## 5.6 Robustez frente a errores del modelo

Como el estudio no se valida en un motor físico, se comprobó si la ventaja de la sintonía optimizada depende de que el modelo sea exacto. Se simularon 100 plantas con K y τ sorteados de forma uniforme entre 70 % y 130 % de sus valores nominales (semilla 7), y en cada una se aplicaron las dos sintonías.

::: {custom-style="TablaNumero"}
Tabla 8
:::

::: {custom-style="TablaTitulo"}
Respuesta de las dos sintonías en 100 plantas con K y τ variados en ±30 %
:::

| Indicador | Ziegler–Nichols | Optimizada |
| --- | --- | --- |
| Mp medio (%) | 15,8 | 1,8 |
| Mp máximo (%) | 21,2 | 5,5 |
| Plantas con Mp ≤ 5 % | 0 de 100 | 98 de 100 |
| ts mediano (s) | > 3 (solo 3 de 100 se estabilizan) | 0,53 (máximo 0,69) |
| IAE medio (rad·s) | 0,568 | 0,263 |
| IAE máximo (rad·s) | 0,611 | 0,319 |

Con errores de hasta 30 % en los parámetros del motor, la sintonía optimizada siempre se estabiliza antes de 0,7 s y solo en 2 de las 100 plantas pasa ligeramente el límite de 5 % de sobreimpulso (máximo 5,5 %). Ziegler–Nichols nunca baja de 15 %. Por eso la conclusión de la comparación no depende de que el modelo sea exacto.

## 5.7 Qué significan los resultados en la práctica

Para un brazo que debe girar 90°, las cifras de las tablas se leen así:

- **Sobreimpulso:** con Ziegler–Nichols el eslabón se pasa unos 14° (15,5 % de 90°) y llega hasta unos 104° antes de volver; si hubiera una pieza en 95°, la golpearía. Con la sintonía optimizada se pasa menos de 1° (0,82 %).
- **Tiempo de establecimiento:** con la sintonía optimizada el brazo queda dentro de ±1,8° de la posición pedida (banda del 2 %) en 0,48 s. Con Ziegler–Nichols sigue oscilando a los 3 s, así que no podría empezar la siguiente tarea.
- **IAE:** es el área entre la posición pedida y la real. Dividida entre los 90° (1,571 rad), equivale al tiempo que el brazo estaría atrasado todo el recorrido: 0,16 s con la sintonía optimizada frente a 0,36 s con Ziegler–Nichols.
- **Efecto de Kd:** pasar Kd de 0,3 a 1,2 baja el sobreimpulso en promedio 8,8 puntos (dos veces el coeficiente −4,40), unos 8° menos de sobrepaso. En el modelo matemático es el aumento de ζ.
- **Efecto de Ki:** pasar Ki de 0 a 20 sube el sobreimpulso en promedio 7,2 puntos, unos 6,5° más. Como la planta ya integra y el eslabón gira en horizontal, el término integral no hace falta.
- **Interacción entre Kp y Kd:** subir Kp solo conviene si Kd también es alto. Con Kd = 0,3, pasar Kp de 10 a 25 eleva el sobreimpulso de 4,9 % a 17,7 %; con Kd = 1,2 lo deja en 3,0 % y además baja el tiempo de establecimiento de 0,89 s a 0,51 s.
- **Valor p y F:** p < 0,05 significa que, si la ganancia no tuviera efecto, habría menos de 5 % de probabilidad de ver una diferencia así solo por la variación entre corridas. F indica cuántas veces es mayor el efecto que esa variación.

**Uso de las ecuaciones de regresión.** Para predecir con ganancias reales se pasa primero a unidades codificadas: A = (Kp − 17,5)/7,5, B = (Ki − 10)/10 y C = (Kd − 0,75)/0,45. Por ejemplo, Kp = 20, Ki = 0 y Kd = 1,0 dan A = 0,33, B = −1 y C = 0,56, y las ecuaciones de 5.3 predicen IAE ≈ 0,299 rad·s y Mp ≈ 4,6 %. Las predicciones solo valen dentro de la región estudiada.

**Regla práctica para el laboratorio.** Para un motorreductor parecido, conviene empezar con Kp = 25, Ki = 0 y Kd = 1,2. Si el eslabón trabaja en vertical y queda un error final por la gravedad, se agrega un Ki pequeño y se sube de a poco mientras el sobreimpulso siga por debajo de 5 %.

## 5.8 Discusión

El resultado coincide con Africa et al. (2023) y Fadel (2026): Ziegler–Nichols entrega ganancias demasiado agresivas para un motor DC con reductor, y hace falta un ajuste posterior. La diferencia es que aquí ese ajuste no se hace a mano, sino con un diseño factorial que además cuantifica cuánto pesa cada ganancia, en la línea de Fadel (2026) y Acosta Villamil et al. (2020). Los métodos de optimización como PSO o algoritmos genéticos (Rahayu et al., 2022; Suseno y Ma'arif, 2021) también encuentran buenas ganancias, pero no explican el efecto de cada una; el diseño factorial sí lo hace y con pocas corridas.

Hay tres límites que conviene decir. Primero, el óptimo cae en una esquina de la región y hay curvatura significativa, así que probablemente existe un punto mejor fuera de ella; el siguiente paso sería un ascenso por máxima pendiente o un diseño central compuesto. Segundo, Ki = 0 funciona porque la planta ya integra y el eslabón gira en horizontal; con gravedad o carga externa haría falta un término integral para no dejar error permanente, como observan Maung et al. (2018) con la fricción. Tercero, el estudio es por simulación: el modelo omite la inductancia, el juego del reductor y el cambio de la fricción con la velocidad, así que los valores absolutos deben confirmarse en un motor físico, aunque el análisis de robustez (5.6) indica que la ventaja de la sintonía optimizada se mantiene con errores de ±30 % en K y τ.

# 6. Conclusiones, recomendaciones y cronograma

## 6.1 Conclusiones

1. Las ganancias Kp, Ki y Kd y sus interacciones dobles tienen un efecto significativo (p < 0,05) sobre el sobreimpulso, el tiempo de establecimiento y el IAE de la articulación. Kd es el factor que más reduce el sobreimpulso y Ki el que más lo aumenta.
2. Los modelos de regresión con interacciones explican más del 98 % de la variación de cada respuesta (R² ajustado de 0,984 a 0,993), por lo que sirven para predecir dentro de la región estudiada.
3. La combinación Kp = 25, Ki = 0 y Kd = 1,2 minimiza el IAE respetando Mp ≤ 5 %. Frente a Ziegler–Nichols reduce el IAE en 55 % y lleva el sobreimpulso de 15,5 % a menos de 1 %.
4. Estas conclusiones salen de un experimento por simulación. El análisis de robustez muestra que la ventaja de la sintonía optimizada se mantiene con errores de ±30 % en K y τ; la validación en un motor físico queda como trabajo futuro.
5. El modelo matemático de segundo orden explica estos efectos: Kp fija la rapidez del brazo (ωn) y Kd su amortiguamiento (ζ). Para la sintonía optimizada da ζ = 0,78 y predice un sobreimpulso de 2,1 %, cercano al 1,0 % que da la simulación con la planta nominal.

## 6.2 Recomendaciones

- Validar los resultados en un montaje físico (motorreductor con encoder, puente H y Arduino), identificando antes K y τ del motor con un escalón de tensión en lazo abierto.
- Ampliar la región con un ascenso por máxima pendiente o un diseño central compuesto, porque el óptimo cayó en una esquina y hay curvatura.
- Repetir el experimento con el eslabón en plano vertical, donde la gravedad exige un término integral.
- Aplicar el mismo procedimiento a cada articulación de un brazo de varios grados de libertad.

## 6.3 Cronograma

::: {custom-style="TablaNumero"}
Tabla 9
:::

::: {custom-style="TablaTitulo"}
Cronograma de actividades
:::

| Actividad | Responsable | Fecha |
| --- | --- | --- |
| Revisar el texto y completar antecedentes | Mamani Galindo y Ramos Yapo | 15–16 dic |
| Correr los scripts de simulación y revisar los resultados | Ramos Yapo | 16 dic |
| Revisar el análisis estadístico y la robustez | Mamani Galindo | 17 dic |
| Pasar el texto a la plantilla y completar referencias | Ambos | 18 dic |
| Entrega en el Aula Virtual (cierra 13:32) | Ambos | 19 dic |

# 7. Referencias

Acosta Villamil, D. R., Noguera Polania, J. F., Verdeza Villalobos, A., Foliaco Romero, B. L., Rincón Montenegro, A. F., & Sanjuan Mejía, M. E. (2020). Control scheme selection and optimal tuning in industrial process control using factorial experiment design. *Revista Facultad de Ingeniería Universidad de Antioquia*, (103). <https://doi.org/10.17533/udea.redin.20201010>

Africa, A. D. M., Chua, J. O. Q., & Solis, J. L. H. (2023). PID tuning of speed controller using Ziegler-Nichols and manual method DC motor. En *2023 IEEE 15th International Conference on Humanoid, Nanotechnology, Information Technology, Communication and Control, Environment, and Management (HNICEM)*. IEEE. https://doi.org/10.1109/HNICEM60674.2023.10589041

Aldemir, A., & Anwer, M. S. (2020). Determination of optimal PID control parameters by response surface methodology. *International Advanced Researches and Engineering Journal, 4*(2), 142–153. <https://doi.org/10.35860/iarej.711314>

Camcıoğlu, Ş., Özyurt, B., Doğan, İ. C., & Hapoğlu, H. (2017). Application of response surface methodology as a new PID tuning method in an electrocoagulation process control case. *Water Science and Technology, 76*(12), 3410–3427. <https://doi.org/10.2166/wst.2017.506>

Eswehli, A., & Alsogkier, I. (2026). Modeling, simulation and implementation of DC motor position servo control using PID controller and incremental encoder. *Journal of Academic Research*, *30*(1), 15–26. https://doi.org/10.65540/jar.v30i1.1332

Fadel, M. E. da S. (2026). *Sintonia de controladores PID usando planejamento experimental* \[Trabajo académico, Universidade Tecnológica Federal do Paraná\]. Repositorio Institucional RIUT.

Htun, Y. H. T., Hlaing, M. S., & Hla, T. T. (2023). Master-slave synchronization of robotic arm using PID controller. *Indonesian Journal of Electrical Engineering and Informatics, 11*(1), 77–87. <https://doi.org/10.52549/ijeei.v11i1.4171>

Huba, M., Chamraz, S., Bistak, P., & Vrancic, D. (2021). Making the PI and PID controller tuning inspired by Ziegler and Nichols precise and reliable. *Sensors, 21*(18), 6157. <https://doi.org/10.3390/s21186157>

Matei, D.-I., Negroiu, A., & Bucur, G. (2024). DC motor angular position control system using Arduino platform. *Romanian Journal of Petroleum & Gas Technology, 5*(2), 105–118. <https://doi.org/10.51865/JPGT.2024.02.07>

Maung, M. M., Latt, M. M., & Nwe, C. M. (2018). DC motor angular position control using PID controller with friction compensation. *International Journal of Scientific and Research Publications, 8*(11). <https://doi.org/10.29322/IJSRP.8.11.2018.p8321>

Montgomery, D. C. (2017). *Design and analysis of experiments* (9.ª ed.). Wiley.

Moulahcene, F., Laib, H., & Merazga, A. (2022). Angular position control of DC gear-motor using PID controllers for robotic arm. En *2022 International Conference on Electrical, Computer and Energy Technologies (ICECET)*. IEEE. https://doi.org/10.1109/ICECET55527.2022.9872821

Ogata, K. (2010). *Ingeniería de control moderna* (5.ª ed.). Pearson Educación.

Rahayu, E. S., Ma'arif, A., & Çakan, A. (2022). Particle swarm optimization (PSO) tuning of PID control on DC motor. *International Journal of Robotics and Control Systems, 2*(2).

Rohman, M., & Saputra, D. I. (2021). Modeling and controlling the actuator joint angle position on the robot arm base using discrete PID algorithm. *Ultima Computing: Jurnal Sistem Komputer, 13*(2), 50–56. <https://doi.org/10.31937/sk.v13i2.2103>

Roque Calsin, A., & Tipula Tipula, Y. J. (2018). [*Diseño e implementación de un prototipo de control automático para pruebas de arranque y regulación de velocidad de un motor trifásico mediante el enlace de la plataforma Arduino–LabVIEW para el Laboratorio de Control y Automatización de la EPIME – UNA – Puno*](https://repositorio.unap.edu.pe/server/api/core/bitstreams/d5a24c34-0a70-48c8-9037-9b34e17084a1/content) \[Tesis de pregrado, Universidad Nacional del Altiplano\]. Repositorio Institucional UNAP.

Ruiz Daza, C. (2014). [*Control Kinect de un brazo robótico de 5 GDL a través de una interfaz intuitiva*](https://repositorio.ucsm.edu.pe/server/api/core/bitstreams/4f6846e6-33c5-441d-ad1e-8927a7a33d52/content) \[Tesis de pregrado, Universidad Católica de Santa María\]. Repositorio UCSM.

Saputra, D., Ma'arif, A., Maghfiroh, H., Chotikunnan, P., & Rahmadhia, S. N. (2023). Design and application of PLC-based speed control for DC motor using PID with identification system and MATLAB tuner. *International Journal of Robotics and Control Systems, 3*(2).

Suseno, E. W., & Ma'arif, A. (2021). Tuning of PID controller parameters with genetic algorithm method on DC motor. *International Journal of Robotics and Control Systems, 1*(1). <https://doi.org/10.31763/ijrcs.v1i1.249>

Valdivia Corzo, R. A. (2021). [*Modelamiento y control de velocidad de motor DC mediante algoritmo PID basado en reglas de Ziegler-Nichols*](https://repositorio.ucsm.edu.pe/server/api/core/bitstreams/7462ff9b-773c-4c95-8281-09be44472b08/content) \[Tesis de pregrado, Universidad Católica de Santa María\]. Repositorio UCSM.

Vo, D.-H., Le, N.-C., Nguyen, T.-Y.-N., Huynh, T.-P., Huynh, N.-T., Tran, K.-H., Nguyen, B.-C., Do, T.-G., Tran, G.-H., & Nguyen, V.-D.-H. (2025). Position control of 3-DOF experimental articulated robot arm using PID controller. *Journal of Fuzzy Systems and Control, 3*(1). <https://doi.org/10.59247/jfsc.v3i1.291>

Widagdo, R. S., Hariadi, B., & Setyadjit, K. (2023). Modelling and analysis of Ziegler-Nichols and Chien-Hrones-Reswick tuning PID on DC motor speed control. *Jurnal Teknologi Elektro, 14*(1), 23–27. <https://doi.org/10.22441/jte.2023.v14i1.005>

Ziegler, J. G., & Nichols, N. B. (1942). Optimum settings for automatic controllers. *Transactions of the ASME, 64*(8), 759–768.

# Anexo A. Protocolo de la simulación

## A.1 Requisitos

- Una computadora con Python 3.10 o superior.
- Las librerías numpy, scipy, pandas y statsmodels (se instalan con `pip install numpy scipy pandas statsmodels`).
- Los archivos pid\_doe.py y robustez.py de la carpeta del proyecto, guardados en una misma carpeta.

## A.2 Parámetros del modelo

::: {custom-style="TablaNumero"}
Tabla 10
:::

::: {custom-style="TablaTitulo"}
Parámetros del modelo de simulación
:::

| Parámetro | Valor |
| --- | --- |
| Ganancia de velocidad K | 0,90 rad/(V·s) |
| Constante de tiempo τ | 0,08 s |
| Retardo de cómputo y PWM | 10 ms |
| Periodo de muestreo Ts | 5 ms |
| Paso de integración | 0,5 ms |
| Saturación de la tensión | ±12 V |
| Fricción de Coulomb | 0,02 V |
| Resolución del encoder | 1320 pulsos/vuelta (0,27°) |
| Filtro de la derivada | N = 20 |
| Variación entre corridas | K: 3 %, τ: 8 % (desviación estándar) |
| Semillas | 2026 (experimento) y 7 (robustez) |

## A.3 Pasos para reproducir los resultados

1. Abrir una terminal en la carpeta donde están los dos scripts.
2. Ejecutar `python pid_doe.py`. Corre las 38 corridas en el orden de A.4 y guarda datos\_factorial.csv, datos\_comparacion.csv y resultados.json.
3. Ejecutar `python robustez.py`. Corre las 100 plantas de 5.6 y guarda robustez.json.
4. Comparar con las tablas de la fase concluyente. Con las mismas semillas, los números salen iguales.

## A.4 Orden de las corridas

Corridas 1 a 28: diseño factorial, en el orden sorteado con semilla 2026.

::: {custom-style="TablaNumero"}
Tabla 11
:::

::: {custom-style="TablaTitulo"}
Orden aleatorizado de las corridas del factorial
:::

| Corrida | Kp | Ki | Kd | Corrida | Kp | Ki | Kd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | 20 | 0,3 | 15 | 25 | 20 | 0,3 |
| 2 | 25 | 20 | 1,2 | 16 | 25 | 0 | 1,2 |
| 3 | 25 | 0 | 0,3 | 17 | 10 | 20 | 0,3 |
| 4 | 25 | 0 | 1,2 | 18 | 25 | 20 | 1,2 |
| 5 | 10 | 0 | 1,2 | 19 | 25 | 20 | 0,3 |
| 6 | 10 | 20 | 1,2 | 20 | 25 | 0 | 0,3 |
| 7 | 10 | 20 | 1,2 | 21 | 10 | 0 | 0,3 |
| 8 | 10 | 0 | 0,3 | 22 | 17,5 | 10 | 0,75 |
| 9 | 17,5 | 10 | 0,75 | 23 | 10 | 20 | 1,2 |
| 10 | 25 | 20 | 0,3 | 24 | 25 | 0 | 1,2 |
| 11 | 17,5 | 10 | 0,75 | 25 | 17,5 | 10 | 0,75 |
| 12 | 10 | 0 | 1,2 | 26 | 25 | 20 | 1,2 |
| 13 | 10 | 0 | 0,3 | 27 | 25 | 0 | 0,3 |
| 14 | 10 | 0 | 1,2 | 28 | 10 | 20 | 0,3 |

Corridas 29 a 38: comparación, en este orden: 29 ZN, 30 OPT, 31 OPT, 32 ZN, 33 ZN, 34 ZN, 35 OPT, 36 ZN, 37 OPT, 38 OPT. Las ganancias ZN salen de la simulación del ensayo de oscilación (4.4) y las optimizadas del análisis de las corridas 1 a 28, por eso este bloque se corre al final.
