#!/usr/bin/env python3
"""
Neural-Flow Framework — biblioteca compartilhada dos guards
===========================================================
Helpers usados por todos os validadores. Existe para que os guards nao dupliquem
logica de parsing: o proprio framework registra que duplicar comando operacional
foi o vetor que propagou uma forma errada para ~25 arquivos.

Sem dependencia externa, de proposito: os guards precisam rodar em qualquer
projeto, qualquer stack, sem instalar nada.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path

# Assinatura de origem. O `nf_gate` so executa arquivo que a carrega — projeto
# brownfield pode ter um script homonimo com outra interface, e chama-lo com os
# nossos argumentos produz erro de uso confuso em vez de diagnostico.
NF_GUARD_ASSINATURA = "neural-flow-framework"

# ── Normalizacao ───────────────────────────────────────────────────────────────


def sem_acento(texto: str) -> str:
    """'Confiança' e 'Confianca' sao a mesma coisa para efeito de validacao."""
    decomposto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


def chave(texto: str) -> str:
    """Normaliza nome de campo: sem acento, minusculo, sem pontuacao de borda."""
    return sem_acento(texto).strip().lower().rstrip("?:").strip()


# ── Placeholders ───────────────────────────────────────────────────────────────

_PLACEHOLDERS = {
    "a preencher",
    "aaaa-mm-dd",
    "yyyy-mm-dd",
    "todo",
    "tbd",
    "...",
    "n/a",
    "xxx",
}


def eh_placeholder(valor: str) -> bool:
    """Valor de template ainda nao preenchido nao conta como conteudo."""
    limpo = sem_acento(valor).strip().strip("`*").strip()
    if not limpo:
        return True
    if limpo.lower() in _PLACEHOLDERS:
        return False if limpo.lower() in {"n/a"} else True
    if limpo.startswith("<") and limpo.endswith(">"):
        return True
    return bool(re.fullmatch(r"[Xx]{3,}|\.{3,}", limpo))


# ── Leitura ────────────────────────────────────────────────────────────────────


def ler(caminho: Path) -> list[str] | None:
    if not caminho.is_file():
        return None
    try:
        return caminho.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        return None


def eh_template(linhas: list[str]) -> bool:
    """Arquivo ainda no estado de template (nao copiado/preenchido) nao e validado."""
    cabecalho = sem_acento(" ".join(linhas[:8]).upper())
    return "TEMPLATE NEURAL-FLOW" in cabecalho


def arquivos(raiz: Path, *padroes: str) -> list[Path]:
    """Arquivos que casam com qualquer glob, ignorando ruido de build."""
    ignorar = {".git", "node_modules", ".venv", "venv", "dist", "build_out", "__pycache__"}
    achados: list[Path] = []
    for padrao in padroes:
        for caminho in sorted(raiz.glob(padrao)):
            if not caminho.is_file():
                continue
            if ignorar & set(caminho.parts):
                continue
            achados.append(caminho)
    return achados


# ── Parsing de campos ──────────────────────────────────────────────────────────

# Casa "- Campo: valor" e "- **Campo:** valor" e "- **Campo**: valor"
_RE_CAMPO = re.compile(
    r"^\s*[-*]\s+(?:\*\*)?(?P<campo>[^:*\n]{1,60}?)(?:\*\*)?\s*:\s*(?:\*\*)?(?P<valor>.*?)(?:\*\*)?\s*$"
)


def campos(linhas: list[str], inicio: int = 0, fim: int | None = None) -> dict[str, str]:
    """Extrai campos de lista markdown → {chave normalizada: valor cru}."""
    resultado: dict[str, str] = {}
    for linha in linhas[inicio : fim if fim is not None else len(linhas)]:
        m = _RE_CAMPO.match(linha)
        if m:
            resultado.setdefault(chave(m.group("campo")), m.group("valor").strip())
    return resultado


# "1. Titulo", "1) Titulo", "01 - Titulo", "§2 Titulo" → "Titulo".
# Spec numerada e a forma mais comum de escrever secao obrigatoria; sem isto o
# guard nao acha nenhuma delas.
_RE_ENUMERACAO = re.compile(r"^\s*(?:§\s*)?\d{1,3}\s*[.)\-–—:]?\s+")

# "- [x] 1.2 Contrato" / "* [ ] 1.2 Contrato" → "1.2".
# O formato e compartilhado pelo guard de politica de acoes e por qualquer
# outro validador que precise relacionar um artefato a uma sprint.
_RE_CHECKLIST_ITEM = re.compile(r"^\s*[-*]\s*\[(?: |x|X)\]\s*(\d+(?:\.\d+)*)\b")


def checklist_itens(linhas: list[str]) -> set[str]:
    """Extrai IDs de itens numerados de checklists Markdown."""
    return {m.group(1) for linha in linhas if (m := _RE_CHECKLIST_ITEM.match(linha))}


# "## 🧭 Snapshot Operacional" → "Snapshot Operacional". Emoji em heading e
# convencao comum em docs, e `sem_acento` so remove diacritico — o simbolo
# sobrevivia e o `startswith` de `secao` falhava, reportando como ausente uma
# secao que esta la. Roda antes da enumeracao para tolerar "🧭 1. Titulo".
_RE_ORNAMENTO = re.compile(r"^\W+", re.UNICODE)


def titulo_normalizado(texto: str) -> str:
    limpo = _RE_ORNAMENTO.sub("", texto.strip())
    return chave(_RE_ENUMERACAO.sub("", limpo))


def faixas_secoes(linhas: list[str], titulo: str, *, exato: bool = False):
    """Intervalos [inicio, fim) de conteudo de secoes Markdown."""
    alvo = titulo_normalizado(titulo)
    inicio = None
    nivel = 0
    for n, linha in enumerate(linhas):
        m = re.match(r"^(#{1,6})\s+(.*)$", linha)
        if not m:
            continue
        if inicio is not None and len(m[1]) <= nivel:
            yield inicio, n
            inicio = None
        nome = titulo_normalizado(m[2])
        corresponde = nome == alvo if exato else nome.startswith(alvo)
        if inicio is None and corresponde:
            inicio, nivel = n + 1, len(m[1])
    if inicio is not None:
        yield inicio, len(linhas)


def secao(linhas: list[str], titulo: str) -> tuple[int, int] | None:
    return next(faixas_secoes(linhas, titulo), None)


RE_NUMERO = re.compile(r"ADR[-_ ]?(?:[A-Z]+[-_])?(\d{1,4})", re.IGNORECASE)


def numero_do_adr(caminho: Path, linhas: list[str]) -> int | None:
    m = RE_NUMERO.search(caminho.name)
    if m:
        return int(m.group(1))
    for linha in linhas[:5]:
        m = RE_NUMERO.search(linha)
        if m:
            return int(m.group(1))
    return None


def status_do_adr(linhas: list[str]) -> tuple[str, int]:
    faixa = secao(linhas, "Status")
    if faixa is None:
        return "", 1
    for n in range(faixa[0], faixa[1]):
        texto = linhas[n].strip().lstrip("-* ").strip()
        if texto and not texto.startswith("#"):
            return sem_acento(texto).lower(), n + 1
    return "", faixa[0]


@dataclass(frozen=True)
class Superacao:
    anterior: int
    sucessor: int
    escopo: str
    linha: int


def superacoes_adr(numero: int, linhas: list[str]) -> list[Superacao]:
    """Le apenas declaracoes da secao Status. Propostas nao revogam decisoes."""
    status, linha_status = status_do_adr(linhas)
    if status.startswith("superado por"):
        alvo = RE_NUMERO.search(status)
        return [Superacao(numero, int(alvo[1]), "", linha_status)] if alvo else []
    if not status.startswith("aceito"):
        return []

    faixa = secao(linhas, "Status")
    if not faixa:
        return []
    pos, fim = faixa
    relacoes = []
    while pos < fim:
        linha = pos + 1
        texto = linhas[pos].strip().lstrip("-* ")
        pos += 1
        declaracao = re.match(r"supera\b\s*:?\s+(.*)", texto, re.I)
        if not declaracao:
            continue
        partes = [declaracao[1]]
        while not partes[-1].endswith(".") and pos < fim and linhas[pos].strip() and not re.match(
            r"^(?:[-*#]|supera\b)", linhas[pos].strip(), re.I
        ):
            partes.append(linhas[pos].strip())
            pos += 1
        clausula = sem_acento(" ".join(partes)).replace("`", "").rstrip(".")
        alvos = re.split(r"\s+(?:no contrato de|na secao)\s+", clausula, maxsplit=1, flags=re.I)
        escopo = chave(alvos[1]) if len(alvos) == 2 else ""
        resto = RE_NUMERO.sub("", alvos[0])
        if not RE_NUMERO.search(alvos[0]) or re.sub(r"\be\b|[\s,;]", "", resto, flags=re.I):
            raise ValueError(f"linha {linha}: referencia de ADR invalida em '{clausula}'")
        for alvo in RE_NUMERO.finditer(alvos[0]):
            relacoes.append(Superacao(int(alvo[1]), numero, escopo, linha))
    return relacoes


def carregar_assinado(arquivo: str, atributo: str, *pastas: Path):
    """Carrega um modulo do framework, inclusive quando instalado lado a lado."""
    for pasta in pastas:
        for nome in (f"nf_{arquivo}", arquivo):
            caminho = pasta / nome
            if not caminho.is_file() or "NF_GUARD_ASSINATURA" not in caminho.read_text(
                encoding="utf-8", errors="replace"
            ):
                continue
            spec = importlib.util.spec_from_file_location(f"_{Path(arquivo).stem}_instalado", caminho)
            if spec and spec.loader:
                modulo = importlib.util.module_from_spec(spec)
                try:
                    spec.loader.exec_module(modulo)
                except (ImportError, SyntaxError, OSError):
                    continue
                if hasattr(modulo, atributo):
                    return modulo
    return None


def carregar_gate(*pastas: Path):
    return carregar_assinado("nf_gate.py", "GUARDS", *pastas)


def carregar_config(root: Path) -> tuple[dict, str | None]:
    caminho = root / ".neural-flow.json"
    if not caminho.is_file():
        return {}, None
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {}, f".neural-flow.json invalido: {exc}"
    if not isinstance(dados, dict):
        return {}, ".neural-flow.json deve conter um objeto JSON"
    return dados, None


def numero(valor: str) -> float | None:
    """Interpreta '250k', '1.2M', '250_000', '250.000' → float. None se nao for numero."""
    limpo = sem_acento(valor).strip().strip("`*").replace("_", "").replace(" ", "")
    limpo = re.sub(r"(tokens?|usd|\$|R\$)", "", limpo, flags=re.IGNORECASE).strip()
    m = re.fullmatch(r"(?P<n>[\d.,]+)\s*(?P<suf>[kKmM])?", limpo)
    if not m:
        return None
    bruto = m.group("n")
    if "." in bruto and "," in bruto:
        # pt-BR: 1.234,56 → ponto e milhar, virgula e decimal
        bruto = bruto.replace(".", "").replace(",", ".")
    elif "," in bruto:
        bruto = bruto.replace(",", ".")
    elif bruto.count(".") == 1 and len(bruto.rsplit(".", 1)[1]) == 3:
        # 250.000 e milhar; 1.2 e decimal e fica como esta
        bruto = bruto.replace(".", "")
    try:
        n = float(bruto)
    except ValueError:
        return None
    suf = (m.group("suf") or "").lower()
    return n * {"k": 1_000, "m": 1_000_000}.get(suf, 1)


# ── Resultado ──────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Achado:
    arquivo: str
    linha: int | None
    codigo: str
    msg: str

    def __str__(self) -> str:
        local = f"{self.arquivo}:{self.linha}" if self.linha else self.arquivo
        return f"[{self.codigo}] {local} — {self.msg}"


@dataclass
class Resultado:
    erros: list[Achado] = field(default_factory=list)
    verificados: list[str] = field(default_factory=list)

    def erro(self, arquivo: Path | str, linha: int | None, codigo: str, msg: str) -> None:
        self.erros.append(Achado(str(arquivo), linha, codigo, msg))

    def verificado(self, caminho: Path | str) -> None:
        self.verificados.append(str(caminho))

    def juntar(self, outro: "Resultado") -> None:
        self.erros.extend(outro.erros)
        self.verificados.extend(outro.verificados)

    @property
    def ok(self) -> bool:
        return not self.erros


def relatar(nome: str, res: Resultado, protocolo: str, quiet: bool = False) -> int:
    """Imprime o resultado padronizado e devolve o exit code."""
    if os.environ.get("NF_GUARD_FORMATO") == "json":
        print(json.dumps({"arquivos": res.verificados, "achados": [asdict(a) for a in res.erros]}))
        return int(not res.ok)
    if not res.verificados and res.ok:
        if not quiet:
            print(f"{nome}: nada a validar — OK")
        return 0
    if not quiet:
        for caminho in res.verificados:
            print(f"  verificado: {caminho}")
    if res.erros:
        print(f"\n{nome}: FAIL — {len(res.erros)} violacao(oes)\n")
        for erro in res.erros:
            print(f"  {erro}")
        print(f"\nProtocolo: {protocolo}")
        return 1
    print(f"\n{nome}: PASS — {len(res.verificados)} arquivo(s) conforme")
    return 0
