import unittest

from oficina import pode_inscrever


class TestVagas(unittest.TestCase):
    def test_nona_inscricao(self):
        self.assertTrue(pode_inscrever(9), "A nona inscricao deve ser aceita.")

    def test_decima_inscricao(self):
        self.assertTrue(pode_inscrever(10), "A decima inscricao ainda cabe na oficina.")

    def test_decima_primeira_inscricao(self):
        self.assertFalse(pode_inscrever(11), "A decima primeira inscricao excede as vagas.")
