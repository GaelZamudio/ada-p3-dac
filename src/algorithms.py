"""Algoritmos educativos: no se delegan la selección ni el producto a NumPy."""
import numpy as np


def quickselect(a, k):
    """Selecciona el elemento en la posición k (base uno), modificando a.

    Partición en tres zonas para no degenerar con muchos valores repetidos.
    Pivote central determinista: O(n) esperado para datos aleatorios,
    O(n²) en el peor caso. Espacio auxiliar O(1).
    """
    if not 1 <= k <= len(a):
        raise ValueError('k debe estar entre 1 y n')
    k -= 1
    lo, hi = 0, len(a) - 1
    while lo < hi:
        pivot = int(a[(lo + hi) // 2])
        lt, i, gt = lo, lo, hi
        while i <= gt:
            value = int(a[i])
            if value < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif value > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1
        elif k > gt:
            lo = gt + 1
        else:
            return int(a[k])
    return int(a[lo])


def traditional(a, b, n, layout):
    """Producto i-k-j explícito; int64 con datos acotados para evitar overflow."""
    c = np.zeros((n, n) if layout == '2d' else n * n, dtype=np.int64)
    if layout == '2d':
        for i in range(n):
            for k in range(n):
                aik = int(a[i, k])
                for j in range(n):
                    c[i, j] += aik * int(b[k, j])
    else:
        for i in range(n):
            for k in range(n):
                aik = int(a[i * n + k])
                for j in range(n):
                    c[i * n + j] += aik * int(b[k * n + j])
    return c


def _quadrants(a, n, layout):
    h = n // 2
    if layout == '2d':
        return (a[:h, :h].copy(), a[:h, h:].copy(),
                a[h:, :h].copy(), a[h:, h:].copy())
    parts = [np.empty(h * h, dtype=np.int64) for _ in range(4)]
    for block, (row, col) in zip(parts, [(0, 0), (0, h), (h, 0), (h, h)]):
        for i in range(h):
            block[i*h:(i+1)*h] = a[(row+i)*n+col:(row+i)*n+col+h]
    return parts


def strassen(a, b, n, layout, cutoff=32):
    """Siete productos recursivos. n potencia de dos; base tradicional."""
    if n < 1 or n & (n - 1) or cutoff < 1 or layout not in ('1d', '2d'):
        raise ValueError('n debe ser potencia de dos, cutoff >= 1 y layout 1d/2d')
    if n <= cutoff:
        return traditional(a, b, n, layout)
    a11, a12, a21, a22 = _quadrants(a, n, layout)
    b11, b12, b21, b22 = _quadrants(b, n, layout)
    h = n // 2
    def mul(x, y):
        return strassen(x, y, h, layout, cutoff)
    m1 = mul(a11 + a22, b11 + b22)
    m2 = mul(a21 + a22, b11)
    m3 = mul(a11, b12 - b22)
    m4 = mul(a22, b21 - b11)
    m5 = mul(a11 + a12, b22)
    m6 = mul(a21 - a11, b11 + b12)
    m7 = mul(a12 - a22, b21 + b22)
    blocks = (m1 + m4 - m5 + m7, m3 + m5, m2 + m4, m1 - m2 + m3 + m6)
    c = np.empty((n, n) if layout == '2d' else n*n, dtype=np.int64)
    if layout == '2d':
        c[:h, :h], c[:h, h:], c[h:, :h], c[h:, h:] = blocks
    else:
        for block, (row, col) in zip(blocks, [(0, 0), (0, h), (h, 0), (h, h)]):
            for i in range(h):
                c[(row+i)*n+col:(row+i)*n+col+h] = block[i*h:(i+1)*h]
    return c
