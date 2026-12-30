#!/usr/bin/env python3
"""Exige a evidencia das integracoes aplicaveis a cada sprint adotada."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from nf_guards import (Resultado, arquivos, campos, carregar_assinado, chave, eh_placeholder,
                       eh_template, ler, relatar, secao)

NF_GUARD_ASSINATURA = "neural-flow-framework"
PROTOCOLO = "docs/protocols/integracoes-obrigatorias.md"
integracoes = carregar_assinado("nf_integracoes.py", "ETAPAS", Path(__file__).resolve().parent)


def validar_sprint(raiz: Path, sprint: Path, resultado: Resultado,
                   etapa_alvo: str = "", revisao: str = "") -> None:
    linhas = ler(sprint)
    if linhas is None or eh_template(linhas):
        if etapa_alvo:
            resultado.erro(sprint, None, "I1", "sprint alvo deve ser um artefato legivel")
        return
    snapshot = secao(linhas, "Snapshot Operacional") or (0, 0)
    status = chave(campos(linhas, *snapshot).get("status", "").strip("`"))
    if not etapa_alvo and status != "concluida":
        return
    resultado.verificado(sprint)
    faixa = secao(linhas, "Integracoes obrigatorias") or (0, 0)
    decisoes = campos(linhas, *faixa)
    for etapa in (etapa_alvo,) if etapa_alvo else integracoes.ETAPAS:
        decisao = decisoes.get(etapa, "").strip().strip("`").strip()
        motivo = decisao.removeprefix("nao se aplica - ").strip()
        if (not etapa_alvo and decisao.startswith("nao se aplica - ")
                and not eh_placeholder(motivo) and chave(motivo) not in {"nenhum", "n/a", "nao se aplica"}):
            continue
        if decisao != "exigida":
            resultado.erro(sprint, None, "I2", f"{etapa}: declare 'exigida' ou justifique a nao aplicabilidade")
            continue
        try:
            recibo = integracoes.caminho_recibo(raiz, sprint, etapa)
            if not recibo.is_file():
                raise ValueError("recibo ausente; use nf_integracoes.py registrar apos executar a ferramenta")
            dados = json.loads(recibo.read_text(encoding="utf-8"))
            if not isinstance(dados, dict) or any(not isinstance(dados.get(campo), str) for campo in ("alvo", "relatorio")):
                raise ValueError("formato invalido de recibo")
            if etapa == "revisao-pr" and etapa_alvo and dados.get("revisao") != revisao:
                raise ValueError("o SHA registrado nao coincide com o HEAD atual do PR")
            # O guard normal preserva o alvo revisado no historico. O check
            # direcionado exige que o alvo local ainda tenha o mesmo conteudo.
            historico = None if etapa_alvo else dados.get("sha256_alvo", "")
            conferido = integracoes.construir_recibo(
                raiz, sprint, etapa, dados["alvo"], dados["relatorio"], dados.get("revisao", ""),
                sha256_historico=historico,
            )
            if dados != conferido:
                raise ValueError("recibo divergente; confira os arquivos e repita a revisao se o alvo mudou")
            resultado.verificado(recibo)
            resultado.verificado(raiz / conferido["relatorio"])
        except (OSError, ValueError, TypeError) as exc:
            resultado.erro(sprint, None, "I3", f"{integracoes.ETAPAS[etapa]} ({etapa}): {exc}")


def main() -> int:
    resultado = Resultado()
    if integracoes is None:
        resultado.erro(Path(__file__), None, "I1", "modulo do framework nf_integracoes.py ausente")
        return relatar("integracoes", resultado, PROTOCOLO)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--etapa", choices=integracoes.ETAPAS)
    ap.add_argument("--sprint")
    ap.add_argument("--revisao", default="")
    args = ap.parse_args()
    raiz = Path(args.root).resolve()
    try:
        politica = integracoes.caminho_no_projeto(raiz, integracoes.POLITICA)
        if politica.is_file():
            resultado.verificado(politica)
            dados = json.loads(politica.read_text(encoding="utf-8"))
            if not isinstance(dados, dict) or type(dados.get("primeira_sprint")) is not int or dados["primeira_sprint"] < 1:
                raise ValueError("primeira_sprint deve ser um inteiro positivo")
            if args.etapa:
                if not args.sprint or (args.etapa == "revisao-pr" and not args.revisao):
                    raise ValueError("informe --sprint e, para revisao-pr, --revisao com o HEAD atual")
                sprint = integracoes.sprint_no_projeto(raiz, args.sprint)
                validar_sprint(raiz, sprint, resultado, args.etapa, args.revisao)
            else:
                for sprint in arquivos(raiz, "docs/sprints/sprint-*.md"):
                    if (integracoes.numero_sprint(sprint) or 0) >= dados["primeira_sprint"]:
                        integracoes.caminho_no_projeto(raiz, sprint.relative_to(raiz))
                        validar_sprint(raiz, sprint, resultado)
        elif args.etapa or (raiz / integracoes.GUIA).is_file():
            raise ValueError("politica ausente; instale as integracoes neste projeto")
    except (OSError, ValueError) as exc:
        resultado.erro(raiz / integracoes.POLITICA, None, "I1", str(exc))
    return relatar("integracoes", resultado, PROTOCOLO)


if __name__ == "__main__":
    sys.exit(main())
