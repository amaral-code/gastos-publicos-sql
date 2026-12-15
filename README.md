[English](README.en.md)

[![CI](https://github.com/amaral-code/gastos-publicos-sql/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/gastos-publicos-sql/actions/workflows/ci.yml)

# Cartão corporativo do governo federal: sinais de risco em SQL

Todas as transações do Cartão de Pagamento do Governo Federal (CPGF) de
janeiro de 2024 a outubro de 2026: 441 mil linhas, R$ 338,4 milhões,
34 arquivos do Portal da Transparência. Em PostgreSQL: regras de risco
(compra acima do limite legal, fracionamento, valor fora da curva do
fornecedor), desvio robusto pela mediana, Lei de Benford e uma CTE
recursiva que liga unidades pelos fornecedores em comum. O resultado é
uma fila de auditoria: onde olhar primeiro.

**Sinal não é irregularidade.** Compra acima do limite pode ter
autorização, compra no sábado pode ser operação de campo e saque pode
ser a única forma de pagar numa aldeia. As regras dizem onde vale fazer
uma pergunta; quem responde é quem tem o processo na mão. Por isso
nenhuma consulta mostra o nome de quem usou o cartão.

## Como explicar em 1 minuto

1. **Problema:** o governo gasta mais de R$ 100 milhões por ano no
   cartão corporativo, em centenas de milhares de compras pequenas.
   Ninguém audita uma por uma. A pergunta é como ordenar a fila.
2. **Regras:** a Portaria Normativa MF 1.344/2023 limita cada despesa a
   5% do valor do art. 75, II da Lei 14.133 (R$ 3.274,60 em 2026). Daí
   saem as regras de compra acima do limite e de fracionamento (duas
   compras no mesmo fornecedor, no mesmo dia, que juntas passam do
   teto). Somam-se o valor atípico para o fornecedor (z robusto pela
   mediana e pelo MAD) e a compra no fim de semana.
3. **Estatística:** Lei de Benford no primeiro e nos dois primeiros
   dígitos, com o MAD de Nigrini, e a comparação entre unidades em vez
   de contra o zero absoluto (compra de cartão tem teto e preço de
   prateleira, e isso já tira o conjunto de Benford).
4. **Grafo:** unidades e fornecedores com sinais de limite viram um
   grafo, e uma CTE recursiva acha os componentes conexos: grupos de
   unidades que compram dos mesmos fornecedores com os mesmos sinais.
5. **Resultado:** uma nota por unidade, a média dos percentis de cada
   sinal, e as dez unidades onde um auditor começaria
   ([consulta 12](consultas/12_onde_olhar_primeiro.sql)).

## O que os dados mostram

Detalhe em [docs/conclusoes.md](docs/conclusoes.md); tabelas completas em
[RESPOSTAS.md](RESPOSTAS.md).

| | |
|---|---|
| Gasto total (34 meses) | R$ 338,4 milhões em 441.366 transações |
| Sigiloso (sem data, portador nem fornecedor) | 43,4% do valor, quase todo na Presidência e no Ministério da Justiça |
| Compras acima do limite | 5.017 (1,7% das compras), 19,5% do valor das compras |
| Logo abaixo do limite (95% a 100%) contra logo acima (100% a 105%) | 1.526 contra 384 compras: quatro vezes mais |
| Fracionamento no mesmo dia | 1.552 casos, 5.324 compras, R$ 8,1 milhões |
| Fracionamento em dias seguidos (escapa da regra do mesmo dia) | 776 casos, R$ 4,3 milhões |
| Compra sem fornecedor identificado | 19.447 compras, R$ 18,3 milhões |
| Compra paga a intermediário de pagamento (a loja real não aparece) | 7.909 compras, R$ 7,2 milhões |
| Benford, primeiro dígito, todas as compras | MAD 0,0059: conformidade próxima |
| Benford, dois primeiros dígitos | MAD 0,0022: não conformidade, por excesso de valores redondos (que começam com 30, 50, 80) |

## Arquitetura

```
extrair/cgu.py       34 zips da CGU -> dados/bruto/  (+ dados/versoes.csv com SHA-256)
extrair/amostra.py   10% das unidades, pseudonimizada -> dados/amostra/  (no git, 1 MB)
banco.py             esquema + carga mês a mês (substitui o mês, confere antes do COMMIT)

esquema/   controle (arquivo, carga_log), pouso, dimensões, limite legal, fato
carga/     dimensões e o mês, em SQL
camadas/   compra (com o limite do dia), sinais, Benford, rede
qualidade/ dez checagens, cada uma uma view
consultas/ doze perguntas, cada uma com pergunta, motivo e técnica no topo
```

- **O mês é a unidade de carga.** A CGU pode republicar o arquivo de um
  mês. Arquivo com o mesmo SHA-256 não é lido; com outro, o mês inteiro
  é substituído numa transação, e a `carga_log` guarda que aconteceu.
- **Três conferências antes do COMMIT:** toda linha é do mês do nome do
  arquivo, nenhuma se perdeu nos JOINs e a soma do fato é a soma do
  arquivo. Se uma falha, o mês volta ao que era (há teste).
- **O limite é uma tabela com vigência**, não uma constante: muda todo
  ano por decreto, e a compra de dezembro de 2025 usa o de 2025.

## Técnicas de SQL

| Técnica | Onde |
|---|---|
| CTE recursiva com `UNION` como condição de parada, componente conexo | [camadas/40_rede.sql](camadas/40_rede.sql) |
| Ilhas (gaps and islands) com `LAG` e soma acumulada | [consultas/06](consultas/06_fracionamento_em_dias_seguidos.sql) |
| Mediana e MAD com `percentile_cont`, z robusto | [camadas/20_sinais.sql](camadas/20_sinais.sql) |
| Benford com `GROUPING SETS` (por unidade e total numa passada só) | [camadas/30_benford.sql](camadas/30_benford.sql) |
| `percent_rank` para pôr regras de escala diferente na mesma régua | [consultas/12](consultas/12_onde_olhar_primeiro.sql) |
| `width_bucket` para o histograma em volta do limite | [consultas/04](consultas/04_logo_abaixo_do_limite.sql) |
| Agregação condicional com `FILTER` | [consultas/01](consultas/01_visao_geral.sql) |
| `DISTINCT ON` para "o maior de cada grupo" | [consultas/10](consultas/10_benford_por_unidade.sql) e [11](consultas/11_rede_de_fornecedores.sql) |
| Coluna gerada (`GENERATED ALWAYS AS ... STORED`) para tipo e limite | [esquema/03_dimensoes.sql](esquema/03_dimensoes.sql) |
| Dígito verificador de CNPJ em SQL puro | [qualidade/01_checagens.sql](qualidade/01_checagens.sql) |
| Funções `BEGIN ATOMIC` (corpo validado na criação) | camadas e qualidade |

## Qualidade dos dados

Cada checagem é uma view que devolve as linhas suspeitas. O teste planta
um erro de cada tipo e confere que só a checagem certa acusa.

| Checagem | Dados reais |
|---|---|
| Linhas e soma do fato iguais às do arquivo | 0 diferenças |
| Valor zero ou negativo | 0 |
| Data depois do mês do extrato | 0 |
| Lançamento mais de 60 dias antes do extrato | 4 |
| Sigilosa com dado aberto / aberta sem data ou portador | 0 / 0 |
| Compra sem fornecedor identificado | 19.447 |
| CNPJ com dígito verificador inválido | 0 |
| Linhas idênticas no mesmo mês (mantidas: dois almoços iguais são duas compras) | 5.968 grupos |

## Como rodar

Precisa de PostgreSQL 14 ou mais novo (funções `BEGIN ATOMIC`) e Python 3.11.

```bash
python -m venv .venv && .venv/Scripts/activate      # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                                # e ajuste a conexão

# só a amostra que está no repositório (segundos)
python banco.py --amostra
pytest
python responder.py --markdown amostra

# os dados completos (9 MB de zips, menos de 1 minuto de carga)
python extrair/cgu.py
python banco.py
python responder.py --markdown
```

O servidor da CGU fica atrás de um firewall que pede captcha depois de
uma rajada de pedidos. O `extrair/cgu.py` espera 10 segundos entre um
arquivo e outro, para no primeiro captcha e continua de onde parou na
próxima vez. O captcha não é contornado.

Mês novo saiu: `python extrair/cgu.py` e `python banco.py --continuar`.

## Privacidade

O Portal publica o nome de quem usou o cartão (Lei de Acesso à
Informação). Este repositório não repete:

- nenhuma consulta seleciona nome ou CPF de portador (há teste que lê o
  SQL e falha se aparecer);
- a amostra no git troca portador e favorecido pessoa física por
  "PORTADOR 1", "PESSOA FISICA 1" e um CPF mascarado sequencial;
- os zips completos ficam fora do git (`dados/bruto/` no `.gitignore`).

Unidade gestora e fornecedor pessoa jurídica aparecem: são órgão público
e empresa contratada, e é sobre eles que as perguntas são.

## Estrutura

```
banco.py, responder.py      carga e respostas
extrair/                    download e amostra
esquema/ carga/ camadas/ qualidade/ consultas/   o SQL, na ordem em que roda
tests/                      71 testes: carga, regras, qualidade, amostra
docs/decisoes.md            por que cada escolha
docs/conclusoes.md          o que os números dizem e o que não dizem
docs/perguntas-de-entrevista.md
```

## Fonte

[Portal da Transparência, Cartão de Pagamento do Governo Federal](https://portaldatransparencia.gov.br/download-de-dados/cpgf),
CGU, publicado em 11/12/2026. Limites: Portaria Normativa MF 1.344/2023 e
os Decretos 11.317/2022, 11.871/2023, 12.343/2024 e 12.807/2025.

## Treino

[docs/perguntas-de-entrevista.md](docs/perguntas-de-entrevista.md): as
perguntas que este projeto costuma gerar numa entrevista, com resposta.
