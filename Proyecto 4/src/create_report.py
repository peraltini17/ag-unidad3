from __future__ import annotations
import csv, json, shutil
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "informe"
DATA = ROOT / "data"
RES = ROOT / "resultados"

def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), fill); tcPr.append(shd)

def add_field(p, instr):
    run=p.add_run(); fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), instr); run._r.append(fld)

def footer(section, roman=False):
    p=section.footer.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("TESI | Algoritmos evolutivos | ")
    add_field(p, 'PAGE \\* ROMAN' if roman else 'PAGE')

def style_doc(doc):
    sec=doc.sections[0]; sec.top_margin=Cm(3); sec.bottom_margin=Cm(3); sec.left_margin=Cm(3); sec.right_margin=Cm(3)
    for s in doc.styles:
        if s.type==1:
            s.font.name='Arial'; s._element.rPr.rFonts.set(qn('w:eastAsia'),'Arial'); s.font.size=Pt(12)
    for name,size in [('Title',20),('Heading 1',14),('Heading 2',13)]:
        st=doc.styles[name]; st.font.name='Arial'; st._element.rPr.rFonts.set(qn('w:eastAsia'),'Arial'); st.font.size=Pt(size); st.font.bold=True
    footer(sec)

def para(doc, text='', bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space=6):
    p=doc.add_paragraph(); p.alignment=align; p.paragraph_format.line_spacing=1.5; p.paragraph_format.space_after=Pt(space)
    r=p.add_run(text); r.bold=bold; r.italic=italic; r.font.name='Arial'; r.font.size=Pt(12)
    return p

def heading(doc, text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(8); p.paragraph_format.space_after=Pt(10)
    r=p.add_run(text); r.bold=True; r.font.name='Arial'; r.font.size=Pt(14); return p

def page(doc): doc.add_page_break()

def image(doc, path, width_cm=15.5):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(str(path), width=Cm(width_cm))

def table_results(doc):
    rows=list(csv.DictReader(open(RES/'resumen_corridas.csv',encoding='utf-8')))
    t=doc.add_table(rows=1, cols=5); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    heads=['Semilla','GA (u.)','Aleatoria (u.)','Mejora (%)','Ruta encontrada']
    for c,h in zip(t.rows[0].cells,heads): c.text=h; set_cell_shading(c,'1F4E79'); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for c in t.rows[0].cells:
        for r in c.paragraphs[0].runs: r.font.color.rgb=__import__('docx').shared.RGBColor(255,255,255); r.bold=True; r.font.size=Pt(9)
    for row in rows:
        cells=t.add_row().cells
        vals=[row['seed'],row['ga_distance'],row['baseline_distance'],row['improvement_pct'],row['route']]
        for c,v in zip(cells,vals): c.text=v; c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for c in cells:
            for p in c.paragraphs:
                p.paragraph_format.line_spacing=1.0
                for r in p.runs: r.font.name='Arial'; r.font.size=Pt(8)

def main():
    doc=Document(); style_doc(doc)
    # Carátula
    for logo in [ROOT/'informe'/'logo_tesi.png', ROOT/'informe'/'logo_isc.png']:
        if logo.exists(): image(doc,logo, width_cm=5.5)
    para(doc,'TECNOLÓGICO DE ESTUDIOS SUPERIORES DE IXTAPALUCA',True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'INGENIERÍA EN SISTEMAS COMPUTACIONALES',True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'ALGORITMOS EVOLUTIVOS',True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'Optimización de rutas de reparto mediante algoritmo genético',True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'Integrantes:\nGuerrero Arroyo Danna Yuritzi\nGil Matías David Eduardo\nPeralta Ramírez Ángel Adair\nMorales Neri Iván',align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'Docente: Prof. Ing. Esteban Ramírez de la Rosa\nGrupo: 1952 | Semestre: 9\nFecha de entrega: diciembre de 2026',align=WD_ALIGN_PARAGRAPH.CENTER)
    page(doc)
    # Rubrica anexada inmediatamente después de la carátula.
    for i in range(1,5):
        image(doc, OUT/'rubrica_paginas'/f'rubrica-{i}.png', width_cm=15.6)
        if i<4: page(doc)
    page(doc)
    heading(doc,'Índice')
    for line in ['I. Introducción .................................................. I','II. Justificación y objetivos ................................ II','III. Marco teórico .............................................. III','IV. Desarrollo y diseño del algoritmo ........................ IV','V. Experimentos y parámetros ................................ V','VI. Resultados .................................................... VI','VII. Análisis, conclusiones y mejoras ........................ VII','VIII. Conclusiones individuales y referencias ................ VIII','IX. Anexo técnico: pseudocódigo y trazabilidad ............... IX','X. Discusión ampliada y reproducibilidad ...................... X','XI. Riesgos, ética y plan de mejora ........................... XI','Índice de figuras: Figura 1, ruta; Figura 2, convergencia; Figura 3, comparación','Índice de tablas: Tabla 1, resultados; Tabla 2, distancias por tramo']:
        para(doc,line,align=WD_ALIGN_PARAGRAPH.LEFT,space=2)
    # Sección técnica, numeración romana.
    sec=doc.add_section(WD_SECTION.NEW_PAGE); sec.top_margin=Cm(3); sec.bottom_margin=Cm(3); sec.left_margin=Cm(3); sec.right_margin=Cm(3); footer(sec,True)
    heading(doc,'I. Introducción')
    para(doc,'La distribución de pedidos requiere visitar varios puntos y regresar al centro de operación. Cuando el orden de las visitas se decide por intuición, una ruta puede incluir rodeos, cruces innecesarios y una distancia total mayor. Este trabajo plantea el problema como una variante del problema del agente viajero y lo resuelve con un algoritmo genético implementado en Python.')
    para(doc,'El proyecto integra representación de soluciones, población inicial, función de aptitud, selección por torneo, cruce OX, mutación por intercambio, elitismo y criterio de paro por número de generaciones. El experimento utiliza un dataset sintético de 12 clientes y un depósito, de manera que cualquier integrante puede reproducir los resultados sin depender de datos privados.')
    para(doc,'La pregunta de evaluación es: ¿un algoritmo genético puede encontrar rutas más cortas que una búsqueda aleatoria con el mismo problema y un presupuesto comparable de evaluaciones?')
    page(doc); heading(doc,'II. Justificación y objetivos')
    para(doc,'Justificación. Reducir la distancia de una ruta disminuye tiempo de traslado, consumo de combustible y exposición a retrasos. En problemas combinatorios, enumerar todas las permutaciones se vuelve impracticable rápidamente; por ello se requiere una estrategia de búsqueda que explore y conserve soluciones prometedoras.')
    para(doc,'Objetivo general. Diseñar, implementar y evaluar un algoritmo genético que minimice la distancia de una ruta de reparto con inicio y fin en un depósito.')
    para(doc,'Objetivos específicos. (1) Generar un dataset reproducible. (2) Implementar operadores evolutivos configurables. (3) Ejecutar tres corridas con semillas diferentes. (4) Comparar contra una línea base aleatoria. (5) Documentar resultados, limitaciones y mejoras posibles.')
    page(doc); heading(doc,'III. Marco teórico')
    para(doc,'Un algoritmo genético mantiene una población de soluciones codificadas como cromosomas. Cada cromosoma recibe una aptitud; en un problema de minimización, una ruta corta es mejor. La selección da mayor probabilidad de reproducción a individuos de mejor aptitud, el cruce recombina información y la mutación introduce diversidad.')
    para(doc,'Para una ruta, la representación natural es una permutación de los clientes. El cruce de orden (OX) conserva un segmento del primer padre y completa los genes faltantes en el orden del segundo padre, por lo que no repite clientes. La mutación por intercambio selecciona dos posiciones y las permuta. El elitismo conserva las mejores rutas de cada generación.')
    para(doc,'La distancia se calculó con la métrica euclidiana: d = raíz de ((x1-x2)^2 + (y1-y2)^2). La función objetivo suma las distancias entre puntos consecutivos, incluyendo el regreso al depósito. El criterio de paro es alcanzar 250 generaciones.')
    page(doc); heading(doc,'IV. Desarrollo y diseño del algoritmo')
    para(doc,'Problema y restricciones. El depósito DEP debe aparecer al inicio y al final. Cada cliente A-L debe visitarse exactamente una vez. Las variables de decisión son las posiciones de los 12 clientes en la permutación. No se consideran ventanas de tiempo, capacidades ni tráfico; esas condiciones quedan como extensión.')
    para(doc,'Parámetros. Población de 80 individuos; 250 generaciones; cruce OX con probabilidad 0.90; mutación por intercambio con probabilidad 0.12; torneo de tres participantes; elitismo de dos individuos. Las semillas 42, 123 y 2026 permiten comparar corridas reproducibles.')
    para(doc,'Línea base. Se generaron 5,000 permutaciones aleatorias por semilla y se conservó la mejor. Esta base mide cuánto mejora la evolución frente a una búsqueda sin aprendizaje entre iteraciones. El código está en src/ga_route_optimizer.py y src/run_experiments.py.')
    image(doc, RES/'mejor_ruta.png', 15.2); para(doc,'Figura 1. Mejor ruta encontrada en la corrida con semilla 123.',italic=True,align=WD_ALIGN_PARAGRAPH.CENTER)
    page(doc); heading(doc,'V. Experimentos y parámetros')
    para(doc,'Se ejecutaron tres corridas independientes sobre el mismo dataset. La semilla cambia la población inicial y las decisiones aleatorias de selección, cruce y mutación. Se registró la mejor distancia de cada generación y la ruta final. Los resultados se guardaron en CSV y JSON para facilitar auditoría.')
    table_results(doc)
    para(doc,'Tabla 1. Resumen de las tres corridas y su comparación con la línea base.',italic=True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'La comparación usa la mejora porcentual (base - GA) / base. El valor positivo indica que la ruta evolutiva fue más corta.')
    page(doc); heading(doc,'VI. Resultados')
    image(doc, RES/'convergencia.png', 15.4); para(doc,'Figura 2. Convergencia por generación; la línea roja representa la mejor solución aleatoria.',italic=True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'La corrida con semilla 123 obtuvo la mejor distancia: 350.836 unidades. Las corridas 2026 y 42 obtuvieron 363.309 y 407.812 unidades. La línea base produjo 414.889, 448.660 y 508.336 unidades respectivamente. El promedio de mejora de las tres corridas fue 17.35 %.')
    page(doc); heading(doc,'VII. Análisis, conclusiones y mejoras')
    image(doc, RES/'comparacion.png', 15.2); para(doc,'Figura 3. Distancia final de cada corrida y de la línea base.',italic=True,align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,'El algoritmo encontró rutas competitivas en las tres semillas y la mejor corrida siguió el recorrido DEP-A-B-C-D-E-F-G-H-I-J-K-L-DEP. La convergencia muestra descensos rápidos al principio y mejoras más pequeñas al final, lo que sugiere que el elitismo conserva buenas soluciones y que la diversidad se vuelve el principal reto.')
    para(doc,'Limitaciones. El dataset es sintético; la distancia euclidiana no representa calles, tráfico o restricciones de carga. El algoritmo puede caer en óptimos locales y su resultado depende de la semilla y de los parámetros. Mejoras futuras: usar coordenadas geográficas y una API de rutas, agregar capacidades y ventanas de tiempo, comparar con 2-opt y aumentar el número de repeticiones para obtener intervalos de confianza.')
    para(doc,'Conclusión. En este escenario, el algoritmo genético redujo la distancia frente a la búsqueda aleatoria y cumplió con los operadores evolutivos solicitados. La solución es reproducible y deja una base clara para incorporar restricciones de un caso productivo real.')
    page(doc); heading(doc,'VIII. Conclusiones individuales y referencias')
    para(doc,'Guerrero Arroyo Danna Yuritzi. La actividad mostró que una representación correcta de la ruta es esencial para evitar clientes repetidos y que la evaluación por distancia permite comparar soluciones de forma objetiva.')
    para(doc,'Gil Matías David Eduardo. La selección por torneo y el elitismo ayudaron a conservar las mejores rutas, mientras que la mutación mantuvo diversidad para continuar explorando.')
    para(doc,'Peralta Ramírez Ángel Adair. La comparación con una línea base permitió separar una mejora real del algoritmo de una ruta favorable obtenida por azar.')
    para(doc,'Morales Neri Iván. El proyecto puede crecer hacia restricciones de tráfico, capacidad y horarios; la estructura modular facilita agregar esos componentes.')
    para(doc,'Referencias (formato APA).')
    para(doc,'Deb, K., Pratap, A., Agarwal, S., & Meyarivan, T. (2002). A fast and elitist multiobjective genetic algorithm: NSGA-II. IEEE Transactions on Evolutionary Computation, 6(2), 182–197. https://doi.org/10.1109/4235.996017',align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc,'Goldberg, D. E. (1989). Genetic algorithms in search, optimization, and machine learning. Addison-Wesley.',align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc,'Holland, J. H. (1975). Adaptation in natural and artificial systems. University of Michigan Press.',align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc,'Mitchell, M. (1998). An introduction to genetic algorithms. MIT Press.',align=WD_ALIGN_PARAGRAPH.LEFT)
    page(doc); heading(doc,'IX. Anexo técnico: pseudocódigo, complejidad y trazabilidad')
    para(doc,'Pseudocódigo del algoritmo. El siguiente flujo resume la implementación entregada en src/ga_route_optimizer.py:')
    para(doc,'1. Leer el depósito y los clientes desde clientes.csv.\n2. Crear una población de permutaciones aleatorias.\n3. Repetir durante 250 generaciones: evaluar la distancia de cada ruta; conservar los dos mejores individuos; seleccionar padres mediante torneo; aplicar cruce OX; aplicar mutación por intercambio; completar la nueva población.\n4. Evaluar la última población y guardar la mejor ruta, su distancia y la historia de convergencia.',align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc,'Complejidad. Con n clientes, evaluar una ruta cuesta O(n). Una generación evalúa P individuos, por lo que el costo aproximado es O(G·P·n), donde G=250, P=80 y n=12. La búsqueda exhaustiva requeriría revisar n! permutaciones; para 12 clientes son 479,001,600 órdenes antes de considerar simetrías. El algoritmo genético no garantiza el óptimo global, pero reduce el costo de exploración mediante selección y recombinación.')
    para(doc,'Criterio de validación. Se verificó que cada ruta contenga exactamente los códigos A-L una vez, que DEP sea primero y último, y que la distancia reportada sea igual a la suma de los tramos calculados con las coordenadas del CSV. La semilla se fija con random.Random(seed), lo que permite reproducir cada corrida.')
    para(doc,'Tabla 2. Distancias de la mejor ruta, semilla 123, en unidades euclidianas.',italic=True,align=WD_ALIGN_PARAGRAPH.CENTER)
    t=doc.add_table(rows=1,cols=4); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for c,h in zip(t.rows[0].cells,['Tramo','Distancia','Tramo','Distancia']): c.text=h
    segs=[('DEP-A','46.043'),('A-B','17.692'),('B-C','19.416'),('C-D','28.862'),('D-E','25.495'),('E-F','26.926'),('F-G','26.833'),('G-H','28.160'),('H-I','27.857'),('I-J','26.249'),('J-K','29.155'),('K-L','31.385'),('L-DEP','16.763')]
    for i in range(0,len(segs),2):
        row=t.add_row().cells; pair=segs[i:i+2]
        vals=[x for pairx in pair for x in pairx]+(['',''] if len(pair)<2 else [])
        for c,v in zip(row,vals): c.text=v
    page(doc); heading(doc,'X. Discusión ampliada y reproducibilidad')
    para(doc,'Calidad de la solución. Mediante programación dinámica sobre el mismo dataset se obtuvo una referencia exacta de 348.206 unidades. La mejor corrida genética fue 350.836, es decir, quedó 0.76 % por encima de esa referencia. Esto aporta una comprobación adicional: el algoritmo no solo supera a la línea base, sino que se acerca al óptimo del caso pequeño utilizado.')
    para(doc,'Variabilidad. Las distancias finales fueron 407.812, 350.836 y 363.309 unidades; el promedio fue 373.985 y la desviación estándar muestral 29.951. La dispersión confirma que una sola corrida no es suficiente para juzgar el método. Por eso el proyecto incluye tres semillas y recomienda reportar promedio, variabilidad y mejor caso.')
    para(doc,'Reproducibilidad. Para repetir el experimento se instala Python 3.10 o posterior, se ejecuta python src/run_experiments.py y se conservan los archivos CSV y JSON producidos. La ejecución vuelve a generar el dataset con las mismas coordenadas y mantiene los parámetros en el objeto parameters de cada corrida.')
    para(doc,'Trazabilidad de archivos. clientes.csv contiene las entradas; ga_route_optimizer.py contiene la función de distancia y los operadores; run_experiments.py controla semillas y gráficas; resumen_corridas.csv contiene la tabla de resultados; corridas_completas.json conserva rutas y convergencia; las imágenes PNG son salidas derivadas y el README explica la ejecución.')
    page(doc); heading(doc,'XI. Riesgos, ética y plan de mejora')
    para(doc,'Riesgos técnicos. Un aumento de clientes incrementa el espacio de búsqueda y puede requerir una población mayor. Una mutación muy baja puede provocar convergencia prematura; una muy alta puede destruir rutas buenas. Los parámetros deben validarse con más repeticiones y, en un caso real, con datos históricos de distancia y tiempo.')
    para(doc,'Uso responsable. El dataset no contiene personas, domicilios ni información sensible. En una aplicación productiva se deben anonimizar direcciones, controlar el acceso a coordenadas y revisar que la ruta no imponga cargas desiguales a repartidores. El algoritmo debe apoyar la planeación y conservar supervisión humana para restricciones de seguridad.')
    para(doc,'Plan de mejora. Fase 1: incorporar una matriz de tiempos reales. Fase 2: agregar capacidad de vehículo y ventanas de entrega mediante penalizaciones. Fase 3: comparar con vecino más cercano, 2-opt y búsqueda tabú. Fase 4: ejecutar al menos 30 semillas y reportar intervalos de confianza. Fase 5: documentar el costo computacional y validar con un supervisor operativo.')
    doc.save(OUT/'Informe_tecnico_algoritmo_genetico.docx')

if __name__=='__main__': main()
