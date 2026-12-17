"""MEMORY.md nao pode divergir do registro de guards (Sprint 14).

A tabela de modulos declara quantos validadores e guards existem; o numero
real e o dicionario GUARDS de scripts/nf_gate.py. Sem este teste a contagem
envelhece em silencio a cada guard novo ou retirado.
"""
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from nf_gate import GUARDS  # noqa: E402


class ContagemDeGuards(unittest.TestCase):
    def test_memory_declara_a_contagem_do_registro(self):
        texto = (RAIZ / "MEMORY.md").read_text(encoding="utf-8")
        linha = next(
            (l for l in texto.splitlines() if l.startswith("| Guards |")), None
        )
        self.assertIsNotNone(linha, "MEMORY.md sem a linha '| Guards |' na tabela de modulos")
        validadores = re.search(r"\+ (\d+) validadores", linha)
        guards = re.search(r"(\d+) guards", linha)
        self.assertIsNotNone(validadores, linha)
        self.assertIsNotNone(guards, linha)
        self.assertEqual(int(validadores.group(1)), len(GUARDS), linha)
        self.assertEqual(int(guards.group(1)), len(GUARDS), linha)


if __name__ == "__main__":
    unittest.main()
