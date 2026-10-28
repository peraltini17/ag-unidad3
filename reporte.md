# Reporte: Algoritmo Genetico - Unidad 3

## 1. Problema elegido

Maximizar la funcion:

    f(x) = x * sin(10*pi*x) + 1,   con x en [-1, 2]

Es una funcion unidimensional multimodal (muchos maximos locales), lo que
la convierte en un buen banco de pruebas para un algoritmo genetico.

## 2. Representacion y justificacion

Se eligio **representacion binaria**: cada individuo es una cadena de 16 bits
que se decodifica a un numero real con la formula:

    x = A + (B - A) * entero(cromosoma) / (2^N - 1)

con A = -1, B = 2 y N = 16. Esto da una resolucion de (2-(-1))/(2^16-1) ≈ 4.6e-5,
suficiente para aproximar el optimo global. La codificacion binaria permite
operadores geneticos simples (bit-flip, cruce por segmentos) y es el esquema
canonico de los AG (Holland, 1975).

## 3. Operadores geneticos

- **Seleccion: torneo (k = 3).** Se eligen 3 individuos al azar y gana el de
  mayor aptitud. Mantiene presion selectiva sin depender de escalas de fitness
  (a diferencia de la ruleta, que falla con aptitudes negativas).
- **Cruce: dos puntos.** Con probabilidad pc = 0.8 se intercambia el segmento
  entre dos cortes aleatorios de los padres, combinando bloques de bits.
- **Mutacion: bit-flip.** Cada bit se invierte con probabilidad pm = 0.05.  Explora zonas nuevas del espacio y evita convergencia prematura.
- **Elitismo: 1 individuo.** El mejor pasa intacto a la siguiente generacion,
  garantizando que la mejor aptitud nunca empeora.

## 4. Funcion de aptitud

La propia funcion objetivo se usa como aptitud (problema de maximizacion):

    fitness(cromosoma) = f(x_decodificado)

No se requiere transformacion ni penalizacion porque no hay restricciones
adicionales (la decodificacion ya garantiza x en [-1, 2]).

## 5. Parametros utilizados (config.json)

| Parametro        | Valor |
|------------------|-------|
| Poblacion        | 50    |
| Generaciones     | 100   |
| Prob. cruce      | 0.8   |
| Prob. mutacion   | 0.05  |
| Semilla          | 42    |
| Bits (N)         | 16    |
| Torneo (k)       | 3     |
| Elitismo         | 1     |

## 6. Resultados

El AG converge en aproximadamente 12 generaciones:

- Mejor individuo (bits): 1111001101000000
- x = 1.850629
- f(x) = **2.850268**

(Ver grafica convergencia.png / convergencia.svg.)

## 7. Validacion (fuerza bruta)

Se evaluo la funcion en 2^20 puntos uniformes del dominio:

- x = 1.850549, f(x) = 2.850274

| Metodo | x | f(x) | Error en f |
|---|---|---|---|
| Algoritmo Genetico | 1.850629 | 2.850268 | 6.1e-6 |
| Fuerza bruta | 1.850549 | 2.850274 | — |

El error relativo es del orden de 10^-6, por lo que el AG alcanza el optimo
global con una precision practicamente igual a la de la busqueda exhaustiva,
pero evaluando solo ~5000 puntos (50 x 100) frente a ~1 millon.

## 8. Analisis

- La **convergencia rapida** se explica por la presion selectiva del torneo
  combinada con el elitismo.
- Un **pm demasiado alto** degrada el resultado (destruye buenos bloques);
  un pm demasiado bajo causa estancamiento en maximos locales.
- La **semilla fija** hace el experimento reproducible.
- El AG es ~200 veces mas eficiente en evaluaciones que la fuerza bruta para
  el mismo nivel de precision, y escala mejor a problemas de mayor dimension.
