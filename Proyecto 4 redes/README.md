# Redes de Hopfield y Kohonen

Proyecto del tercer parcial de Redes neuronales. Hopfield aprende las letras A y B y recupera patrones con ruido. Kohonen organiza 150 puntos sintéticos en una rejilla de 3 × 3.

## Ejecutar y demostrar

Desde la raíz del proyecto, con Python 3.10 o posterior:

```powershell
python -m pip install -r requirements.txt
python src/run_project.py
python src/run_project.py --model hopfield --pattern B --flip 0 6 19
python src/run_project.py --model som --size 3 --epochs 80
```

Usa `--input-pattern "01110/10001/10001/11111/10001"` para introducir una cuadrícula propia de Hopfield. `--flip` acepta posiciones de 0 a 24, desde la esquina superior izquierda, por filas. La consola muestra el estado inicial y cada barrido hasta estabilizarse o llegar a 20 barridos. Usa `--out otra_carpeta` si quieres conservar los resultados de la ejecución base mientras cambias los parámetros.

## Archivos

- `informe/` contiene el PDF de entrega y su versión editable de Word. El análisis comparativo ocupa tres páginas y comienza después de la introducción.
- `presentacion/` contiene siete diapositivas y un guion de 6 minutos con comandos para la demostración.
- `data/` contiene los patrones A y B y los 150 puntos. La etiqueta de origen del CSV sirve para interpretar los resultados.
- `resultados/` contiene las secuencias gráficas de A y B, el mapa SOM, su curva de error, las asignaciones por BMU y los registros en CSV y JSON.
- `anexos/` contiene la consigna y la lista de cotejo originales. Ambos archivos se incluyen después de la portada del informe.
- `formatos/` incluye las plantillas de autoevaluación y coevaluación.

La recuperación con cinco inversiones o menos fue de 100 de 100 ensayos por nivel en este experimento. Con ocho inversiones fue de 92 de 100 y con doce fue de 10 de 100. En el SOM el error medio de cuantización de los datos de entrenamiento pasó de 0.1726 a 0.0742.

Antes de la entrega física, confirma los nombres, grupo, semestre y representante. Cada integrante debe revisar su conclusión y firmar a mano con tinta azul en los espacios de la rúbrica.
