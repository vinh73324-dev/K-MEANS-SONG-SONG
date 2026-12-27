"""Run after make all: python -m unittest discover -s tests -v."""
import csv
import math
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class KmeansCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.data = self.folder / "data.csv"
        self.data.write_text("6,2,2\n0,0\n0,2\n2,0\n20,20\n20,22\n22,20\n")
        self.output = self.folder / "results.csv"

    def run_program(self, mode="seq", options=(), output=None):
        exe = ROOT / "bin" / (f"kmeans_{mode}" + (".exe" if os.name == "nt" else ""))
        args = [str(exe), str(self.data), "blobs", "test", "1",
                str(output or self.output), str(self.folder / f"{mode}.csv")]
        if mode == "par":
            args.append("2")
        return subprocess.run([*args, *options], capture_output=True)

    def test_methods_and_seeds_match_between_modes(self):
        for method in ("random", "kmeans++"):
            for seed in (0, 17, 26, 4294967295):
                for mode in ("seq", "par"):
                    result = self.run_program(mode, ("--init", method, "--seed", str(seed)))
                    self.assertEqual(result.returncode, 0, result.stderr)
                with self.output.open() as stream:
                    seq, par = list(csv.DictReader(stream))[-2:]
                self.assertEqual(seq["init_method"], method)
                self.assertEqual(par["seed"], str(seed))
                self.assertEqual(seq["iterations"], par["iterations"])
                self.assertTrue(math.isclose(float(seq["sse"]), float(par["sse"]), rel_tol=1e-9))
                self.assertAlmostEqual(float(seq["sse"]), 10.6667, places=4)
                self.assertEqual((self.folder / "seq.csv").read_bytes(),
                                 (self.folder / "par.csv").read_bytes())

    def test_defaults_and_repeatability(self):
        self.assertEqual(self.run_program().returncode, 0)
        before = (self.folder / "seq.csv").read_bytes()
        self.assertEqual(self.run_program(options=("--init", "random", "--seed", "17")).returncode, 0)
        self.assertEqual(before, (self.folder / "seq.csv").read_bytes())

    def test_invalid_options_fail_without_output(self):
        for options in (("--init", "invalid"), ("--init",), ("--seed",),
                        ("--seed", "-1"), ("--seed", "4294967296"),
                        ("--seed", "17x"), ("--unknown", "x")):
            self.assertNotEqual(self.run_program(options=options).returncode, 0)
            self.assertFalse(self.output.exists())

    def test_old_csv_is_not_modified(self):
        self.output.write_text("mode,sse\nsequential,12\n")
        before = self.output.read_bytes()
        self.assertNotEqual(self.run_program().returncode, 0)
        self.assertEqual(before, self.output.read_bytes())

    def test_identical_points_and_k_equals_n(self):
        self.data.write_text("3,2,3\n1,1\n1,1\n1,1\n")
        for mode in ("seq", "par"):
            self.assertEqual(self.run_program(mode, ("--init", "kmeans++")).returncode, 0)
        with self.output.open() as stream:
            for row in csv.DictReader(stream):
                self.assertEqual(float(row["sse"]), 0)


if __name__ == "__main__":
    unittest.main()
