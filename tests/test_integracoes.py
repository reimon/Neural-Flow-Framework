import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
SPRINT = "docs/sprints/sprint-02.md"
POLITICA = "docs/integracoes-neural-flow.json"


class IntegracoesObrigatorias(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)

    def gravar(self, nome, conteudo):
        arquivo = self.raiz / nome
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8")

    def rodar(self, script, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / script), "--root", str(self.raiz), *args],
                              text=True, capture_output=True, timeout=20)

    def sprint(self, status="concluida", **decisoes):
        self.gravar(POLITICA, '{"primeira_sprint": 2}')
        etapas = dict.fromkeys(("interface", "arquitetura", "pesquisa", "revisao-pr"),
                               "nao se aplica - manutencao documental de comandos locais")
        etapas.update(decisoes)
        campos = "\n".join(f"- {chave}: `{valor}`" for chave, valor in etapas.items())
        self.gravar(SPRINT, f"# Sprint 2\n\n## Snapshot Operacional\n\n- Status: `{status}`\n\n"
                           f"## Integracoes obrigatorias\n\n{campos}\n")

    def gate(self, *args):
        return self.rodar("nf_gate.py", "integracoes", *args)

    def registrar(self, etapa, alvo, relatorio, *args):
        r = self.rodar("nf_integracoes.py", "registrar", etapa, "--sprint", SPRINT,
                       "--alvo", alvo, "--relatorio", relatorio, *args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout.strip()

    def relatorio(self, nome, ferramenta, alvo, revisao=""):
        campos = f"- Ferramenta: `{ferramenta}`\n- Alvo: `{alvo}`\n"
        if revisao:
            campos += f"- Revisao: `{revisao}`\n"
        self.gravar(nome, f"## Execucao\n\n{campos}\n## Resultado\n\nAchado ficticio conferido na revisao.")

    def test_fechamento_exige_aplicabilidade_recibo_e_alvo_atual(self):
        self.sprint(interface="a definir")
        self.assertIn("[I2]", self.gate().stdout)
        self.sprint(interface="exigida")
        falha = self.gate()
        self.assertEqual(falha.returncode, 1, falha.stdout)
        self.assertIn("recibo ausente", falha.stdout)
        self.gravar("tela.html", "<h1>Tela de teste</h1>")
        self.relatorio("resultado.md", "unslop", "tela.html")
        self.registrar("interface", "tela.html", "resultado.md")
        self.assertEqual(self.gate().returncode, 0)
        self.gravar("tela.html", "<p>Tela mudou</p>")
        self.assertIn("recibo divergente", self.gate("--sprint", SPRINT, "--etapa", "interface").stdout)
        self.assertEqual(self.gate().returncode, 0, "a proxima sprint pode editar um alvo historico")

    def test_revisao_de_pr_valida_o_sha_enquanto_sprint_esta_em_andamento(self):
        self.sprint(status="em andamento", **{"revisao-pr": "exigida"})
        args = ("--sprint", SPRINT, "--etapa", "revisao-pr", "--revisao")
        self.assertEqual(self.gate().returncode, 0)
        self.assertEqual(self.gate(*args, "a" * 40).returncode, 1)
        url = "https://github.com/exemplo/repo/pull/2"
        self.relatorio("pr.md", "code-review@claude-plugins-official", url, "a" * 40)
        self.registrar("revisao-pr", url, "pr.md", "--revisao", "a" * 40)
        self.assertEqual(self.gate(*args, "a" * 40).returncode, 0)
        self.assertIn("HEAD atual", self.gate(*args, "b" * 40).stdout)
        pr = self.raiz / "pr.md"
        pr.write_text(pr.read_text() + "\nRelatorio modificado apos a revisao.")
        self.assertIn("recibo divergente", self.gate(*args, "a" * 40).stdout)

    def test_pesquisa_precisa_de_saida_publica_vinculada_a_url(self):
        self.sprint(pesquisa="exigida")
        url = "https://example.com/"
        relatorio = {"ok": True, "channel": "web", "action": "read", "backend": "jina",
                     "items": [{"url": url, "text": "Fonte publica ficticia."}]}
        self.gravar("alcance.json", json.dumps(relatorio))
        self.registrar("pesquisa", url, "alcance.json")
        self.assertEqual(self.gate().returncode, 0)
        relatorio["items"][0]["url"] = "https://example.org/"
        self.gravar("alcance.json", json.dumps(relatorio))
        self.assertIn("URL alvo", self.gate().stdout)
        falha = self.rodar("nf_integracoes.py", "ler-publico", "https://127.0.0.1/")
        self.assertEqual(falha.returncode, 1)
        self.assertIn("publica", falha.stderr)

    def test_sprints_anteriores_e_projeto_sem_politica(self):
        self.gravar("docs/sprints/sprint-01.md", "## Snapshot Operacional\n\n- Status: `concluida`\n")
        self.assertIn("sem artefato", self.gate().stdout)
        self.gravar(POLITICA, '{"primeira_sprint": 2}')
        self.assertEqual(self.gate().returncode, 0)
        self.gravar(POLITICA, '{"primeira_sprint": false}')
        self.assertIn("[I1]", self.gate().stdout)

    def test_instalacao_configura_politica_sem_baixar_as_ferramentas(self):
        projeto = self.raiz / "projeto"
        env = dict(os.environ, HOME=str(self.raiz), CODEX_HOME=str(self.raiz / "codex"))
        r = subprocess.run([sys.executable, str(SCRIPTS / "nf_install.py"), "--target", str(projeto),
                            "--mode", "brownfield", "--smoke-gate", "no", "--ponytail", "no"],
                           capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads((projeto / POLITICA).read_text()), {"primeira_sprint": 1})
        self.assertTrue((projeto / "scripts/nf_integracoes.py").is_file())
        self.assertTrue((projeto / "docs/protocols/integracoes-obrigatorias.md").is_file())
        self.assertFalse((projeto / ".neural-flow/agent-reach").exists())

    def test_guard_nao_aceita_validador_ausente_nem_importa_helper_homonimo(self):
        for nome in ("nf_gate.py", "nf_guards.py"):
            self.gravar(f"scripts/{nome}", (SCRIPTS / nome).read_text())
        self.sprint()
        comando = [sys.executable, str(self.raiz / "scripts/nf_gate.py"), "integracoes", "--root", str(self.raiz)]
        proc = subprocess.run(comando, capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.gravar("scripts/validate_integracoes.py", (SCRIPTS / "validate_integracoes.py").read_text())
        self.gravar("scripts/nf_nf_integracoes.py", (SCRIPTS / "nf_integracoes.py").read_text())
        self.gravar("scripts/nf_integracoes.py", "raise RuntimeError('homonimo provido pelo projeto')")
        proc = subprocess.run(comando, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_pesquisa_rejeita_perfil_apontando_para_fora(self):
        base = self.raiz / ".neural-flow/agent-reach"
        base.mkdir(parents=True)
        (base / "home").symlink_to(self.raiz, target_is_directory=True)
        r = self.rodar("nf_integracoes.py", "ler-publico", "https://example.com/")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("dentro do projeto", r.stderr)
