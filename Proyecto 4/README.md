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

## Entregables

- `informe/Informe_tecnico_algoritmo_genetico.docx`: informe editable con carátula, rúbrica después de la carátula, índices, desarrollo, tablas, figuras, conclusiones individuales y referencias APA.
- `informe/Informe_tecnico_algoritmo_genetico.pdf`: versión PDF lista para revisar/imprimir; la rúbrica original está insertada después de la carátula.
- `presentacion/Presentacion_algoritmo_genetico_ampliada.pptx`: versión ampliada de 12 diapositivas para una defensa de 10–15 minutos, con formalización, pseudocódigo, complejidad, protocolo experimental, resultados, ruta, riesgos y plan de mejora. El archivo anterior se conserva como referencia.
- `data/clientes.csv`: dataset sintético reproducible.
- `src/`: implementación del algoritmo y generador de experimentos.
- `resultados/`: datos y gráficas generados.
- `formatos/`: autoevaluación y coevaluación para completar con firmas.
- `anexos/`: copia del documento de instrucciones/rúbrica recibido.

## Revisión antes de entregar

Completar grupo si cambia, verificar nombres y firmar con tinta azul en los formatos físicos. Revisar que la ruta, las semillas y las cifras de las tablas coincidan con la ejecución local.
