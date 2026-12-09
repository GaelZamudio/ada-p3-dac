"""Tablas, gráficas e interpretación descriptiva de observaciones reales."""
import csv
import json
import math
from pathlib import Path
import statistics


def generate(folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    folder = Path(folder)
    metadata = json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
    with (folder/'raw.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    grouped = {}
    for row in rows:
        if row['status'] == 'ok':
            key = (row['language'], row['algorithm'], int(row['n']), int(row['bits']), row['layout'])
            grouped.setdefault(key, []).append(row)
    summary = []
    for (lang, alg, n, bits, layout), values in sorted(grouped.items()):
        times = [float(r['seconds']) for r in values]
        memory = [float(r['peak_mib']) for r in values]
        summary.append(dict(language=lang, algorithm=alg, n=n, bits=bits, layout=layout,
                            samples=len(values), median_seconds=statistics.median(times),
                            min_seconds=min(times), max_seconds=max(times),
                            median_peak_mib=statistics.median(memory), max_peak_mib=max(memory)))
    fields = ['language', 'algorithm', 'n', 'bits', 'layout', 'samples', 'median_seconds',
              'min_seconds', 'max_seconds', 'median_peak_mib', 'max_peak_mib']
    with (folder/'summary.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(summary)
    figures = []
    for problem in ('quickselect', 'matrix'):
        for metric, ylabel in (('median_seconds', 'Mediana de tiempo (s)'), ('median_peak_mib', 'Mediana del pico RSS (MiB)')):
            fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), constrained_layout=True)
            found = False
            for ax, language in zip(axes, ('python', 'cpp')):
                series = {}
                for row in summary:
                    if row['language'] != language or (row['algorithm']=='quickselect') != (problem=='quickselect'):
                        continue
                    label = f"{row['bits']} bits" if problem=='quickselect' else f"{row['algorithm']} · {row['layout']}"
                    series.setdefault(label, []).append(row)
                for label, data in series.items():
                    data.sort(key=lambda r:r['n'])
                    ax.plot([r['n'] for r in data], [r[metric] for r in data], marker='o', label=label)
                    found = True
                ax.set(title=language, xlabel='n', ylabel=ylabel, xscale='log', yscale='log')
                ax.grid(True, alpha=.25)
                if series: ax.legend(fontsize=8)
                else: ax.text(.5, .5, 'Sin mediciones', transform=ax.transAxes, ha='center')
            if found:
                name = f'{problem}_{metric}.png'
                fig.savefig(folder/name, dpi=160)
                figures.append(name)
            plt.close(fig)
    failures = [r for r in rows if r['status'] != 'ok']
    profile = metadata['profile']
    args = metadata['arguments']
    requested = ((len(metadata['sizes_quickselect'])*2 if args['problem'] in ('all','quickselect') else 0)
                 + (len(metadata['sizes_matrix'])*4 if args['problem'] in ('all','matrix') else 0))
    requested *= (2 if args['language']=='both' else 1) * args['repeats']
    complete = (profile=='full' and args['language']=='both' and args['problem']=='all'
                and len(rows)==requested and not failures)
    text = [
        '# Práctica 3 — Divide y vencerás', '',
        '**Instituto Politécnico Nacional · Escuela Superior de Cómputo**', '',
        '**Asignatura:** Análisis y Diseño de Algoritmos  ',
        '**Alumno:** Zamudio Monroy Gael Armando  ',
        '**Boleta:** 2026630389 · **Grupo:** 3BV1  ',
        '**Profesor:** García Floriano Andrés', '',
        '## Estado de los resultados', '',
        ('Corrida completa para todos los tamaños, lenguajes y variantes requeridos.' if complete else
         '**Resultados parciales o de validación. Este reporte todavía no cubre toda la práctica.**'), '',
        f"Perfil: `{profile}`. Registros guardados: {len(rows)}/{requested}; exitosos: {len(rows)-len(failures)}; fallidos: {len(failures)}.", '',
        'Las cifras provienen de [raw.csv](raw.csv). Las estadísticas están en [summary.csv](summary.csv). '
        'No se rellenan tamaños pendientes ni se atribuyen fallos a falta de memoria sin evidencia.', '',
        '## 1. Objetivo y metodología', '',
        'Se implementaron Quickselect, multiplicación tradicional y Strassen en Python y C++17. '
        'Cada muestra se ejecutó en un proceso nuevo. Se cronometró únicamente la llamada al algoritmo; '
        'se excluyeron generación del dataset, arranque del proceso y comprobación del resultado. '
        'La reserva de la salida y los temporales internos del algoritmo sí se incluyen.', '',
        f"Entorno: {metadata['platform']}. Procesador informado: {metadata['processor'] or 'no disponible'}. "
        f"CPU lógicas: {metadata['cpu_count']}. Python: {metadata['python'].splitlines()[0]}. NumPy: {metadata['numpy']}.", '',
        f"Fecha registrada: {metadata['created']}. Repeticiones solicitadas: {args['repeats']}; "
        f"semilla inicial: {args['seed']}; umbral de Strassen: {args['cutoff']}; límite por proceso: {args['timeout']} s.", '',
        'Compilador: ' + metadata.get('compiler', 'No usado en esta corrida').splitlines()[0] + '.', '',
        'La memoria es el máximo de memoria física residente del proceso (PeakWorkingSetSize en Windows). '
        'Se consulta después del algoritmo y antes de verificarlo. **Incluye intérprete, bibliotecas, '
        'dataset y temporales de generación**, por lo que no es memoria auxiliar exclusiva del algoritmo. '
        'El pico puede haberse alcanzado antes del intervalo cronometrado. No se resta un supuesto costo base. '
        'Se reportan mediana y máximo de los picos observados entre repeticiones.', '',
        '## 2. Quickselect', '',
        'La posición k se expresa desde 1. En las mediciones se usa k = floor(n/2)+1 '
        '(mediana superior para n par). La API acepta cualquier 1 ≤ k ≤ n. '
        'Se elige el elemento central como pivote y se divide in situ en menores, iguales y mayores. '
        'Solo se continúa en la región que contiene la posición buscada; no se ordena todo el arreglo.', '',
        'Los datasets contienen n valores distintos en [1, 10⁷], obtenidos con '
        '`1 + floor(i·9,999,999/(n−1))` para i=0,…,n−1, y luego permutados con Fisher–Yates '
        'y xorshift32. Para n=10⁷ contienen exactamente 1,…,10⁷. La reducción módulo i+1 '
        'introduce un sesgo pequeño: es una permutación pseudoaleatoria reproducible, no un muestreo '
        'uniforme criptográfico. Los lenguajes y tipos reciben los mismos valores en el mismo orden por semilla. '
        'Python usa arreglos NumPy int32/int64, porque int de Python no representa un ancho fijo; '
        'C++ usa int32_t/int64_t. Los valores caben en ambos tipos: se compara almacenamiento, no magnitudes distintas.', '',
        'Tamaños requeridos: 1,000; 5,000; 10,000; 50,000; 100,000; 500,000; 1,000,000; 5,000,000; 10,000,000.', '',
        'Una partición cuesta Θ(n). Para particiones balanceadas T(n)=T(n/2)+Θ(n)=Θ(n); '
        'el tiempo esperado bajo una permutación aleatoria también es Θ(n). En el peor caso '
        'T(n)=T(n−1)+Θ(n)=Θ(n²). La implementación iterativa usa O(1) espacio auxiliar '
        'durante la selección, además del arreglo O(n). La distribución empleada no garantiza el caso balanceado.', '',
        '## 3. Multiplicación de matrices', '',
        'Se usan matrices enteras con valores pseudoaleatorios en [−10,10], almacenadas en int64, '
        'con n ∈ {16,32,64,128,256,512}. Los datos están acotados para evitar desbordamiento '
        'en los productos e intermediarios de estos tamaños. La multiplicación tradicional utiliza '
        'tres ciclos en orden i-k-j y cuesta Θ(n³).', '',
        'Strassen separa cada matriz en cuatro bloques y calcula siete productos recursivos:', '',
        '```text',
        'M1 = (A11+A22)(B11+B22)    M2 = (A21+A22)B11',
        'M3 = A11(B12-B22)          M4 = A22(B21-B11)',
        'M5 = (A11+A12)B22          M6 = (A21-A11)(B11+B12)',
        'M7 = (A12-A22)(B21+B22)',
        'C11 = M1+M4-M5+M7          C12 = M3+M5',
        'C21 = M2+M4               C22 = M1-M2+M3+M6',
        '```', '',
        'La recurrencia T(n)=7T(n/2)+Θ(n²) da Θ(n^log₂7) ≈ Θ(n^2.807). '
        'Con umbral fijo conserva ese orden asintótico. Para n menor o igual al umbral, '
        'esta versión híbrida usa el producto tradicional; esos puntos no muestran recursión de Strassen. '
        'La ejecución recursiva secuencial y los bloques temporales requieren O(n²) espacio auxiliar; '
        'la constante es mayor que la del producto tradicional, cuya salida ocupa Θ(n²).', '',
        'En C++, la representación 2D es vector<vector<int64_t>> con filas separadas y la 1D '
        'es un único vector contiguo indexado por i·n+j. En Python se comparan ndarray 2D '
        'y ndarray 1D: **ambos son contiguos**, por lo que esa comparación evalúa principalmente '
        'la indexación y el manejo de bloques, no filas dispersas. Los productos se implementan '
        'con ciclos propios; las sumas de bloques de Python usan operaciones NumPy compiladas. '
        'Estas decisiones limitan cualquier atribución de diferencias exclusivamente al lenguaje o a la caché.', '',
        '## 4. Verificación', '',
        'El comando `python run.py test` compara todos los rangos k de arreglos pequeños con una '
        'ordenación independiente, incluidos duplicados, negativos, extremos de tipos y entradas ordenadas. '
        'En Python, ambos productos se comparan elemento a elemento con NumPy; se prueban identidad y cero. '
        'En C++, Strassen se contrasta con el producto tradicional. Se fuerza recursión con umbral 2. '
        'También se contrastan resultados entre lenguajes en casos pequeños.', '',
        'Durante cada medición, Quickselect valida el rango del resultado contando valores menores e iguales. '
        'Python valida matrices contra NumPy fuera del cronómetro. C++ comprueba C·1=A·(B·1), '
        'una condición necesaria que no garantiza igualdad elemento a elemento; se complementa con las pruebas '
        'anteriores. El checksum permite detectar discrepancias entre variantes, pero tampoco prueba igualdad completa.', '',
        '## 5. Resultados', '',
        '| Lenguaje | Algoritmo | n | Bits | Forma | Muestras | Mediana (s) | Mín.–máx. (s) | Pico mediano (MiB) | Pico máximo (MiB) |',
        '|---|---|---:|---:|---|---:|---:|---:|---:|---:|'
    ]
    for r in summary:
        text.append(f"| {r['language']} | {r['algorithm']} | {r['n']} | {r['bits']} | {r['layout']} | {r['samples']} | "
                    f"{r['median_seconds']:.6f} | {r['min_seconds']:.6f}–{r['max_seconds']:.6f} | "
                    f"{r['median_peak_mib']:.2f} | {r['max_peak_mib']:.2f} |")
    for name in figures:
        text += ['', f'![{name.removesuffix(".png").replace("_", " ")}]({name})']
    text += ['', '## 6. Comparaciones observadas', '',
             'Los cocientes siguientes usan medianas. Un cociente mayor que 1 en tradicional/Strassen '
             'indica que Strassen fue más rápido en ese punto. No demuestra una ventaja para tamaños no medidos.', '',
             '| Lenguaje | n | Forma | Tradicional / Strassen |', '|---|---:|---|---:|']
    lookup = {(r['language'], r['algorithm'], r['n'], r['bits'], r['layout']):r for r in summary}
    for r in summary:
        if r['algorithm'] == 'strassen':
            t = lookup.get((r['language'], 'traditional', r['n'], r['bits'], r['layout']))
            if t and r['median_seconds'] > 0:
                text.append(f"| {r['language']} | {r['n']} | {r['layout']} | {t['median_seconds']/r['median_seconds']:.3f} |")
    text += ['', '| Lenguaje | Algoritmo | n | Tiempo 2D / 1D |', '|---|---|---:|---:|']
    for r in summary:
        if r['algorithm'] != 'quickselect' and r['layout']=='1d':
            other = lookup.get((r['language'], r['algorithm'], r['n'], r['bits'], '2d'))
            if other and r['median_seconds']>0:
                text.append(f"| {r['language']} | {r['algorithm']} | {r['n']} | {other['median_seconds']/r['median_seconds']:.3f} |")
    text += ['', 'Para Quickselect, se compara el crecimiento entre el menor y el mayor tamaño observado. '
             'El exponente empírico p = log(t₂/t₁)/log(n₂/n₁) es descriptivo; las muestras finitas '
             'y el ruido no constituyen una demostración de complejidad.', '']
    for lang in ('python','cpp'):
        for bits in (32,64):
            data = sorted([r for r in summary if r['language']==lang and r['algorithm']=='quickselect' and r['bits']==bits], key=lambda r:r['n'])
            if len(data)>1 and data[0]['median_seconds']>0 and data[-1]['median_seconds']>0:
                a,b=data[0],data[-1]
                p=math.log(b['median_seconds']/a['median_seconds'])/math.log(b['n']/a['n'])
                text.append(f"- {lang}, {bits} bits: p ≈ {p:.3f} entre n={a['n']} y n={b['n']}.")
    text += ['', '## 7. Incidencias y evidencia', '']
    if failures:
        for r in failures:
            error = r['error'].replace('`', "'").replace('\n',' ')
            text.append(f"- {r['language']} {r['algorithm']} n={r['n']} {r['bits']} bits {r['layout']}: **{r['status']}**. {error}")
    else:
        text.append('No se registraron fallos en esta corrida. Esto no implica que se haya probado todo el perfil completo.')
    text += ['', 'Un timeout indica que se alcanzó el límite configurado del proceso, que incluye generación y '
             'verificación. No se interpreta automáticamente como agotamiento de memoria. '
             'Las excepciones y salidas fallidas quedan registradas en raw.csv.', '']
    evidence = folder/'evidencias'
    images = sorted(p for p in evidence.glob('*') if p.suffix.lower() in ('.png','.jpg','.jpeg','.webp')) if evidence.exists() else []
    if images:
        for path in images:
            text += [f'![Evidencia: {path.stem}](evidencias/{path.name})', '']
    else:
        text += ['**Capturas pendientes:** coloca las capturas reales en `evidencias/` dentro de esta corrida '
                 'y vuelve a generar el reporte. Consulta `docs/CAPTURAS.md`. No se simulan capturas.', '']
    text += ['## 8. Conclusión y límites', '',
             'Quickselect resuelve una estadística de orden sin ordenar el arreglo completo. Strassen reduce '
             'el número de multiplicaciones recursivas a cambio de sumas, copias y memoria temporal. '
             'Su menor exponente asintótico no obliga a que gane para todos los tamaños medidos. '
             'Las tablas anteriores permiten comparar cada tamaño, representación y lenguaje sin extrapolar '
             'a partir de una sola muestra.', '',
             ('Se cubrió el conjunto requerido de casos; conviene acompañar los datos con las capturas de ejecución.' if complete else
              'Esta corrida no permite cerrar la entrega completa: deben ejecutarse los casos pendientes del perfil full.'), '',
             'Los picos de memoria incluyen costos distintos del entorno Python y C++, así como la preparación '
             'del dataset. El costo teórico exclusivo de un arreglo de Quickselect es 4n u 8n bytes; '
             'a n=10⁷ son aproximadamente 38.15 o 76.29 MiB. Esos valores teóricos no reemplazan las mediciones.', '',
             '## 9. Reproducibilidad y uso de IA', '',
             'Código: `src/algorithms.py`, `src/worker.py`, `src/benchmark.cpp`. '
             'Orquestación: `run.py`. Reporte: `scripts/report.py`. '
             'El archivo metadata.json conserva parámetros, versiones y comando de compilación. '
             'Se usó asistencia de IA para preparar código, pruebas y redacción automática; '
             'las mediciones corresponden a ejecuciones del programa y deben revisarse antes de entregar.', '']
    (folder/'REPORTE.md').write_text('\n'.join(text), encoding='utf-8')
    (folder/'evidencias').mkdir(exist_ok=True)
    print(f'Reporte generado: {folder / "REPORTE.md"}', flush=True)
