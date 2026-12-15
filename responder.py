"""Roda as consultas e as checagens e escreve as respostas em markdown.

O arquivo depende do que está carregado (tabela `fonte`):
- completo (441 mil transações): RESPOSTAS.md, gerado na máquina de
  quem baixou os arquivos da CGU. É o que o README cita.
- amostra (10% das unidades): RESPOSTAS_AMOSTRA.md. O CI carrega a amostra, regera este
  e falha se mudar: prova que as consultas rodam e que o código publicado
  é o que produz o arquivo.

Uso: python responder.py                      (mostra no terminal)
     python responder.py --markdown           (regrava o arquivo)
     python responder.py --markdown amostra   (lê o esquema da amostra)
"""

import sys
from decimal import Decimal

import banco


def cabecalho(sql: str) -> tuple[str, str]:
    """Separa o comentário do topo (pergunta, motivo, técnica) do SQL."""
    linhas = sql.splitlines()
    comentario = []
    while linhas and linhas[0].startswith("--"):
        comentario.append(linhas.pop(0)[2:].strip())
    return " ".join(comentario), "\n".join(linhas).strip()


def formatar(valor) -> str:
    """Número no jeito brasileiro. Milhar só a partir de 10 mil, para o ano 2022 não virar 2.022."""
    if valor is None:
        return ""
    if isinstance(valor, Decimal) and valor == valor.to_integral_value():
        valor = int(valor)
    if isinstance(valor, int):
        return f"{valor:,}".replace(",", ".") if abs(valor) >= 10000 else str(valor)
    if isinstance(valor, Decimal | float):
        if abs(valor) >= 10000:
            return f"{valor:,}".replace(",", "_").replace(".", ",").replace("_", ".")
        return str(valor).replace(".", ",")
    return str(valor).replace("|", "/")


def tabela(cursor) -> str:
    colunas = [c.name for c in cursor.description]
    linhas = cursor.fetchall()
    saida = ["| " + " | ".join(colunas) + " |", "|" + "---|" * len(colunas)]
    saida += ["| " + " | ".join(formatar(v) for v in linha) + " |" for linha in linhas]
    return "\n".join(saida)


ARQUIVO = {"completo": "RESPOSTAS.md", "amostra": "RESPOSTAS_AMOSTRA.md"}
DESCRICAO = {
    "completo": (
        "Arquivos do cartão corporativo (CPGF) de janeiro de 2024 a outubro de 2026, "
        "carregados por `python banco.py`. Nenhuma tabela mostra o nome de portador. "
        "Não edite à mão: regere com `python responder.py --markdown`."
    ),
    "amostra": (
        "Amostra de 10% das unidades gestoras, pseudonimizada (`dados/amostra`). Serve para o CI "
        "provar que as consultas rodam: os números de verdade estão em RESPOSTAS.md. "
        "Não edite à mão: o CI regera este arquivo e falha se ele mudar."
    ),
}


def fonte(con) -> str:
    return con.execute("SELECT pasta FROM fonte").fetchone()[0]


def gerar(con) -> str:
    partes = [
        "# Respostas" + (" (amostra de 10% das unidades)" if fonte(con) == "amostra" else ""),
        "",
        DESCRICAO[fonte(con)],
        "",
        "## Qualidade dos dados",
        "",
        "Linhas suspeitas que cada checagem encontrou nos dados reais.",
        "",
        "| checagem | linhas |",
        "|---|---|",
    ]
    visoes = con.execute(
        "SELECT table_name FROM information_schema.views "
        "WHERE table_schema = current_schema() AND table_name LIKE 'q%' ORDER BY 1"
    ).fetchall()
    for (visao,) in visoes:
        total = con.execute(f"SELECT count(*) FROM {visao}").fetchone()[0]
        partes.append(f"| `{visao}` | {formatar(total)} |")
    for arquivo in sorted((banco.RAIZ / "consultas").glob("*.sql")):
        comentario, sql = cabecalho(arquivo.read_text(encoding="utf-8"))
        cursor = con.execute(sql)
        partes += [
            "",
            f"## {arquivo.stem.replace('_', ' ', 1)}",
            "",
            comentario,
            "",
            f"[SQL](consultas/{arquivo.name})",
            "",
            tabela(cursor),
        ]
    return "\n".join(partes) + "\n"


if __name__ == "__main__":
    esquema = next((arg for arg in sys.argv[1:] if not arg.startswith("--")), "gastos")
    with banco.conectar(esquema) as conexao:
        texto = gerar(conexao)
        destino = banco.RAIZ / ARQUIVO[fonte(conexao)]
    if "--markdown" in sys.argv:
        destino.write_text(texto, encoding="utf-8")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(texto)
