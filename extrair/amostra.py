"""Gera a amostra que vai para o git: 10% das unidades gestoras, inteiras.

Por unidade, e não por linha: as regras olham grupos (mesma unidade,
mesmo fornecedor, mesmo dia), e uma amostra de linhas soltas desmancharia
exatamente o que elas procuram. A unidade entra se o MD5 do código cai
no décimo escolhido; a escolha não depende da ordem dos arquivos.

Os dados vão para um repositório público, então a amostra é
pseudonimizada:
- portador: nome vira "PORTADOR 1", "PORTADOR 2"... e o CPF mascarado
  vira um número de sequência no mesmo formato (***.000.001-**);
- favorecido pessoa física: o mesmo tratamento ("PESSOA FISICA 1");
- empresa fica como está: CNPJ e razão social são públicos e são o que
  as regras e as consultas mostram.
A numeração segue a ordem de aparição (mês, linha), então é estável.

Uso: python extrair/amostra.py
"""

import csv
import gzip
import hashlib
import io
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "dados" / "bruto"
AMOSTRA = RAIZ / "dados" / "amostra"
DECIMO = 3  # qual décimo das unidades entra


def entra(codigo_ug: str) -> bool:
    return int(hashlib.md5(codigo_ug.encode()).hexdigest(), 16) % 10 == DECIMO


def mascara(n: int) -> str:
    return f"***.{n // 1000:03d}.{n % 1000:03d}-**"


def main() -> None:
    AMOSTRA.mkdir(parents=True, exist_ok=True)
    portadores: dict[tuple[str, str], int] = {}
    pessoas: dict[tuple[str, str], int] = {}
    total = 0
    for zip_ in sorted(BRUTO.glob("*_CPGF.zip")):
        with zipfile.ZipFile(zip_) as z:
            (membro,) = [n for n in z.namelist() if n.lower().endswith(".csv")]
            texto = z.read(membro).decode("latin-1")
        leitor = csv.reader(io.StringIO(texto, newline=""), delimiter=";")
        cabecalho = next(leitor)
        saida = io.StringIO(newline="")
        escritor = csv.writer(saida, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n")
        escritor.writerow(cabecalho)
        for linha in leitor:
            if not entra(linha[4]):
                continue
            if linha[8]:
                n = portadores.setdefault((linha[8], linha[9]), len(portadores) + 1)
                linha[8], linha[9] = mascara(n), f"PORTADOR {n}"
            if linha[10].startswith("***"):
                n = pessoas.setdefault((linha[10], linha[11]), len(pessoas) + 1)
                linha[10], linha[11] = mascara(n), f"PESSOA FISICA {n}"
            escritor.writerow(linha)
            total += 1
        destino = AMOSTRA / zip_.name.replace(".zip", ".csv.gz")
        # mtime=0: o mesmo conteúdo dá o mesmo .gz, e o git não vê mudança à toa
        with gzip.GzipFile(destino, "wb", mtime=0) as gz:
            gz.write(saida.getvalue().encode("latin-1"))
    print(f"{total} linhas, {len(portadores)} portadores, {len(pessoas)} pessoas físicas", file=sys.stderr)


if __name__ == "__main__":
    main()
