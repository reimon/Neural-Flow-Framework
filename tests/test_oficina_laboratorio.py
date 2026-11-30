"""Contrato do material distribuido para o aluno."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "laboratorios/vagas-da-oficina"


class TestLaboratorio(unittest.TestCase):
    def test_copias_do_aluno(self):
        for etapa, codigo in (("inicio", 1), ("resolvido", 0)):
            with self.subTest(etapa=etapa), tempfile.TemporaryDirectory() as pasta:
                shutil.copy(LAB / etapa / "oficina.py", pasta)
                shutil.copy(LAB / "test_oficina.py", pasta)
                proc = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_oficina"],
                                      cwd=pasta, capture_output=True, text=True)
                self.assertEqual(proc.returncode, codigo, proc.stderr)
                self.assertIn("Ran 3 tests", proc.stderr)
                if etapa == "inicio":
                    self.assertIn("FAIL: test_decima_inscricao", proc.stderr)
                    self.assertIn("FAILED (failures=1)", proc.stderr)
