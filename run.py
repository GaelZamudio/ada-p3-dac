"""CLI de la práctica. Ejecutar: python run.py --help."""
import argparse
import csv
import datetime as dt
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
EXE = ROOT / 'build' / ('benchmark.exe' if os.name == 'nt' else 'benchmark')
FIELDS = ['language', 'algorithm', 'n', 'bits', 'layout', 'repeat', 'seed', 'cutoff',
          'status', 'seconds', 'peak_mib', 'result', 'valid', 'wall_seconds', 'error']


def compile_cpp():
    EXE.parent.mkdir(exist_ok=True)
    candidates = [os.environ.get('CXX'), 'C:/msys64/mingw64/bin/g++.exe',
                  'C:/msys64/ucrt64/bin/g++.exe', shutil.which('g++'), shutil.which('clang++')]
    failures = []
    for candidate in dict.fromkeys(c for c in candidates if c):
        try:
            compiler_env = os.environ.copy()
            compiler_env['PATH'] = str(Path(candidate).resolve().parent) + os.pathsep + compiler_env.get('PATH', '')
            version = subprocess.run([candidate, '--version'], capture_output=True, text=True, check=True, env=compiler_env).stdout
            cmd = [candidate, '-std=c++17', '-O2', '-Wall', '-Wextra', str(ROOT/'src/benchmark.cpp'), '-o', str(EXE)]
            if os.name == 'nt':
                cmd += ['-static', '-lpsapi']
            completed = subprocess.run(cmd, capture_output=True, text=True, check=True, env=compiler_env)
            if completed.stderr:
                print(completed.stderr)
            print('Compilado:', version.splitlines()[0], flush=True)
            return dict(compiler=version, command=cmd)
        except (OSError, subprocess.CalledProcessError) as exc:
            failures.append(f'{candidate}: {getattr(exc, "stderr", "") or str(exc)}')
    raise RuntimeError('No se pudo compilar. Define CXX con la ruta a g++:\n' + '\n'.join(failures))


def command(language, algorithm, n, bits, layout, seed, cutoff):
    prefix = [sys.executable, str(ROOT/'src/worker.py')] if language == 'python' else [str(EXE)]
    return prefix + list(map(str, (algorithm, n, bits, layout, seed, cutoff)))


def test():
    compile_cpp()
    subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(ROOT/'tests'), '-v'], check=True)
    subprocess.run([str(EXE), 'test'], check=True)
    # Los mismos datos deben producir los mismos resultados en ambos lenguajes.
    cases = [('quickselect', 1001, bits, '1d') for bits in (32, 64)]
    cases += [(algorithm, 32, 64, layout) for algorithm in ('traditional', 'strassen') for layout in ('1d', '2d')]
    for algorithm, n, bits, layout in cases:
        results = [json.loads(subprocess.check_output(command(lang, algorithm, n, bits, layout, 42, 4), text=True))
                   for lang in ('python', 'cpp')]
        if not all(r['valid'] for r in results) or results[0]['result'] != results[1]['result']:
            raise RuntimeError(f'Discrepancia entre lenguajes: {algorithm}, {bits}, {layout}')
    print('\nCORRECCION OK: Python, C++ y comparacion entre lenguajes.', flush=True)


def benchmark(args):
    if args.repeats < 1 or args.timeout <= 0 or args.cutoff < 1:
        raise ValueError('repeats, timeout y cutoff deben ser positivos')
    languages = ['python', 'cpp'] if args.language == 'both' else [args.language]
    compiler = compile_cpp() if 'cpp' in languages else {}
    import numpy as np
    sizes_q = [1000, 10000] if args.profile == 'smoke' else [1000, 5000, 10000, 50000, 100000, 500000, 1000000, 5000000, 10000000]
    sizes_m = [16, 64] if args.profile == 'smoke' else [16, 32, 64, 128, 256, 512]
    run_id = dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '-' + args.profile
    folder = ROOT / 'resultados' / run_id
    folder.mkdir(parents=True)
    metadata = dict(profile=args.profile, created=dt.datetime.now().astimezone().isoformat(),
                    platform=platform.platform(), processor=platform.processor(), python=sys.version,
                    numpy=np.__version__, cpu_count=os.cpu_count(), arguments=vars(args),
                    sizes_quickselect=sizes_q, sizes_matrix=sizes_m, **compiler)
    (folder/'metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    cases = []
    if args.problem in ('all', 'quickselect'):
        cases += [('quickselect', n, bits, '1d') for n in sizes_q for bits in (32, 64)]
    if args.problem in ('all', 'matrix'):
        cases += [(algorithm, n, 64, layout) for n in sizes_m
                  for layout in ('1d', '2d') for algorithm in ('traditional', 'strassen')]
    total = len(cases)*len(languages)*args.repeats
    count = failures = 0
    print(f'{total} mediciones. Resultados: {folder}', flush=True)
    with (folder/'raw.csv').open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        try:
            for algorithm, n, bits, layout in cases:
                for repeat in range(args.repeats):
                    # Mismos datos para lenguajes, representaciones y algoritmos.
                    seed = args.seed + repeat
                    for language in languages:
                        count += 1
                        row = dict(language=language, algorithm=algorithm, n=n, bits=bits,
                                   layout=layout, repeat=repeat+1, seed=seed, cutoff=args.cutoff)
                        start = time.perf_counter()
                        print(f'[{count}/{total}] {language} {algorithm} n={n} {bits}bits {layout} rep={repeat+1}', flush=True)
                        try:
                            proc = subprocess.run(command(language, algorithm, n, bits, layout, seed, args.cutoff),
                                                  capture_output=True, text=True, timeout=args.timeout)
                            if proc.returncode:
                                row.update(status='error', error=(proc.stderr or proc.stdout or f'exit={proc.returncode}')[-4000:])
                            else:
                                result = json.loads(proc.stdout)
                                row.update(result, status='ok' if result['valid'] else 'incorrect')
                        except subprocess.TimeoutExpired:
                            row.update(status='timeout', error=f'Limite configurado: {args.timeout}s por proceso; no demuestra falta de RAM.')
                        except (OSError, ValueError) as exc:
                            row.update(status='error', error=str(exc))
                        row['wall_seconds'] = time.perf_counter() - start
                        writer.writerow(row)
                        file.flush()
                        failures += row['status'] != 'ok'
                        print(f"  {row['status']} tiempo={row.get('seconds', '-')}s pico={row.get('peak_mib', '-')} MiB", flush=True)
        except KeyboardInterrupt:
            print('\nInterrumpido. Los registros terminados quedaron guardados.', flush=True)
    print(f'FIN: {count}/{total} intentos, {failures} fallos. CSV: {folder / "raw.csv"}', flush=True)
    from scripts.report import generate
    generate(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('test', help='Pruebas Python/C++ y comparacion de resultados')
    sub.add_parser('build', help='Compilar C++')
    bench = sub.add_parser('bench', help='Mediciones aisladas y reporte automatico')
    bench.add_argument('--profile', choices=['smoke', 'full'], default='smoke')
    bench.add_argument('--language', choices=['both', 'python', 'cpp'], default='both')
    bench.add_argument('--problem', choices=['all', 'quickselect', 'matrix'], default='all')
    bench.add_argument('--repeats', type=int, default=3)
    bench.add_argument('--seed', type=int, default=42)
    bench.add_argument('--cutoff', type=int, default=32)
    bench.add_argument('--timeout', type=float, default=900)
    report = sub.add_parser('report', help='Regenerar reporte de una corrida')
    report.add_argument('folder', type=Path)
    args = parser.parse_args()
    if args.action == 'test': test()
    elif args.action == 'build': compile_cpp()
    elif args.action == 'bench': benchmark(args)
    else:
        from scripts.report import generate
        generate(args.folder.resolve())


if __name__ == '__main__':
    main()
