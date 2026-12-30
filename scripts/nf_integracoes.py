#!/usr/bin/env python3
"""Prepara ferramentas por etapa e registra a evidencia para o gate offline."""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from nf_guards import campos, eh_placeholder, ler, secao

NF_GUARD_ASSINATURA = "neural-flow-framework"
POLITICA = Path("docs/integracoes-neural-flow.json")
GUIA = Path("docs/protocols/integracoes-obrigatorias.md")
ETAPAS = {
    "interface": "unslop",
    "arquitetura": "egm@egm",
    "pesquisa": "agent-reach",
    "revisao-pr": "code-review@claude-plugins-official",
}
UNSLOP_REPO = "heydamir/unslop"
UNSLOP_REF = "620163eedb3529d9cd23a3994ed8d287d06f760d"
EGM_REPO = "google/elephant-goldfish-model"
ANTHROPIC_REPO = "anthropics/claude-plugins-official"
REACH_PACOTE = (
    "https://github.com/Panniantong/Agent-Reach/releases/download/v1.6.1/"
    "agent_reach-1.6.1-py3-none-any.whl"
    "#sha256=6a1085cae53118c5f1271ab24041e55ec17c509932612b919208f04d10183acb"
)


def numero_sprint(caminho: Path) -> int | None:
    encontrado = re.fullmatch(r"sprint-(\d+)(?:-.+)?\.md", caminho.name)
    return int(encontrado[1]) if encontrado else None


def caminho_no_projeto(raiz: Path, relativo: str | Path) -> Path:
    caminho = Path(relativo)
    if caminho.is_absolute() or not (raiz / caminho).resolve().is_relative_to(raiz):
        raise ValueError(f"caminho deve ficar dentro do projeto: {relativo}")
    return raiz / caminho


def sprint_no_projeto(raiz: Path, relativo: str | Path) -> Path:
    caminho = caminho_no_projeto(raiz, relativo)
    if caminho.parent != raiz / "docs" / "sprints" or not numero_sprint(caminho) or not caminho.is_file():
        raise ValueError("informe uma sprint existente em docs/sprints/sprint-NN-*.md")
    return caminho


def caminho_recibo(raiz: Path, sprint: Path, etapa: str) -> Path:
    relativo = Path("docs/evidencias/integracoes") / sprint.stem / f"{etapa}.json"
    return caminho_no_projeto(raiz, relativo)


def url_publica(valor: str) -> str:
    url = urlsplit(valor)
    host = url.hostname or ""
    if url.scheme != "https" or url.username or url.password or "." not in host or url.query:
        raise ValueError("informe uma URL HTTPS publica, sem credenciais ou query")
    try:
        endereco = ipaddress.ip_address(host)
    except ValueError:
        if host.rstrip(".").endswith((".localhost", ".local", ".internal")):
            raise ValueError("informe uma URL HTTPS publica") from None
    else:
        if not endereco.is_global:
            raise ValueError("informe uma URL HTTPS publica")
    return valor


def imprimir_digital(caminho: Path) -> str:
    digest = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for parte in iter(lambda: arquivo.read(65536), b""):
            digest.update(parte)
    return digest.hexdigest()


def construir_recibo(raiz: Path, sprint: Path, etapa: str, alvo: str, relatorio: str,
                     revisao: str = "", *, sha256_historico: str | None = None) -> dict:
    rel = caminho_no_projeto(raiz, relatorio)
    if not rel.is_file() or rel.resolve() in {sprint.resolve(), caminho_recibo(raiz, sprint, etapa).resolve()}:
        raise ValueError("informe o relatorio real da ferramenta em um arquivo separado no projeto")

    if etapa == "pesquisa":
        url_publica(alvo)
        dados = json.loads(rel.read_text(encoding="utf-8"))
        if not isinstance(dados, dict) or dados.get("ok") is not True or dados.get("action") != "read":
            raise ValueError("o relatorio de pesquisa deve ser a saida JSON bem-sucedida do Agent Reach")
        itens = dados.get("items")
        if dados.get("channel") != "web" or dados.get("backend") != "jina" or not isinstance(itens, list) or not any(
            isinstance(item, dict) and item.get("url") == alvo and item.get("text")
            for item in itens
        ):
            raise ValueError("a saida do Agent Reach deve mostrar a leitura publica da URL alvo")
    else:
        linhas = ler(rel) or []
        execucao = campos(linhas, *(secao(linhas, "Execucao") or (0, 0)))
        esperado = {"ferramenta": ETAPAS[etapa], "alvo": alvo}
        if etapa == "revisao-pr":
            esperado["revisao"] = revisao
        if any(execucao.get(chave, "").strip("`") != valor for chave, valor in esperado.items()):
            raise ValueError("a secao Execucao do relatorio deve identificar ferramenta, alvo e SHA do PR")
        faixa = secao(linhas, "Resultado")
        if faixa is None or all(eh_placeholder(linha) for linha in linhas[faixa[0]:faixa[1]]):
            raise ValueError("o relatorio deve conter a secao Resultado preenchida com a saida da ferramenta")

    registro = {"versao": 1, "sprint": sprint.relative_to(raiz).as_posix(),
                "ferramenta": ETAPAS[etapa], "alvo": alvo,
                "relatorio": rel.relative_to(raiz).as_posix(), "sha256_relatorio": imprimir_digital(rel)}
    if etapa in {"interface", "arquitetura"}:
        if sha256_historico is None:
            arquivo = caminho_no_projeto(raiz, alvo)
            if ".." in Path(alvo).parts or not arquivo.is_file() or arquivo.resolve() == rel.resolve():
                raise ValueError("informe um arquivo-alvo distinto do relatorio")
            registro["sha256_alvo"] = imprimir_digital(arquivo)
        else:
            if (Path(alvo).is_absolute() or ".." in Path(alvo).parts or not Path(alvo).name
                    or not re.fullmatch(r"[a-f0-9]{64}", sha256_historico)):
                raise ValueError("alvo ou hash historico invalido")
            registro["sha256_alvo"] = sha256_historico
    elif etapa == "revisao-pr":
        url = urlsplit(url_publica(alvo))
        if not re.fullmatch(r"/[^/]+/[^/]+/pull/\d+/?", url.path) or not re.fullmatch(r"[a-f0-9]{40}", revisao):
            raise ValueError("informe a URL do PR e --revisao com o SHA de 40 caracteres efetivamente revisado")
        registro["revisao"] = revisao
    return registro


def registrar(raiz: Path, args) -> None:
    sprint = sprint_no_projeto(raiz, args.sprint)
    recibo = caminho_recibo(raiz, sprint, args.etapa)
    dados = construir_recibo(raiz, sprint, args.etapa, args.alvo, args.relatorio, args.revisao)
    recibo.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=recibo.parent, delete=False) as arq:
        temporario = Path(arq.name)
        try:
            json.dump(dados, arq, ensure_ascii=False, indent=2)
            arq.write("\n")
            arq.close()
            temporario.replace(recibo)
        finally:
            temporario.unlink(missing_ok=True)
    print(recibo.relative_to(raiz))


def executar(args: list[str], raiz: Path, *, env: dict | None = None) -> str:
    programa = shutil.which(args[0]) if not Path(args[0]).is_absolute() else args[0]
    if not programa:
        raise ValueError(f"{args[0]} nao encontrado no PATH")
    resultado = subprocess.run([programa, *args[1:]], cwd=raiz, env=env, stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, timeout=120)
    if resultado.returncode:
        raise ValueError(f"{Path(programa).name} {args[1]} falhou (exit {resultado.returncode})")
    return resultado.stdout


def instalar_unslop(raiz: Path) -> None:
    alvos = [caminho_no_projeto(raiz, Path(d) / "skills/unslop") for d in (".agents", ".claude")]
    pendentes = []
    for destino in alvos:
        if not destino.exists():
            pendentes.append(destino)
            continue
        origem = destino / "ORIGEM.md"
        if not (destino / "SKILL.md").is_file() or not origem.is_file() or UNSLOP_REF not in origem.read_text():
            raise ValueError(f"skill unslop ja existe em {destino.relative_to(raiz)}; confira a origem antes de migrar")
    if not pendentes:
        return
    with tempfile.TemporaryDirectory(prefix="nf-unslop-") as pasta:
        checkout = Path(pasta)
        executar(["git", "init", "--quiet"], checkout)
        executar(["git", "fetch", "--quiet", "--depth=1", f"https://github.com/{UNSLOP_REPO}.git", UNSLOP_REF], checkout)
        executar(["git", "-c", "core.hooksPath=/dev/null", "checkout", "--quiet", "--detach", "FETCH_HEAD"], checkout)
        origem = checkout / "skills/unslop"
        for destino in pendentes:
            destino.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".unslop-", dir=destino.parent) as staging:
                pacote = Path(staging) / "unslop"
                shutil.copytree(origem, pacote)
                shutil.copyfile(checkout / "LICENSE", pacote / "LICENSE")
                (pacote / "ORIGEM.md").write_text(
                    f"Unslop por Damir Sokolovsky, CC BY 4.0.\n"
                    f"https://github.com/{UNSLOP_REPO}/tree/{UNSLOP_REF}\n", encoding="utf-8")
                pacote.rename(destino)


def ambiente_pesquisa(raiz: Path) -> tuple[Path, dict]:
    base = caminho_no_projeto(raiz, ".neural-flow/agent-reach").resolve()
    destinos = {campo: caminho_no_projeto(base, nome) for campo, nome in (
        ("HOME", "home"), ("UV_TOOL_DIR", "tools"), ("UV_TOOL_BIN_DIR", "bin"), ("UV_CACHE_DIR", "cache"),
    )}
    nome = "agent-reach.exe" if os.name == "nt" else "agent-reach"
    cli = caminho_no_projeto(base, Path("bin") / nome)
    destinos["HOME"].mkdir(parents=True, exist_ok=True)
    env = {nome: os.environ[nome] for nome in (
        "PATH", "LANG", "LC_ALL", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR", "SSL_CERT_FILE",
    ) if nome in os.environ}
    env.update({campo: str(caminho) for campo, caminho in destinos.items()})
    env["USERPROFILE"] = env["HOME"]
    return cli, env


def preparar(raiz: Path, etapa: str, agente: str = "") -> None:
    if etapa == "interface":
        instalar_unslop(raiz)
    elif etapa == "pesquisa":
        cli, env = ambiente_pesquisa(raiz)
        executar(["uv", "--no-config", "tool", "install", REACH_PACOTE], Path(env["HOME"]), env=env)
        executar([str(cli), "version"], Path(env["HOME"]), env=env)
    elif etapa == "arquitetura" and (agente or ("codex" if shutil.which("codex") else "claude")) == "codex":
        executar(["codex", "plugin", "marketplace", "add", EGM_REPO], Path.home())
        executar(["codex", "plugin", "add", ETAPAS[etapa]], Path.home())
    else:
        origem = EGM_REPO if etapa == "arquitetura" else ANTHROPIC_REPO
        executar(["claude", "plugin", "marketplace", "add", origem, "--scope", "project"], raiz)
        executar(["claude", "plugin", "install", ETAPAS[etapa], "--scope", "project"], raiz)
    print(f"{ETAPAS[etapa]} preparado. Use a ferramenta e registre o resultado conforme {GUIA}.")


def ler_publico(raiz: Path, url: str) -> None:
    endereco = url_publica(url)
    cli, env = ambiente_pesquisa(raiz)
    if not cli.is_file():
        raise ValueError("execute preparar pesquisa para instalar o Agent Reach no projeto")
    print(executar([str(cli), "web", "read", endereco, "--backend", "jina"], Path(env["HOME"]), env=env).strip())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    acoes = parser.add_subparsers(dest="acao", required=True)
    instalar = acoes.add_parser("preparar")
    instalar.add_argument("etapa", choices=ETAPAS)
    instalar.add_argument("--agente", choices=("claude", "codex"), default="")
    pesquisa = acoes.add_parser("ler-publico")
    pesquisa.add_argument("url")
    registro = acoes.add_parser("registrar")
    registro.add_argument("etapa", choices=ETAPAS)
    for campo in ("sprint", "alvo", "relatorio"):
        registro.add_argument(f"--{campo}", required=True)
    registro.add_argument("--revisao", default="")
    args = parser.parse_args()
    raiz = Path(args.root).resolve()
    try:
        if args.acao == "preparar":
            preparar(raiz, args.etapa, args.agente)
        elif args.acao == "ler-publico":
            ler_publico(raiz, args.url)
        else:
            registrar(raiz, args)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"integracoes: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
