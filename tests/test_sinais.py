"""Cada regra com um caso que ela tem que achar e um vizinho que ela não pode achar."""

from datetime import date
from decimal import Decimal

import pytest

import banco
import montagem as m
from montagem import linha

OUTRA = m.cnpj("22333444")
TERCEIRA = m.cnpj("33444555")


def sinais(con, regra):
    return con.execute(
        "SELECT unidade_gestora, transacoes, valor FROM sinal WHERE regra = %s ORDER BY unidade_gestora, data",
        (regra,),
    ).fetchall()


def test_limite_do_dia_da_compra(vazio, tmp_path):
    # limite de 2025: 5% de 62.725,59 = 3.136,27; de 2026: 3.274,60
    m.mes(tmp_path, "202512", linha(data="20/12/2025", valor="3.200,00"))
    m.mes(tmp_path, "202603", linha(data="10/03/2026", valor="3.200,00"), linha(data="10/03/2026", valor="3.274,60"))
    m.carregar(vazio, tmp_path)
    assert vazio.execute("SELECT vigente_de, limite FROM limite_pequeno_vulto ORDER BY 1").fetchall()[-2:] == [
        (date(2025, 1, 1), Decimal("3136.27")),
        (date(2026, 1, 1), Decimal("3274.60")),
    ]
    # 3.200 passa do limite de 2025 e não do de 2026; 3.274,60 é o limite, não passa
    assert sinais(vazio, "acima do limite") == [("110001", 1, Decimal("3200.00"))]


def test_compra_antes_da_portaria_nao_tem_limite(vazio, tmp_path):
    m.mes(tmp_path, "202401", linha(data="20/11/2023", valor="9.000,00"))
    m.carregar(vazio, tmp_path)
    assert m.um(vazio, "SELECT limite FROM compra") is None
    assert sinais(vazio, "acima do limite") == []


def test_fracionamento_no_mesmo_dia(vazio, tmp_path):
    m.mes(
        tmp_path,
        "202603",
        # mesmo fornecedor, mesmo dia, cada uma abaixo e a soma acima: sinal
        linha(valor="2.000,00"),
        linha(valor="2.000,00", cpf="***.999.888-**", portador="OUTRO SERVIDOR"),
        # outro fornecedor no mesmo dia: não soma com as de cima
        linha(fav=OUTRA, fav_nome="OUTRA LTDA", valor="3.000,00"),
        # mesmo fornecedor em outra unidade: não soma
        linha(ug="110002", valor="3.000,00"),
        # dois dias diferentes: não é desta regra
        linha(fav=TERCEIRA, fav_nome="TERCEIRA LTDA", valor="2.000,00", data="11/03/2026"),
        linha(fav=TERCEIRA, fav_nome="TERCEIRA LTDA", valor="2.000,00", data="12/03/2026"),
    )
    m.carregar(vazio, tmp_path)
    assert sinais(vazio, "fracionamento") == [("110001", 2, Decimal("4000.00"))]


def test_fracionamento_ignora_compra_que_ja_passa_do_limite(vazio, tmp_path):
    # a de 4.000 já é "acima do limite"; o par não é fracionamento
    m.mes(tmp_path, "202603", linha(valor="4.000,00"), linha(valor="100,00"))
    m.carregar(vazio, tmp_path)
    assert sinais(vazio, "fracionamento") == []
    assert len(sinais(vazio, "acima do limite")) == 1


def test_fracionamento_ignora_intermediario(vazio, tmp_path):
    pagarme = dict(fav=m.cnpj("18727053"), fav_nome="PAGAR.ME S.A.")
    m.mes(tmp_path, "202603", linha(valor="2.000,00", **pagarme), linha(valor="2.000,00", **pagarme))
    m.carregar(vazio, tmp_path)
    assert sinais(vazio, "fracionamento") == []


def test_fracionamento_em_dias_seguidos(vazio, tmp_path):
    # a consulta 06 junta compras com até 2 dias de distância numa ilha
    m.mes(
        tmp_path,
        "202603",
        linha(valor="2.000,00", data="02/03/2026"),
        linha(valor="1.500,00", data="04/03/2026"),
        linha(valor="900,00", data="20/03/2026"),  # 16 dias depois: outra ilha, sozinha
    )
    m.carregar(vazio, tmp_path)
    sql = (banco.RAIZ / "consultas" / "06_fracionamento_em_dias_seguidos.sql").read_text(encoding="utf-8")
    assert vazio.execute(sql).fetchall() == [("dias seguidos", 1, 2, Decimal("4"), Decimal("3.0"))]


def test_valor_atipico_pela_mediana(vazio, tmp_path):
    normais = [linha(valor=f"{100 + i},00", data=f"{1 + i % 28:02d}/03/2026") for i in range(24)]
    m.mes(tmp_path, "202603", *normais, linha(valor="2.500,00", data="15/03/2026"))
    m.carregar(vazio, tmp_path)
    achados = sinais(vazio, "valor atípico")
    assert achados == [("110001", 1, Decimal("2500.00"))]


def test_valor_atipico_exige_vinte_compras(vazio, tmp_path):
    normais = [linha(valor=f"{100 + i},00") for i in range(18)]
    m.mes(tmp_path, "202603", *normais, linha(valor="2.500,00"))
    m.carregar(vazio, tmp_path)
    assert sinais(vazio, "valor atípico") == []


def test_fim_de_semana(vazio, tmp_path):
    # 7/3/2026 é sábado, 8 é domingo, 9 é segunda
    m.mes(tmp_path, "202603", *[linha(data=f"0{d}/03/2026") for d in (7, 8, 9)])
    m.carregar(vazio, tmp_path)
    assert vazio.execute("SELECT detalhe FROM sinal WHERE regra = 'fim de semana' ORDER BY data").fetchall() == [
        ("sábado",),
        ("domingo",),
    ]


@pytest.mark.parametrize(
    ("valor", "quantos", "esperado"),
    [(1000, 1, 1), (1000, 2, 10), (0.04, 1, 4), (0.04, 2, None), (99.9, 2, 99), (1234.56, 2, 12), (0.105, 2, 10)],
)
def test_primeiros_digitos(vazio, valor, quantos, esperado):
    assert m.um(vazio, "SELECT primeiros_digitos(%s::numeric, %s)", valor, quantos) == esperado


def test_benford_conta_e_compara(vazio, tmp_path):
    valores = ["1,00", "10,00", "150,00", "2,00", "300,00"]
    m.mes(tmp_path, "202603", *[linha(valor=v) for v in valores])
    m.carregar(vazio, tmp_path)
    linhas = vazio.execute(
        "SELECT digitos, n, observada, round(esperada, 4) FROM benford(1, 1) WHERE unidade_gestora IS NULL ORDER BY 1"
    ).fetchall()
    assert len(linhas) == 9
    assert linhas[0] == (1, 5, Decimal("0.6"), Decimal("0.3010"))
    assert linhas[8] == (9, 5, Decimal("0"), Decimal("0.0458"))


@pytest.mark.parametrize(
    ("mad", "quantos", "esperado"),
    [
        (0.006, 1, "conformidade próxima"),
        (0.0061, 1, "conformidade aceitável"),
        (0.015, 1, "conformidade marginal"),
        (0.016, 1, "não conformidade"),
        (0.0018, 2, "conformidade aceitável"),
        (0.0023, 2, "não conformidade"),
    ],
)
def test_classificacao_de_nigrini(vazio, mad, quantos, esperado):
    assert m.um(vazio, "SELECT nigrini(%s::numeric, %s)", mad, quantos) == esperado


def test_rede_liga_unidades_pelo_fornecedor(vazio, tmp_path):
    # 110001 -- LOJA -- 110002 -- OUTRA -- 110003: um componente só.
    # 110009 com TERCEIRA: outro componente.
    acima = "4.000,00"
    m.mes(
        tmp_path,
        "202603",
        linha(ug="110001", valor=acima),
        linha(ug="110002", valor=acima),
        linha(ug="110002", fav=OUTRA, fav_nome="OUTRA LTDA", valor=acima),
        linha(ug="110003", fav=OUTRA, fav_nome="OUTRA LTDA", valor=acima),
        linha(ug="110009", fav=TERCEIRA, fav_nome="TERCEIRA LTDA", valor=acima),
        # filial da LOJA (mesma raiz de CNPJ) em outra unidade: entra no mesmo nó
        linha(ug="110004", fav=m.cnpj("11222333", 2), fav_nome="LOJA A FILIAL", valor=acima),
    )
    m.carregar(vazio, tmp_path)
    grupos = vazio.execute(
        "SELECT array_agg(no ORDER BY no) FROM componentes() WHERE no LIKE 'ug:%' GROUP BY componente ORDER BY 1"
    ).fetchall()
    assert grupos == [(["ug:110001", "ug:110002", "ug:110003", "ug:110004"],), (["ug:110009"],)]
    # com no máximo 2 unidades por fornecedor, a LOJA (3 unidades) sai e o grupo se parte
    grupos = vazio.execute(
        "SELECT array_agg(no ORDER BY no) FROM componentes(2) WHERE no LIKE 'ug:%' GROUP BY componente ORDER BY 1"
    ).fetchall()
    assert grupos == [(["ug:110002", "ug:110003"],), (["ug:110009"],)]
