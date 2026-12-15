"""Cada checagem: dado limpo dá zero linhas, e um erro plantado aparece nela.

As três primeiras a carga já impede (ela confere antes do COMMIT). Para
provar que a view também acha, o erro é plantado depois, direto no banco.
"""

import pytest

import montagem as m
from montagem import SIGILO, linha


@pytest.fixture
def limpo(vazio, tmp_path):
    m.mes(
        tmp_path,
        "202603",
        linha(),
        linha(valor="250,00", data="20/02/2026"),
        linha(cpf="", portador="Sigiloso", fav="-11", fav_nome="Sigiloso", tipo=SIGILO, data="", valor="80,00"),
    )
    m.carregar(vazio, tmp_path)
    return vazio, tmp_path


def checagens(con):
    return [
        r[0]
        for r in con.execute(
            "SELECT table_name FROM information_schema.views "
            "WHERE table_schema = current_schema() AND table_name LIKE 'q%' ORDER BY 1"
        ).fetchall()
    ]


def contagem(con):
    return {v: m.um(con, f"SELECT count(*) FROM {v}") for v in checagens(con)}


def test_dez_checagens_e_todas_limpas(limpo):
    con, _ = limpo
    assert len(checagens(con)) == 10
    assert set(contagem(con).values()) == {0}


ABERTA = "(SELECT min(linha) FROM transacao WHERE portador IS NOT NULL)"


@pytest.mark.parametrize(
    ("checagem", "erro"),
    [
        ("q01_linhas_diferentes_do_arquivo", f"DELETE FROM transacao WHERE linha = {ABERTA}"),
        ("q02_soma_diferente_do_arquivo", f"UPDATE transacao SET valor = valor + 1 WHERE linha = {ABERTA}"),
        ("q04_data_depois_do_extrato", f"UPDATE transacao SET data = '2026-04-02' WHERE linha = {ABERTA}"),
        ("q05_lancamento_atrasado", f"UPDATE transacao SET data = '2025-12-01' WHERE linha = {ABERTA}"),
        ("q06_sigilosa_com_dado_aberto", "UPDATE transacao SET data = '2026-03-01' WHERE portador IS NULL"),
        ("q07_aberta_sem_data_ou_portador", f"UPDATE transacao SET data = NULL WHERE linha = {ABERTA}"),
    ],
)
def test_erro_plantado_no_banco(limpo, checagem, erro):
    con, _ = limpo
    con.execute(erro)
    achados = {k: v for k, v in contagem(con).items() if v}
    assert checagem in achados
    # q01 e q02 mexem na soma; as outras não podem acusar mais nada
    if checagem not in ("q01_linhas_diferentes_do_arquivo", "q02_soma_diferente_do_arquivo"):
        assert list(achados) == [checagem]


def test_valor_zero(limpo):
    # q03: um estorno (valor zero ou negativo) passaria pela carga; aqui é plantado no banco
    con, _ = limpo
    con.execute(f"UPDATE transacao SET valor = 0 WHERE linha = {ABERTA}")
    assert m.um(con, "SELECT count(*) FROM q03_valor_nao_positivo") == 1


@pytest.mark.parametrize(
    ("checagem", "linha_errada"),
    [
        ("q08_compra_sem_fornecedor", linha(fav="-1", fav_nome="SEM INFORMACAO")),
        ("q09_cnpj_invalido", linha(fav="11222333000182", fav_nome="DIGITO ERRADO LTDA")),
        ("q10_linhas_identicas", linha()),  # a fixture já tem uma igual a esta
    ],
)
def test_erro_plantado_no_arquivo(limpo, checagem, linha_errada):
    con, pasta = limpo
    m.mes(
        pasta,
        "202603",
        linha(),
        linha(valor="250,00", data="20/02/2026"),
        linha(cpf="", portador="Sigiloso", fav="-11", fav_nome="Sigiloso", tipo=SIGILO, data="", valor="80,00"),
        linha_errada,
    )
    m.carregar(con, pasta)
    achados = {k: v for k, v in contagem(con).items() if v}
    assert achados == {checagem: 1}


@pytest.mark.parametrize(
    ("cnpj", "valido"),
    [
        ("11222333000181", True),
        ("11222333000182", False),
        ("00000000000000", False),
        ("1122233300018", False),
        (m.cnpj("18727053"), True),
    ],
)
def test_cnpj_valido(vazio, cnpj, valido):
    assert m.um(vazio, "SELECT cnpj_valido(%s)", cnpj) is valido
