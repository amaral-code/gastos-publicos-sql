"""Baixa os arquivos mensais do Cartão de Pagamento do Governo Federal (CPGF).

A CGU publica um zip por mês no Portal da Transparência. O arquivo de um
mês pode ser republicado depois (lançamento que chega atrasado), então
cada download entra no dados/versoes.csv com o tamanho, o SHA-256 e o
Last-Modified do servidor: é o registro de qual versão foi carregada.

Mês que ainda não saiu responde 403. O script para no primeiro e não
trata isso como erro. Arquivo já baixado não é pedido de novo.

Uso: python extrair/cgu.py [AAAAMM_inicial] [AAAAMM_final]
"""

import csv
import email.utils
import hashlib
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/cpgf"
RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "dados" / "bruto"
VERSOES = RAIZ / "dados" / "versoes.csv"
CAMPOS = ["arquivo", "publicado_em", "bytes", "sha256", "baixado_em"]


def meses(inicio: str, fim: str):
    ano, mes = int(inicio[:4]), int(inicio[4:])
    while f"{ano}{mes:02d}" <= fim:
        yield f"{ano}{mes:02d}"
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)


def baixar(url: str, destino: Path) -> str | None:
    """Devolve a data de publicação, ou None se o mês ainda não saiu.

    O servidor fica atrás de um firewall (CloudFront) que, depois de uma
    rajada de pedidos, passa a responder 405 com um desafio de captcha.
    Captcha não se contorna: o script para e diz para rodar mais tarde.
    """
    pedido = urllib.request.Request(url, headers={"User-Agent": "gastos-publicos-sql"})
    for tentativa in range(4):
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                conteudo = r.read()
                tamanho = int(r.headers["Content-Length"])
                publicado = email.utils.parsedate_to_datetime(r.headers["Last-Modified"])
            if len(conteudo) == tamanho:
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(conteudo)
                return publicado.strftime("%Y-%m-%d")
            print(f"  tentativa {tentativa + 1}: veio {len(conteudo)} de {tamanho} bytes", file=sys.stderr)
        except urllib.error.HTTPError as erro:
            if erro.code in (403, 404):
                return None
            if erro.headers.get("x-amzn-waf-action") == "captcha":
                raise SystemExit(
                    "o servidor pediu captcha: espere alguns minutos e rode de novo (continua de onde parou)"
                ) from None
            print(f"  tentativa {tentativa + 1}: {erro}", file=sys.stderr)
        except OSError as erro:
            print(f"  tentativa {tentativa + 1}: {erro}", file=sys.stderr)
        time.sleep(2 ** (tentativa + 1))
    raise SystemExit(f"download não terminou: {url}")


def gravar(versoes: list[dict]) -> None:
    versoes.sort(key=lambda v: (v["arquivo"], v["publicado_em"]))
    VERSOES.parent.mkdir(parents=True, exist_ok=True)
    with VERSOES.open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(versoes)


def main() -> None:
    inicio = sys.argv[1] if len(sys.argv) > 1 else "202401"
    fim = sys.argv[2] if len(sys.argv) > 2 else time.strftime("%Y%m")
    versoes = []
    if VERSOES.exists():
        with VERSOES.open(encoding="utf-8", newline="") as f:
            versoes = list(csv.DictReader(f))
    conhecidas = {(v["arquivo"], v["sha256"]) for v in versoes}

    for competencia in meses(inicio, fim):
        nome = f"{competencia}_CPGF.zip"
        destino = BRUTO / nome
        if destino.exists() and any(v["arquivo"] == nome for v in versoes):
            continue  # já baixado; para buscar uma republicação, apague o arquivo
        publicado = baixar(f"{BASE}/{nome}", destino)
        if publicado is None:
            print(f"{nome}: ainda não publicado, parando")
            break
        resumo = hashlib.sha256(destino.read_bytes()).hexdigest()
        print(f"{nome}: {destino.stat().st_size / 1024:.0f} KB, publicado em {publicado}", flush=True)
        if (nome, resumo) not in conhecidas:
            versoes.append(
                {
                    "arquivo": nome,
                    "publicado_em": publicado,
                    "bytes": destino.stat().st_size,
                    "sha256": resumo,
                    "baixado_em": time.strftime("%Y-%m-%d"),
                }
            )
            conhecidas.add((nome, resumo))
            # grava a cada arquivo: se o firewall interromper, o próximo
            # run sabe o que já veio
            gravar(versoes)
        time.sleep(10)  # sem rajada: é ela que faz o firewall pedir captcha


if __name__ == "__main__":
    main()
