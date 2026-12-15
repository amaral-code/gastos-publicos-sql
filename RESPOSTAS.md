# Respostas

Arquivos do cartão corporativo (CPGF) de janeiro de 2024 a outubro de 2026, carregados por `python banco.py`. Nenhuma tabela mostra o nome de portador. Não edite à mão: regere com `python responder.py --markdown`.

## Qualidade dos dados

Linhas suspeitas que cada checagem encontrou nos dados reais.

| checagem | linhas |
|---|---|
| `q01_linhas_diferentes_do_arquivo` | 0 |
| `q02_soma_diferente_do_arquivo` | 0 |
| `q03_valor_nao_positivo` | 0 |
| `q04_data_depois_do_extrato` | 0 |
| `q05_lancamento_atrasado` | 4 |
| `q06_sigilosa_com_dado_aberto` | 0 |
| `q07_aberta_sem_data_ou_portador` | 0 |
| `q08_compra_sem_fornecedor` | 19.447 |
| `q09_cnpj_invalido` | 0 |
| `q10_linhas_identicas` | 5968 |

## 01 visao_geral

Pergunta: quanto o governo federal gasta no cartão corporativo, e em quê? Por que importa: é a régua para o resto. Sinal de R$ 1 milhão é muito ou pouco dependendo do total. Técnica: agregação condicional (FILTER) por ano do extrato. O ano do extrato, e não o da compra, porque a sigilosa não tem data. 2026 vai até outubro. Valores em R$ mil.

[SQL](consultas/01_visao_geral.sql)

| ano | transacoes | total | sigiloso_pct | saque_pct | compra_pct | compra_sem_fornecedor_pct | compra_via_intermediario_pct | portadores | unidades |
|---|---|---|---|---|---|---|---|---|---|
| 2024 | 143.849 | 111.803 | 49,6 | 5,5 | 44,9 | 8,8 | 6,7 | 5852 | 1148 |
| 2025 | 160.799 | 122.253 | 41,4 | 7,6 | 51 | 11 | 3 | 6136 | 1215 |
| 2026 | 136.718 | 104.327 | 39,2 | 7,5 | 53,3 | 12,6 | 3,5 | 6055 | 1219 |

## 02 orgaos

Pergunta: quais órgãos mais gastam no cartão, e quanto disso é sigiloso? Por que importa: a sigilosa não passa por nenhuma regra deste repositório (não tem data nem fornecedor). Saber onde ela se concentra diz onde a análise é cega. Técnica: agregação por órgão superior com participação no total (função de janela sobre o agregado). Os 34 meses; R$ mil.

[SQL](consultas/02_orgaos.sql)

| orgao_superior | total | do_total_pct | sigiloso_pct | unidades |
|---|---|---|---|---|
| Ministério da Justiça e Segurança Pública | 104.967 | 31 | 77,7 | 69 |
| Presidência da República | 63.604 | 18,8 | 98,5 | 9 |
| Ministério da Defesa | 51.260 | 15,1 | 0,1 | 454 |
| Ministério da Educação | 39.268 | 11,6 | 0 | 400 |
| Ministério do Planejamento e Orçamento | 22.559 | 6,7 | 0 | 31 |
| Ministério do Meio Ambiente e Mudança do Cl | 10.103 | 3 | 0 | 32 |
| Ministério da Fazenda | 8715 | 2,6 | 31 | 47 |
| Ministério do Desenvolvimento Agrário e Agr | 7160 | 2,1 | 0 | 47 |
| Ministério da Saúde | 5959 | 1,8 | 0 | 57 |
| Ministério da Agricultura e Pecuária | 5140 | 1,5 | 0 | 57 |
| Ministério de Minas e Energia | 3165 | 0,9 | 0 | 10 |
| Ministério da Ciência, Tecnologia e Inovaç | 3114 | 0,9 | 0 | 22 |

## 03 saques

Pergunta: quais unidades usam o cartão mais para sacar dinheiro do que para comprar? Por que importa: o saque é a exceção na regra do cartão (o pagamento direto deixa o fornecedor registrado; o dinheiro vivo, não). Unidade que saca muito gasta sem deixar rastro de para quem pagou. Técnica: participação do saque no gasto aberto (sem as sigilosas), com piso de R$ 50 mil para não ranquear unidade pequena por acaso. Os 34 meses; R$ mil.

[SQL](consultas/03_saques.sql)

| unidade_gestora | unidade | orgao_superior | gasto_aberto | sacado | saque_pct | saques |
|---|---|---|---|---|---|---|
| 114606 | SUPERINTENDENCIA ESTADUAL DO IBGE NO PAR | Ministério do Planejamento e O | 3177 | 2608 | 82,1 | 3432 |
| 114607 | SUPERINTENDENCIA ESTADUAL DO IBGE NO AMA | Ministério do Planejamento e O | 967 | 791 | 81,7 | 964 |
| 114604 | SUPERINTENDENCIA ESTADUAL DO IBGE NO AMA | Ministério do Planejamento e O | 4721 | 3789 | 80,3 | 4313 |
| 240002 | 2A.COMISSAO BRASILEIRA DEMARCADORA DE LI | Ministério das Relações Exteri | 117 | 93 | 79,4 | 95 |
| 114619 | SUPERINTENDENCIA ESTADUAL DO IBGE NO ES | Ministério do Planejamento e O | 405 | 312 | 77 | 521 |
| 114625 | SUPERINTENDENCIA DO IBGE NO RIO GRANDE D | Ministério do Planejamento e O | 1236 | 845 | 68,4 | 2010 |
| 114609 | SUPERINTENDENCIA ESTADUAL DO IBGE NO PIA | Ministério do Planejamento e O | 196 | 132 | 67,5 | 289 |
| 114603 | SUPERINTENDENCIA ESTADUAL DO IBGE NO AC | Ministério do Planejamento e O | 240 | 156 | 65 | 235 |
| 114639 | SUPERINTENDENCIA ESTADUAL EM TOCANTINS | Ministério do Planejamento e O | 447 | 289 | 64,8 | 400 |
| 114608 | SUPERINTENDENCIA ESTADUAL DO IBGE NO MAR | Ministério do Planejamento e O | 1215 | 694 | 57,2 | 1556 |
| 114623 | SUPERINTENDENCIA ESTADUAL DO IBGE NO PAR | Ministério do Planejamento e O | 834 | 463 | 55,5 | 926 |
| 114624 | SUPERINTENDENCIA ESTADUAL IBGE SANTA CAT | Ministério do Planejamento e O | 697 | 384 | 55,2 | 571 |

## 04 logo_abaixo_do_limite

Pergunta: as compras se amontoam logo abaixo do limite de pequeno vulto? Por que importa: se o teto não influenciasse ninguém, a faixa de 90% a 100% do limite teria mais ou menos tantas compras quanto a de 100% a 110%. Muito mais compras logo abaixo é o desenho de quem ajusta o valor para caber. Técnica: largura da faixa em proporção do limite do dia (o limite muda todo ano), contagem por faixa de 5 pontos percentuais com width_bucket. A razão compara as duas faixas vizinhas ao limite.

[SQL](consultas/04_logo_abaixo_do_limite.sql)

| do_limite | compras | valor_mil | barra |
|---|---|---|---|
| 70% a 75% | 1500 | 3412 | ##################################### |
| 75% a 80% | 1570 | 3838 | ####################################### |
| 80% a 85% | 1285 | 3318 | ################################ |
| 85% a 90% | 1267 | 3501 | ############################### |
| 90% a 95% | 1452 | 4246 | #################################### |
| 95% a 100% | 1514 | 4628 | ##################################### |
| 100% a 105% | 396 | 1259 | ######### |
| 105% a 110% | 292 | 989 | ####### |
| 110% a 115% | 283 | 997 | ####### |
| 115% a 120% | 256 | 945 | ###### |
| 120% a 125% | 246 | 946 | ###### |
| 125% a 130% | 211 | 840 | ##### |

## 05 fracionamento

Pergunta: onde aparece compra dividida no mesmo dia para caber no limite? Por que importa: é a irregularidade mais citada pela CGU e pelo TCU no uso do cartão. Duas notas de R$ 2.000 no mesmo fornecedor e no mesmo dia são, na prática, uma compra de R$ 4.000. Técnica: a regra R2 (camadas/20_sinais.sql), agregada por unidade. A regra já deixa de fora o intermediário de pagamento. R$ mil.

[SQL](consultas/05_fracionamento.sql)

| unidade_gestora | unidade | dias_fracionados | compras | valor | fornecedores |
|---|---|---|---|---|---|
| 373030 | SUPERINT.REG.DO NORDESTE DO PARA - SR(01 | 99 | 578 | 539 | 37 |
| 373085 | SUPERINTEND. REGIONAL DE TOCANTINS - SR( | 71 | 274 | 469,9 | 4 |
| 200334 | COORDENACAO GERAL DE ADMINISTRACAO CGAD/ | 57 | 396 | 758,5 | 6 |
| 791010 | CENTRO DE INTENDEN. DA MARINHA EM NITERO | 56 | 172 | 271,2 | 44 |
| 443033 | INSTITUTO CHICO MENDES - SEDE | 49 | 168 | 280,6 | 42 |
| 160321 | ESTABELECIMENTO CENTRAL DE TRANSPORTE | 39 | 161 | 172,4 | 32 |
| 153056 | UNIVERSIDADE FEDERAL FLUMINENSE | 39 | 95 | 154,4 | 31 |
| 114604 | SUPERINTENDENCIA ESTADUAL DO IBGE NO AMA | 37 | 213 | 225,3 | 15 |
| 160098 | BASE ADMINISTRATIVA DO CMDO DE OP ESPECI | 29 | 99 | 188,6 | 21 |
| 366003 | GRUPO HOSPITALAR CONCEICAO S.A | 29 | 88 | 125,7 | 18 |
| 193099 | IBAMA-INST.BRAS.DO MEIO AMB.E DOS REC.NA | 27 | 98 | 154,5 | 22 |
| 153080 | UNIVERSIDADE FEDERAL DE PERNAMBUCO | 25 | 62 | 121,1 | 15 |

## 06 fracionamento_em_dias_seguidos

Pergunta: quanto fracionamento escapa da regra do mesmo dia, espalhado em dias seguidos? Por que importa: quem conhece a regra divide a compra em segunda e terça. Se a regra do mesmo dia acha X, esta mostra quanto há além de X. Técnica: ilhas (gaps and islands). Para cada unidade e fornecedor, as compras em ordem de data; uma ilha nova começa quando a distância para a compra anterior passa de 2 dias (LAG, e uma soma acumulada dos começos de ilha vira o número dela). Ilha suspeita: mais de um dia, cada compra dentro do limite e a soma acima dele. "Mesmo dia" aqui conta menos casos que a regra R2: quando há compra no dia seguinte, a ilha engole o dia e passa para "dias seguidos".

[SQL](consultas/06_fracionamento_em_dias_seguidos.sql)

| padrao | casos | compras | valor_mil | dias_em_media |
|---|---|---|---|---|
| mesmo dia | 1230 | 3830 | 5899 | 1 |
| dias seguidos | 776 | 4092 | 4322 | 3,1 |

## 07 valor_atipico

Pergunta: quais compras ficam mais longe do que o fornecedor costuma cobrar? Por que importa: um fornecedor que recebe R$ 150 por compra e de repente recebe R$ 4.000 merece uma pergunta. Erro de digitação, compra fora do ramo ou preço fora de mercado aparecem aqui. Técnica: a regra R3 (z robusto pela mediana e pelo MAD). Mostra o fornecedor (empresa, CNPJ é público) e a unidade; o portador não.

[SQL](consultas/07_valor_atipico.sql)

| unidade_gestora | fornecedor | data | valor | detalhe |
|---|---|---|---|---|
| 160213 | CURINGA PNEUMATICOS LTDA | 2025-11-14 | 36.428 | mediana do fornecedor R$ 565,00 em 21 compras; z robusto 49,9 |
| 160213 | CURINGA PNEUMATICOS LTDA | 2025-11-14 | 36.409 | mediana do fornecedor R$ 565,00 em 21 compras; z robusto 49,8 |
| 791010 | B.FACIL SERVICOS E TECNOLOGIA S.A | 2025-04-25 | 25.900 | mediana do fornecedor R$ 400,00 em 36 compras; z robusto 59,8 |
| 160213 | CURINGA PNEUMATICOS LTDA | 2025-11-14 | 25.131 | mediana do fornecedor R$ 565,00 em 21 compras; z robusto 34,2 |
| 691500 | JC REFRIGERACAO E COMERCIO LTDA | 2025-11-19 | 24.133 | mediana do fornecedor R$ 378,78 em 28 compras; z robusto 46,3 |
| 160524 | R M DE SOUZA | 2024-03-15 | 21.100 | mediana do fornecedor R$ 1789,00 em 77 compras; z robusto 11,0 |
| 200334 | GOL LINHAS AEREAS S.A. | 2026-09-29 | 18.523,20 | mediana do fornecedor R$ 2233,52 em 263 compras; z robusto 22,0 |
| 443055 | BICHO PURO COMERCIO VAREJISTA DE PR | 2026-08-24 | 17.600 | mediana do fornecedor R$ 1713,00 em 29 compras; z robusto 9,3 |
| 160447 | JZAGO MATERIAIS DE CONSTRUCAO LTDA. | 2024-06-21 | 17.576 | mediana do fornecedor R$ 75,50 em 22 compras; z robusto 218,7 |
| 200334 | GOL LINHAS AEREAS S.A. | 2026-09-30 | 16.536,48 | mediana do fornecedor R$ 2233,52 em 263 compras; z robusto 19,3 |
| 160136 | R M DE SOUZA | 2024-03-14 | 15.000 | mediana do fornecedor R$ 1789,00 em 77 compras; z robusto 7,5 |
| 160026 | L. N. DOS S. MOREIRA COMERCIO E SER | 2024-10-10 | 15.000 | mediana do fornecedor R$ 2033,75 em 26 compras; z robusto 6,8 |

## 08 benford_primeiro_digito

Pergunta: os valores das compras seguem a Lei de Benford no primeiro dígito? Por que importa: é o teste clássico de auditoria para valor inventado. Antes de usar por unidade, é preciso saber se o conjunto inteiro segue a lei: se nem o todo segue, o desvio de uma unidade não quer dizer nada. Técnica: benford(1) (camadas/30_benford.sql): proporção observada por dígito contra log10(1 + 1/d). Todas as compras abertas dos 34 meses.

[SQL](consultas/08_benford_primeiro_digito.sql)

| digito | compras | observada_pct | esperada_pct | diferenca_pp |
|---|---|---|---|---|
| 1 | 290.687 | 30,5 | 30,1 | 0,4 |
| 2 | 290.687 | 19,2 | 17,6 | 1,6 |
| 3 | 290.687 | 13,1 | 12,5 | 0,6 |
| 4 | 290.687 | 8,9 | 9,7 | -0,8 |
| 5 | 290.687 | 7,3 | 7,9 | -0,6 |
| 6 | 290.687 | 5,9 | 6,7 | -0,8 |
| 7 | 290.687 | 5,6 | 5,8 | -0,2 |
| 8 | 290.687 | 4,9 | 5,1 | -0,2 |
| 9 | 290.687 | 4,5 | 4,6 | 0 |

## 09 benford_dois_digitos

Pergunta: quais pares de primeiros dígitos aparecem muito mais do que Benford prevê? Por que importa: o teste de dois dígitos é o que Nigrini recomenda para auditoria, porque mostra o valor que se repete. Um excesso em 29, 49 e 99 é preço de prateleira (R$ 29,90); um excesso logo abaixo de um teto é outra coisa. Técnica: benford(2) no total, os dez maiores excessos em pontos percentuais, e o MAD do conjunto com a classificação de Nigrini.

[SQL](consultas/09_benford_dois_digitos.sql)

| digitos | observada_pct | esperada_pct | vezes_o_esperado | mad_do_conjunto | conformidade |
|---|---|---|---|---|---|
| 30 | 2,42 | 1,42 | 1,70 | 0,00221 | não conformidade |
| 50 | 1,76 | 0,86 | 2,05 | 0,00221 | não conformidade |
| 20 | 3,01 | 2,12 | 1,42 | 0,00221 | não conformidade |
| 80 | 1,42 | 0,54 | 2,63 | 0,00221 | não conformidade |
| 10 | 4,94 | 4,14 | 1,19 | 0,00221 | não conformidade |
| 60 | 1,40 | 0,72 | 1,95 | 0,00221 | não conformidade |
| 15 | 3,36 | 2,80 | 1,20 | 0,00221 | não conformidade |
| 70 | 1,15 | 0,62 | 1,87 | 0,00221 | não conformidade |
| 40 | 1,58 | 1,07 | 1,47 | 0,00221 | não conformidade |
| 25 | 2,16 | 1,70 | 1,27 | 0,00221 | não conformidade |

## 10 benford_por_unidade

Pergunta: quais unidades mais se afastam de Benford, comparadas com as outras? Por que importa: compra de cartão tem teto e preço de prateleira, e o conjunto inteiro já sai de Benford por isso. A comparação justa é entre unidades: a que se afasta muito mais do que as outras é a que pede explicação. Técnica: MAD do primeiro dígito por unidade (só unidade com 300 ou mais compras), posição em percentil entre as unidades (percent_rank) e o dígito que mais sobra em cada uma (DISTINCT ON).

[SQL](consultas/10_benford_por_unidade.sql)

| unidade_gestora | unidade | compras | mad | percentil | conformidade | digito_que_sobra | sobra_pp |
|---|---|---|---|---|---|---|---|
| 110001 | SECRETARIA DE ADMINISTRACAO/PR | 1075 | 0,10082 | 100 | não conformidade | 2 | 45,4 |
| 373055 | SUPERINTENDENCIA REG.DE MINAS GERAIS-SR( | 654 | 0,09827 | 100 | não conformidade | 9 | 35,8 |
| 400056 | SECRETARIA DE INSPECAO DO TRABALHO - SIT | 4810 | 0,08787 | 99 | não conformidade | 3 | 21,5 |
| 373080 | SUPERINTENDENCIA REGIONAL DE GOIAS - SR( | 2109 | 0,08389 | 99 | não conformidade | 3 | 19,4 |
| 114608 | SUPERINTENDENCIA ESTADUAL DO IBGE NO MAR | 2162 | 0,07498 | 98 | não conformidade | 2 | 20,2 |
| 114607 | SUPERINTENDENCIA ESTADUAL DO IBGE NO AMA | 386 | 0,06643 | 98 | não conformidade | 2 | 20,5 |
| 133088 | SUPERINT. REGIONAL DO DF E ENTORNO-SR(28 | 509 | 0,06321 | 97 | não conformidade | 2 | 16,8 |
| 110511 | CENTRO GESTOR OP. SISTEMA PROTECAO AMAZO | 559 | 0,05746 | 97 | não conformidade | 3 | 16,5 |
| 373085 | SUPERINTEND. REGIONAL DE TOCANTINS - SR( | 684 | 0,05382 | 97 | não conformidade | 1 | 18,7 |
| 533013 | SUPERINTEND. DO DESENVOLVIMENTO DA AMAZO | 464 | 0,05334 | 96 | não conformidade | 1 | 12,1 |
| 160120 | 4º DEPOSITO DE SUPRIMENTO | 470 | 0,05010 | 96 | não conformidade | 3 | 19,2 |
| 200394 | SUPERINTENDENCIA REGIONAL NO ESTADO DO R | 393 | 0,04847 | 95 | não conformidade | 8 | 9,9 |

## 11 rede_de_fornecedores

Pergunta: há grupos de unidades ligadas pelos mesmos fornecedores com compras acima do limite ou fracionadas? Por que importa: se o mesmo fornecedor aparece em sinais de várias unidades, o assunto pode ser o fornecedor ou um jeito de comprar do órgão, e não um servidor isolado. Técnica: componente conexo por CTE recursiva (componentes(), em camadas/40_rede.sql), sem fornecedor ligado a mais de 2 unidades (as redes nacionais juntariam tudo). Os 5 maiores grupos, com o órgão que mais aparece em cada um (DISTINCT ON sobre a contagem).

[SQL](consultas/11_rede_de_fornecedores.sql)

| grupo | unidades | fornecedores | orgao_mais_comum | unidades_do_orgao |
|---|---|---|---|---|
| 1 | 85 | 1384 | Ministério da Defesa | 61 |
| 2 | 14 | 129 | Ministério da Defesa | 10 |
| 3 | 3 | 19 | Ministério da Defesa | 2 |
| 4 | 2 | 35 | Ministério da Justiça e Segurança Públic | 1 |
| 5 | 2 | 24 | Ministério da Educação | 1 |

## 12 onde_olhar_primeiro

Pergunta: se um auditor tivesse tempo para dez unidades, quais seriam? Por que importa: cada regra sozinha tem falso positivo. Unidade que aparece em várias regras ao mesmo tempo é onde a chance de achar algo é maior, e é isso que uma fila de auditoria precisa. Técnica: taxa de cada sinal por 100 compras da unidade, convertida em percentil entre as unidades (percent_rank), e a média dos percentis. Percentil e não a taxa crua, para uma regra com taxa alta (fim de semana) não engolir as outras. Fim de semana pesa metade: é o sinal mais fraco. Só unidade com 200 ou mais compras abertas.

[SQL](consultas/12_onde_olhar_primeiro.sql)

| unidade_gestora | unidade | compras | acima_pct | fracionada_pct | atipica_pct | fim_de_semana_pct | nota |
|---|---|---|---|---|---|---|---|
| 160026 | COMANDO DA 22ª BRIGADA DE INFANTARIA D | 252 | 19,4 | 5,6 | 1,2 | 12,3 | 93 |
| 160016 | COMANDO DO COMANDO MILITAR DA AMAZONIA | 727 | 10 | 3,4 | 2,1 | 10 | 92 |
| 160161 | 2º BATALHAO DE INFANTARIA DE SELVA | 333 | 4,5 | 7,2 | 0,9 | 20,1 | 90 |
| 200382 | SUPERINTENDENCIA REGIONAL NO ESTADO DO | 605 | 11,2 | 2,8 | 1,5 | 5,5 | 89 |
| 791010 | CENTRO DE INTENDEN. DA MARINHA EM NITE | 5414 | 5,1 | 3,2 | 2,7 | 5,9 | 89 |
| 200334 | COORDENACAO GERAL DE ADMINISTRACAO CGA | 2100 | 17,2 | 18,9 | 0,4 | 16,4 | 88 |
| 160167 | 53º BATALHAO DE INFANTARIA DE SELVA | 244 | 17,2 | 2,5 | 0,8 | 11,1 | 87 |
| 160249 | ACADEMIA MILITAR DAS AGULHAS NEGRAS | 610 | 6,6 | 4,1 | 1 | 5,1 | 87 |
| 731060 | CENTRO DE INTEND. DA MARINHA PARADA DE | 1318 | 5,2 | 2,9 | 1,4 | 7,1 | 87 |
| 160170 | COMANDO 23ª BRIGADA DE INFANTARIA DE S | 583 | 2,2 | 2,1 | 2,7 | 14,2 | 86 |
