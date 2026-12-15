"""A carga mês a mês: substitui, não duplica, e desfaz o mês que não fecha."""

from datetime import date
from decimal import Decimal

import pytest

import banco
import montagem as m
from montagem import COMPRA, SAQUE, SIGILO, linha


def sigilosa(valor="500,00", ug="110322"):
    return linha(ug=ug, cpf="", portador="Sigiloso", fav="-11", fav_nome="Sigiloso", tipo=SIGILO, data="", valor=valor)


def test_carrega_um_mes_e_confere(vazio, tmp_path):
    m.mes(tmp_path, "202603", linha(), linha(valor="1.234,56"), sigilosa())
    assert m.carregar(vazio, tmp_path) == {"nova": 1}
    assert vazio.execute("SELECT count(*), sum(valor) FROM transacao").fetchone() == (3, Decimal("1834.56"))
    assert vazio.execute("SELECT linhas, valor FROM arquivo").fetchone() == (3, Decimal("1834.56"))


def test_valor_com_separador_de_milhar(vazio, tmp_path):
    m.mes(tmp_path, "202603", linha(valor="12.345,67"))
    m.carregar(vazio, tmp_path)
    assert m.um(vazio, "SELECT valor FROM transacao") == Decimal("12345.67")


def test_rodar_de_novo_nao_muda_nada(vazio, tmp_path):
    m.mes(tmp_path, "202602", linha(data="10/02/2026"))
    m.mes(tmp_path, "202603", linha(), linha(valor="50,00"))
    m.carregar(vazio, tmp_path)
    antes = vazio.execute("SELECT * FROM transacao ORDER BY competencia, linha").fetchall()
    assert m.carregar(vazio, tmp_path) == {"igual": 2}
    assert vazio.execute("SELECT * FROM transacao ORDER BY competencia, linha").fetchall() == antes


def test_republicacao_substitui_o_mes_inteiro(vazio, tmp_path):
    m.mes(tmp_path, "202602", linha(data="10/02/2026"))
    m.mes(tmp_path, "202603", linha(valor="100,00"), linha(valor="200,00"))
    m.carregar(vazio, tmp_path)
    # a CGU republica março: uma compra sumiu, outra chegou atrasada
    m.mes(tmp_path, "202603", linha(valor="100,00"), linha(valor="75,00", data="28/02/2026"), linha(valor="5,00"))
    assert m.carregar(vazio, tmp_path) == {"igual": 1, "substituida": 1}
    assert vazio.execute(
        "SELECT array_agg(valor ORDER BY linha) FROM transacao WHERE competencia = '2026-03-01'"
    ).fetchone()[0] == [Decimal("100.00"), Decimal("75.00"), Decimal("5.00")]
    # fevereiro ficou como estava
    assert m.um(vazio, "SELECT count(*) FROM transacao WHERE competencia = '2026-02-01'") == 1
    assert vazio.execute(
        "SELECT acao, linhas_antes, linhas_depois FROM carga_log WHERE nome = '202603_CPGF.csv' ORDER BY carregado_em"
    ).fetchall() == [("nova", 0, 2), ("substituida", 2, 3)]


def test_linha_de_outro_mes_desfaz_o_mes(vazio, tmp_path):
    m.mes(tmp_path, "202603", linha(valor="100,00"))
    m.carregar(vazio, tmp_path)
    m.mes(tmp_path, "202603", linha(valor="999,00"), linha(mes="04"))
    with pytest.raises(banco.ErroDeCarga, match="outro mês"):
        m.carregar(vazio, tmp_path)
    # o mês voltou ao que era, e o arquivo também
    assert vazio.execute("SELECT count(*), sum(valor) FROM transacao").fetchone() == (1, Decimal("100.00"))
    assert m.um(vazio, "SELECT linhas FROM arquivo") == 1


def test_sigilosa_entra_sem_portador_nem_data(vazio, tmp_path):
    m.mes(tmp_path, "202603", sigilosa())
    m.carregar(vazio, tmp_path)
    assert vazio.execute("SELECT portador, data FROM transacao").fetchone() == (None, None)
    assert m.um(vazio, "SELECT tipo FROM favorecido") == "sigiloso"
    assert m.um(vazio, "SELECT natureza FROM tipo_transacao") == "sigilo"


def test_cpf_mascarado_repetido_sao_pessoas_diferentes(vazio, tmp_path):
    m.mes(tmp_path, "202603", linha(portador="ANA SOUZA"), linha(portador="BRUNO LIMA"))
    m.carregar(vazio, tmp_path)
    assert m.um(vazio, "SELECT count(*) FROM portador") == 2
    assert m.um(vazio, "SELECT count(DISTINCT portador) FROM transacao") == 2


def test_linhas_identicas_sao_duas_compras(vazio, tmp_path):
    m.mes(tmp_path, "202603", linha(valor="35,00"), linha(valor="35,00"))
    m.carregar(vazio, tmp_path)
    assert m.um(vazio, "SELECT count(*) FROM transacao") == 2


def test_nome_mais_recente_vence(vazio, tmp_path):
    m.mes(tmp_path, "202602", linha(data="10/02/2026", fav_nome="LOJA A LTDA"))
    m.mes(tmp_path, "202603", linha(fav_nome="LOJA A COMERCIO LTDA"))
    m.carregar(vazio, tmp_path)
    assert m.um(vazio, "SELECT nome FROM favorecido") == "LOJA A COMERCIO LTDA"


def test_tipos_de_favorecido_e_intermediario(vazio, tmp_path):
    m.mes(
        tmp_path,
        "202603",
        linha(fav=m.cnpj("18727053"), fav_nome="PAGAR.ME S.A."),
        linha(fav=m.cnpj("44555666"), fav_nome="MERCADO PAGO INSTITUICAO DE PAGAMENTO LTDA"),
        linha(fav=m.cnpj("77888999"), fav_nome="STONE ROCHAS ORNAMENTAIS LTDA"),
        linha(fav="***.333.444-**", fav_nome="JOSE DA SILVA"),
        linha(fav="-2", fav_nome="NAO SE APLICA", tipo=SAQUE),
        linha(fav="-1", fav_nome="SEM INFORMACAO", tipo=COMPRA),
    )
    m.carregar(vazio, tmp_path)
    assert dict(vazio.execute("SELECT nome, (tipo, intermediario)::text FROM favorecido").fetchall()) == {
        "PAGAR.ME S.A.": "(empresa,t)",
        "MERCADO PAGO INSTITUICAO DE PAGAMENTO LTDA": "(empresa,t)",
        "STONE ROCHAS ORNAMENTAIS LTDA": "(empresa,f)",
        "JOSE DA SILVA": '("pessoa física",f)',
        "NAO SE APLICA": '("não se aplica",f)',
        "SEM INFORMACAO": '("sem informação",f)',
    }


def test_mes_do_nome_do_arquivo(vazio, tmp_path):
    m.mes(tmp_path, "202512", linha(data="05/12/2025"))
    m.carregar(vazio, tmp_path)
    assert m.um(vazio, "SELECT competencia FROM transacao") == date(2025, 12, 1)
