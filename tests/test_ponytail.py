import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]


class TestInstalacaoPonytail(unittest.TestCase):
    def setUp(self) -> None:
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        base = Path(pasta.name)
        codex = base / "codex"
        codex.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$NF_TESTE_COMANDOS"\n'
                         'exit "${NF_TESTE_CODEX_SAIDA:-0}"\n', encoding="utf-8")
        codex.chmod(0o755)
        self.registro = base / "comandos"
        self.ambiente = dict(os.environ, PATH=f"{base}{os.pathsep}{os.defpath}",
                             HOME=str(base), XDG_CONFIG_HOME=str(base / "config"),
                             CODEX_HOME=str(base / "perfil-codex"),
                             NF_TESTE_COMANDOS=str(self.registro))
        self.projeto = base / "projeto"

    def instalar(self, *args: str) -> str:
        comando = [sys.executable, str(RAIZ / "scripts/nf_install.py"),
                   "--target", str(self.projeto), "--mode", "brownfield", "--smoke-gate", "no"]
        resultado = subprocess.run(comando + list(args), env=self.ambiente, stdin=subprocess.DEVNULL,
                                   capture_output=True, text=True, timeout=30)
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
        return resultado.stdout

    def test_instalacao_com_consentimento_executa_os_dois_comandos(self) -> None:
        saida = self.instalar("--ponytail", "yes")
        self.assertEqual(self.registro.read_text(encoding="utf-8").splitlines(), [
            "plugin marketplace add DietrichGebert/ponytail", "plugin add ponytail@ponytail",
        ])
        self.assertIn("/hooks", saida)
        self.assertTrue((self.projeto / ".neural-flow/dashboard.html").is_file())

    def test_rede_indisponivel_preserva_a_instalacao_principal(self) -> None:
        self.ambiente["NF_TESTE_CODEX_SAIDA"] = "1"
        saida = self.instalar("--ponytail", "yes")
        self.assertEqual(self.registro.read_text(encoding="utf-8").splitlines(), [
            "plugin marketplace add DietrichGebert/ponytail",
        ])
        self.assertIn("Ponytail nao instalado", saida)
        self.assertTrue((self.projeto / ".neural-flow/dashboard.html").is_file())

    def test_dry_run_recusa_e_auto_sem_terminal_pulam_o_plugin(self) -> None:
        self.projeto.mkdir()
        for args in (("--dry-run", "--ponytail", "yes"), ("--ponytail", "no"), ()):
            with self.subTest(args=args):
                self.instalar(*args)
                self.assertFalse(self.registro.exists())

    def test_default_ativa_nos_agentes_do_projeto_sem_executar_codex(self) -> None:
        self.instalar("--ponytail", "no")
        agentes = self.projeto / "AGENTS.md"
        original = agentes.read_bytes() + b"\n## Instrucao do projeto\n\nUsar os nomes do dominio.\n"
        agentes.write_bytes(original)
        self.assertFalse((self.projeto / ".agents/skills/ponytail").exists())
        self.instalar()
        self.instalar()
        self.assertFalse(self.registro.exists())
        self.assertTrue(agentes.read_bytes().startswith(original))
        self.assertEqual(agentes.read_text().count("<!-- neural-flow:ponytail -->"), 1)
        self.assertEqual((self.projeto / "CLAUDE.md").read_text().count("@AGENTS.md"), 1)
        for rel in ("CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md", ".cursor/rules/neural-flow.mdc"):
            self.assertIn("AGENTS.md", (self.projeto / rel).read_text())
        for pasta in (".agents", ".claude"):
            for nome in ("SKILL.md", "AGENTS.md", "LICENSE", "ORIGEM.md"):
                self.assertTrue((self.projeto / f"{pasta}/skills/ponytail/{nome}").is_file())

        (self.projeto / ".agents/skills/ponytail/AGENTS.md").unlink()
        r = subprocess.run([sys.executable, str(self.projeto / "scripts/nf_gate.py"),
                            "agentes", "--root", str(self.projeto)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("[P7]", r.stdout)


class TestAtividadeNoDashboard(unittest.TestCase):
    def test_periodos_recortam_uso_da_mesma_sessao_e_board_so_aparece_quando_existe(self) -> None:
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            projeto = base / "projeto"
            projeto.mkdir()
            perfil_codex = base / "perfil-codex"
            sessoes = perfil_codex / "sessions"
            sessoes.mkdir(parents=True)
            momento = datetime.now(timezone.utc)
            sessao = {"type": "session_meta", "payload": {"id": "ficcao", "cwd": str(projeto)}}
            eventos = [sessao]
            for dias, tokens, duracao in ((14, 600, 55_000), (2, 321, 75_000)):
                carimbo = (momento - timedelta(days=dias)).isoformat()
                eventos.append({"timestamp": carimbo,
                                "payload": {"type": "token_count", "info": {
                                    "last_token_usage": {"input_tokens": tokens}}}})
                turno = {"type": "event_msg", "timestamp": carimbo, "payload": {
                    "type": "task_complete", "turn_id": str(dias), "duration_ms": duracao}}
                eventos.extend([turno, turno])
            eventos.extend([{"type": "turn_context", "payload": {"cwd": str(base / "outro")}},
                            {"timestamp": momento.isoformat(), "payload": eventos[1]["payload"]},
                            {"type": "event_msg", "timestamp": momento.isoformat(), "payload": {
                                "type": "task_complete", "turn_id": "externo", "duration_ms": 999_000}}])
            (sessoes / "rollout-ficticio.jsonl").write_text(
                "\n".join(json.dumps(evento) for evento in eventos), encoding="utf-8")
            aborto = {"type": "event_msg", "timestamp": momento.isoformat(), "payload": {
                "type": "turn_aborted", "turn_id": "interrompido", "duration_ms": 4000}}
            (sessoes / "rollout-abortado.jsonl").write_text("\n".join(json.dumps(evento) for evento in (
                {"type": "session_meta", "payload": {"id": "interrompida", "cwd": str(projeto)}}, aborto,
            )), encoding="utf-8")
            config = base / "config local"
            ambiente = dict(os.environ, HOME=str(base), XDG_CONFIG_HOME=str(config), CODEX_HOME=str(perfil_codex))
            comando = [sys.executable, str(RAIZ / "scripts/nf_dashboard.py"), "--root", str(projeto),
                       "--sem-tema"]
            painel = projeto / ".neural-flow/dashboard.html"

            subprocess.run(comando + ["--dias", "1"], env=ambiente, capture_output=True, check=True)
            pagina = painel.read_text(encoding="utf-8")
            self.assertNotIn("Abrir Board do Ponytail</a>", pagina)
            self.assertIn("<code>interrompida</code>", pagina)
            self.assertIn('<td class="num">sem registro</td><td>4 s</td>', pagina)
            self.assertIn("Sem consumo de tokens registrado neste periodo.", pagina)
            board = config / "ponytail/band/board.html"
            board.parent.mkdir(parents=True)
            board.write_text("<p>conteudo local de todos os projetos</p>", encoding="utf-8")
            subprocess.run(comando + ["--dias", "90"], env=ambiente, capture_output=True, check=True)
            pagina = painel.read_text(encoding="utf-8")

            for dias, total, tempo in ((7, 321, "1 min 15 s"), (30, 921, "2 min 10 s"), (90, 921, "2 min 10 s")):
                with self.subTest(dias=dias):
                    periodo = pagina.split(f'data-activity-window="{dias}"', 1)[1].split("</section>", 1)[0]
                    self.assertIn(f'<td class="num">{total}</td>', periodo)
                    self.assertIn("<td>Codex</td>", periodo)
                    self.assertIn("<code>ficcao</code>", periodo)
                    self.assertIn(f'<td>{tempo}</td>', periodo)
                    self.assertIn("<td>sem registro</td>", periodo)
            self.assertIn(f'href="{board.as_uri()}"', pagina)
            self.assertNotIn("conteudo local de todos os projetos", pagina)

            exportado = base / "exportado.html"
            subprocess.run(comando + ["--out", str(exportado)], env=ambiente, capture_output=True, check=True)
            self.assertNotIn("Abrir Board do Ponytail</a>", exportado.read_text(encoding="utf-8"))
