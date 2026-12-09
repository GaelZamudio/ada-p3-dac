# Requisitos recibidos

Resuelve los siguientes problemas en al menos dos lenguajes de programación:

1. Dado un arreglo A de n elementos desordenados y un entero k>=1 y k<=n, encuentra el elemento que ocuparía la posición k si el arreglo está ordenado de forma creciente.
   - Considera el algoritmo de Quickselect o Selección de Hoare.
   - Aplícalo en un dataset de números de 32 bits y otro dataset de números de 64 bits.
   - Trata que los números generados estén distribuidos en permutación pseudoaleatoria y los valores vayan de 1 a 10^7.
   - Prueba con n={1000,5000,10000,50000,100000,500000,1000000,5000000,10000000}.
2. Implementa el algoritmo de multiplicación de Strassen:
   - Matrices cuadradas de números enteros, n={16,32,64,128,256,512}.
   - Compara el tiempo respecto al algoritmo tradicional.
   - Compara arreglos bidimensionales frente a unidimensionales contiguos.
3. Reporta tiempos y consumos de memoria. Si faltan recursos de cómputo, adjunta capturas que evidencien el problema.

## Correspondencia

| Requisito | Implementación / evidencia |
|---|---|
| Dos lenguajes | Python y C++17 |
| Quickselect | `quickselect` en ambos archivos de algoritmos |
| 32/64 bits | NumPy int32/int64; C++ int32_t/int64_t |
| Permutación y rango | Fisher–Yates de valores distintos en [1,10⁷] |
| Nueve tamaños de selección | Perfil full de `run.py` |
| Seis tamaños de matrices | Perfil full de `run.py` |
| Tradicional y Strassen | Mismos datos por semilla, variante y lenguaje |
| 2D vs 1D | Dos representaciones, con diferencias de almacenamiento documentadas |
| Tiempo y memoria | `raw.csv`, `summary.csv`, gráficas y reporte |
| Fallos reales | Estado/error CSV y capturas del usuario |

Decisiones experimentales no fijadas por el enunciado: tres repeticiones, k de la mediana superior, matrices int64 con entradas [−10,10], umbral 32 en Strassen y límite configurable de 900 segundos por proceso. No se presenta el perfil reducido como cumplimiento de los tamaños requeridos.
