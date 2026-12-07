import unittest
import runpy
from pathlib import Path
from unittest.mock import patch
from who_fetch import normalize


class NormalizeTests(unittest.TestCase):
    def test_script_starts_who_fetch(self):
        with patch('urllib.request.urlopen', side_effect=RuntimeError('WHO request reached')):
            with self.assertRaisesRegex(RuntimeError, 'WHO request reached'):
                runpy.run_path(str(Path(__file__).resolve().parents[1] / 'who_fetch.py'), run_name='__main__')

    def test_filters_other_sexes_and_preserves_uncertainty(self):
        rows = [
            {"SpatialDim": "JPN", "TimeDim": 2023, "Dim1": "SEX_BTSX", "NumericValue": 1.25, "Low": 1.1, "High": 1.4},
            {"SpatialDim": "JPN", "TimeDim": 2023, "Dim1": "SEX_MLE", "NumericValue": 1.5},
            {"SpatialDim": "USA", "TimeDim": 2022, "Dim1": "SEX_BTSX", "NumericValue": None},
        ]
        result = normalize(rows)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["lower"], 1.1)
        self.assertEqual(result[0]["upper"], 1.4)

    def test_rejects_duplicate_country_year(self):
        row = {"SpatialDim": "JPN", "TimeDim": 2023, "Dim1": "SEX_BTSX", "NumericValue": 1}
        with self.assertRaises(ValueError):
            normalize([row, row])


if __name__ == "__main__":
    unittest.main()
