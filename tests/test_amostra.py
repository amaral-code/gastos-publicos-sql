"""A amostra carregada de verdade, e o que ela promete: pseudônimo e regras funcionando."""

import csv
import gzip
from decimal import Decimal

import pytest

import banco

CONSULTAS = sorted((banco.RAIZ / "consultas").glob("*.sql"))


def test_amostra_carrega_os_34_meses(amostra):
    con, resumo = amostra
    assert resumo == {"nova": 34}
    assert con.execute("SELECT pasta FROM fonte").fetchone() == ("amostra",)


def test_carregar_de_novo_nao_faz_nada(amostra):
    con, _ = amostra
    antes = con.execute("SELECT count(*), sum(valor) FROM transacao").fetchone()
    assert banco.carregar(con, banco.AMOSTRA, "amostra") == {"igual": 34}
    assert con.execute("SELECT count(*), sum(valor) FROM transacao").fetchone() == antes


def test_soma_do_banco_e_a_soma_dos_arquivos(amostra):
    """Conta independente, em Python, direto dos .csv.gz."""
    con, _ = amostra
    total = Decimal(0)
    for arquivo in banco.AMOSTRA.glob("*.csv.gz"):
        with gzip.open(arquivo, "rt", encoding="latin-1", newline="") as f:
            for linha in csv.DictReader(f, delimiter=";"):
                total += Decimal(linha["VALOR TRANSAÇÃO"].replace(".", "").replace(",", "."))
    assert con.execute("SELECT sum(valor) FROM transacao").fetchone()[0] == total


def test_nenhum_nome_de_pessoa_na_amostra(amostra):
    con, _ = amostra
    assert con.execute("SELECT count(*) FROM portador WHERE nome !~ '^PORTADOR \\d+$'").fetchone()[0] == 0
    assert (
        con.execute(
            "SELECT count(*) FROM favorecido WHERE tipo = 'pessoa física' AND nome !~ '^PESSOA FISICA \\d+$'"
        ).fetchone()[0]
        == 0
    )


def test_todas_as_regras_disparam_na_amostra(amostra):
    con, _ = amostra
    regras = {r[0] for r in con.execute("SELECT DISTINCT regra FROM sinal").fetchall()}
    assert regras == {"acima do limite", "fracionamento", "valor atípico", "fim de semana"}


def test_carga_fecha_com_os_arquivos(amostra):
    con, _ = amostra
    for visao in ("q01_linhas_diferentes_do_arquivo", "q02_soma_diferente_do_arquivo"):
        assert con.execute(f"SELECT count(*) FROM {visao}").fetchone()[0] == 0


@pytest.mark.parametrize("arquivo", CONSULTAS, ids=lambda a: a.stem)
def test_consulta_roda_e_devolve_linhas(amostra, arquivo):
    con, _ = amostra
    linhas = con.execute(arquivo.read_text(encoding="utf-8")).fetchall()
    assert linhas, f"{arquivo.name} não devolveu nada"


def test_consultas_nao_mostram_portador(amostra):
    """Nenhuma consulta seleciona o nome ou o CPF de quem usou o cartão."""
    for arquivo in CONSULTAS:
        sql = arquivo.read_text(encoding="utf-8")
        assert "cpf_mascarado" not in sql, arquivo.name
        assert "portador p" not in sql and "JOIN portador" not in sql, arquivo.name


def test_completo_fecha_com_os_arquivos(completo):
    for visao in ("q01_linhas_diferentes_do_arquivo", "q02_soma_diferente_do_arquivo"):
        assert completo.execute(f"SELECT count(*) FROM {visao}").fetchone()[0] == 0
    assert completo.execute("SELECT count(*) FROM arquivo").fetchone()[0] == 34
