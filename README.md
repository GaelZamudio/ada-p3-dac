# ADA P3 — Divide y vencerás

Práctica local en **Python y C++17**: Quickselect de 32/64 bits y multiplicación tradicional frente a Strassen, con representaciones 1D y 2D. Genera CSV, gráficas y un reporte Markdown a partir de resultados reales.

## Ejecutar en PowerShell

Desde esta carpeta, con Python y un compilador g++ instalados:

```powershell
python -m pip install -r requirements.txt
python run.py test
python run.py bench --profile full
```

El último comando es la medición completa: **252 procesos**, tres repeticiones por combinación. Puede tardar varios minutos o más, especialmente en Python. Mantén el equipo conectado y evita cargas intensivas simultáneas. No necesita Colab ni un remoto GitHub.

Para comprobar primero el flujo con pocos datos:

```powershell
python run.py bench --profile smoke --repeats 1
```

`smoke` **no sustituye** el experimento completo. Cada corrida se guarda en `resultados/FECHA-HORA-PERFIL/` y nunca sobrescribe otra. Al terminar se generan:

- `raw.csv`: cada medición, estado, resultado, tiempo y pico de memoria.
- `summary.csv`: medianas, rangos de tiempo y máximos de memoria.
- `metadata.json`: equipo, versiones, compilador y parámetros.
- Cuatro gráficas PNG: tiempo y memoria de selección y matrices.
- `REPORTE.md`: metodología, análisis teórico, tablas, comparaciones reales e incidencias.
- `evidencias/`: aquí van tus capturas de esa corrida.

Si interrumpes con Ctrl+C, los registros ya escritos se conservan. Una corrida parcial se identifica como tal en el reporte. No hay reanudación automática: una nueva ejecución crea otra carpeta.

## Datos y opciones

Quickselect usa exactamente `1000, 5000, 10000, 50000, 100000, 500000, 1000000, 5000000, 10000000`. Cada dataset es una permutación pseudoaleatoria de n valores distintos distribuidos entre 1 y 10⁷; con n=10⁷ contiene todos los enteros de ese intervalo. Los datos y el orden son idénticos en ambos lenguajes y anchos por semilla. Se toma `k = n//2 + 1`, con **k desde 1**. Las funciones admiten cualquier posición válida.

Las matrices usan `16, 32, 64, 128, 256, 512`, enteros int64 en [−10,10]. Strassen es híbrido con umbral 32 por defecto; usa `--cutoff 1` para recursión hasta escalares. Ambos modos cumplen las fórmulas de Strassen, pero los tiempos no son intercambiables. La representación Python 2D es un ndarray contiguo, al igual que la 1D; en C++ 2D usa filas independientes y 1D un único vector. Consulta las limitaciones en el reporte.

```powershell
python run.py bench --profile full --repeats 3 --timeout 1800
python run.py bench --profile full --language cpp
python run.py bench --profile full --problem quickselect
python run.py report resultados/NOMBRE-DE-TU-CORRIDA
```

`--timeout` limita el tiempo **total del proceso**, no solo el del algoritmo. Un timeout no equivale a quedarse sin RAM. Las corridas por lenguaje o problema se reportan como parciales; para un reporte integral usa el comando completo.

El pico de memoria es el máximo residente del proceso desde su inicio, consultado antes de verificar. Incluye runtime, bibliotecas y generación del dataset; no es memoria auxiliar aislada del algoritmo. El tiempo sí excluye preparación y verificación. La memoria de generación puede dominar el pico, sobre todo en Python.

## Compilador

El programa prueba primero `CXX`, después instalaciones MSYS2 conocidas y finalmente g++/clang++ en PATH. En este equipo, el g++ de `C:\MinGW\bin` falla al iniciar; el de `C:\msys64\mingw64\bin` funciona. No se cambia el PATH del sistema.

```powershell
$env:CXX = 'C:\msys64\mingw64\bin\g++.exe'
python run.py build
```

Se compila con `-std=c++17 -O2 -Wall -Wextra`; en Windows se enlazan estáticamente las dependencias del runtime y se usa PSAPI para memoria. No se ejecutan los benchmarks con sanitizadores ni en modo debug.

## Archivos y entrega

| Archivo | Función |
|---|---|
| `src/algorithms.py` | Algoritmos Python comentados |
| `src/worker.py` | Datos reproducibles y medición aislada Python |
| `src/benchmark.cpp` | Implementaciones, pruebas y medición C++ |
| `tests/test_algorithms.py` | Pruebas contra referencias independientes |
| `run.py` | Compilación, pruebas y ejecución del experimento |
| `scripts/report.py` | Reporte, tablas y gráficas |
| `docs/ENUNCIADO.md` | Requisitos originales y correspondencia |
| `docs/CAPTURAS.md` | Guía de capturas y cierre del reporte |

Después de ejecutar el perfil completo, toma las capturas indicadas, colócalas en la carpeta de la corrida y regenera el reporte. Comparte **la carpeta completa de esa corrida**, porque el Markdown referencia gráficas y capturas por rutas relativas. No entregues solo el Markdown ni uses el reporte smoke como resultado final.

No se inventan fallos, mediciones ni capturas. Se usó asistencia de IA para preparar el proyecto; revisa y comprende los algoritmos y el análisis antes de entregar. La subida a GitHub es opcional y no se ha configurado un remoto.
