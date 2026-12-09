# Práctica 3 — Divide y vencerás

**Instituto Politécnico Nacional · Escuela Superior de Cómputo**

**Asignatura:** Análisis y Diseño de Algoritmos  
**Alumno:** Zamudio Monroy Gael Armando  
**Boleta:** 2026630389 · **Grupo:** 3BV1  
**Profesor:** García Floriano Andrés

## Estado de los resultados

**Resultados parciales o de validación. Este reporte todavía no cubre toda la práctica.**

Perfil: `smoke`. Registros guardados: 24/24; exitosos: 24; fallidos: 0.

Las cifras provienen de [raw.csv](raw.csv). Las estadísticas están en [summary.csv](summary.csv). No se rellenan tamaños pendientes ni se atribuyen fallos a falta de memoria sin evidencia.

## 1. Objetivo y metodología

Se implementaron Quickselect, multiplicación tradicional y Strassen en Python y C++17. Cada muestra se ejecutó en un proceso nuevo. Se cronometró únicamente la llamada al algoritmo; se excluyeron generación del dataset, arranque del proceso y comprobación del resultado. La reserva de la salida y los temporales internos del algoritmo sí se incluyen.

Entorno: Windows-11-10.0.26300-SP0. Procesador informado: AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD. CPU lógicas: 16. Python: 3.13.1 (tags/v3.13.1:0671451, Dec  3 2024, 19:06:28) [MSC v.1942 64 bit (AMD64)]. NumPy: 2.2.4.

Fecha registrada: 2026-12-09T00:45:01.440413-06:00. Repeticiones solicitadas: 1; semilla inicial: 42; umbral de Strassen: 32; límite por proceso: 900 s.

Compilador: g++.exe (Rev2, Built by MSYS2 project) 13.2.0.

La memoria es el máximo de memoria física residente del proceso (PeakWorkingSetSize en Windows). Se consulta después del algoritmo y antes de verificarlo. **Incluye intérprete, bibliotecas, dataset y temporales de generación**, por lo que no es memoria auxiliar exclusiva del algoritmo. El pico puede haberse alcanzado antes del intervalo cronometrado. No se resta un supuesto costo base. Se reportan mediana y máximo de los picos observados entre repeticiones.

## 2. Quickselect

La posición k se expresa desde 1. En las mediciones se usa k = floor(n/2)+1 (mediana superior para n par). La API acepta cualquier 1 ≤ k ≤ n. Se elige el elemento central como pivote y se divide in situ en menores, iguales y mayores. Solo se continúa en la región que contiene la posición buscada; no se ordena todo el arreglo.

Los datasets contienen n valores distintos en [1, 10⁷], obtenidos con `1 + floor(i·9,999,999/(n−1))` para i=0,…,n−1, y luego permutados con Fisher–Yates y xorshift32. Para n=10⁷ contienen exactamente 1,…,10⁷. La reducción módulo i+1 introduce un sesgo pequeño: es una permutación pseudoaleatoria reproducible, no un muestreo uniforme criptográfico. Los lenguajes y tipos reciben los mismos valores en el mismo orden por semilla. Python usa arreglos NumPy int32/int64, porque int de Python no representa un ancho fijo; C++ usa int32_t/int64_t. Los valores caben en ambos tipos: se compara almacenamiento, no magnitudes distintas.

Tamaños requeridos: 1,000; 5,000; 10,000; 50,000; 100,000; 500,000; 1,000,000; 5,000,000; 10,000,000.

Una partición cuesta Θ(n). Para particiones balanceadas T(n)=T(n/2)+Θ(n)=Θ(n); el tiempo esperado bajo una permutación aleatoria también es Θ(n). En el peor caso T(n)=T(n−1)+Θ(n)=Θ(n²). La implementación iterativa usa O(1) espacio auxiliar durante la selección, además del arreglo O(n). La distribución empleada no garantiza el caso balanceado.

## 3. Multiplicación de matrices

Se usan matrices enteras con valores pseudoaleatorios en [−10,10], almacenadas en int64, con n ∈ {16,32,64,128,256,512}. Los datos están acotados para evitar desbordamiento en los productos e intermediarios de estos tamaños. La multiplicación tradicional utiliza tres ciclos en orden i-k-j y cuesta Θ(n³).

Strassen separa cada matriz en cuatro bloques y calcula siete productos recursivos:

```text
M1 = (A11+A22)(B11+B22)    M2 = (A21+A22)B11
M3 = A11(B12-B22)          M4 = A22(B21-B11)
M5 = (A11+A12)B22          M6 = (A21-A11)(B11+B12)
M7 = (A12-A22)(B21+B22)
C11 = M1+M4-M5+M7          C12 = M3+M5
C21 = M2+M4               C22 = M1-M2+M3+M6
```

La recurrencia T(n)=7T(n/2)+Θ(n²) da Θ(n^log₂7) ≈ Θ(n^2.807). Con umbral fijo conserva ese orden asintótico. Para n menor o igual al umbral, esta versión híbrida usa el producto tradicional; esos puntos no muestran recursión de Strassen. La ejecución recursiva secuencial y los bloques temporales requieren O(n²) espacio auxiliar; la constante es mayor que la del producto tradicional, cuya salida ocupa Θ(n²).

En C++, la representación 2D es vector<vector<int64_t>> con filas separadas y la 1D es un único vector contiguo indexado por i·n+j. En Python se comparan ndarray 2D y ndarray 1D: **ambos son contiguos**, por lo que esa comparación evalúa principalmente la indexación y el manejo de bloques, no filas dispersas. Los productos se implementan con ciclos propios; las sumas de bloques de Python usan operaciones NumPy compiladas. Estas decisiones limitan cualquier atribución de diferencias exclusivamente al lenguaje o a la caché.

## 4. Verificación

El comando `python run.py test` compara todos los rangos k de arreglos pequeños con una ordenación independiente, incluidos duplicados, negativos, extremos de tipos y entradas ordenadas. En Python, ambos productos se comparan elemento a elemento con NumPy; se prueban identidad y cero. En C++, Strassen se contrasta con el producto tradicional. Se fuerza recursión con umbral 2. También se contrastan resultados entre lenguajes en casos pequeños.

Durante cada medición, Quickselect valida el rango del resultado contando valores menores e iguales. Python valida matrices contra NumPy fuera del cronómetro. C++ comprueba C·1=A·(B·1), una condición necesaria que no garantiza igualdad elemento a elemento; se complementa con las pruebas anteriores. El checksum permite detectar discrepancias entre variantes, pero tampoco prueba igualdad completa.

## 5. Resultados

| Lenguaje | Algoritmo | n | Bits | Forma | Muestras | Mediana (s) | Mín.–máx. (s) | Pico mediano (MiB) | Pico máximo (MiB) |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| cpp | quickselect | 1000 | 32 | 1d | 1 | 0.000008 | 0.000008–0.000008 | 3.98 | 3.98 |
| cpp | quickselect | 1000 | 64 | 1d | 1 | 0.000009 | 0.000009–0.000009 | 3.98 | 3.98 |
| cpp | quickselect | 10000 | 32 | 1d | 1 | 0.000075 | 0.000075–0.000075 | 4.01 | 4.01 |
| cpp | quickselect | 10000 | 64 | 1d | 1 | 0.000090 | 0.000090–0.000090 | 4.05 | 4.05 |
| cpp | strassen | 16 | 64 | 1d | 1 | 0.000007 | 0.000007–0.000007 | 3.98 | 3.98 |
| cpp | strassen | 16 | 64 | 2d | 1 | 0.000012 | 0.000012–0.000012 | 4.00 | 4.00 |
| cpp | strassen | 64 | 64 | 1d | 1 | 0.000416 | 0.000416–0.000416 | 4.29 | 4.29 |
| cpp | strassen | 64 | 64 | 2d | 1 | 0.000404 | 0.000404–0.000404 | 4.30 | 4.30 |
| cpp | traditional | 16 | 64 | 1d | 1 | 0.000009 | 0.000009–0.000009 | 3.98 | 3.98 |
| cpp | traditional | 16 | 64 | 2d | 1 | 0.000011 | 0.000011–0.000011 | 4.00 | 4.00 |
| cpp | traditional | 64 | 64 | 1d | 1 | 0.000309 | 0.000309–0.000309 | 4.07 | 4.07 |
| cpp | traditional | 64 | 64 | 2d | 1 | 0.000232 | 0.000232–0.000232 | 4.09 | 4.09 |
| python | quickselect | 1000 | 32 | 1d | 1 | 0.000725 | 0.000725–0.000725 | 26.81 | 26.81 |
| python | quickselect | 1000 | 64 | 1d | 1 | 0.000646 | 0.000646–0.000646 | 26.71 | 26.71 |
| python | quickselect | 10000 | 32 | 1d | 1 | 0.009069 | 0.009069–0.009069 | 26.79 | 26.79 |
| python | quickselect | 10000 | 64 | 1d | 1 | 0.009092 | 0.009092–0.009092 | 26.76 | 26.76 |
| python | strassen | 16 | 64 | 1d | 1 | 0.001026 | 0.001026–0.001026 | 26.78 | 26.78 |
| python | strassen | 16 | 64 | 2d | 1 | 0.001143 | 0.001143–0.001143 | 26.75 | 26.75 |
| python | strassen | 64 | 64 | 1d | 1 | 0.063316 | 0.063316–0.063316 | 27.16 | 27.16 |
| python | strassen | 64 | 64 | 2d | 1 | 0.062895 | 0.062895–0.062895 | 26.91 | 26.91 |
| python | traditional | 16 | 64 | 1d | 1 | 0.001128 | 0.001128–0.001128 | 26.82 | 26.82 |
| python | traditional | 16 | 64 | 2d | 1 | 0.001175 | 0.001175–0.001175 | 26.60 | 26.60 |
| python | traditional | 64 | 64 | 1d | 1 | 0.069601 | 0.069601–0.069601 | 26.85 | 26.85 |
| python | traditional | 64 | 64 | 2d | 1 | 0.070751 | 0.070751–0.070751 | 26.99 | 26.99 |

![quickselect median seconds](quickselect_median_seconds.png)

![quickselect median peak mib](quickselect_median_peak_mib.png)

![matrix median seconds](matrix_median_seconds.png)

![matrix median peak mib](matrix_median_peak_mib.png)

## 6. Comparaciones observadas

Los cocientes siguientes usan medianas. Un cociente mayor que 1 en tradicional/Strassen indica que Strassen fue más rápido en ese punto. No demuestra una ventaja para tamaños no medidos.

| Lenguaje | n | Forma | Tradicional / Strassen |
|---|---:|---|---:|
| cpp | 16 | 1d | 1.178 |
| cpp | 16 | 2d | 0.919 |
| cpp | 64 | 1d | 0.741 |
| cpp | 64 | 2d | 0.573 |
| python | 16 | 1d | 1.099 |
| python | 16 | 2d | 1.028 |
| python | 64 | 1d | 1.099 |
| python | 64 | 2d | 1.125 |

| Lenguaje | Algoritmo | n | Tiempo 2D / 1D |
|---|---|---:|---:|
| cpp | strassen | 16 | 1.685 |
| cpp | strassen | 64 | 0.971 |
| cpp | traditional | 16 | 1.314 |
| cpp | traditional | 64 | 0.750 |
| python | strassen | 16 | 1.114 |
| python | strassen | 64 | 0.993 |
| python | traditional | 16 | 1.042 |
| python | traditional | 64 | 1.017 |

Para Quickselect, se compara el crecimiento entre el menor y el mayor tamaño observado. El exponente empírico p = log(t₂/t₁)/log(n₂/n₁) es descriptivo; las muestras finitas y el ruido no constituyen una demostración de complejidad.

- python, 32 bits: p ≈ 1.097 entre n=1000 y n=10000.
- python, 64 bits: p ≈ 1.149 entre n=1000 y n=10000.
- cpp, 32 bits: p ≈ 0.949 entre n=1000 y n=10000.
- cpp, 64 bits: p ≈ 1.021 entre n=1000 y n=10000.

## 7. Incidencias y evidencia

No se registraron fallos en esta corrida. Esto no implica que se haya probado todo el perfil completo.

Un timeout indica que se alcanzó el límite configurado del proceso, que incluye generación y verificación. No se interpreta automáticamente como agotamiento de memoria. Las excepciones y salidas fallidas quedan registradas en raw.csv.

**Capturas pendientes:** coloca las capturas reales en `evidencias/` dentro de esta corrida y vuelve a generar el reporte. Consulta `docs/CAPTURAS.md`. No se simulan capturas.

## 8. Conclusión y límites

Quickselect resuelve una estadística de orden sin ordenar el arreglo completo. Strassen reduce el número de multiplicaciones recursivas a cambio de sumas, copias y memoria temporal. Su menor exponente asintótico no obliga a que gane para todos los tamaños medidos. Las tablas anteriores permiten comparar cada tamaño, representación y lenguaje sin extrapolar a partir de una sola muestra.

Esta corrida no permite cerrar la entrega completa: deben ejecutarse los casos pendientes del perfil full.

Los picos de memoria incluyen costos distintos del entorno Python y C++, así como la preparación del dataset. El costo teórico exclusivo de un arreglo de Quickselect es 4n u 8n bytes; a n=10⁷ son aproximadamente 38.15 o 76.29 MiB. Esos valores teóricos no reemplazan las mediciones.

## 9. Reproducibilidad y uso de IA

Código: `src/algorithms.py`, `src/worker.py`, `src/benchmark.cpp`. Orquestación: `run.py`. Reporte: `scripts/report.py`. El archivo metadata.json conserva parámetros, versiones y comando de compilación. Se usó asistencia de IA para preparar código, pruebas y redacción automática; las mediciones corresponden a ejecuciones del programa y deben revisarse antes de entregar.
