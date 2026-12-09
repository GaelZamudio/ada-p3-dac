# Práctica 3 — Divide y vencerás

**Instituto Politécnico Nacional · Escuela Superior de Cómputo**

**Asignatura:** Análisis y Diseño de Algoritmos  
**Alumno:** Zamudio Monroy Gael Armando  
**Boleta:** 2026630389 · **Grupo:** 3BV1  
**Profesor:** García Floriano Andrés

## Estado de los resultados

Corrida completa para todos los tamaños, lenguajes y variantes requeridos.

Perfil: `full`. Registros guardados: 252/252; exitosos: 252; fallidos: 0.

Las cifras provienen de [raw.csv](raw.csv). Las estadísticas están en [summary.csv](summary.csv). No se rellenan tamaños pendientes ni se atribuyen fallos a falta de memoria sin evidencia.

## 1. Objetivo y metodología

Se implementaron Quickselect, multiplicación tradicional y Strassen en Python y C++17. Cada muestra se ejecutó en un proceso nuevo. Se cronometró únicamente la llamada al algoritmo; se excluyeron generación del dataset, arranque del proceso y comprobación del resultado. La reserva de la salida y los temporales internos del algoritmo sí se incluyen.

Entorno: Windows-11-10.0.26300-SP0. Procesador informado: AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD. CPU lógicas: 16. Python: 3.13.1 (tags/v3.13.1:0671451, Dec  3 2024, 19:06:28) [MSC v.1942 64 bit (AMD64)]. NumPy: 2.2.4.

Fecha registrada: 2026-12-09T09:43:31.998898-06:00. Repeticiones solicitadas: 3; semilla inicial: 42; umbral de Strassen: 32; límite por proceso: 900 s.

Compilador: g++.exe (Rev2, Built by MSYS2 project) 13.2.0.

La memoria es el máximo de memoria física residente del proceso (PeakWorkingSetSize en Windows). Se consulta después del algoritmo y antes de verificarlo. **Incluye intérprete, bibliotecas, dataset y temporales de generación**, por lo que no es memoria auxiliar exclusiva del algoritmo. El pico puede haberse alcanzado antes del intervalo cronometrado. No se resta un supuesto costo base. Se reportan mediana y máximo de los picos observados entre repeticiones.

## 2. Quickselect

La posición k se expresa desde 1. En las mediciones se usa k = floor(n/2)+1 (mediana superior para n par). La API acepta cualquier 1 ≤ k ≤m n. Se elige el elemento central como pivote y se divide in situ en menores, iguales y mayores. Solo se continúa en la región que contiene la posición buscada; no se ordena todo el arreglo.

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
| cpp | quickselect | 1000 | 32 | 1d | 3 | 0.000007 | 0.000005–0.000008 | 3.89 | 3.89 |
| cpp | quickselect | 1000 | 64 | 1d | 3 | 0.000008 | 0.000005–0.000009 | 3.89 | 3.90 |
| cpp | quickselect | 5000 | 32 | 1d | 3 | 0.000031 | 0.000029–0.000034 | 3.91 | 3.91 |
| cpp | quickselect | 5000 | 64 | 1d | 3 | 0.000035 | 0.000033–0.000037 | 3.93 | 3.93 |
| cpp | quickselect | 10000 | 32 | 1d | 3 | 0.000069 | 0.000061–0.000082 | 3.93 | 3.93 |
| cpp | quickselect | 10000 | 64 | 1d | 3 | 0.000079 | 0.000064–0.000085 | 3.96 | 3.96 |
| cpp | quickselect | 50000 | 32 | 1d | 3 | 0.000366 | 0.000300–0.000398 | 4.07 | 4.07 |
| cpp | quickselect | 50000 | 64 | 1d | 3 | 0.000376 | 0.000340–0.000398 | 4.27 | 4.27 |
| cpp | quickselect | 100000 | 32 | 1d | 3 | 0.000698 | 0.000388–0.000718 | 4.27 | 4.27 |
| cpp | quickselect | 100000 | 64 | 1d | 3 | 0.000698 | 0.000410–0.000810 | 4.65 | 4.65 |
| cpp | quickselect | 500000 | 32 | 1d | 3 | 0.002841 | 0.002772–0.003425 | 5.80 | 5.80 |
| cpp | quickselect | 500000 | 64 | 1d | 3 | 0.003199 | 0.002896–0.003684 | 7.70 | 7.71 |
| cpp | quickselect | 1000000 | 32 | 1d | 3 | 0.006756 | 0.006680–0.006886 | 7.70 | 7.71 |
| cpp | quickselect | 1000000 | 64 | 1d | 3 | 0.006973 | 0.006660–0.007562 | 11.52 | 11.52 |
| cpp | quickselect | 5000000 | 32 | 1d | 3 | 0.035423 | 0.025627–0.036710 | 22.96 | 22.96 |
| cpp | quickselect | 5000000 | 64 | 1d | 3 | 0.036792 | 0.026589–0.039838 | 42.04 | 42.04 |
| cpp | quickselect | 10000000 | 32 | 1d | 3 | 0.063037 | 0.043489–0.066589 | 42.04 | 42.04 |
| cpp | quickselect | 10000000 | 64 | 1d | 3 | 0.067600 | 0.049932–0.071470 | 80.19 | 80.19 |
| cpp | strassen | 16 | 64 | 1d | 3 | 0.000007 | 0.000006–0.000007 | 3.90 | 3.90 |
| cpp | strassen | 16 | 64 | 2d | 3 | 0.000011 | 0.000011–0.000012 | 3.91 | 3.91 |
| cpp | strassen | 32 | 64 | 1d | 3 | 0.000042 | 0.000042–0.000043 | 3.93 | 3.93 |
| cpp | strassen | 32 | 64 | 2d | 3 | 0.000038 | 0.000034–0.000052 | 3.93 | 3.93 |
| cpp | strassen | 64 | 64 | 1d | 3 | 0.000420 | 0.000416–0.000427 | 4.21 | 4.21 |
| cpp | strassen | 64 | 64 | 2d | 3 | 0.000434 | 0.000410–0.000456 | 4.22 | 4.23 |
| cpp | strassen | 128 | 64 | 1d | 3 | 0.003005 | 0.002720–0.003011 | 5.23 | 5.23 |
| cpp | strassen | 128 | 64 | 2d | 3 | 0.002995 | 0.002941–0.003322 | 5.10 | 5.11 |
| cpp | strassen | 256 | 64 | 1d | 3 | 0.019757 | 0.019655–0.020057 | 8.34 | 8.34 |
| cpp | strassen | 256 | 64 | 2d | 3 | 0.019866 | 0.019687–0.021048 | 8.44 | 8.44 |
| cpp | strassen | 512 | 64 | 1d | 3 | 0.140273 | 0.139728–0.142690 | 20.75 | 20.75 |
| cpp | strassen | 512 | 64 | 2d | 3 | 0.128033 | 0.126594–0.128615 | 21.20 | 21.21 |
| cpp | traditional | 16 | 64 | 1d | 3 | 0.000006 | 0.000006–0.000007 | 3.89 | 3.90 |
| cpp | traditional | 16 | 64 | 2d | 3 | 0.000011 | 0.000010–0.000011 | 3.91 | 3.91 |
| cpp | traditional | 32 | 64 | 1d | 3 | 0.000042 | 0.000042–0.000042 | 3.93 | 3.93 |
| cpp | traditional | 32 | 64 | 2d | 3 | 0.000035 | 0.000034–0.000044 | 3.93 | 3.93 |
| cpp | traditional | 64 | 64 | 1d | 3 | 0.000311 | 0.000308–0.000326 | 3.99 | 3.99 |
| cpp | traditional | 64 | 64 | 2d | 3 | 0.000253 | 0.000238–0.000275 | 4.02 | 4.02 |
| cpp | traditional | 128 | 64 | 1d | 3 | 0.002425 | 0.002422–0.002433 | 4.27 | 4.27 |
| cpp | traditional | 128 | 64 | 2d | 3 | 0.001801 | 0.001782–0.001977 | 4.31 | 4.32 |
| cpp | traditional | 256 | 64 | 1d | 3 | 0.019718 | 0.019644–0.021419 | 5.40 | 5.41 |
| cpp | traditional | 256 | 64 | 2d | 3 | 0.014143 | 0.014028–0.014963 | 5.50 | 5.50 |
| cpp | traditional | 512 | 64 | 1d | 3 | 0.153347 | 0.153296–0.153759 | 9.91 | 9.91 |
| cpp | traditional | 512 | 64 | 2d | 3 | 0.111325 | 0.110891–0.111750 | 10.14 | 10.14 |
| python | quickselect | 1000 | 32 | 1d | 3 | 0.000886 | 0.000642–0.001467 | 26.86 | 26.94 |
| python | quickselect | 1000 | 64 | 1d | 3 | 0.000859 | 0.000652–0.001529 | 26.71 | 26.79 |
| python | quickselect | 5000 | 32 | 1d | 3 | 0.003982 | 0.003927–0.007192 | 26.71 | 26.80 |
| python | quickselect | 5000 | 64 | 1d | 3 | 0.004259 | 0.004082–0.007391 | 26.79 | 26.90 |
| python | quickselect | 10000 | 32 | 1d | 3 | 0.012408 | 0.008773–0.012490 | 26.75 | 26.90 |
| python | quickselect | 10000 | 64 | 1d | 3 | 0.012711 | 0.009129–0.012715 | 26.79 | 26.84 |
| python | quickselect | 50000 | 32 | 1d | 3 | 0.066599 | 0.039297–0.080497 | 27.35 | 27.48 |
| python | quickselect | 50000 | 64 | 1d | 3 | 0.070420 | 0.040436–0.076160 | 27.45 | 27.50 |
| python | quickselect | 100000 | 32 | 1d | 3 | 0.138050 | 0.093632–0.176290 | 28.11 | 28.27 |
| python | quickselect | 100000 | 64 | 1d | 3 | 0.149702 | 0.100840–0.177428 | 28.25 | 28.27 |
| python | quickselect | 500000 | 32 | 1d | 3 | 0.382970 | 0.331742–0.894977 | 33.98 | 34.16 |
| python | quickselect | 500000 | 64 | 1d | 3 | 0.408659 | 0.345395–0.889286 | 34.20 | 34.21 |
| python | quickselect | 1000000 | 32 | 1d | 3 | 1.104730 | 0.755309–1.167835 | 41.82 | 41.90 |
| python | quickselect | 1000000 | 64 | 1d | 3 | 1.123854 | 0.774061–1.179861 | 41.85 | 41.86 |
| python | quickselect | 5000000 | 32 | 1d | 3 | 5.064134 | 3.366194–5.875159 | 102.64 | 102.76 |
| python | quickselect | 5000000 | 64 | 1d | 3 | 5.162897 | 3.399211–6.205234 | 102.90 | 102.91 |
| python | quickselect | 10000000 | 32 | 1d | 3 | 11.038155 | 9.378527–15.841848 | 178.95 | 179.03 |
| python | quickselect | 10000000 | 64 | 1d | 3 | 11.594795 | 9.697228–16.039474 | 179.13 | 179.17 |
| python | strassen | 16 | 64 | 1d | 3 | 0.001022 | 0.001018–0.001071 | 26.63 | 26.67 |
| python | strassen | 16 | 64 | 2d | 3 | 0.001139 | 0.001127–0.001196 | 26.72 | 26.92 |
| python | strassen | 32 | 64 | 1d | 3 | 0.008726 | 0.008669–0.008792 | 26.84 | 27.01 |
| python | strassen | 32 | 64 | 2d | 3 | 0.008772 | 0.008736–0.008798 | 26.89 | 26.91 |
| python | strassen | 64 | 64 | 1d | 3 | 0.060410 | 0.060279–0.060946 | 27.00 | 27.01 |
| python | strassen | 64 | 64 | 2d | 3 | 0.061940 | 0.061316–0.061972 | 26.97 | 27.20 |
| python | strassen | 128 | 64 | 1d | 3 | 0.422718 | 0.421809–0.522724 | 27.83 | 27.92 |
| python | strassen | 128 | 64 | 2d | 3 | 0.436687 | 0.434637–0.441711 | 27.84 | 27.94 |
| python | strassen | 256 | 64 | 1d | 3 | 2.957474 | 2.941470–3.043472 | 30.78 | 30.88 |
| python | strassen | 256 | 64 | 2d | 3 | 3.031626 | 3.024154–3.051362 | 30.77 | 30.91 |
| python | strassen | 512 | 64 | 1d | 3 | 21.077639 | 20.811188–21.274795 | 42.93 | 42.95 |
| python | strassen | 512 | 64 | 2d | 3 | 21.325801 | 21.129820–21.363445 | 42.92 | 42.97 |
| python | traditional | 16 | 64 | 1d | 3 | 0.001050 | 0.001017–0.001059 | 26.73 | 26.90 |
| python | traditional | 16 | 64 | 2d | 3 | 0.001186 | 0.001118–0.001262 | 26.78 | 26.80 |
| python | traditional | 32 | 64 | 1d | 3 | 0.008554 | 0.008505–0.008973 | 26.97 | 26.98 |
| python | traditional | 32 | 64 | 2d | 3 | 0.008716 | 0.008671–0.009149 | 26.79 | 26.83 |
| python | traditional | 64 | 64 | 1d | 3 | 0.068979 | 0.068692–0.069077 | 26.88 | 26.93 |
| python | traditional | 64 | 64 | 2d | 3 | 0.068889 | 0.068454–0.071856 | 26.83 | 26.89 |
| python | traditional | 128 | 64 | 1d | 3 | 0.546851 | 0.545873–0.547844 | 27.17 | 27.31 |
| python | traditional | 128 | 64 | 2d | 3 | 0.554449 | 0.542787–0.557622 | 27.21 | 27.25 |
| python | traditional | 256 | 64 | 1d | 3 | 4.306257 | 4.292636–4.372577 | 28.60 | 28.79 |
| python | traditional | 256 | 64 | 2d | 3 | 4.328971 | 4.328566–4.358925 | 28.43 | 28.52 |
| python | traditional | 512 | 64 | 1d | 3 | 34.798321 | 34.617959–40.889265 | 34.54 | 34.55 |
| python | traditional | 512 | 64 | 2d | 3 | 34.912355 | 34.892459–35.108297 | 34.57 | 34.66 |

![quickselect median seconds](quickselect_median_seconds.png)

![quickselect median peak mib](quickselect_median_peak_mib.png)

![matrix median seconds](matrix_median_seconds.png)

![matrix median peak mib](matrix_median_peak_mib.png)

## 6. Comparaciones observadas

Los cocientes siguientes usan medianas. Un cociente mayor que 1 en tradicional/Strassen indica que Strassen fue más rápido en ese punto. No demuestra una ventaja para tamaños no medidos.

| Lenguaje | n | Forma | Tradicional / Strassen |
|---|---:|---|---:|
| cpp | 16 | 1d | 0.956 |
| cpp | 16 | 2d | 0.965 |
| cpp | 32 | 1d | 0.991 |
| cpp | 32 | 2d | 0.913 |
| cpp | 64 | 1d | 0.740 |
| cpp | 64 | 2d | 0.584 |
| cpp | 128 | 1d | 0.807 |
| cpp | 128 | 2d | 0.601 |
| cpp | 256 | 1d | 0.998 |
| cpp | 256 | 2d | 0.712 |
| cpp | 512 | 1d | 1.093 |
| cpp | 512 | 2d | 0.870 |
| python | 16 | 1d | 1.027 |
| python | 16 | 2d | 1.042 |
| python | 32 | 1d | 0.980 |
| python | 32 | 2d | 0.994 |
| python | 64 | 1d | 1.142 |
| python | 64 | 2d | 1.112 |
| python | 128 | 1d | 1.294 |
| python | 128 | 2d | 1.270 |
| python | 256 | 1d | 1.456 |
| python | 256 | 2d | 1.428 |
| python | 512 | 1d | 1.651 |
| python | 512 | 2d | 1.637 |

| Lenguaje | Algoritmo | n | Tiempo 2D / 1D |
|---|---|---:|---:|
| cpp | strassen | 16 | 1.676 |
| cpp | strassen | 32 | 0.900 |
| cpp | strassen | 64 | 1.032 |
| cpp | strassen | 128 | 0.997 |
| cpp | strassen | 256 | 1.006 |
| cpp | strassen | 512 | 0.913 |
| cpp | traditional | 16 | 1.692 |
| cpp | traditional | 32 | 0.830 |
| cpp | traditional | 64 | 0.814 |
| cpp | traditional | 128 | 0.743 |
| cpp | traditional | 256 | 0.717 |
| cpp | traditional | 512 | 0.726 |
| python | strassen | 16 | 1.114 |
| python | strassen | 32 | 1.005 |
| python | strassen | 64 | 1.025 |
| python | strassen | 128 | 1.033 |
| python | strassen | 256 | 1.025 |
| python | strassen | 512 | 1.012 |
| python | traditional | 16 | 1.130 |
| python | traditional | 32 | 1.019 |
| python | traditional | 64 | 0.999 |
| python | traditional | 128 | 1.014 |
| python | traditional | 256 | 1.005 |
| python | traditional | 512 | 1.003 |

Para Quickselect, se compara el crecimiento entre el menor y el mayor tamaño observado. El exponente empírico p = log(t₂/t₁)/log(n₂/n₁) es descriptivo; las muestras finitas y el ruido no constituyen una demostración de complejidad.

- python, 32 bits: p ≈ 1.024 entre n=1000 y n=10000000.
- python, 64 bits: p ≈ 1.033 entre n=1000 y n=10000000.
- cpp, 32 bits: p ≈ 0.984 entre n=1000 y n=10000000.
- cpp, 64 bits: p ≈ 0.986 entre n=1000 y n=10000000.

## 7. Incidencias y evidencia

No se registraron fallos en esta corrida. Esto no implica que se haya probado todo el perfil completo.

Un timeout indica que se alcanzó el límite configurado del proceso, que incluye generación y verificación. No se interpreta automáticamente como agotamiento de memoria. Las excepciones y salidas fallidas quedan registradas en raw.csv.

![Evidencia: 01-correccion](evidencias/01-correccion.png)

![Evidencia: 02-mediciones](evidencias/02-mediciones.png)

## 8. Conclusión y límites

Quickselect resuelve una estadística de orden sin ordenar el arreglo completo. Strassen reduce el número de multiplicaciones recursivas a cambio de sumas, copias y memoria temporal. Su menor exponente asintótico no obliga a que gane para todos los tamaños medidos. Las tablas anteriores permiten comparar cada tamaño, representación y lenguaje sin extrapolar a partir de una sola muestra.

Se cubrió el conjunto requerido de casos; conviene acompañar los datos con las capturas de ejecución.

Los picos de memoria incluyen costos distintos del entorno Python y C++, así como la preparación del dataset. El costo teórico exclusivo de un arreglo de Quickselect es 4n u 8n bytes; a n=10⁷ son aproximadamente 38.15 o 76.29 MiB. Esos valores teóricos no reemplazan las mediciones.

## 9. Reproducibilidad y uso de IA

Código: `src/algorithms.py`, `src/worker.py`, `src/benchmark.cpp`. Orquestación: `run.py`. Reporte: `scripts/report.py`. El archivo metadata.json conserva parámetros, versiones y comando de compilación. Se usó asistencia de IA para preparar pruebas y redacción automática.
