"""Meses do cartão escritos à mão, no formato exato do arquivo da CGU.

Cada teste monta só as linhas que importam; o resto vem dos padrões de
linha(). Os CNPJs têm dígito verificador válido (cnpj()), para a
checagem q09 não acusar o próprio teste.
"""

from pathlib import Path

import banco

CABECALHO = [
    "CÓDIGO ÓRGÃO SUPERIOR", "NOME ÓRGÃO SUPERIOR", "CÓDIGO ÓRGÃO", "NOME ÓRGÃO",
    "CÓDIGO UNIDADE GESTORA", "NOME UNIDADE GESTORA", "ANO EXTRATO", "MÊS EXTRATO",
    "CPF PORTADOR", "NOME PORTADOR", "CNPJ OU CPF FAVORECIDO", "NOME FAVORECIDO",
    "TRANSAÇÃO", "DATA TRANSAÇÃO", "VALOR TRANSAÇÃO",
]  # fmt: skip

COMPRA = "COMPRA A/V - R$ - APRES"
SAQUE = "SAQUE CASH/ATM BB"
SIGILO = "Informações protegidas por sigilo"


def cnpj(raiz: str, filial: int = 1) -> str:
    """CNPJ com os dois dígitos verificadores certos."""
    base = f"{raiz:0>8}{filial:04d}"
    for pesos in ([5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2], [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]):
        resto = sum(int(d) * p for d, p in zip(base, pesos)) % 11
        base += "0" if resto < 2 else str(11 - resto)
    return base


LOJA = cnpj("11222333")


def linha(**campos) -> dict:
    """Uma compra comum; cada campo pode ser trocado pelo nome curto."""
    padrao = {
        "ug": "110001",
        "orgao": "20000",
        "superior": "20000",
        "cpf": "***.111.222-**",
        "portador": "ANA SOUZA",
        "fav": LOJA,
        "fav_nome": "LOJA A LTDA",
        "tipo": COMPRA,
        "data": "10/03/2026",
        "valor": "100,00",
    }
    padrao.update(campos)
    return padrao


def mes(pasta: Path, competencia: str, *linhas: dict) -> Path:
    """Escreve AAAAMM_CPGF.csv como a CGU publica (latin-1, ';', aspas)."""
    ano, mes_ = competencia[:4], competencia[4:]
    texto = [";".join(f'"{c}"' for c in CABECALHO)]
    for l in linhas:
        campos = [
            l["superior"], f"Órgão {l['superior']}", l["orgao"], f"Órgão {l['orgao']}",
            l["ug"], f"UNIDADE {l['ug']}", l.get("ano", ano), l.get("mes", mes_),
            l["cpf"], l["portador"], l["fav"], l["fav_nome"],
            l["tipo"], l["data"], l["valor"],
        ]  # fmt: skip
        texto.append(";".join(f'"{c}"' for c in campos))
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f"{competencia}_CPGF.csv"
    caminho.write_bytes(("\r\n".join(texto) + "\r\n").encode("latin-1"))
    return caminho


def carregar(con, pasta: Path) -> dict[str, int]:
    return banco.carregar(con, pasta)


def um(con, sql: str, *parametros):
    return con.execute(sql, parametros).fetchone()[0]
