# Algoritmo Genetico - Unidad 3

AG en Python que maximiza (x) = x*sin(10*pi*x) + 1 en [-1, 2], con
representacion binaria, seleccion por torneo, cruce de dos puntos, mutacion
bit-flip y elitismo. Incluye validacion por fuerza bruta y grafica de
convergencia.

## Requisitos

- Python 3.8+
- matplotlib (opcional, para la grafica PNG)

    pip install -r requirements.txt

## Uso

    python ag.py

El programa ofrece un menu: cargar config.json o capturar parametros manualmente.

## Estructura

- g.py - codigo fuente comentado
- config.json - parametros configurables
- eporte.md - reporte de resultados y validacion
- convergencia.svg - grafica de convergencia de la corrida por defecto
- equirements.txt - dependencias
