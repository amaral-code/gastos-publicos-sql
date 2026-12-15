"""Conexão, montagem do esquema e a carga dos meses do cartão corporativo.

A conexão usa as variáveis padrão do PostgreSQL (PGHOST, PGPORT, PGUSER,
PGPASSWORD, PGDATABASE), que o psycopg lê sozinho. Localmente elas ficam
no .env, fora do git; no CI vêm do workflow.

Cada arquivo é um mês do extrato (202510_CPGF.zip). A carga anda pelos
meses em ordem e, para cada um:

- arquivo com o mesmo SHA-256 do que já está no banco: não é nem lido;
- arquivo novo ou republicado: COPY para o pouso, dimensões, e o mês
  inteiro é substituído no fato, numa transação só;
- antes do COMMIT, três conferências: toda linha é do mês do nome do
  arquivo, nenhuma linha se perdeu nos JOINs e a soma do fato é a soma do
  arquivo. Se uma falha, o mês volta ao que era.

Rodar duas vezes não muda nada na segunda (há teste).

Uso: python banco.py              (dados/bruto, os zips da CGU; esquema gastos)
     python banco.py --amostra    (dados/amostra, no git; esquema amostra)
     python banco.py --continuar  (só os meses novos ou republicados, sem remontar)
"""

import gzip
import hashlib
import io
import os
import re
import sys
import time
import zipfile
from datetime import date
from pathlib import Path

import psycopg

RAIZ = Path(__file__).parent
BRUTO = RAIZ / "dados" / "bruto"
AMOSTRA = RAIZ / "dados" / "amostra"
PASTAS_DDL = ("esquema", "camadas", "qualidade")
MES = re.compile(r"^(\d{4})(\d{2})_CPGF\.(zip|csv\.gz|csv)$")
COLUNAS = (
    "cod_orgao_sup, nome_orgao_sup, cod_orgao, nome_orgao, cod_ug, nome_ug, ano_extrato, mes_extrato, "
    "cpf_portador, nome_portador, doc_favorecido, nome_favorecido, transacao, data_transacao, valor_transacao"
)


class ErroDeCarga(Exception):
    """Uma conferência do mês falhou; a transação do mês foi desfeita."""


def carregar_env(caminho: Path = RAIZ / ".env") -> None:
    if not caminho.exists():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if "=" in linha and not linha.lstrip().startswith("#"):
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())


def conectar(esquema: str = "gastos") -> psycopg.Connection:
    carregar_env()
    return psycopg.connect(options=f"-c search_path={esquema}", autocommit=True)


def montar(con: psycopg.Connection, esquema: str) -> None:
    """Recria o esquema do zero e roda todo o DDL dentro dele."""
    con.execute(f'DROP SCHEMA IF EXISTS "{esquema}" CASCADE')
    con.execute(f'CREATE SCHEMA "{esquema}"')
    con.execute(f'SET search_path TO "{esquema}"')
    for pasta in PASTAS_DDL:
        for arquivo in sorted((RAIZ / pasta).glob("*.sql")):
            con.execute(arquivo.read_text(encoding="utf-8"))


def ler_csv(caminho: Path) -> bytes:
    """O CSV do mês, de dentro do zip da CGU ou do .csv.gz da amostra."""
    if caminho.suffix == ".zip":
        with zipfile.ZipFile(caminho) as z:
            (membro,) = [n for n in z.namelist() if n.lower().endswith(".csv")]
            return z.read(membro)
    if caminho.suffix == ".gz":
        return gzip.decompress(caminho.read_bytes())
    return caminho.read_bytes()


def meses_na_pasta(pasta: Path) -> list[tuple[date, Path]]:
    meses = []
    for caminho in pasta.iterdir():
        if m := MES.match(caminho.name):
            meses.append((date(int(m[1]), int(m[2]), 1), caminho))
    return sorted(meses)


def carregar_mes(con: psycopg.Connection, competencia: date, caminho: Path) -> str:
    """Carrega um mês. Devolve 'nova', 'substituida' ou 'igual'."""
    resumo = hashlib.sha256(caminho.read_bytes()).hexdigest()
    anterior = con.execute("SELECT sha256, linhas FROM arquivo WHERE competencia = %s", (competencia,)).fetchone()
    if anterior and anterior[0] == resumo:
        con.execute(
            "INSERT INTO carga_log (nome, sha256, acao, linhas_antes, linhas_depois) VALUES (%s, %s, 'igual', %s, %s)",
            (caminho.name, resumo, anterior[1], anterior[1]),
        )
        return "igual"

    conteudo = ler_csv(caminho)
    with con.transaction():
        con.execute("TRUNCATE pouso RESTART IDENTITY")
        comando = f"COPY pouso ({COLUNAS}) FROM STDIN (FORMAT csv, DELIMITER ';', HEADER true, ENCODING 'LATIN1')"
        with con.cursor() as cur, cur.copy(comando) as copia:
            origem = io.BytesIO(conteudo)
            while bloco := origem.read(1 << 20):
                copia.write(bloco)

        linhas, valor, fora_do_mes = con.execute(
            """
            SELECT count(*),
                   coalesce(sum(replace(replace(valor_transacao, '.', ''), ',', '.')::numeric), 0),
                   count(*) FILTER (WHERE make_date(ano_extrato::int, mes_extrato::int, 1) <> %s)
            FROM pouso
            """,
            (competencia,),
        ).fetchone()
        if fora_do_mes:
            raise ErroDeCarga(f"{caminho.name}: {fora_do_mes} linhas de outro mês do extrato")

        con.execute(
            """
            INSERT INTO arquivo (nome, competencia, sha256, linhas, valor) VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (competencia) DO UPDATE
            SET nome = excluded.nome, sha256 = excluded.sha256, linhas = excluded.linhas,
                valor = excluded.valor, carregado_em = clock_timestamp()
            """,
            (caminho.name, competencia, resumo, linhas, valor),
        )
        con.execute((RAIZ / "carga" / "10_dimensoes.sql").read_text(encoding="utf-8"))
        con.execute("SELECT set_config('carga.competencia', %s, true)", (competencia.isoformat(),))
        con.execute((RAIZ / "carga" / "20_mes.sql").read_text(encoding="utf-8"))

        no_fato, soma = con.execute(
            "SELECT count(*), coalesce(sum(valor), 0) FROM transacao WHERE competencia = %s", (competencia,)
        ).fetchone()
        if no_fato != linhas:
            raise ErroDeCarga(f"{caminho.name}: {linhas} linhas no arquivo, {no_fato} no fato")
        if soma != valor:
            raise ErroDeCarga(f"{caminho.name}: soma {valor} no arquivo, {soma} no fato")

        acao = "substituida" if anterior else "nova"
        con.execute(
            "INSERT INTO carga_log (nome, sha256, acao, linhas_antes, linhas_depois) VALUES (%s, %s, %s, %s, %s)",
            (caminho.name, resumo, acao, anterior[1] if anterior else 0, linhas),
        )
    return acao


def carregar(con: psycopg.Connection, pasta: Path, fonte: str = "completo") -> dict[str, int]:
    con.execute("INSERT INTO fonte (pasta) SELECT %s WHERE NOT EXISTS (SELECT FROM fonte)", (fonte,))
    resumo: dict[str, int] = {}
    for competencia, caminho in meses_na_pasta(pasta):
        acao = carregar_mes(con, competencia, caminho)
        resumo[acao] = resumo.get(acao, 0) + 1
        print(f"{caminho.name}: {acao}", flush=True)
    con.execute("TRUNCATE pouso")
    for (tabela,) in con.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname = current_schema() AND tablename <> 'pouso'"
    ).fetchall():
        con.execute(f'ANALYZE "{tabela}"')
    return resumo


def main() -> None:
    amostra = "--amostra" in sys.argv
    esquema, pasta, fonte = ("amostra", AMOSTRA, "amostra") if amostra else ("gastos", BRUTO, "completo")
    inicio = time.time()
    with conectar(esquema) as con:
        if "--continuar" not in sys.argv:
            montar(con, esquema)
        resumo = carregar(con, pasta, fonte)
    print(f"{resumo} em {time.time() - inicio:.0f} s")


if __name__ == "__main__":
    main()
