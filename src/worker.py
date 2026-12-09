"""Un proceso nuevo por medición: evita acumular los máximos de memoria."""
import argparse
import ctypes
import json
import sys
import time
import numpy as np
from algorithms import quickselect, traditional, strassen


def hashes(n, seed):
    x = np.arange(n, dtype=np.uint64) + np.uint64(seed)
    x += np.uint64(0x9e3779b97f4a7c15)
    x = (x ^ (x >> 30)) * np.uint64(0xbf58476d1ce4e5b9)
    x = (x ^ (x >> 27)) * np.uint64(0x94d049bb133111eb)
    return x ^ (x >> 31)


def selection_data(n, bits, seed):
    if not 1 <= n <= 10_000_000:
        raise ValueError('n fuera de 1..10^7')
    # n valores distintos que cubren 1..10^7; con n=10^7 se usan todos.
    a = (1 + np.arange(n, dtype=np.int64) * 9_999_999 // max(1, n-1)).astype(
        np.int32 if bits == 32 else np.int64)
    # Fisher-Yates con xorshift32 reproducible también en C++.
    state = (seed & 0xffffffff) or 1
    for i in range(n-1, 0, -1):
        state ^= (state << 13) & 0xffffffff
        state ^= state >> 17
        state ^= (state << 5) & 0xffffffff
        j = state % (i+1)
        a[i], a[j] = a[j], a[i]
    return a


def matrix_data(n, layout, seed):
    a = (hashes(n*n, seed) % 21).astype(np.int64) - 10
    return a.reshape(n, n) if layout == '2d' else a


def peak_mib():
    if sys.platform == 'win32':
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [('cb', wintypes.DWORD), ('faults', wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in (
                    'peak', 'working', 'quota_peak_paged', 'quota_paged',
                    'quota_peak_nonpaged', 'quota_nonpaged', 'pagefile', 'peak_pagefile')]
        get_process = ctypes.windll.kernel32.GetCurrentProcess
        get_process.restype = wintypes.HANDLE
        get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
        get_memory.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        counters = Counters()
        counters.cb = ctypes.sizeof(counters)
        if not get_memory(get_process(), ctypes.byref(counters), counters.cb):
            raise ctypes.WinError()
        return counters.peak / 2**20
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak / (2**20 if sys.platform == 'darwin' else 1024)


def run(algorithm, n, bits, layout, seed, cutoff):
    if algorithm == 'quickselect':
        a = selection_data(n, bits, seed)
        start = time.perf_counter()
        result = quickselect(a, n//2+1)
        seconds = time.perf_counter() - start
        peak = peak_mib()
        less, equal = np.count_nonzero(a < result), np.count_nonzero(a == result)
        valid = bool(less <= n//2 < less + equal)
    else:
        a, b = matrix_data(n, layout, seed), matrix_data(n, layout, seed+1)
        start = time.perf_counter()
        c = (traditional(a, b, n, layout) if algorithm == 'traditional'
             else strassen(a, b, n, layout, cutoff))
        seconds = time.perf_counter() - start
        peak = peak_mib()
        # Producto NumPy solo para verificar, nunca dentro del intervalo medido.
        valid = bool(np.array_equal(c.reshape(n, n), a.reshape(n, n) @ b.reshape(n, n)))
        result = int(c.sum())
    return dict(seconds=seconds, peak_mib=peak, result=result, valid=valid)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('algorithm', choices=['quickselect', 'traditional', 'strassen'])
    p.add_argument('n', type=int)
    p.add_argument('bits', type=int, choices=[32, 64])
    p.add_argument('layout', choices=['1d', '2d'])
    p.add_argument('seed', type=int)
    p.add_argument('cutoff', type=int)
    args = p.parse_args()
    result = run(**vars(args))
    print(json.dumps(result))
    sys.exit(0 if result['valid'] else 2)
