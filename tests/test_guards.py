#!/usr/bin/env python3
"""
Neural-Flow Framework — testes dos guards
=========================================
O framework diz que diretriz sem guard nao esta pronta. O corolario e que
**guard sem teste tambem nao esta**: quem alterar um regex daqui precisa que algo
o pegue.

Estes testes provam as duas direcoes, que e o que separa cobertura real de verde
decorativo:

  * fixture CONFORME → todo guard passa (exit 0);
  * fixture VIOLADOR → todo guard falha (exit 1) **e emite os codigos esperados**.

Verificar so a primeira direcao seria o falso positivo que o protocolo de
Calibracao proibe: um guard quebrado que nunca reprova nada passaria no teste.

Rodar:
    python3 -m unittest discover -s tests -v
    python3 tests/test_guards.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPTS = RAIZ / "scripts"
CONFORME = RAIZ / "tests" / "fixtures" / "conforme"
VIOLADOR = RAIZ / "tests" / "fixtures" / "violador"

sys.path.insert(0, str(SCRIPTS))

# guard → (script, codigos que a fixture violador tem de disparar)
GUARDS = {
    "sprint": ("validate_sprint_state.py", {"S1", "S2", "S4", "S5"}),
    "budget": ("validate_token_budget.py", {"B3"}),
    "context": ("validate_context_sources.py", {"V1"}),
    "adr": ("validate_adr.py", {"A1", "A3", "A4", "A5", "A6"}),
    "spec": ("validate_module_spec.py",
             {"P1", "P4", "P5", "P6", "P7", "P8", "P9"}),
    "calibration": ("validate_calibration.py", {"C1", "C2", "C3", "C4", "C5", "C6"}),
}

RE_CODIGO = re.compile(r"^\s*\[([A-Z]\d)\]", re.MULTILINE)


def rodar(script: str, raiz: Path) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / script), "--root", str(raiz)],
        capture_output=True, text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


class TestFixtureConforme(unittest.TestCase):
    """Projeto que segue os protocolos nao pode ser reprovado (sem falso positivo)."""

    def test_todo_guard_passa(self) -> None:
        for guard, (script, _) in GUARDS.items():
            with self.subTest(guard=guard):
                codigo, saida = rodar(script, CONFORME)
                self.assertEqual(
                    codigo, 0,
                    f"guard '{guard}' reprovou a fixture conforme:\n{saida}",
                )
                self.assertNotIn("FAIL", saida)


class TestFixtureViolador(unittest.TestCase):
    """Projeto que viola os protocolos TEM de ser reprovado (sem falso negativo)."""

    def test_todo_guard_reprova(self) -> None:
        for guard, (script, _) in GUARDS.items():
            with self.subTest(guard=guard):
                codigo, saida = rodar(script, VIOLADOR)
                self.assertEqual(
                    codigo, 1,
                    f"guard '{guard}' NAO reprovou a fixture violador:\n{saida}",
                )

    def test_codigos_esperados_disparam(self) -> None:
        """Nao basta reprovar: tem de reprovar pelo motivo certo."""
        for guard, (script, esperados) in GUARDS.items():
            with self.subTest(guard=guard):
                _, saida = rodar(script, VIOLADOR)
                emitidos = set(RE_CODIGO.findall(saida))
                faltando = esperados - emitidos
                self.assertFalse(
                    faltando,
                    f"guard '{guard}' nao emitiu {sorted(faltando)}; "
                    f"emitiu {sorted(emitidos)}\n{saida}",
                )


class TestRegrasCriticas(unittest.TestCase):
    """Casos que codificam regra de seguranca do manifesto — nao podem regredir."""

    def test_escopo_sensivel_em_a3_e_bloqueado(self) -> None:
        _, saida = rodar("validate_sprint_state.py", VIOLADOR)
        self.assertIn("S4", saida)
        self.assertIn("A0/A1", saida)

    def test_ciclo_de_supersecao_e_detectado(self) -> None:
        _, saida = rodar("validate_adr.py", VIOLADOR)
        self.assertIn("ciclo de supersecao", saida)

    def test_baixa_nao_fecha_item(self) -> None:
        _, saida = rodar("validate_calibration.py", VIOLADOR)
        self.assertIn("C2", saida)
        self.assertIn("BAIXA nunca fecha item", saida)

    def test_irreversivel_exige_humano(self) -> None:
        _, saida = rodar("validate_calibration.py", VIOLADOR)
        self.assertIn("C5", saida)

    def test_budget_estourado_sem_mitigacao(self) -> None:
        _, saida = rodar("validate_token_budget.py", VIOLADOR)
        self.assertIn("B3", saida)
        self.assertIn("130%", saida)

    def test_consumo_em_andamento_com_crases_e_aceito(self) -> None:
        """Regressao: o template escreve valores em crases.

        Sem remover a decoracao markdown, `em andamento` nao casava com o estado
        literal e o guard acusava B2 em toda sprint aberta — ou seja, em toda
        sprint de todo adotante que usasse o template como esta escrito.
        """
        import tempfile

        sprint = """# Sprint 9
## Snapshot Operacional
- App/Escopo: `x`
- Status: `em andamento`
- Data de inicio: `2026-08-01`
- Data planejada de conclusao: `2026-08-15`
- Ultima atualizacao: `2026-08-08`
- Nivel de autonomia: `A1`
- Blocker principal: `nenhum`
- Proxima acao: `seguir`
## FinOps de Tokens
- Token budget: `1M`
- Consumo observado: `em andamento`
"""
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "docs" / "sprints"
            destino.mkdir(parents=True)
            (destino / "sprint-09.md").write_text(sprint, encoding="utf-8")
            codigo, saida = rodar("validate_token_budget.py", Path(tmp))
            self.assertEqual(codigo, 0, f"B2 falso positivo com crases:\n{saida}")

    def test_alerta_sem_mitigacao_reprova_sem_traceback(self) -> None:
        """B3 precisa reprovar 70%+ sem alerta e emitir diagnostico, nao NameError."""
        import tempfile

        sprint = """# Sprint 9
## Snapshot Operacional
- Status: `em andamento`
## FinOps de Tokens
- Token budget: `1000`
- Consumo observado: `800`
- Mitigacao aplicada: `nenhuma`
"""
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "docs" / "sprints"
            destino.mkdir(parents=True)
            (destino / "sprint-09.md").write_text(sprint, encoding="utf-8")
            codigo, saida = rodar("validate_token_budget.py", Path(tmp))
            self.assertEqual(codigo, 1, saida)
            self.assertIn("B3", saida)
            self.assertNotIn("NameError", saida)

    def _budget_sem_registro(self, justificativa: str | None) -> tuple[int, str]:
        """Sprint concluida cujo consumo nao pode ser medido (ADR-016)."""
        import tempfile

        sprint = """# Sprint 9
## Snapshot Operacional
- Status: `concluida`
## FinOps de Tokens
- Token budget: `1M`
- Consumo observado: `sem registro`
"""
        if justificativa is not None:
            sprint += f"- Justificativa da ausencia de registro: `{justificativa}`\n"
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "docs" / "sprints"
            destino.mkdir(parents=True)
            (destino / "sprint-09.md").write_text(sprint, encoding="utf-8")
            return rodar("validate_token_budget.py", Path(tmp))

    def test_consumo_sem_registro_justificado_fecha_sprint(self) -> None:
        codigo, saida = self._budget_sem_registro(
            "transcripts do periodo ausentes desta estacao")
        self.assertEqual(codigo, 0, saida)

    def test_consumo_sem_registro_sem_justificativa_reprova_b4(self) -> None:
        for justificativa in (None, "nao se aplica", ""):
            with self.subTest(justificativa=justificativa):
                codigo, saida = self._budget_sem_registro(justificativa)
                self.assertEqual(codigo, 1, saida)
                self.assertIn("B4", saida)

    def test_calibracao_exige_resultado_de_verificacao(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            build = Path(tmp) / "build"
            build.mkdir()
            (build / "PLANO.md").write_text("# Plano\n- [x] E1 — tarefa\n", encoding="utf-8")
            (build / "DIARIO.md").write_text(
                "# Diario\n- E1 — tarefa concluida — confianca: ALTA\n",
                encoding="utf-8",
            )
            codigo, saida = rodar("validate_calibration.py", Path(tmp))
            self.assertEqual(codigo, 1, saida)
            self.assertIn("C7", saida)

    def test_evidencia_de_sprint_precisa_de_resultado_observado(self) -> None:
        import tempfile

        sprint = """# Sprint 9
## Snapshot Operacional
- Status: `concluida`
## Evidencias de Implementacao
- Tudo funcionou.
"""
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "docs" / "sprints"
            destino.mkdir(parents=True)
            (destino / "sprint-09.md").write_text(sprint, encoding="utf-8")
            codigo, saida = rodar("validate_context_sources.py", Path(tmp))
            self.assertEqual(codigo, 1, saida)
            self.assertIn("V3", saida)

    def test_referencia_historica_so_resolve_decisao_e_evidencia_do_adr_superado(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "scripts").mkdir()
            adrs = raiz / "docs" / "adr"
            adrs.mkdir(parents=True)
            legado = adrs / "ADR-001-original.md"
            caminho = "scripts/removido.py"
            evidencia = f"## Decisao\n- Adotar `{caminho}`\n## Evidencia\n- Artefato: `{caminho}`\n"
            legado.write_text(evidencia, encoding="utf-8")
            novo = adrs / "ADR-002-substituto.md"
            link = f"https://github.com/exemplo/projeto/blob/{'0' * 40}/{caminho}"
            texto = (
                "## Status\n\nAceito\n\nSupera ADR-001.\n"
                f"## Referencias historicas\n\n- `{legado.name}` [{caminho}]({link})\n"
            )
            novo.write_text(texto.replace("Supera ADR-001", "Supera ADR-003"), encoding="utf-8")
            codigo, saida = rodar("validate_context_sources.py", raiz)
            self.assertEqual(codigo, 1, saida)
            self.assertIn("V1", saida)

            novo.write_text(texto, encoding="utf-8")
            codigo, saida = rodar("validate_context_sources.py", raiz)
            self.assertEqual(codigo, 0, saida)

            legado.write_text(evidencia + f"## Operacao\n- Use `{caminho}`.\n", encoding="utf-8")
            codigo, saida = rodar("validate_context_sources.py", raiz)
            self.assertEqual(codigo, 1, saida)
            self.assertIn("V1", saida)


class TestRastreabilidadeDeSpec(unittest.TestCase):
    """As checagens que separam spec detalhada de spec decorativa.

    Portadas do validador de um projeto real, onde a rigidez foi o que sustentou
    doze modulos no mesmo nivel. Sem elas o guard aceitava qualquer texto com os
    titulos certos.
    """

    def _spec(self, tmp: Path, corpo: str, config: dict | None = None) -> Path:
        destino = tmp / "docs" / "modulos" / "01-x"
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "spec.md").write_text(corpo, encoding="utf-8")
        if config is not None:
            (tmp / ".neural-flow.json").write_text(json.dumps(config), encoding="utf-8")
        return destino / "spec.md"

    def _rodar(self, tmp: Path) -> tuple[int, str]:
        return rodar("validate_module_spec.py", tmp)

    BASE = "# M\n\n## Proposito\n\n{corpo}\n"
    CFG = {"spec_sections": ["Proposito"]}

    def test_p5_id_definido_e_nunca_citado_e_spec_morta(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            self._spec(Path(t), self.BASE.format(
                corpo="- **ACM-INV-001** — saldo nunca fica negativo"), self.CFG)
            codigo, saida = self._rodar(Path(t))
            self.assertEqual(codigo, 1)
            self.assertIn("P5", saida)
            self.assertIn("spec morta", saida)

    def test_p5_id_citado_e_nunca_definido_e_pendurado(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            self._spec(Path(t), self.BASE.format(
                corpo="O calculo respeita ACM-INV-042."), self.CFG)
            codigo, saida = self._rodar(Path(t))
            self.assertEqual(codigo, 1)
            self.assertIn("referencia pendurada", saida)

    def test_p5_definido_e_citado_passa(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            self._spec(Path(t), self.BASE.format(
                corpo="- **ACM-INV-001** — saldo nunca fica negativo\n\n"
                      "O aceite verifica ACM-INV-001 na escrita."), self.CFG)
            codigo, saida = self._rodar(Path(t))
            self.assertEqual(codigo, 0, saida)

    def test_p9_negacao_nao_e_promessa(self) -> None:
        """"Nunca prometer aprovacao garantida" e o oposto de prometer.

        Sem tratar negacao, o guard reprovaria justamente a linha que estabelece
        a regra — e o time aprenderia a desligar a checagem.
        """
        import tempfile

        cfg = dict(self.CFG, spec_linguagem_proibida=["aprovacao garantida"])
        with tempfile.TemporaryDirectory() as t:
            self._spec(Path(t), self.BASE.format(
                corpo="Nunca prometer aprovacao garantida ao usuario."), cfg)
            codigo, saida = self._rodar(Path(t))
            self.assertEqual(codigo, 0, saida)

        with tempfile.TemporaryDirectory() as t:
            self._spec(Path(t), self.BASE.format(
                corpo="O usuario recebe aprovacao garantida em 24h."), cfg)
            codigo, saida = self._rodar(Path(t))
            self.assertEqual(codigo, 1)
            self.assertIn("P9", saida)

    def test_p8_fonte_sem_data_de_verificacao(self) -> None:
        import tempfile

        cfg = dict(self.CFG, spec_fontes=["dados/"])
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            (tmp / "dados").mkdir()
            (tmp / "dados" / "taxas.json").write_text('{"taxa": 1}', encoding="utf-8")
            self._spec(tmp, self.BASE.format(corpo="Taxas em `dados/taxas.json`."), cfg)
            codigo, saida = self._rodar(tmp)
            self.assertEqual(codigo, 1)
            self.assertIn("last_verified", saida)

            (tmp / "dados" / "taxas.json").write_text(
                '{"taxa": 1, "last_verified": "2026-08-01"}', encoding="utf-8")
            codigo, saida = self._rodar(tmp)
            self.assertEqual(codigo, 0, saida)

    def test_p10_estrutura_multiarquivo_e_indice(self) -> None:
        import tempfile

        cfg = dict(self.CFG, spec_estrutura={"arquivos": 2, "readme": True})
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            d = tmp / "docs" / "modulos" / "01-x"
            d.mkdir(parents=True)
            (tmp / ".neural-flow.json").write_text(json.dumps(cfg), encoding="utf-8")
            (d / "01-a.md").write_text("# A\n\n## Proposito\n\nx\n", encoding="utf-8")
            codigo, saida = self._rodar(tmp)
            self.assertEqual(codigo, 1)
            self.assertIn("P10", saida)

            (d / "02-b.md").write_text("# B\n\n## Proposito\n\ny\n", encoding="utf-8")
            (d / "README.md").write_text("# I\n\n- [a](01-a.md)\n", encoding="utf-8")
            codigo, saida = self._rodar(tmp)
            self.assertIn("nao esta linkado no README", saida)

            (d / "README.md").write_text(
                "# I\n\n- [a](01-a.md)\n- [b](02-b.md)\n", encoding="utf-8")
            codigo, saida = self._rodar(tmp)
            self.assertEqual(codigo, 0, saida)

    def test_sem_configuracao_as_checagens_de_dominio_ficam_desligadas(self) -> None:
        """Projeto que nao configurou nada continua passando como antes."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            self._spec(Path(t), self.BASE.format(
                corpo="O usuario recebe aprovacao garantida."), self.CFG)
            codigo, saida = self._rodar(Path(t))
            self.assertEqual(codigo, 0, saida)


class TestProjetoSemArtefato(unittest.TestCase):
    """O guard trava quem usa errado — nao atrapalha quem nao usa."""

    def test_diretorio_vazio_passa(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            for guard, (script, _) in GUARDS.items():
                with self.subTest(guard=guard):
                    codigo, saida = rodar(script, Path(tmp))
                    self.assertEqual(codigo, 0, f"{guard} reprovou projeto vazio:\n{saida}")

    def test_template_nao_preenchido_e_ignorado(self) -> None:
        import shutil
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "build"
            destino.mkdir()
            shutil.copy(RAIZ / "templates/loop/PLANO-template.md", destino / "PLANO.md")
            shutil.copy(
                RAIZ / "templates/loop/DIVERGENCIAS-template.md",
                destino / "DIVERGENCIAS.md",
            )
            codigo, saida = rodar("validate_calibration.py", Path(tmp))
            self.assertEqual(codigo, 0, saida)


class TestTemplatesProduzemArtefatoConforme(unittest.TestCase):
    """O template preenchido tem de passar nos guards.

    Regressao real: `sprint-template.md` trazia `../../docs/Manifest-Dev-AI.md`,
    caminho relativo ao lugar de origem. Copiado para `docs/sprints/` no projeto
    do adotante, virava referencia pendurada — e o PRIMEIRO commit de quem
    seguisse o guia era bloqueado por defeito nosso, nao dele.
    """

    def test_sprint_template_preenchido_passa(self) -> None:
        import tempfile

        preenchimentos = {
            "- App/Escopo: `a preencher`": "- App/Escopo: `api de faturamento`",
            "- Status: `planejada`": "- Status: `em andamento`",
            "- Data de inicio: `YYYY-MM-DD`": "- Data de inicio: `2026-08-08`",
            "- Data planejada de conclusao: `YYYY-MM-DD`":
                "- Data planejada de conclusao: `2026-08-22`",
            "- Ultima atualizacao: `YYYY-MM-DD`": "- Ultima atualizacao: `2026-08-08`",
            "- Proxima acao: `a preencher`": "- Proxima acao: `modelar tabela`",
            "- Token budget: `a preencher`": "- Token budget: `500k`",
            "## Escopo incluido\n\n- Item 1\n- Item 2":
                "## Escopo incluido\n\n- Modelagem de faturas",
            "## Fora do escopo\n\n- Item 1\n- Item 2":
                "## Fora do escopo\n\n- Integracao com gateway",
        }
        texto = (RAIZ / "templates/sprint-template.md").read_text(encoding="utf-8")
        for de, para in preenchimentos.items():
            self.assertIn(de, texto, f"template mudou; preenchimento {de!r} nao encontrado")
            texto = texto.replace(de, para)

        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "docs" / "sprints"
            destino.mkdir(parents=True)
            (destino / "sprint-01.md").write_text(texto, encoding="utf-8")
            for guard in ("sprint", "budget", "context"):
                with self.subTest(guard=guard):
                    script = GUARDS[guard][0]
                    codigo, saida = rodar(script, Path(tmp))
                    self.assertEqual(
                        codigo, 0,
                        f"template preenchido reprovado por '{guard}':\n{saida}",
                    )


class TestTextoDoTemplateNaoDesligaGuard(unittest.TestCase):
    """Regressao critica: a nota explicativa do template desligava o guard.

    S4 e B3 procuravam as palavras "excecao formal" / "mitigacao" em qualquer
    lugar do documento. O `sprint-template.md` explica essas regras no proprio
    corpo — entao toda sprint criada a partir dele nascia com S4 e B3
    permanentemente suprimidos. Um guard que nunca reprova e pior que nenhum:
    da a sensacao de cobertura sem a cobertura.

    Agora a excecao/mitigacao tem de ser um CAMPO com conteudo real.
    """

    def _sprint_do_template(self, **trocas: str) -> str:
        texto = (RAIZ / "templates/sprint-template.md").read_text(encoding="utf-8")
        base = {
            "- App/Escopo: `a preencher`": "- App/Escopo: `rotacao de segredo no key vault`",
            "- Status: `planejada`": "- Status: `em andamento`",
            "- Data de inicio: `YYYY-MM-DD`": "- Data de inicio: `2026-08-08`",
            "- Data planejada de conclusao: `YYYY-MM-DD`":
                "- Data planejada de conclusao: `2026-08-22`",
            "- Ultima atualizacao: `YYYY-MM-DD`": "- Ultima atualizacao: `2026-08-08`",
            "- Proxima acao: `a preencher`": "- Proxima acao: `rotacionar`",
            "- Token budget: `a preencher`": "- Token budget: `500k`",
            "## Escopo incluido\n\n- Item 1\n- Item 2": "## Escopo incluido\n\n- Rotacao",
            "## Fora do escopo\n\n- Item 1\n- Item 2": "## Fora do escopo\n\n- Automacao",
        }
        base.update(trocas)
        for de, para in base.items():
            texto = texto.replace(de, para)
        return texto

    def _rodar_em_tmp(self, texto: str, script: str) -> tuple[int, str]:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "docs" / "sprints"
            destino.mkdir(parents=True)
            (destino / "sprint-01.md").write_text(texto, encoding="utf-8")
            return rodar(script, Path(tmp))

    def test_s4_reprova_a3_em_escopo_sensivel_vindo_do_template(self) -> None:
        texto = self._sprint_do_template(
            **{"- Nivel de autonomia: `A1`": "- Nivel de autonomia: `A3`"}
        )
        self.assertIn("Excecao formal", texto, "a nota do template deve continuar la")
        codigo, saida = self._rodar_em_tmp(texto, "validate_sprint_state.py")
        self.assertEqual(codigo, 1, f"S4 nao reprovou A3 em escopo sensivel:\n{saida}")
        self.assertIn("S4", saida)

    def test_s4_aceita_a3_com_excecao_formal_declarada_como_campo(self) -> None:
        texto = self._sprint_do_template(
            **{
                "- Nivel de autonomia: `A1`":
                    "- Nivel de autonomia: `A3`\n"
                    "- Excecao formal: aprovada por seguranca em 2026-08-08, ticket SEC-42",
            }
        )
        codigo, saida = self._rodar_em_tmp(texto, "validate_sprint_state.py")
        self.assertEqual(codigo, 0, f"excecao formal declarada nao foi aceita:\n{saida}")

    def test_b3_reprova_estouro_vindo_do_template(self) -> None:
        texto = self._sprint_do_template(
            **{"- Consumo observado: `em andamento`": "- Consumo observado: `900k`"}
        )
        self.assertIn("mitigacao", texto.lower(), "a nota do template deve continuar la")
        codigo, saida = self._rodar_em_tmp(texto, "validate_token_budget.py")
        self.assertEqual(codigo, 1, f"B3 nao reprovou estouro de budget:\n{saida}")
        self.assertIn("B3", saida)

    def test_b3_aceita_estouro_com_mitigacao_declarada(self) -> None:
        texto = self._sprint_do_template(
            **{
                "- Consumo observado: `em andamento`": "- Consumo observado: `900k`",
                "- Mitigacao aplicada: `nao se aplica`":
                    "- Mitigacao aplicada: `tier reduzido para leve; budget revisto na sprint 2`",
            }
        )
        codigo, saida = self._rodar_em_tmp(texto, "validate_token_budget.py")
        self.assertEqual(codigo, 0, f"mitigacao declarada nao foi aceita:\n{saida}")


class TestRetiradaReferenciaAzure(unittest.TestCase):
    def test_reindexacao_e_servidor_azure_foram_retirados(self) -> None:
        for caminho in (
            ".github/workflows/reindex.yml",
            "mcp/neural-memory-server/server.py",
            "scripts/setup-hooks.sh",
            "scripts/nf_azure_auth.py",
            "scripts/nf_azure_smoke.py",
            "scripts/search.py",
        ):
            with self.subTest(caminho=caminho):
                self.assertFalse((RAIZ / caminho).exists())

        servidores = json.loads((RAIZ / ".vscode/mcp.json").read_text())["servers"]
        self.assertNotIn("neural-memory", servidores)
        self.assertIn("smoke-gate", servidores)
        codigo, saida = rodar("ingest.py", RAIZ)
        self.assertNotEqual(codigo, 0)
        self.assertIn("ADR-015", saida)


class TestInstalador(unittest.TestCase):
    """O instalador nao pode entregar um projeto que ja nasce reprovado.

    Este e o teste mais importante da suite do ponto de vista de adocao: se
    `nf_install.py` gera artefato que o proprio gate rejeita, o primeiro commit
    do usuario e bloqueado por defeito nosso — e ele desinstala o framework.

    Ja aconteceu tres vezes durante a construcao: AGENTS.md apontava para um
    manifesto inexistente; o `_template.md` de ADR era cobrado como ADR sem
    numero; e os exemplos de `DIVERGENCIAS.md` eram lidos como divergencias
    pendentes de verdade.
    """

    INSTALADOR = SCRIPTS / "nf_install.py"

    def _instalar(self, destino: Path, *extra: str) -> subprocess.CompletedProcess:
        # Ref explicito mantem o teste hermetico: sem ele o instalador consulta a
        # API do GitHub, o que deixa a suite lenta e refem de limite de requisicao.
        # A resolucao dinamica tem teste proprio.
        if not any(a == "--smoke-gate-ref" for a in extra):
            extra = (*extra, "--smoke-gate-ref", "v0.5.0")
        return subprocess.run(
            [sys.executable, str(self.INSTALADOR), "--target", str(destino), *extra],
            capture_output=True, text=True,
        )

    def test_greenfield_gera_projeto_que_passa_no_gate(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "ideia"
            proc = self._instalar(destino, "--name", "Projeto Teste", "--mode", "greenfield")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("nf_gate: PASS", proc.stdout)
            self.assertFalse((destino / "scripts" / "nf_action_gateway.py").exists())
            self.assertFalse((destino / ".neural-flow" / "action-policy.json").exists())

            for esperado in (
                "COMECE-AQUI.md", "AGENTS.md", "MEMORY.md",
                "docs/sprints/sprint-01.md", "docs/PADRAO-ESPECIFICACAO-MODULOS.md",
                "docs/adr/_template.md", "build/PROTOCOLO.md", "build/PLANO.md",
                "build/DIVERGENCIAS.md", ".githooks/pre-commit",
                "scripts/nf_gate.py", ".github/workflows/neural-flow-gates.yml",
            ):
                with self.subTest(arquivo=esperado):
                    self.assertTrue((destino / esperado).is_file(), f"faltou {esperado}")

    def test_brownfield_preserva_o_que_existe(self) -> None:
        import tempfile
        from nf_agentes import PONYTAIL_ATIVACAO

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "legado"
            (destino / "src").mkdir(parents=True)
            (destino / "src" / "index.ts").write_text("export const x = 1;\n", encoding="utf-8")
            pkg_original = {
                "name": "api-legado", "version": "2.3.0",
                "scripts": {"test": "vitest"},
                "devDependencies": {"vitest": "^2.0.0"},
            }
            (destino / "package.json").write_text(
                json.dumps(pkg_original, indent=2), encoding="utf-8"
            )
            agents_original = "# AGENTS.md do time\n\nNao sobrescreva isto.\n"
            (destino / "AGENTS.md").write_text(agents_original, encoding="utf-8")
            subprocess.run(["git", "init", "-q", "."], cwd=destino, check=True)

            proc = self._instalar(destino)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("brownfield", proc.stdout)
            self.assertIn("nf_gate: PASS", proc.stdout)

            # As instrucoes originais permanecem intactas antes da ativacao anexada.
            self.assertEqual((destino / "AGENTS.md").read_text(encoding="utf-8"),
                             agents_original + "\n\n" + PONYTAIL_ATIVACAO)
            pkg = json.loads((destino / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["version"], "2.3.0")
            self.assertEqual(pkg["scripts"]["test"], "vitest")
            self.assertEqual(pkg["devDependencies"]["vitest"], "^2.0.0")
            # E o smoke-gate tem de entrar.
            self.assertIn("@kaiketsu/smoke-gate", pkg["devDependencies"])

    def test_smoke_gate_registrado_no_mcp(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            self._instalar(destino, "--mode", "greenfield")
            mcp = json.loads((destino / ".mcp.json").read_text(encoding="utf-8"))
            args = mcp["mcpServers"]["smoke-gate"]["args"]
            self.assertTrue(
                any(a.startswith("github:reimon/smoke-gate#") for a in args),
                f"smoke-gate nao registrado no MCP: {args}",
            )
            self.assertIn("mcp", args)

    def test_smoke_gate_usa_a_versao_mais_recente(self) -> None:
        """A versao e resolvida na instalacao, nao fixada no codigo do framework.

        Assim cada instalacao nasce com a mais nova sem precisar de release nossa,
        e o projeto instalado continua reproduzivel — referencia flutuante faria o
        mesmo commit auditar diferente em dias diferentes.
        """
        sys.path.insert(0, str(SCRIPTS))
        from nf_install import SMOKE_GATE_FALLBACK, resolver_ref_smoke_gate

        # Override explicito sempre vence e nao consulta a rede.
        self.assertEqual(resolver_ref_smoke_gate("main"), ("main", None))
        self.assertEqual(resolver_ref_smoke_gate("v9.9.9"), ("v9.9.9", None))

        # Sem override: tag valida (da rede) ou fallback declarado — nunca vazio.
        ref, _aviso = resolver_ref_smoke_gate(None)
        self.assertRegex(
            ref, r"^(v?\d+\.\d+\.\d+|main)$",
            f"ref resolvido invalido: {ref!r}",
        )
        self.assertTrue(SMOKE_GATE_FALLBACK.startswith("v"))

    def test_ref_do_smoke_gate_e_respeitado_nos_artefatos(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            (destino).mkdir()
            (destino / "package.json").write_text(
                json.dumps({"name": "x", "version": "1.0.0"}), encoding="utf-8"
            )
            self._instalar(destino, "--smoke-gate-ref", "v9.9.9")
            pkg = json.loads((destino / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(
                pkg["devDependencies"]["@kaiketsu/smoke-gate"],
                "github:reimon/smoke-gate#v9.9.9",
            )
            action = (destino / ".github" / "workflows" / "smoke-gate.yml").read_text(
                encoding="utf-8"
            )
            self.assertIn("reimon/smoke-gate/action@v9.9.9", action)

    def test_claude_md_traz_os_principios_de_execucao(self) -> None:
        """CLAUDE.md e o que muda o comportamento do agente antes de qualquer guard."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            self._instalar(destino, "--mode", "greenfield")
            claude = destino / "CLAUDE.md"
            self.assertTrue(claude.is_file(), "CLAUDE.md nao foi instalado")
            texto = claude.read_text(encoding="utf-8")
            for principio in (
                "Think Before Coding", "Simplicity First",
                "Surgical Changes", "Goal-Driven Execution",
            ):
                with self.subTest(principio=principio):
                    self.assertIn(principio, texto)
            self.assertIn("multica-ai/andrej-karpathy-skills", texto, "fonte nao creditada")
            self.assertIn("AGENTS.md", texto, "deve apontar para a fonte de verdade")
            self.assertIn("nf_gate.py", texto, "deve ensinar a rodar os guards")
            self.assertNotIn("TEMPLATE Neural-Flow", texto, "cabecalho de template vazou")

    def test_nenhum_artefato_nasce_invisivel_para_o_gate(self) -> None:
        """O cabecalho `> TEMPLATE Neural-Flow` desliga `eh_template()`.

        Copiado tal e qual para o projeto, o artefato nasce permanentemente
        invisivel para os guards: o gate passa, e nao valida nada. Aconteceu com
        o `MEMORY.md`, que era lido com `read_text` direto em vez de
        `copiar_template`.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            self._instalar(destino, "--name", "Projeto Teste", "--mode", "greenfield")
            for caminho in sorted(destino.rglob("*.md")):
                # `docs/adr/_template.md` e instalado *como* template, de
                # proposito: e o modelo que o time copia para criar um ADR.
                if caminho.name.startswith("_"):
                    continue
                with self.subTest(arquivo=caminho.relative_to(destino)):
                    self.assertNotIn(
                        "TEMPLATE Neural-Flow",
                        caminho.read_text(encoding="utf-8"),
                        "artefato instalado carrega o cabecalho de template",
                    )

    def test_instalacao_e_idempotente(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            self._instalar(destino, "--mode", "greenfield")
            segunda = self._instalar(destino, "--mode", "greenfield")
            self.assertEqual(segunda.returncode, 0, segunda.stdout + segunda.stderr)
            self.assertIn("Criados (0)", segunda.stdout)

    def test_dry_run_nao_escreve(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            destino.mkdir()
            proc = self._instalar(destino, "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(list(destino.iterdir()), [], "dry-run escreveu no disco")

    def test_wrapper_shell_tem_sintaxe_valida(self) -> None:
        self.assertEqual(
            subprocess.run(["bash", "-n", str(RAIZ / "install.sh")]).returncode, 0
        )

    def test_skills_operacionais_sao_instaladas_e_habilitadas(self) -> None:
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_agentes import DIRETORIOS_SKILLS, SKILLS_OBRIGATORIAS

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            self._instalar(destino, "--mode", "greenfield")
            for dir_rel in DIRETORIOS_SKILLS:
                for skill in SKILLS_OBRIGATORIAS:
                    caminho = destino / dir_rel / skill / "SKILL.md"
                    with self.subTest(dir=dir_rel, skill=skill):
                        self.assertTrue(caminho.is_file(), f"faltou {caminho}")
                        texto = caminho.read_text(encoding="utf-8")
                        self.assertNotIn("disable-model-invocation: true", texto)
            for doc in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
                texto_doc = (destino / doc).read_text(encoding="utf-8")
                self.assertIn("mattpocock/skills", texto_doc)
                self.assertIn(".agents/skills/", texto_doc)


class TestDashboard(unittest.TestCase):
    """O dashboard le artefatos do repositorio e gera HTML auto-contido.

    Auto-contido nao e detalhe estetico: uma pagina que busca CDN nao abre
    offline, nao roda em CI isolado e vaza para onde o time nao controla.
    """

    DASH = SCRIPTS / "nf_dashboard.py"

    def test_marcador_de_serie_temporal_preserva_o_diametro(self) -> None:
        from xml.etree import ElementTree
        from nf_dashboard import area_temporal

        svg = ElementTree.fromstring(area_temporal([("01", 40), ("02", 20)], "blue"))
        marcador = svg.find("./path[@class='chart-endpoint']")
        self.assertIsNotNone(marcador)
        self.assertEqual(marcador.get("d"), "M94.00,38.00 h0")
        self.assertEqual(marcador.get("stroke-linecap"), "round")
        self.assertEqual(marcador.get("vector-effect"), "non-scaling-stroke")

    def _dados(self, **campos):
        from nf_dashboard import Dados

        padrao = dict(projeto="Projeto", gerado_em="2026-10-12 12:00",
                      adrs={"total": 0, "por_status": {}},
                      smoke={"configurado": False}, loop={"ativo": False})
        padrao.update(campos)
        return Dados(**padrao)

    def _sprint(self, numero="1", **campos):
        from nf_dashboard import Sprint

        padrao = dict(arquivo=f"docs/sprints/sprint-{numero}.md", numero=numero,
                      titulo=f"Sprint {numero}: Trabalho", status="em andamento",
                      autonomia="A1", inicio="2026-10-01", prazo="2026-10-20",
                      budget=1000, consumo=None, feitos=1, total=3, bloqueados=0)
        padrao.update(campos)
        return Sprint(**padrao)

    def test_sprint_em_destaque_e_a_mais_recente_em_andamento(self) -> None:
        antiga = self._sprint("1")
        recente = self._sprint("10")
        concluida = self._sprint("11", status="concluida")
        dados = self._dados(sprints=[concluida, recente, antiga])
        self.assertIs(dados.ativa, recente)
        for status in ("planejada", "bloqueada", "concluida", "cancelada"):
            with self.subTest(status=status):
                self.assertIsNone(self._dados(sprints=[self._sprint(status=status)]).ativa)

    def test_sem_guard_ativo_nao_afirma_conformidade(self) -> None:
        from nf_dashboard import render

        for estado in ("inativo", "ausente"):
            with self.subTest(estado=estado):
                dados = self._dados(guards=[dict(nome="sprint", protocolo="State Protocol",
                                                estado=estado, achados=[], o_que="Sprint")])
                texto = render(dados).split("<script", 1)[0]
                self.assertIn("Nenhum controle ativo para avaliar este projeto.", texto)
                self.assertNotIn("Os controles ativos deste retrato estao conformes.", texto)
                self.assertNotIn("0/0", texto)

    def test_pendencias_respeitam_data_status_e_orcamento(self) -> None:
        from nf_dashboard import prioridades

        sprints = [self._sprint("1", prazo="2026-10-10", consumo=850),
                   self._sprint("2", prazo="2026-10-10", status="concluida"),
                   self._sprint("3", prazo="2026-10-12"),
                   self._sprint("4", prazo="invalido")]
        dados = self._dados(sprints=sprints)
        achados = prioridades(dados)
        titulos = [a[0] for a in achados]
        self.assertIn("Sprint 1: 2 dias em atraso", titulos)
        self.assertIn("Sprint 1: 85% do orcamento de tokens", titulos)
        self.assertFalse(any("Sprint 2" in t or "Sprint 3:" in t or "Sprint 4:" in t for t in titulos))
        dados.gerado_em = "2026-10-09 12:00"
        self.assertFalse(any("em atraso" in a[0] for a in prioridades(dados)))
        dados.gerado_em = "data invalida"
        self.assertFalse(any("em atraso" in a[0] for a in prioridades(dados)))

    def test_finops_distingue_consumo_ausente_de_zero(self) -> None:
        from nf_dashboard import render
        from nf_tokens import Telemetria

        dados = self._dados(sprints=[self._sprint("1", status="bloqueada"),
                                    self._sprint("2", status="cancelada"),
                                    self._sprint("3", consumo=0)],
                            tokens=Telemetria(disponivel=True))
        finops = render(dados).split('id="finops"', 1)[1].split("</section>", 1)[0]
        valores = re.findall(r'<span class="fin-v [^"]+">([^<]+)</span>', finops)
        self.assertEqual(valores, ["sem registro", "sem registro", "0 / 1k (0%)"])
        self.assertEqual(re.findall(r'<span class="fin-v">([^<]+)</span>', finops), ["0", "0"])

    def test_base_opcional_ausente_nao_e_tratada_como_bloqueio(self) -> None:
        from nf_dashboard import prioridades

        docs = {"enabled": False, "ready": False}
        self.assertEqual(prioridades(self._dados(documentos_produto=docs)), [])
        docs["enabled"] = True
        self.assertTrue(prioridades(self._dados(documentos_produto=docs)))
        docs["ready"] = True
        self.assertEqual(prioridades(self._dados(documentos_produto=docs)), [])

    def test_blocker_do_snapshot_aparece_mesmo_em_sprint_em_andamento(self) -> None:
        from nf_dashboard import prioridades

        sprint = self._sprint(blocker="Aguardando revisao visual")
        self.assertIn(("Sprint 1 com bloqueio", "Aguardando revisao visual", "registro-sprint-1"),
                      prioridades(self._dados(sprints=[sprint])))
        for valor in ("", "nenhum", "nenhuma", "nenhum para a entrega tecnica", "nao se aplica", "a preencher"):
            with self.subTest(valor=valor):
                sprint.blocker = valor
                self.assertFalse(prioridades(self._dados(sprints=[sprint])))

    def test_resumo_prioriza_falhas_e_bloqueios_com_links_para_evidencias(self) -> None:
        from nf_dashboard import render

        dados = self._dados(
            sprints=[self._sprint("1", prazo="2026-10-10", consumo=900),
                     self._sprint("2", blocker="Aguardando revisao", consumo=800)],
            guards=[dict(nome="sprint", protocolo="State Protocol", estado="fail",
                         o_que="Sprint", achados=[dict(codigo="S4", msg="Escopo sensivel")])],
            documentos_produto={"enabled": True, "ready": False},
        )
        texto = render(dados)
        resumo, operacao = texto.split('id="operacao" tabindex="-1"', 1)
        self.assertEqual(texto.count("<main>"), 1)
        abertas, restantes = resumo.split('<details class="priority-more">', 1)
        destinos = re.findall(r'<li><a href="#([^"]+)"', abertas)
        self.assertEqual(destinos, ["guard-1", "registro-sprint-2", "registro-sprint-1", "finops"])
        self.assertIn("S4 — Escopo sensivel", abertas)
        self.assertIn('href="#documentos-produto"', restantes)
        self.assertIn('id="guard-1"', operacao)
        self.assertIn('id="registro-sprint-2"', operacao)

    def test_bloqueio_apos_checklist_completo_aparece_no_resumo_e_no_historico(self) -> None:
        from nf_dashboard import prioridades, render

        sprint = self._sprint(status="bloqueada", feitos=3, total=3, blocker="Recuperar consumo historico")
        dados = self._dados(sprints=[sprint])
        self.assertEqual(prioridades(dados), [
            ("Sprint 1 com checklist concluido", "Recuperar consumo historico", "registro-sprint-1"),
        ])
        historico = render(dados).split('id="historico"', 1)[1].split("</section>", 1)[0]
        self.assertIn('<td>bloqueada<br><span class="muted small">Checklist concluido</span></td>', historico)

    def test_atalhos_e_pendencias_possuem_destinos_e_ids_unicos(self) -> None:
        from html.parser import HTMLParser
        from nf_dashboard import render

        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids = []
                self.destinos = set()

            def handle_starttag(self, tag, attrs):
                valores = dict(attrs)
                if "id" in valores:
                    self.ids.append(valores["id"])
                href = valores.get("href", "")
                if href.startswith("#"):
                    self.destinos.add(href[1:])

        for sprints in ([], [self._sprint("1", prazo="2026-10-01")]):
            with self.subTest(sprints=len(sprints)):
                parser = Links()
                parser.feed(render(self._dados(sprints=sprints)))
                self.assertEqual(len(parser.ids), len(set(parser.ids)))
                self.assertFalse(parser.destinos - set(parser.ids))

    def test_proxima_acao_e_blocker_nao_injetam_html(self) -> None:
        from nf_dashboard import render

        dado = '<script>alert("x")</script>'
        sprint = self._sprint(proxima_acao=dado, blocker=dado, bloqueados=1)
        texto = render(self._dados(sprints=[sprint]))
        self.assertIn("&lt;script&gt;", texto)
        self.assertNotIn(dado, texto)

    def _gerar(self, raiz: Path, saida: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.DASH), "--root", str(raiz), "--out", str(saida)],
            capture_output=True, text=True,
        )

    def test_gera_html_valido_a_partir_da_fixture(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "d.html"
            proc = self._gerar(CONFORME, saida)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = saida.read_text(encoding="utf-8")
            self.assertTrue(texto.startswith("<!doctype html>"))
            self.assertIn("</html>", texto)
            self.assertIn('name="language"', texto)
            self.assertIn('id="nf-dashboard-i18n"', texto)
            for secao in ("Sprint ativa", "Guards", "FinOps", "smoke-gate",
                          "Protocolos", "Loop autonomo"):
                with self.subTest(secao=secao):
                    self.assertIn(secao, texto)

    def test_html_e_auto_contido(self) -> None:
        """A pagina tem de renderizar offline, sem uma unica requisicao.

        A garantia e sobre RECURSO BUSCADO, nao sobre a palavra "https". Um
        hyperlink nao dispara requisicao ao abrir a pagina — proibi-lo tiraria a
        capacidade de linkar o grafo do graphify, que e justamente o ponto.

        O seletor de idioma usa um script inline e os textos ficam no proprio
        documento. Nenhum script, folha de estilo ou frame externo e aceito.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "d.html"
            self._gerar(CONFORME, saida)
            texto = saida.read_text(encoding="utf-8")
            for proibido in ("src=", "@import", "<iframe", "<link "):
                with self.subTest(proibido=proibido):
                    self.assertNotIn(
                        proibido, texto,
                        f"dashboard nao pode buscar recurso externo ({proibido})",
                    )
            # url(http...) em CSS tambem e busca; url(data:) nao.
            self.assertNotRegex(texto, r"url\(\s*['\"]?https?:")

    def test_linka_os_artefatos_do_graphify(self) -> None:
        """O grafo interativo tem varios MB: linkar, nunca embutir."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "sub" / "d.html"
            proc = self._gerar(RAIZ / "tests" / "fixtures" / "demo", saida)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = saida.read_text(encoding="utf-8")
            for artefato in ("graph.html", "wiki/index.md", "GRAPH_REPORT.md"):
                with self.subTest(artefato=artefato):
                    self.assertIn(artefato, texto)
            # O caminho tem de ser relativo e independente da maquina. Quando a
            # saida cai fora da arvore analisada, `relpath` produziria algo como
            # `../../../../Users/<voce>/...` — por isso o fallback para o caminho
            # canonico a partir da raiz do projeto.
            self.assertNotIn(str(RAIZ), texto)
            self.assertNotIn("/Users/", texto)
            self.assertNotIn("/home/", texto)
            import re as _re
            for href in _re.findall(r'href="([^"]*graphify-out[^"]*)"', texto):
                with self.subTest(href=href):
                    self.assertFalse(href.startswith("/"), "link absoluto")
                    self.assertNotIn("..", href.split("graphify-out")[0].strip("./"))

    def test_ajuda_contextual_em_todo_quadro_e_protocolo(self) -> None:
        """Cada quadro e cada protocolo explica o que representa.

        A ajuda usa o `popover` nativo do HTML: janela de verdade, com Esc e
        clique-fora. Os scripts de idioma e navegacao ficam inline,
        preservando a garantia de auto-contencao.
        """
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_dashboard import AJUDA_PROTOCOLOS, AJUDA_QUADROS, AJUDA_TILES

        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "d.html"
            self._gerar(RAIZ / "tests" / "fixtures" / "demo", saida)
            texto = saida.read_text(encoding="utf-8")

            esperados = (
                [f'popovertarget="ajuda-{k}"' for k in AJUDA_QUADROS]
                + [f'popovertarget="ajuda-tile-{k}"' for k in AJUDA_TILES]
            )
            for alvo in esperados:
                with self.subTest(alvo=alvo):
                    self.assertIn(alvo, texto)

            # Todo protocolo listado tem explicacao propria.
            for nome in AJUDA_PROTOCOLOS:
                with self.subTest(protocolo=nome):
                    self.assertIn(f'aria-label="O que e {nome}?"', texto)

            # Toda janela referenciada por um botao precisa existir.
            import re as _re
            alvos = set(_re.findall(r'popovertarget="([^"]+)"', texto))
            ids = set(_re.findall(r'<div popover id="([^"]+)"', texto))
            self.assertFalse(alvos - ids, f"botao sem janela: {sorted(alvos - ids)}")

            self.assertIn('<script id="nf-dashboard-i18n">', texto)
            self.assertIn("popover", texto)

    def test_projeto_vazio_nao_quebra(self) -> None:
        """Sem sprint, sem ADR, sem grafo: informa o que falta, nao explode."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t) / "vazio"
            raiz.mkdir()
            saida = Path(t) / "d.html"
            proc = self._gerar(raiz, saida)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = saida.read_text(encoding="utf-8")
            self.assertIn("Nenhuma sprint encontrada", texto)

    def test_seis_exemplos_offline_e_com_html_escapado(self) -> None:
        import tempfile
        from nf_product_docs import DOCUMENTOS

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t) / "projeto"
            (raiz / ".neural-flow" / "product-examples").mkdir(parents=True)
            for _papel, (_titulo, _desc, modelo, _secoes) in DOCUMENTOS.items():
                (raiz / ".neural-flow" / "product-examples" /
                 f"{Path(modelo).stem}.md.example").write_text(
                    "# Modelo\n<script>alert(1)</script>\n", encoding="utf-8")
            saida = Path(t) / "dashboard.html"
            proc = self._gerar(raiz, saida)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = saida.read_text(encoding="utf-8")
            self.assertEqual(texto.count("Ver exemplo</button>"), 6)
            self.assertEqual(texto.count("Prompt para criar</button>"), 6)
            self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", texto)
            self.assertNotIn("<script>alert(1)</script>", texto)
            self.assertIn("popover", texto)

    def test_documentos_mostram_caminho_ou_prompt_conforme_diagnostico(self) -> None:
        import tempfile
        from nf_dashboard import render
        from nf_product_docs import diagnostico

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            arquivo = raiz / "docs" / "PRD & produto.md"
            arquivo.parent.mkdir()
            (raiz / ".neural-flow.json").write_text(json.dumps({"product_docs": {"documents": {
                "prd": {"path": str(arquivo.relative_to(raiz))},
                "app_flow": {"path": "docs"},
            }}}), encoding="utf-8")
            for nome in ("trd-app.md", "trd-web.md"):
                (raiz / nome).write_text("# TRD\n", encoding="utf-8")

            relatorio = diagnostico(raiz)
            prd = relatorio["documents"][0]
            self.assertEqual((prd["estrutura"], prd["arquivo"]), ("ausente", None))
            texto = render(self._dados(documentos_produto=relatorio))
            self.assertIn('data-copy-prompt="prompt-documento-prd-texto"', texto)
            self.assertIn("Crie o documento PRD para este projeto em docs/PRD &amp; produto.md.", texto)
            self.assertIn("python3 scripts/nf_dashboard.py --root .", texto)
            self.assertIn("trd-app.md, trd-web.md", texto)
            self.assertNotIn('id="prompt-documento-trd"', texto)
            self.assertNotIn('id="prompt-documento-app_flow"', texto)

            arquivo.write_bytes(b"# PRD\n\xff")
            relatorio = diagnostico(raiz)
            prd = relatorio["documents"][0]
            self.assertEqual((prd["estrutura"], prd["arquivo"]), ("incompleto", "docs/PRD & produto.md"))
            texto = render(self._dados(documentos_produto=relatorio))
            self.assertIn("<code>docs/PRD &amp; produto.md</code>", texto)
            self.assertIn("nao foi possivel ler como UTF-8", texto)
            self.assertNotIn('id="prompt-documento-prd"', texto)
            self.assertIn("Corrigir e revisar</button>", texto)

    def test_coletar_atualizacoes_detecta_pendencias_e_conformidade(self) -> None:
        import tempfile
        sys.path.insert(0, str(SCRIPTS))
        from nf_dashboard import coletar_atualizacoes

        with tempfile.TemporaryDirectory() as t:
            vazio = Path(t) / "vazio"
            vazio.mkdir()
            self.assertEqual(coletar_atualizacoes(vazio)["status"], "nao_instalado")

            proj = Path(t) / "proj"
            proj.mkdir()
            (proj / "scripts").mkdir()
            (proj / "scripts" / "nf_gate.py").write_text("# marker\n", encoding="utf-8")
            diag = coletar_atualizacoes(proj)
            self.assertTrue(diag["instalado"])
            self.assertEqual(diag["status"], "pendente")
            self.assertFalse(diag["skills_ok"])
            self.assertTrue(len(diag["pendencias"]) > 0)

        diag_raiz = coletar_atualizacoes(RAIZ)
        self.assertTrue(diag_raiz["instalado"])
        self.assertEqual(diag_raiz["status"], "atualizado")
        self.assertTrue(diag_raiz["skills_ok"])
        self.assertEqual(diag_raiz["skills_agents"], 27)
        self.assertEqual(diag_raiz["skills_claude"], 27)
        self.assertEqual(diag_raiz["portas_ok"], 8)
        self.assertEqual(diag_raiz["pendencias"], [])

    def test_dashboard_renderiza_secao_e_instrucoes_de_atualizacao(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "d.html"
            proc = self._gerar(RAIZ / "tests" / "fixtures" / "demo", saida)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = saida.read_text(encoding="utf-8")

            self.assertIn('id="atualizacoes"', texto)
            self.assertIn('href="#atualizacoes"', texto)
            self.assertIn('popovertarget="ajuda-atualizacoes"', texto)
            self.assertIn("python3 scripts/nf_install.py --target .", texto)
            self.assertIn("python3 scripts/nf_agentes.py --escrever", texto)
            self.assertIn("python3 scripts/nf_gate.py", texto)
            self.assertIn("AGENTS.md", texto)
            self.assertIn("MEMORY.md", texto)



class TestProductDocs(unittest.TestCase):
    def _base_aprovada(self, raiz: Path) -> dict:
        from nf_product_docs import DOCUMENTOS, hash_documento

        produto = {"enabled": True, "documents": {}, "approvals": {}}
        for papel, (titulo, _desc, modelo, secoes) in DOCUMENTOS.items():
            caminho = raiz / "docs/product" / modelo
            caminho.parent.mkdir(parents=True, exist_ok=True)
            partes = [f"# {titulo}"]
            for secao in secoes:
                corpo = "Conteudo sintetico da fixture."
                if papel == "prd" and secao == "Requisitos funcionais":
                    corpo = "| REQ-001 | Entrada da fixture | atual |"
                elif papel == "prd" and secao == "Criterios de aceite":
                    corpo = "- **CA-001:** Entrada verificada na fixture."
                elif papel == "implementation_plan" and secao == "Sequencia de implementacao":
                    corpo = "| 1 | IMP-001 | Entrada | nenhuma | REQ-001 | CA-001 |"
                partes.extend((f"## {secao}", corpo))
            caminho.write_text("\n\n".join(partes) + "\n", encoding="utf-8")
            mapa = {"path": str(caminho.relative_to(raiz))}
            produto["documents"][papel] = mapa
            produto["approvals"][papel] = {
                "sha256": hash_documento(caminho, raiz, mapa), "reviewer": "fixture",
                "evidence": "registro sintetico para teste do guard", "date": "2026-10-12",
            }
        (raiz / ".neural-flow.json").write_text(
            json.dumps({"product_docs": produto}), encoding="utf-8")
        return produto

    def test_aprovacao_registra_versao_revisada_sem_ativar_a_base(self) -> None:
        import tempfile
        from nf_product_docs import diagnostico

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            produto = self._base_aprovada(raiz)
            produto["enabled"] = False
            produto["approvals"].pop("prd")
            config = raiz / ".neural-flow.json"
            config.write_text(json.dumps({"product_docs": produto, "custom": True}), encoding="utf-8")

            prd = diagnostico(raiz)["documents"][0]
            self.assertEqual(prd["status"], "aguardando_revisao")
            self.assertIsNone(prd["aprovacao"])
            comando = [sys.executable, str(SCRIPTS / "nf_product_docs.py"), "--root", str(raiz),
                       "--approve", "prd", "--by", "Revisor de teste", "--evidence", "Revisao #1",
                       "--expected-sha256", prd["sha256"]]
            resultado = subprocess.run(comando, capture_output=True, text=True)
            self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
            relatorio = diagnostico(raiz)
            self.assertFalse(relatorio["enabled"])
            self.assertEqual(relatorio["documents"][0]["status"], "aprovado")
            self.assertEqual(relatorio["documents"][0]["aprovacao"]["evidence"], "Revisao #1")
            gravado = config.read_text(encoding="utf-8")
            self.assertTrue(json.loads(gravado)["custom"])
            self.assertEqual(json.loads(gravado)["product_docs"]["approvals"]["trd"],
                             produto["approvals"]["trd"])

            arquivo = raiz / prd["arquivo"]
            with arquivo.open("a", encoding="utf-8") as saida:
                saida.write("\nReferencia adicional para revisar.\n")
            resultado = subprocess.run(comando, capture_output=True, text=True)
            self.assertEqual(resultado.returncode, 1, resultado.stdout + resultado.stderr)
            self.assertIn("a versao mudou apos a revisao", resultado.stdout)
            self.assertEqual(config.read_text(encoding="utf-8"), gravado)
            prd = diagnostico(raiz)["documents"][0]
            self.assertEqual(prd["status"], "alterado_apos_aprovacao")
            self.assertIsNone(prd["aprovacao"])

    def test_product_docs_atualiza_dashboard_automaticamente(self) -> None:
        import tempfile
        from nf_product_docs import diagnostico

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            produto = self._base_aprovada(raiz)
            produto["approvals"].pop("prd")
            (raiz / ".neural-flow.json").write_text(
                json.dumps({"product_docs": produto}), encoding="utf-8"
            )
            dash = raiz / ".neural-flow" / "dashboard.html"
            self.assertFalse(dash.exists())

            prd = diagnostico(raiz)["documents"][0]
            comando = [sys.executable, str(SCRIPTS / "nf_product_docs.py"), "--root", str(raiz),
                       "--approve", "prd", "--by", "Revisor de teste", "--evidence", "Revisao #2",
                       "--expected-sha256", prd["sha256"]]
            res = subprocess.run(comando, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(dash.is_file(), "dashboard deveria ser gerado automaticamente ao aprovar")
            html_aprovado = dash.read_text(encoding="utf-8")
            self.assertIn("Revisao #2", html_aprovado)

            # Alterar o PRD e rodar diagnostico em JSON: dashboard atualiza e stdout segue JSON valido
            arquivo_prd = raiz / prd["arquivo"]
            with arquivo_prd.open("a", encoding="utf-8") as saida:
                saida.write("\nAjuste apos aprovacao.\n")
            res_diag = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_product_docs.py"), "--root", str(raiz), "--format", "json"],
                capture_output=True, text=True,
            )
            self.assertEqual(res_diag.returncode, 0, res_diag.stdout + res_diag.stderr)
            dados = json.loads(res_diag.stdout)
            self.assertEqual(dados["documents"][0]["status"], "alterado_apos_aprovacao")
            html_atualizado = dash.read_text(encoding="utf-8")
            self.assertIn("Alterado apos aprovacao", html_atualizado)

    def test_guard_sprint_exige_aprovacao_atual_e_tolera_preparacao(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            produto = self._base_aprovada(raiz)
            sprint = raiz / "docs/sprints/sprint-01.md"
            sprint.parent.mkdir(parents=True)
            texto = (CONFORME / "docs/sprints/sprint-01.md").read_text(encoding="utf-8")
            texto = texto.replace("- App/Escopo:", "- Tipo de trabalho: `implementacao`\n- App/Escopo:")
            texto = re.sub(r"^(\s*[-*]\s*\[[ xX]\]\s*\d+(?:\.\d+)*\s+.+)$",
                           r"\1 (IMP-001; REQ-001; CA-001)", texto, flags=re.MULTILINE)
            sprint.write_text(texto, encoding="utf-8")
            code, output = rodar("validate_sprint_state.py", raiz)
            self.assertEqual(code, 0, output)

            produto["approvals"].pop("prd")
            (raiz / ".neural-flow.json").write_text(json.dumps({"product_docs": produto}), encoding="utf-8")
            code, output = rodar("validate_sprint_state.py", raiz)
            self.assertEqual(code, 1, output)
            self.assertIn("S7", output)
            sprint.write_text(texto.replace("`implementacao`", "`preparacao-documental`"), encoding="utf-8")
            code, output = rodar("validate_sprint_state.py", raiz)
            self.assertEqual(code, 0, output)

            self._base_aprovada(raiz)
            prd = raiz / "docs/product/prd.md"
            prd.write_text(prd.read_text(encoding="utf-8").replace("Entrada da fixture", "Entrada alterada"), encoding="utf-8")
            sprint.write_text(texto, encoding="utf-8")
            code, output = rodar("validate_sprint_state.py", raiz)
            self.assertEqual(code, 1, output)
            self.assertIn("S7", output)

    def test_guard_spec_reprova_referencia_e_dependencia_invalidas(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            self._base_aprovada(raiz)
            code, output = rodar("validate_module_spec.py", raiz)
            self.assertEqual(code, 0, output)
            plano = raiz / "docs/product/implementation-plan.md"
            original = plano.read_text(encoding="utf-8")
            for antigo, novo in (("REQ-001", "REQ-999"), ("nenhuma", "IMP-001")):
                with self.subTest(caso=novo):
                    plano.write_text(original.replace(antigo, novo), encoding="utf-8")
                    code, output = rodar("validate_module_spec.py", raiz)
                    self.assertEqual(code, 1, output)
                    self.assertIn("P11", output)

    def test_instalacao_preserva_configuracao_existente_sem_force(self) -> None:
        import tempfile
        from nf_install import Instalacao, instalar_documentos_produto

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            config = raiz / ".neural-flow.json"
            original = '{ "custom": { "keep": true } }\n'
            config.write_text(original, encoding="utf-8")
            inst = Instalacao(raiz, dry_run=False, forcar=False)
            instalar_documentos_produto(inst, framework_existente=True)
            self.assertEqual(config.read_text(encoding="utf-8"), original)
            self.assertTrue(any("preservado" in aviso for aviso in inst.avisos))
            self.assertEqual(len(list((raiz / ".neural-flow/product-examples").glob("*.example"))), 6)

            inst = Instalacao(raiz, dry_run=False, forcar=True)
            instalar_documentos_produto(inst, framework_existente=True)
            dados = json.loads(config.read_text(encoding="utf-8"))
            self.assertEqual(dados["custom"], {"keep": True})
            self.assertFalse(dados["product_docs"]["enabled"])

    def test_instalacao_inicial_e_dry_run_usam_o_contrato_de_escrita(self) -> None:
        import tempfile
        from nf_install import Instalacao, instalar_documentos_produto

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            instalar_documentos_produto(Instalacao(raiz, True, False), False)
            self.assertFalse((raiz / ".neural-flow.json").exists())
            self.assertFalse((raiz / ".neural-flow/product-examples").exists())
            instalar_documentos_produto(Instalacao(raiz, False, False), False)
            config = raiz / ".neural-flow.json"
            antes = config.read_bytes()
            self.assertTrue(json.loads(antes)["product_docs"]["enabled"])
            instalar_documentos_produto(Instalacao(raiz, False, False), True)
            self.assertEqual(config.read_bytes(), antes)

    def _gerar(self, raiz: Path, saida: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "nf_dashboard.py"), "--root", str(raiz), "--out", str(saida)],
            capture_output=True, text=True,
        )

    def test_modelos_existem_e_sao_mostrados_quando_documentos_estao_ausentes(self) -> None:
        import tempfile
        from nf_product_docs import DOCUMENTOS, diagnostico

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            destino = raiz / ".neural-flow" / "product-examples"
            destino.mkdir(parents=True)
            for _papel, (_titulo, _descricao, modelo, _secoes) in DOCUMENTOS.items():
                origem = RAIZ / "templates" / "product-docs" / modelo
                self.assertTrue(origem.is_file(), origem)
                (destino / f"{Path(modelo).stem}.md.example").write_text(
                    origem.read_text(encoding="utf-8"), encoding="utf-8")
            relatorio = diagnostico(raiz)
            self.assertEqual(len(relatorio["documents"]), 6)
            self.assertTrue(all(d["status"] == "ausente" for d in relatorio["documents"]))
            self.assertTrue(all(d["exemplo"] for d in relatorio["documents"]))

    def test_mapeamento_customizado_detecta_lacunas_sem_mover_arquivo(self) -> None:
        import tempfile
        from nf_product_docs import diagnostico

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            arquivo = raiz / "produto.md"
            arquivo.write_text("# PRD\n\n## Visao geral\nProduto de teste.\n", encoding="utf-8")
            (raiz / ".neural-flow.json").write_text(json.dumps({
                "product_docs": {"enabled": True, "documents": {
                    "prd": {"path": "produto.md", "sections": {"Visao geral": "Visao geral"}}
                }}
            }), encoding="utf-8")
            relatorio = diagnostico(raiz)
            prd = next(d for d in relatorio["documents"] if d["id"] == "prd")
            self.assertEqual(prd["arquivo"], "produto.md")
            self.assertEqual(prd["status"], "incompleto")
            self.assertTrue(arquivo.is_file())

    def test_rastreabilidade_da_sprint_exige_referencias_existentes(self) -> None:
        import tempfile
        from nf_product_docs import validar_rastreabilidade_sprint

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            plano = raiz / "plano.md"
            plano.write_text("## Sequencia de implementacao\n\n"
                             "| 1 | IMP-001 | Tela inicial | nenhuma | REQ-001 | CA-001 |\n",
                             encoding="utf-8")
            prd = raiz / "prd.md"
            prd.write_text("# PRD\n\n| REQ-001 | Login | atual |\n| CA-001 | Login valido |\n",
                           encoding="utf-8")
            (raiz / ".neural-flow.json").write_text(json.dumps({
                "product_docs": {"enabled": True, "documents": {
                    "implementation_plan": {"path": "plano.md"}, "prd": {"path": "prd.md"}
                }}
            }), encoding="utf-8")
            sprint = ["## Checklist de Acoes", "", "- [ ] 1.1 Construir tela (IMP-001; REQ-001; CA-001)"]
            self.assertEqual(validar_rastreabilidade_sprint(sprint, raiz), [])
            sprint[-1] = "- [ ] 1.1 Construir tela (IMP-999; REQ-009; CA-999)"
            erros = validar_rastreabilidade_sprint(sprint, raiz)
            self.assertTrue(any("IMP-999" in erro for erro in erros))
            self.assertTrue(any("REQ-009" in erro for erro in erros))
            self.assertTrue(any("CA-999" in erro for erro in erros))

    def test_html_de_sprint_e_escapado(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t) / "p"
            (raiz / "docs" / "sprints").mkdir(parents=True)
            (raiz / "docs" / "sprints" / "s.md").write_text(
                "# Sprint 1: <script>alert(1)</script>\n"
                "## Snapshot Operacional\n- Status: `em andamento`\n", encoding="utf-8")
            saida = Path(t) / "dashboard.html"
            self._gerar(raiz, saida)
            texto = saida.read_text(encoding="utf-8")
            self.assertNotIn("<script>alert", texto)
            self.assertIn("&lt;script&gt;", texto)

    def test_dashboard_exibe_mapa_skills_guias_taticos_e_raio_x_projeto(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "dashboard.html"
            self._gerar(RAIZ, saida)
            texto = saida.read_text(encoding="utf-8")
            for marcador in (
                'id="skills"',
                'id="sf-fluxo"',
                'Fluxo Principal em 6 Etapas',
                '3 On-Ramps + Saude Arquitetural',
                'Smart Zone (~150k)',
                'popovertarget="ficha-skill-tdd"',
                'id="ficha-skill-tdd"',
                'id="ficha-projeto"',
                'Artefatos Nucleares de Governanca',
                'Portas de Entrada Sincronizadas',
                'Catalogo de ADRs do Projeto',
            ):
                with self.subTest(marcador=marcador):
                    self.assertIn(marcador, texto)


class TestTelemetriaDeTokens(unittest.TestCase):
    """Consumo REAL, lido dos transcripts locais — nao o declarado na sprint.

    O teste monta um transcript sintetico em vez de usar `~/.claude` do usuario:
    depender do historico real deixaria o resultado diferente em cada maquina.
    """

    def _transcript(self, base: Path, raiz_projeto: Path, registros: list[dict]) -> None:
        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import slug_do_projeto

        destino = base / slug_do_projeto(raiz_projeto)
        destino.mkdir(parents=True)
        linhas = [json.dumps(r) for r in registros]
        (destino / "sessao.jsonl").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def test_agrega_por_modelo_e_calcula_cache(self) -> None:
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import coletar_tokens

        with tempfile.TemporaryDirectory() as t:
            base, proj = Path(t) / "tr", Path(t) / "proj"
            proj.mkdir()
            agora = "2026-08-08T10:00:00.000Z"
            self._transcript(base, proj, [
                {"type": "user", "timestamp": agora, "message": {"content": "segredo"}},
                {"timestamp": agora, "sessionId": "s1", "message": {
                    "model": "claude-opus-5",
                    "usage": {"input_tokens": 1000, "output_tokens": 500,
                              "cache_creation_input_tokens": 2000,
                              "cache_read_input_tokens": 7000}}},
                {"timestamp": agora, "sessionId": "s1", "message": {
                    "model": "claude-fable-5",
                    "usage": {"input_tokens": 100, "output_tokens": 50,
                              "cache_creation_input_tokens": 0,
                              "cache_read_input_tokens": 900}}},
            ])
            tel = coletar_tokens(proj, dias=36500, base=base)

            self.assertTrue(tel.disponivel, tel.motivo)
            self.assertEqual(tel.geral.requisicoes, 2)
            self.assertEqual(tel.geral.entrada, 1100)
            self.assertEqual(tel.geral.saida, 550)
            self.assertEqual(tel.geral.cache_lido, 7900)
            # faturavel exclui leitura de cache, que custa uma fracao
            self.assertEqual(tel.geral.faturavel, 1100 + 550 + 2000)
            self.assertEqual(tel.sessoes, 1)
            self.assertEqual(set(tel.por_modelo), {"claude-opus-5", "claude-fable-5"})
            self.assertAlmostEqual(tel.geral.aproveitamento_cache, 7900 / 11000, places=3)

    def _sprint(self, raiz: Path, numero: int, inicio: str, fim: str,
                status: str = "em andamento") -> None:
        pasta = raiz / "docs" / "sprints"
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / f"sprint-0{numero}-teste.md").write_text(
            f"# Sprint {numero}: Teste\n\n"
            "## Snapshot Operacional\n\n"
            f"- App/Escopo: `teste`\n- Status: `{status}`\n"
            f"- Data de inicio: `{inicio}`\n"
            f"- Data planejada de conclusao: `{fim}`\n"
            f"- Data real de conclusao: `{fim if status == 'concluida' else 'a definir'}`\n",
            encoding="utf-8",
        )

    def test_recorte_por_sprint_filtra_o_intervalo(self) -> None:
        """Dia fora do intervalo da sprint nao entra na conta."""
        import tempfile
        from datetime import datetime, timezone

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import coletar_tokens, janela_da_sprint

        with tempfile.TemporaryDirectory() as t:
            base, proj = Path(t) / "tr", Path(t) / "proj"
            proj.mkdir()
            self._sprint(proj, 1, "2026-08-01", "2026-08-05", status="concluida")
            self._sprint(proj, 2, "2026-08-06", "2026-08-10", status="concluida")

            def req(dia: str, saida: int) -> dict:
                return {"timestamp": f"2026-08-{dia}T10:00:00.000Z", "sessionId": "s1",
                        "message": {"model": "claude-opus-5",
                                    "usage": {"input_tokens": 0, "output_tokens": saida,
                                              "cache_creation_input_tokens": 0,
                                              "cache_read_input_tokens": 0}}}

            self._transcript(base, proj, [req("03", 100), req("08", 700), req("20", 5000)])

            janela = janela_da_sprint(proj, "2")
            self.assertEqual(janela["inicio"].isoformat(), "2026-08-06")
            self.assertEqual(janela["sobrepostas"], [], "sprints sequenciais nao se sobrepoem")

            tel = coletar_tokens(
                proj, dias=36500, base=base,
                desde=datetime(2026, 8, 6, tzinfo=timezone.utc),
                ate=datetime(2026, 8, 10, 23, 59, 59, tzinfo=timezone.utc),
            )
            self.assertEqual(tel.geral.saida, 700, "vazou consumo de fora do intervalo")
            self.assertEqual(tel.geral.requisicoes, 1)

    def test_sprints_que_dividem_dia_sao_denunciadas(self) -> None:
        """O caso que obrigou a Sprint 2 a registrar limite superior.

        O recorte nao resolve dia partilhado — nao ha como repartir sem inventar
        rateio. O que ele nao pode fazer e deixar o numero com cara de exato.
        """
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import janela_da_sprint

        with tempfile.TemporaryDirectory() as t:
            proj = Path(t) / "proj"
            proj.mkdir()
            self._sprint(proj, 1, "2026-08-01", "2026-08-12", status="concluida")
            self._sprint(proj, 2, "2026-08-10", "2026-08-20", status="concluida")

            janela = janela_da_sprint(proj, "2")
            self.assertEqual(len(janela["sobrepostas"]), 1)
            self.assertIn("sprint-01", janela["sobrepostas"][0])

            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_tokens.py"), "--root", str(proj),
                 "--sprint", "2", "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            recorte = json.loads(proc.stdout)["recorte"]
            self.assertFalse(recorte["exato"], "dia partilhado foi dado como exato")

    def test_sprint_inexistente_e_erro_de_uso(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            proj = Path(t) / "proj"
            proj.mkdir()
            self._sprint(proj, 1, "2026-08-01", "2026-08-05")
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_tokens.py"), "--root", str(proj),
                 "--sprint", "9"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("disponiveis: 1", proc.stdout + proc.stderr)

    def _rollout_codex(self, base: Path, cwd: str, registros: list[dict]) -> None:
        destino = base / "2026" / "08" / "08"
        destino.mkdir(parents=True, exist_ok=True)
        cabecalho = [
            {"type": "session_meta", "timestamp": "2026-08-08T10:00:00.000Z",
             "payload": {"type": "session_meta", "session_id": "cx1", "cwd": cwd}},
            {"type": "turn_context", "timestamp": "2026-08-08T10:00:00.000Z",
             "payload": {"type": "turn_context", "cwd": cwd, "model": "gpt-5.6-terra",
                         "workspace_roots": [cwd]}},
        ]
        linhas = [json.dumps(r) for r in cabecalho + registros]
        (destino / "rollout-teste.jsonl").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    @staticmethod
    def _evento_codex(entrada: int, cache: int, saida: int) -> dict:
        return {"type": "event_msg", "timestamp": "2026-08-08T11:00:00.000Z",
                "payload": {"type": "token_count", "info": {
                    "last_token_usage": {
                        "input_tokens": entrada, "cached_input_tokens": cache,
                        "cache_write_input_tokens": 0, "output_tokens": saida,
                        "total_tokens": entrada + saida},
                    "total_token_usage": {
                        "input_tokens": entrada * 9, "cached_input_tokens": cache * 9,
                        "output_tokens": saida * 9}}}}

    def test_codex_soma_deltas_e_nao_o_acumulado(self) -> None:
        """`total_token_usage` e acumulado da sessao; `last_token_usage` e o delta.

        Somar o acumulado a cada evento inflaria o numero em ordens de grandeza —
        no rollout real desta maquina, 47 eventos multiplicariam tudo por ~47.
        """
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import Telemetria, ler_codex
        from datetime import datetime, timedelta, timezone

        with tempfile.TemporaryDirectory() as t:
            base, proj = Path(t) / "codex", Path(t) / "proj"
            proj.mkdir()
            self._rollout_codex(base, str(proj), [
                self._evento_codex(1000, 400, 200),
                self._evento_codex(500, 100, 50),
            ])
            tel = Telemetria()
            corte = datetime.now(timezone.utc) - timedelta(days=36500)
            ler_codex(proj, corte, tel, diretorio=base)

            # `cached_input_tokens` e SUBCONJUNTO de `input_tokens` na semantica
            # da OpenAI: entrada real = 1000-400 + 500-100 = 1000
            self.assertEqual(tel.geral.entrada, 1000)
            self.assertEqual(tel.geral.cache_lido, 500)
            self.assertEqual(tel.geral.saida, 250)
            self.assertEqual(tel.geral.requisicoes, 2)
            self.assertIn("codex", tel.por_provedor)
            self.assertIn("gpt-5.6-terra", tel.por_modelo)

    def test_codex_filtra_por_projeto(self) -> None:
        """O Codex organiza sessoes por data, nao por projeto. Sem filtrar pelo
        `cwd`, o numero seria de todos os projetos do usuario somados."""
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import Telemetria, ler_codex
        from datetime import datetime, timedelta, timezone

        with tempfile.TemporaryDirectory() as t:
            base = Path(t) / "codex"
            meu, alheio = Path(t) / "meu", Path(t) / "outro"
            meu.mkdir(); alheio.mkdir()
            self._rollout_codex(base, str(alheio), [self._evento_codex(9000, 0, 900)])

            tel = Telemetria()
            corte = datetime.now(timezone.utc) - timedelta(days=36500)
            ler_codex(meu, corte, tel, diretorio=base)
            self.assertEqual(tel.geral.requisicoes, 0, "contou sessao de outro projeto")
            self.assertNotIn("codex", tel.por_provedor)

            tel2 = Telemetria()
            ler_codex(alheio, corte, tel2, diretorio=base)
            self.assertEqual(tel2.geral.requisicoes, 1)

    def test_recorte_codex_funciona_sem_transcripts_do_claude(self) -> None:
        import tempfile
        from datetime import datetime, timezone
        from unittest.mock import patch

        from nf_tokens import coletar_tokens, slug_do_projeto

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            codex, claude, projeto = (raiz / nome for nome in ("codex", "claude", "projeto"))
            projeto.mkdir()
            fora = self._evento_codex(9000, 0, 900)
            fora["timestamp"] = "2026-08-09T11:00:00.000Z"
            self._rollout_codex(codex, str(projeto), [self._evento_codex(100, 0, 5), fora])
            desde = datetime(2026, 8, 8, tzinfo=timezone.utc)
            ate = datetime(2026, 8, 8, 23, 59, 59, tzinfo=timezone.utc)
            bases = [claude, claude / slug_do_projeto(projeto)]
            with patch("nf_tokens.BASE_CODEX", codex):
                for pasta in bases:
                    with self.subTest(pasta=pasta.name):
                        tel = coletar_tokens(projeto, base=claude, desde=desde, ate=ate)
                        self.assertTrue(tel.disponivel, tel.motivo)
                        self.assertEqual(tel.geral.faturavel, 105)
                        self.assertEqual(tel.geral.requisicoes, 1)
                        pasta.mkdir()
                tel = coletar_tokens(projeto, base=claude, desde=desde, ate=ate)
                self.assertEqual(tel.geral.faturavel, 105)

    def test_projeto_sem_transcript_nao_quebra(self) -> None:
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import coletar_tokens

        with tempfile.TemporaryDirectory() as t:
            tel = coletar_tokens(Path(t), dias=30, base=Path(t) / "inexistente")
            self.assertFalse(tel.disponivel)
            self.assertTrue(tel.motivo)

    def test_nao_extrai_conteudo_de_mensagem(self) -> None:
        """Garantia de privacidade: so numeros saem do transcript."""
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_tokens import coletar_tokens

        with tempfile.TemporaryDirectory() as t:
            base, proj = Path(t) / "tr", Path(t) / "proj"
            proj.mkdir()
            self._transcript(base, proj, [
                {"timestamp": "2026-08-08T10:00:00.000Z", "sessionId": "s1", "message": {
                    "model": "m", "content": "TEXTO-CONFIDENCIAL-DO-USUARIO",
                    "usage": {"input_tokens": 10, "output_tokens": 5}}},
            ])
            tel = coletar_tokens(proj, dias=36500, base=base)
            serializado = json.dumps(tel.como_dict())
            self.assertNotIn("CONFIDENCIAL", serializado)
            self.assertEqual(tel.geral.entrada, 10)


class TestDiagrama(unittest.TestCase):
    """O diagrama e gerado do mesmo registro de guards que o `nf_gate` usa.

    Assim, guard novo aparece no desenho sem ninguem lembrar de redesenhar — e o
    teste garante que a versao commitada nao ficou para tras.
    """

    SVG = RAIZ / "docs" / "img" / "arquitetura.svg"

    def test_svg_bem_formado_e_autocontido(self) -> None:
        import xml.etree.ElementTree as ET

        self.assertTrue(self.SVG.is_file(), "docs/img/arquitetura.svg nao existe")
        ET.parse(self.SVG)  # levanta se malformado
        texto = self.SVG.read_text(encoding="utf-8")
        for proibido in ("<script", "<foreignObject", "<image", "xlink:href", "@import"):
            with self.subTest(proibido=proibido):
                self.assertNotIn(proibido, texto)
        # `xmlns="http://www.w3.org/2000/svg"` e identificador de namespace, nao
        # recurso buscado — proibir a string "http" cegamente reprovaria todo SVG
        # valido. O que nao pode e URL em atributo que dispara requisicao.
        import re as _re
        self.assertIsNone(
            _re.search(r'(href|src)\s*=\s*"https?:', texto),
            "SVG referencia recurso externo",
        )

    def test_todo_guard_aparece_no_diagrama(self) -> None:
        sys.path.insert(0, str(SCRIPTS))
        from nf_gate import GUARDS

        texto = self.SVG.read_text(encoding="utf-8")
        for nome, (_s, protocolo, _o) in GUARDS.items():
            with self.subTest(guard=nome):
                self.assertIn(protocolo, texto)

    def test_diagrama_esta_atualizado(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            alvo = Path(t) / "a.svg"
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_diagrama.py"), "--out", str(alvo)],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(
                self.SVG.read_text(encoding="utf-8"),
                alvo.read_text(encoding="utf-8"),
                "docs/img/arquitetura.svg desatualizado. Regenere:\n"
                "  python3 scripts/nf_diagrama.py",
            )


class TestDemoVersionada(unittest.TestCase):
    """`docs/dashboard-demo.html` nao pode apodrecer.

    Uma demo versionada que deixa de refletir o gerador e pior que nenhuma: quem
    chega no repositorio confia nela. Este teste regenera a partir da fixture e
    compara — se alguem mudar o dashboard e esquecer de regerar, o CI reprova.

    A comparacao normaliza carimbos de tempo derivados de mtime: o git nao
    preserva mtime, entao esses valores mudam a cada clone sem que nada real
    tenha mudado.
    """

    DEMO = RAIZ / "docs" / "dashboard-demo.html"
    FIXTURE = RAIZ / "tests" / "fixtures" / "demo"
    CARIMBO = "2026-08-08 12:00"

    @property
    def ARGS(self) -> list[str]:
        # Janela enorme e transcript da fixture: sem isso a demo dependeria da
        # data de hoje (os registros sairiam da janela de 30 dias em um mes) e
        # do `~/.claude` da maquina.
        return ["--root", str(self.FIXTURE), "--name", "AgendaMed",
                "--gerado-em", self.CARIMBO,
                "--transcripts", str(self.FIXTURE / "transcripts"),
                "--dias", "36500", "--sem-tema"]

    @staticmethod
    def _normalizar(texto: str) -> str:
        return re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", "<TEMPO>", texto)

    def test_demo_esta_atualizada(self) -> None:
        import tempfile

        self.assertTrue(self.DEMO.is_file(), "docs/dashboard-demo.html nao existe")
        with tempfile.TemporaryDirectory() as t:
            saida = Path(t) / "d.html"
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_dashboard.py"), *self.ARGS,
                 "--out", str(saida)],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            atual = self._normalizar(self.DEMO.read_text(encoding="utf-8"))
            novo = self._normalizar(saida.read_text(encoding="utf-8"))
            self.assertEqual(
                atual, novo,
                "docs/dashboard-demo.html esta desatualizada. Regenere:\n"
                "  python3 scripts/nf_dashboard.py "
                + " ".join(self.ARGS).replace(str(RAIZ) + "/", "")
                + " --out docs/dashboard-demo.html",
            )

    def test_demo_exercita_as_secoes(self) -> None:
        """Uma demo com secoes vazias nao demonstra nada."""
        texto = self.DEMO.read_text(encoding="utf-8")
        for esperado in (
            "AgendaMed", "112%",            # estouro de budget visivel
            "AMBIGUOUS",                    # arestas pendentes do grafo
            "2 critical",                   # achados do smoke-gate
            "agendamento",                  # comunidades do grafo
            "Aproveitamento de cache",      # telemetria de tokens
            "pendente de revisao humana" if False else "Divergencias",
        ):
            with self.subTest(esperado=esperado):
                self.assertIn(esperado, texto)

    def test_saida_e_reproduzivel(self) -> None:
        """Sem determinismo o teste de drift acusaria mudanca a cada execucao."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            saidas = []
            for i in range(2):
                alvo = Path(t) / f"d{i}.html"
                subprocess.run(
                    [sys.executable, str(SCRIPTS / "nf_dashboard.py"), *self.ARGS,
                     "--out", str(alvo)],
                    capture_output=True, text=True, check=True,
                )
                saidas.append(self._normalizar(alvo.read_text(encoding="utf-8")))
            self.assertEqual(saidas[0], saidas[1])


class TestPortasDeAgente(unittest.TestCase):
    """Cada ferramenta de IA le um arquivo diferente na raiz.

    Instalar so `CLAUDE.md` governa exatamente um agente; o Gemini, o Copilot, o
    Cursor e o Cline entram sem diretriz nenhuma e reimplementam o que ja existe.
    O guard trava isso, e estes testes travam o guard.
    """

    GUARD = SCRIPTS / "validate_agent_entrypoints.py"
    INSTALADOR = SCRIPTS / "nf_install.py"

    def _projeto(self, tmp: Path) -> Path:
        destino = tmp / "p"
        proc = subprocess.run(
            [sys.executable, str(self.INSTALADOR), "--target", str(destino),
             "--name", "P", "--smoke-gate", "no"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return destino

    def _rodar(self, raiz: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.GUARD), "--root", str(raiz)],
            capture_output=True, text=True,
        )

    def test_instalacao_cria_porta_para_toda_ferramenta(self) -> None:
        import tempfile

        sys.path.insert(0, str(SCRIPTS))
        from nf_agentes import PORTAS, corpo

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            for porta in PORTAS:
                with self.subTest(porta=porta.caminho):
                    caminho = raiz / porta.caminho
                    self.assertTrue(caminho.is_file(), f"{porta.ferramenta} sem porta")
                    texto = caminho.read_text(encoding="utf-8")
                    self.assertIn(corpo().strip(), texto, "corpo canonico ausente")
                    self.assertIn("AGENTS.md", texto)
            self.assertEqual(self._rodar(raiz).returncode, 0)

    def test_porta_ausente_trava(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            (raiz / "GEMINI.md").unlink()
            proc = self._rodar(raiz)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("[P1]", proc.stdout)

    def test_porta_editada_a_mao_trava(self) -> None:
        """Editar a porta cria uma regra que so aquela ferramenta conhece."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            (raiz / "GEMINI.md").write_text(
                "<!-- neural-flow:entrypoint v1 -->\n# Minhas regras\n", encoding="utf-8"
            )
            proc = self._rodar(raiz)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("[P2]", proc.stdout)

    def test_indice_desatualizado_trava(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            with (raiz / "AGENTS.md").open("a", encoding="utf-8") as fh:
                fh.write("\n## 9. Deploy\n\n- Nunca fazer deploy manual: so via CI.\n")
            proc = self._rodar(raiz)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("[P5]", proc.stdout)

            subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_indice_regras.py"), "--root", str(raiz)],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(self._rodar(raiz).returncode, 0, "regerar nao resolveu")
            self.assertIn(
                "deploy manual",
                (raiz / ".neural-flow" / "indice-regras.md").read_text(encoding="utf-8"),
                "a regra nova nao entrou no indice",
            )

    def test_regerador_toca_so_as_portas(self) -> None:
        """`--escrever` conserta a porta sem passar por cima do trabalho do time.

        A alternativa que o guard sugeria antes (`nf_install --force`) sobrescreve
        `AGENTS.md` e `MEMORY.md` junto — conserto que apaga o conteudo preenchido
        a mao e pior que o defeito.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            marca_do_time = "\n\n## Mapa de capacidades do time\n\n- Use o repositorio X.\n"
            with (raiz / "AGENTS.md").open("a", encoding="utf-8") as fh:
                fh.write(marca_do_time)
            (raiz / "GEMINI.md").write_text("# lixo\n", encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_agentes.py"), "--root", str(raiz),
                 "--escrever"],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn(
                marca_do_time.strip(),
                (raiz / "AGENTS.md").read_text(encoding="utf-8"),
                "o regerador passou por cima do AGENTS.md do time",
            )
            self.assertIn("AGENTS.md", (raiz / "GEMINI.md").read_text(encoding="utf-8"))

            # Idempotente: segunda passada nao reescreve nada.
            de_novo = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_agentes.py"), "--root", str(raiz),
                 "--escrever"],
                capture_output=True, text=True,
            )
            self.assertIn("0 atualizada(s)", de_novo.stdout)

    def test_reinstalar_libera_o_indice_de_gitignore_antigo(self) -> None:
        """Projeto instalado por versao anterior ignorava `.neural-flow/` inteiro.

        Sem o conserto, o indice nunca chega ao CI nem a maquina de outra pessoa —
        e o guard P5 reprova justamente onde ninguem consegue regerar.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            destino.mkdir()
            subprocess.run(["git", "init", "-q", str(destino)], check=True,
                           capture_output=True)
            (destino / ".gitignore").write_text(
                "# Neural-Flow\n__pycache__/\naudit-report.md\n.neural-flow/*\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(self.INSTALADOR), "--target", str(destino),
                 "--name", "P", "--smoke-gate", "no"],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = (destino / ".gitignore").read_text(encoding="utf-8")
            self.assertIn("!.neural-flow/indice-regras.md", texto)
            checado = subprocess.run(
                ["git", "check-ignore", ".neural-flow/indice-regras.md"],
                cwd=destino, capture_output=True, text=True,
            )
            self.assertNotEqual(checado.returncode, 0, "o indice continua ignorado")

    def test_indice_nao_executa_nf_gate_homonimo_do_projeto(self) -> None:
        """Projeto brownfield pode ter `scripts/nf_gate.py` proprio.

        Ler o registro de guards com `import_module` executaria o modulo do
        projeto — codigo de terceiro rodando dentro de um guard, no pre-commit.
        A assinatura decide qual arquivo pode ser carregado.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t) / "p"
            (raiz / "scripts").mkdir(parents=True)
            bomba = raiz / "scripts" / "nf_gate.py"
            bomba.write_text(
                "raise SystemExit('o nf_gate do projeto foi executado')\n", encoding="utf-8"
            )
            (raiz / "AGENTS.md").write_text(
                "# AGENTS\n\n## Regras\n\n- Nunca commitar sem autorizacao explicita.\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_indice_regras.py"), "--root", str(raiz)],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn("foi executado", proc.stdout + proc.stderr)
            import json as _json

            dados = _json.loads(
                (raiz / ".neural-flow" / "indice-regras.json").read_text(encoding="utf-8")
            )
            self.assertTrue(dados["guards"], "caiu para lista vazia em vez do nosso registro")
            self.assertIn("agentes", [g["guard"] for g in dados["guards"]])

    def test_projeto_sem_governanca_nao_e_cobrado(self) -> None:
        """Sem `AGENTS.md` nao ha fonte de verdade para apontar — nada a validar."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            vazio = Path(t) / "vazio"
            vazio.mkdir()
            proc = self._rodar(vazio)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_instrucoes_do_projeto_nao_sao_apagadas(self) -> None:
        """Brownfield com `GEMINI.md` proprio: anexar, nunca sobrescrever."""
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            destino = Path(t) / "p"
            destino.mkdir()
            (destino / "GEMINI.md").write_text(
                "# Regras do time\n\nNao mexer no diretorio legacy/.\n", encoding="utf-8"
            )
            proc = subprocess.run(
                [sys.executable, str(self.INSTALADOR), "--target", str(destino),
                 "--name", "P", "--smoke-gate", "no"],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            texto = (destino / "GEMINI.md").read_text(encoding="utf-8")
            self.assertIn("legacy/", texto, "instrucao do time foi apagada")
            self.assertIn("AGENTS.md", texto, "diretrizes nao foram anexadas")
            self.assertEqual(self._rodar(destino).returncode, 0)

    def test_skill_ausente_ou_com_invocacao_bloqueada_trava(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            alvo = raiz / ".agents" / "skills" / "tdd" / "SKILL.md"
            original = alvo.read_text(encoding="utf-8")

            # Caso 1: skill com disable-model-invocation: true trava P6
            alvo.write_text(
                "---\nname: tdd\ndisable-model-invocation: true\n---\n" + original,
                encoding="utf-8",
            )
            proc = self._rodar(raiz)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("[P6]", proc.stdout)

            # Caso 2: skill ausente trava P6
            alvo.unlink()
            proc = self._rodar(raiz)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("[P6]", proc.stdout)

            # Regerar restaura a skill e volta a passar
            subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_agentes.py"), "--root", str(raiz),
                 "--escrever"],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(self._rodar(raiz).returncode, 0)


class TestValidadorDoProjeto(unittest.TestCase):
    """Colisao de nome com validador que o projeto ja tinha.

    Reportado em campo: um projeto brownfield tinha `scripts/validate_module_spec.py`
    com interface propria (`--module NN`). O instalador nao sobrescreveu — correto —
    mas o gate chamou aquele arquivo com os NOSSOS argumentos, e o usuario viu
    "the following arguments are required: --module" como se fosse defeito do
    framework. Duas decisoes individualmente certas que juntas quebram.
    """

    ALHEIO = (
        "#!/usr/bin/env python3\n"
        "import argparse, sys\n"
        "ap = argparse.ArgumentParser()\n"
        "ap.add_argument('--module', required=True)\n"
        "a = ap.parse_args()\n"
        "print('modulo', a.module, 'ok')\n"
    )

    def _projeto(self, tmp: Path, falha: bool = False) -> Path:
        raiz = tmp / "p"
        (raiz / "scripts").mkdir(parents=True)
        (raiz / "docs" / "modulos" / "modulo-01-x").mkdir(parents=True)
        corpo = self.ALHEIO + ("sys.exit(1)\n" if falha else "")
        (raiz / "scripts" / "validate_module_spec.py").write_text(corpo, encoding="utf-8")
        import shutil
        for nome in ("nf_gate.py", "nf_guards.py"):
            shutil.copy(SCRIPTS / nome, raiz / "scripts" / nome)
        return raiz

    def _gate(self, raiz: Path, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(raiz / "scripts" / "nf_gate.py"), "spec",
             "--root", str(raiz), *extra],
            capture_output=True, text=True,
        )

    def test_nao_executa_script_alheio_e_explica(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            proc = self._gate(raiz)
            saida = proc.stdout + proc.stderr
            # Nunca o erro de uso do argparse alheio.
            self.assertNotIn("required: --module", saida)
            self.assertIn("e do projeto, nao do framework", saida)
            self.assertIn(".neural-flow.json", saida)
            # Nao reprova o projeto por causa de uma ferramenta que nao e nossa.
            self.assertEqual(proc.returncode, 0, saida)

    def test_comando_configurado_roda_por_modulo(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t))
            (raiz / ".neural-flow.json").write_text(json.dumps({"guards": {"spec": {
                "comando": ["python3", "scripts/validate_module_spec.py",
                            "--module", "{modulo}"],
                "por_modulo": "docs/modulos/modulo-*"}}}), encoding="utf-8")
            proc = self._gate(raiz)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("modulo 01", proc.stdout)

    def test_reprovacao_do_validador_do_projeto_reprova_o_gate(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = self._projeto(Path(t), falha=True)
            (raiz / ".neural-flow.json").write_text(json.dumps({"guards": {"spec": {
                "comando": ["python3", "scripts/validate_module_spec.py",
                            "--module", "{modulo}"],
                "por_modulo": "docs/modulos/modulo-*"}}}), encoding="utf-8")
            proc = self._gate(raiz)
            self.assertEqual(proc.returncode, 1, proc.stdout)

    def test_instalador_nao_sobrescreve_e_instala_ao_lado(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t) / "p"
            (raiz / "scripts").mkdir(parents=True)
            original = self.ALHEIO
            alvo = raiz / "scripts" / "validate_module_spec.py"
            alvo.write_text(original, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "nf_install.py"), "--target", str(raiz),
                 "--smoke-gate", "no"],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(alvo.read_text(encoding="utf-8"), original,
                             "sobrescreveu o validador do projeto")
            self.assertTrue((raiz / "scripts" / "nf_validate_module_spec.py").is_file(),
                            "nao instalou o nosso ao lado")
            self.assertIn("ja existe e nao e do framework", proc.stdout)

    def test_scripts_executados_pelo_gate_carregam_a_assinatura(self) -> None:
        """Todo script orquestrado pelo gate declara a assinatura de origem."""
        sys.path.insert(0, str(SCRIPTS))
        from nf_gate import GUARDS as REGISTRO

        alvos = {script for script, _p, _o in REGISTRO.values()} | {
            "nf_gate.py", "nf_guards.py", "nf_install.py"}
        for nome in sorted(alvos):
            caminho = SCRIPTS / nome
            with self.subTest(script=nome):
                self.assertTrue(caminho.is_file(), f"{nome} nao existe")
                self.assertIn("NF_GUARD_ASSINATURA",
                              caminho.read_text(encoding="utf-8"),
                              "sem assinatura, o gate nao distingue do script do projeto")


class TestHelpers(unittest.TestCase):
    """nf_guards e usado por todos os guards — regressao aqui contamina tudo."""

    def test_numero(self) -> None:
        from nf_guards import numero

        casos = {
            "250k": 250_000, "1.2M": 1_200_000, "250.000": 250_000,
            "1,5": 1.5, "1.234,56": 1234.56, "300000 tokens": 300_000,
            "2M": 2_000_000, "abc": None, "": None,
        }
        for entrada, esperado in casos.items():
            with self.subTest(entrada=entrada):
                obtido = numero(entrada)
                if esperado is None:
                    self.assertIsNone(obtido)
                else:
                    self.assertAlmostEqual(obtido, esperado, places=2)

    def test_eh_placeholder(self) -> None:
        from nf_guards import eh_placeholder

        for vazio in ("a preencher", "YYYY-MM-DD", "<algo>", "", "   ", "TODO"):
            self.assertTrue(eh_placeholder(vazio), f"{vazio!r} deveria ser placeholder")
        for cheio in ("A1", "nenhum", "2026-08-08", "500k", "em andamento"):
            self.assertFalse(eh_placeholder(cheio), f"{cheio!r} nao e placeholder")

    def test_sem_acento(self) -> None:
        from nf_guards import sem_acento

        self.assertEqual(sem_acento("Confiança"), "Confianca")
        self.assertEqual(sem_acento("execuções válidas"), "execucoes validas")

    def test_secao_e_campos(self) -> None:
        from nf_guards import campos, secao

        linhas = [
            "# Doc", "## Snapshot", "- Status: `em andamento`",
            "- **Nivel de autonomia:** A1", "## Outra", "- Status: `errado`",
        ]
        faixa = secao(linhas, "Snapshot")
        self.assertIsNotNone(faixa)
        dados = campos(linhas, *faixa)
        self.assertEqual(dados["status"], "`em andamento`")
        self.assertEqual(dados["nivel de autonomia"], "A1")
        self.assertNotIn("errado", dados.get("status", ""))


class TestOrquestrador(unittest.TestCase):
    def test_nf_gate_agrega_falhas(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "nf_gate.py"), "--root", str(VIOLADOR), "--quiet"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("nf_gate: FAIL", proc.stdout)

    def test_nf_gate_passa_no_conforme(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "nf_gate.py"), "--root", str(CONFORME), "--quiet"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("nf_gate: PASS", proc.stdout)

    def test_guard_desconhecido_e_erro_de_uso(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "nf_gate.py"), "inexistente"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 2)

    def test_nf_gate_informa_guards_inativos(self) -> None:
        import contextlib
        import io
        import tempfile
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            import nf_gate

            saida = io.StringIO()
            with patch.object(sys, "argv", ["nf_gate.py", "--root", tmp, "--quiet"]), \
                 patch.object(nf_gate, "resolver", return_value=(None, False)), \
                 contextlib.redirect_stdout(saida):
                codigo = nf_gate.main()
            self.assertEqual(codigo, 0, saida.getvalue())
            self.assertIn("0 guard(s) conforme", saida.getvalue())
            self.assertIn("inativo(s)", saida.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
