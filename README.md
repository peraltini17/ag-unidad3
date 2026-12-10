# Proyecto: optimización de rutas con algoritmo genético

Carpeta entregable para la evaluación del tercer parcial de **Algoritmos evolutivos**. El proyecto resuelve un problema de optimización de procesos: encontrar una ruta corta que inicia y termina en un depósito y visita 12 clientes.

## Ejecución

Requiere Python 3.10 o posterior. El código usa únicamente la biblioteca estándar para el algoritmo.

```powershell
python src/run_experiments.py
```

El comando genera `data/clientes.csv`, tres corridas con semillas 42, 123 y 2026, `resultados/resumen_corridas.csv`, `resultados/convergencia.csv`, `resultados/corridas_completas.json` y las tres figuras PNG. Para ejecutar una sola corrida:

```powershell
python src/ga_route_optimizer.py --dataset data/clientes.csv --seed 123 --output resultados/una_corrida.json
```

