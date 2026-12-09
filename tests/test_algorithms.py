import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from algorithms import quickselect, traditional, strassen
from worker import selection_data, matrix_data


class Correctness(unittest.TestCase):
    def test_selection_all_ranks(self):
        for bits in (32, 64):
            dtype = np.int32 if bits == 32 else np.int64
            info = np.iinfo(dtype)
            cases = [[1], [2, 2, 2], [3, 2, 1], [-1, 0, -1, 8],
                     [info.min, info.max, 0], list(range(20))]
            cases += [selection_data(n, bits, 42) for n in (2, 3, 17, 80)]
            for values in cases:
                a = np.array(values, dtype=dtype)
                expected = np.sort(a)
                for k in range(len(a)):
                    self.assertEqual(quickselect(a.copy(), k+1), int(expected[k]))

    def test_invalid_selection(self):
        for values, k in (([], 1), ([1], 0), ([1], 2)):
            with self.assertRaises(ValueError):
                quickselect(values, k)

    def test_dataset_requirements(self):
        for bits in (32, 64):
            a = selection_data(1000, bits, 42)
            self.assertEqual(a.dtype.itemsize * 8, bits)
            self.assertEqual(len(np.unique(a)), 1000)
            self.assertEqual(int(a.min()), 1)
            self.assertEqual(int(a.max()), 10_000_000)
            self.assertFalse(np.all(a[:-1] <= a[1:]))
        np.testing.assert_array_equal(selection_data(1000, 32, 42), selection_data(1000, 64, 42))

    def test_matrix_against_independent_product(self):
        for n in (1, 2, 4, 8, 16, 32, 64):
            for layout in ('1d', '2d'):
                a, b = matrix_data(n, layout, 42), matrix_data(n, layout, 43)
                expected = a.reshape(n, n) @ b.reshape(n, n)
                np.testing.assert_array_equal(traditional(a, b, n, layout).reshape(n, n), expected)
                for cutoff in (2, 32):
                    np.testing.assert_array_equal(strassen(a, b, n, layout, cutoff).reshape(n, n), expected)

    def test_identity_and_zero(self):
        for layout in ('1d', '2d'):
            a = matrix_data(8, layout, 19)
            identity = np.eye(8, dtype=np.int64)
            if layout == '1d':
                identity = identity.ravel()
            np.testing.assert_array_equal(strassen(a, identity, 8, layout, 2), a)
            np.testing.assert_array_equal(strassen(a, identity*0, 8, layout, 2), identity*0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
