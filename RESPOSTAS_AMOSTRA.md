# Respostas (amostra de 10% das unidades)

Amostra de 10% das unidades gestoras, pseudonimizada (`dados/amostra`). Serve para o CI provar que as consultas rodam: os números de verdade estão em RESPOSTAS.md. Não edite à mão: o CI regera este arquivo e falha se ele mudar.

## Qualidade dos dados

Linhas suspeitas que cada checagem encontrou nos dados reais.

| checagem | linhas |
|---|---|
| `q01_linhas_diferentes_do_arquivo` | 0 |
| `q02_soma_diferente_do_arquivo` | 0 |
| `q03_valor_nao_positivo` | 0 |
| `q04_data_depois_do_extrato` | 0 |
| `q05_lancamento_atrasado` | 1 |
| `q06_sigilosa_com_dado_aberto` | 0 |
| `q07_aberta_sem_data_ou_portador` | 0 |
| `q08_compra_sem_fornecedor` | 1966 |
| `q09_cnpj_invalido` | 0 |
| `q10_linhas_identicas` | 614 |

## 01 visao_geral

Pergunta: quanto o governo federal gasta no cartão corporativo, e em quê? Por que importa: é a régua para o resto. Sinal de R$ 1 milhão é muito ou pouco dependendo do total. Técnica: agregação condicional (FILTER) por ano do extrato. O ano do extrato, e não o da compra, porque a sigilosa não tem data. 2026 vai até outubro. Valores em R$ mil.

[SQL](consultas/01_visao_geral.sql)

| ano | transacoes | total | sigiloso_pct | saque_pct | compra_pct | compra_sem_fornecedor_pct | compra_via_intermediario_pct | portadores | unidades |
|---|---|---|---|---|---|---|---|---|---|
| 2024 | 17.863 | 21.111 | 75,6 | 2,6 | 21,8 | 6,3 | 7 | 568 | 123 |
| 2025 | 21.356 | 27.376 | 77,1 | 2,5 | 20,5 | 8,8 | 4,5 | 577 | 125 |
| 2026 | 18.672 | 18.755 | 67,1 | 3,7 | 29,2 | 11,1 | 3,7 | 602 | 122 |

## 02 orgaos

Pergunta: quais órgãos mais gastam no cartão, e quanto disso é sigiloso? Por que importa: a sigilosa não passa por nenhuma regra deste repositório (não tem data nem fornecedor). Saber onde ela se concentra diz onde a análise é cega. Técnica: agregação por órgão superior com participação no total (função de janela sobre o agregado). Os 34 meses; R$ mil.

[SQL](consultas/02_orgaos.sql)

| orgao_superior | total | do_total_pct | sigiloso_pct | unidades |
|---|---|---|---|---|
| Presidência da República | 44.997 | 66,9 | 100 | 3 |
| Ministério da Justiça e Segurança Pública | 6990 | 10,4 | 66,5 | 10 |
| Ministério da Educação | 3163 | 4,7 | 0 | 42 |
| Ministério do Desenvolvimento Agrário e Agr | 2393 | 3,6 | 0 | 4 |
| Ministério do Planejamento e Orçamento | 2066 | 3,1 | 0 | 5 |
| Ministério da Defesa | 1911 | 2,8 | 0 | 39 |
| Ministério de Minas e Energia | 998 | 1,5 | 0 | 1 |
| Ministério da Ciência, Tecnologia e Inovaç | 929 | 1,4 | 0 | 6 |
| Ministério da Agricultura e Pecuária | 829 | 1,2 | 0 | 8 |
| Ministério do Meio Ambiente e Mudança do Cl | 818 | 1,2 | 0 | 5 |
| Ministério das Cidades | 577 | 0,9 | 0 | 1 |
| Ministério da Saúde | 451 | 0,7 | 0 | 3 |

## 03 saques

Pergunta: quais unidades usam o cartão mais para sacar dinheiro do que para comprar? Por que importa: o saque é a exceção na regra do cartão (o pagamento direto deixa o fornecedor registrado; o dinheiro vivo, não). Unidade que saca muito gasta sem deixar rastro de para quem pagou. Técnica: participação do saque no gasto aberto (sem as sigilosas), com piso de R$ 50 mil para não ranquear unidade pequena por acaso. Os 34 meses; R$ mil.

[SQL](consultas/03_saques.sql)

| unidade_gestora | unidade | orgao_superior | gasto_aberto | sacado | saque_pct | saques |
|---|---|---|---|---|---|---|
| 114619 | SUPERINTENDENCIA ESTADUAL DO IBGE NO ES | Ministério do Planejamento e O | 405 | 312 | 77 | 521 |
| 114609 | SUPERINTENDENCIA ESTADUAL DO IBGE NO PIA | Ministério do Planejamento e O | 196 | 132 | 67,5 | 289 |
| 114603 | SUPERINTENDENCIA ESTADUAL DO IBGE NO AC | Ministério do Planejamento e O | 240 | 156 | 65 | 235 |
| 200382 | SUPERINTENDENCIA REGIONAL NO ESTADO DO A | Ministério da Justiça e Segura | 1296 | 499 | 38,5 | 526 |
| 114618 | SUPERINTENDENCIA ESTADUAL IBGE MINAS GER | Ministério do Planejamento e O | 1033 | 290 | 28,1 | 1680 |
| 130029 | SUPERINT.DE AGRICULTURA E PECUARIA - SFA | Ministério da Agricultura e Pe | 67 | 16 | 23,4 | 19 |
| 114615 | SUPERINTENDENCIA ESTADUAL DO IBGE EM ALA | Ministério do Planejamento e O | 192 | 42 | 22 | 155 |
| 130094 | SUPERINT.DE AGRICULTURA E PECUARIA - SFA | Ministério da Agricultura e Pe | 355 | 74 | 21 | 104 |
| 200352 | SUPERINTENDENCIA REGIONAL NO ESTADO DO E | Ministério da Justiça e Segura | 288 | 54 | 18,7 | 62 |
| 183025 | SUPERINTENDENCIA DO INMETRO NO ESTADO DE | Ministério do Desenvolvimento, | 70 | 12 | 17,1 | 36 |
| 373030 | SUPERINT.REG.DO NORDESTE DO PARA - SR(01 | Ministério do Desenvolvimento | 2251 | 207 | 9,2 | 233 |
| 170109 | DELEGACIA DA RFB EM CAMPO GRANDE | Ministério da Fazenda | 289 | 26 | 8,9 | 45 |

## 04 logo_abaixo_do_limite

Pergunta: as compras se amontoam logo abaixo do limite de pequeno vulto? Por que importa: se o teto não influenciasse ninguém, a faixa de 90% a 100% do limite teria mais ou menos tantas compras quanto a de 100% a 110%. Muito mais compras logo abaixo é o desenho de quem ajusta o valor para caber. Técnica: largura da faixa em proporção do limite do dia (o limite muda todo ano), contagem por faixa de 5 pontos percentuais com width_bucket. A razão compara as duas faixas vizinhas ao limite.

[SQL](consultas/04_logo_abaixo_do_limite.sql)

| do_limite | compras | valor_mil | barra |
|---|---|---|---|
| 70% a 75% | 150 | 342 | ### |
| 75% a 80% | 147 | 355 | ### |
| 80% a 85% | 99 | 255 | ## |
| 85% a 90% | 98 | 270 | ## |
| 90% a 95% | 140 | 413 | ### |
| 95% a 100% | 154 | 473 | ### |
| 100% a 105% | 33 | 107 |  |
| 105% a 110% | 23 | 77 |  |
| 110% a 115% | 27 | 95 |  |
| 115% a 120% | 18 | 67 |  |
| 120% a 125% | 10 | 39 |  |
| 125% a 130% | 13 | 52 |  |

## 05 fracionamento

Pergunta: onde aparece compra dividida no mesmo dia para caber no limite? Por que importa: é a irregularidade mais citada pela CGU e pelo TCU no uso do cartão. Duas notas de R$ 2.000 no mesmo fornecedor e no mesmo dia são, na prática, uma compra de R$ 4.000. Técnica: a regra R2 (camadas/20_sinais.sql), agregada por unidade. A regra já deixa de fora o intermediário de pagamento. R$ mil.

[SQL](consultas/05_fracionamento.sql)

| unidade_gestora | unidade | dias_fracionados | compras | valor | fornecedores |
|---|---|---|---|---|---|
| 373030 | SUPERINT.REG.DO NORDESTE DO PARA - SR(01 | 99 | 578 | 539 | 37 |
| 193099 | IBAMA-INST.BRAS.DO MEIO AMB.E DOS REC.NA | 27 | 98 | 154,5 | 22 |
| 742050 | CENTRO DE INTEND. TECNOL. DA MARINHA EM | 13 | 39 | 64,4 | 11 |
| 155904 | HOSPITAL DAS CLINICAS DA UFG | 12 | 29 | 56,3 | 6 |
| 200382 | SUPERINTENDENCIA REGIONAL NO ESTADO DO A | 8 | 17 | 37,2 | 7 |
| 114618 | SUPERINTENDENCIA ESTADUAL IBGE MINAS GER | 6 | 13 | 25,3 | 6 |
| 130072 | SUPERINT.DE AGRICULTURA E PECUARIA - SFA | 4 | 11 | 23,9 | 2 |
| 130094 | SUPERINT.DE AGRICULTURA E PECUARIA - SFA | 4 | 13 | 23,2 | 4 |
| 200121 | SUPERINTENDENCIA DA PRF EM GOIAS | 4 | 8 | 19,3 | 4 |
| 275057 | CIA.BRASILEIRA DE TRENS URBANOS-STU/REC | 4 | 14 | 16,4 | 1 |
| 495110 | COMPANHIA DE PESQUISA DE RECURSOS MINERA | 4 | 8 | 14,3 | 2 |
| 120630 | GRUPAMENTO DE APOIO DE MANAUS | 4 | 10 | 13,9 | 4 |

## 06 fracionamento_em_dias_seguidos

Pergunta: quanto fracionamento escapa da regra do mesmo dia, espalhado em dias seguidos? Por que importa: quem conhece a regra divide a compra em segunda e terça. Se a regra do mesmo dia acha X, esta mostra quanto há além de X. Técnica: ilhas (gaps and islands). Para cada unidade e fornecedor, as compras em ordem de data; uma ilha nova começa quando a distância para a compra anterior passa de 2 dias (LAG, e uma soma acumulada dos começos de ilha vira o número dela). Ilha suspeita: mais de um dia, cada compra dentro do limite e a soma acima dele. "Mesmo dia" aqui conta menos casos que a regra R2: quando há compra no dia seguinte, a ilha engole o dia e passa para "dias seguidos".

[SQL](consultas/06_fracionamento_em_dias_seguidos.sql)

| padrao | casos | compras | valor_mil | dias_em_media |
|---|---|---|---|---|
| mesmo dia | 181 | 688 | 898 | 1 |
| dias seguidos | 70 | 454 | 447 | 2,7 |

## 07 valor_atipico

Pergunta: quais compras ficam mais longe do que o fornecedor costuma cobrar? Por que importa: um fornecedor que recebe R$ 150 por compra e de repente recebe R$ 4.000 merece uma pergunta. Erro de digitação, compra fora do ramo ou preço fora de mercado aparecem aqui. Técnica: a regra R3 (z robusto pela mediana e pelo MAD). Mostra o fornecedor (empresa, CNPJ é público) e a unidade; o portador não.

[SQL](consultas/07_valor_atipico.sql)

| unidade_gestora | fornecedor | data | valor | detalhe |
|---|---|---|---|---|
| 791540 | OSMAG-RIO E STOCK FRIO COMERCIO DE | 2026-06-25 | 4475 | mediana do fornecedor R$ 319,63 em 22 compras; z robusto 10,2 |
| 154045 | SENDAS DISTRIBUIDORA S/A | 2024-08-05 | 4053,27 | mediana do fornecedor R$ 148,61 em 157 compras; z robusto 32,6 |
| 158489 | PARAISO COMERCIO VAREJ PROD AGROPEC | 2026-05-28 | 2958,66 | mediana do fornecedor R$ 403,35 em 25 compras; z robusto 6,4 |
| 158489 | PARAISO COMERCIO VAREJ PROD AGROPEC | 2026-02-02 | 2908,40 | mediana do fornecedor R$ 403,35 em 25 compras; z robusto 6,3 |
| 240137 | FERREIRA COSTA & CIA LTDA | 2026-08-21 | 2651,62 | mediana do fornecedor R$ 310,50 em 65 compras; z robusto 7,0 |
| 113204 | BMB MATERIAL DE CONSTRUCAO S.A. | 2024-07-26 | 2376,73 | mediana do fornecedor R$ 169,90 em 63 compras; z robusto 13,2 |
| 742050 | LEROY MERLIN COMPANHIA BRASILEIRA D | 2024-11-07 | 2244,08 | mediana do fornecedor R$ 336,87 em 30 compras; z robusto 6,0 |
| 742050 | ANTONIO APARECIDO DE SOUZA | 2025-09-11 | 2200 | mediana do fornecedor R$ 256,50 em 20 compras; z robusto 11,8 |
| 742050 | ANTONIO APARECIDO DE SOUZA | 2025-03-10 | 2026 | mediana do fornecedor R$ 256,50 em 20 compras; z robusto 10,7 |
| 130094 | SENDAS DISTRIBUIDORA S/A | 2025-02-11 | 2000 | mediana do fornecedor R$ 293,11 em 31 compras; z robusto 7,7 |
| 495110 | LOJA ELETRICA LTDA | 2026-04-14 | 1998,56 | mediana do fornecedor R$ 173,07 em 32 compras; z robusto 11,0 |
| 130094 | SENDAS DISTRIBUIDORA S/A | 2024-11-11 | 1990 | mediana do fornecedor R$ 293,11 em 31 compras; z robusto 7,7 |

## 08 benford_primeiro_digito

Pergunta: os valores das compras seguem a Lei de Benford no primeiro dígito? Por que importa: é o teste clássico de auditoria para valor inventado. Antes de usar por unidade, é preciso saber se o conjunto inteiro segue a lei: se nem o todo segue, o desvio de uma unidade não quer dizer nada. Técnica: benford(1) (camadas/30_benford.sql): proporção observada por dígito contra log10(1 + 1/d). Todas as compras abertas dos 34 meses.

[SQL](consultas/08_benford_primeiro_digito.sql)

| digito | compras | observada_pct | esperada_pct | diferenca_pp |
|---|---|---|---|---|
| 1 | 28.433 | 32 | 30,1 | 1,9 |
| 2 | 28.433 | 18,4 | 17,6 | 0,8 |
| 3 | 28.433 | 12,8 | 12,5 | 0,3 |
| 4 | 28.433 | 8,2 | 9,7 | -1,5 |
| 5 | 28.433 | 7,1 | 7,9 | -0,8 |
| 6 | 28.433 | 5,4 | 6,7 | -1,3 |
| 7 | 28.433 | 5,4 | 5,8 | -0,4 |
| 8 | 28.433 | 5 | 5,1 | -0,1 |
| 9 | 28.433 | 5,6 | 4,6 | 1,1 |

## 09 benford_dois_digitos

Pergunta: quais pares de primeiros dígitos aparecem muito mais do que Benford prevê? Por que importa: o teste de dois dígitos é o que Nigrini recomenda para auditoria, porque mostra o valor que se repete. Um excesso em 29, 49 e 99 é preço de prateleira (R$ 29,90); um excesso logo abaixo de um teto é outra coisa. Técnica: benford(2) no total, os dez maiores excessos em pontos percentuais, e o MAD do conjunto com a classificação de Nigrini.

[SQL](consultas/09_benford_dois_digitos.sql)

| digitos | observada_pct | esperada_pct | vezes_o_esperado | mad_do_conjunto | conformidade |
|---|---|---|---|---|---|
| 10 | 7,32 | 4,14 | 1,77 | 0,00310 | não conformidade |
| 50 | 2,25 | 0,86 | 2,62 | 0,00310 | não conformidade |
| 30 | 2,74 | 1,42 | 1,92 | 0,00310 | não conformidade |
| 20 | 3,29 | 2,12 | 1,55 | 0,00310 | não conformidade |
| 80 | 1,54 | 0,54 | 2,85 | 0,00310 | não conformidade |
| 99 | 1,29 | 0,44 | 2,95 | 0,00310 | não conformidade |
| 70 | 1,38 | 0,62 | 2,24 | 0,00310 | não conformidade |
| 90 | 1,24 | 0,48 | 2,58 | 0,00310 | não conformidade |
| 60 | 1,30 | 0,72 | 1,81 | 0,00310 | não conformidade |
| 25 | 2,28 | 1,70 | 1,34 | 0,00310 | não conformidade |

## 10 benford_por_unidade

Pergunta: quais unidades mais se afastam de Benford, comparadas com as outras? Por que importa: compra de cartão tem teto e preço de prateleira, e o conjunto inteiro já sai de Benford por isso. A comparação justa é entre unidades: a que se afasta muito mais do que as outras é a que pede explicação. Técnica: MAD do primeiro dígito por unidade (só unidade com 300 ou mais compras), posição em percentil entre as unidades (percent_rank) e o dígito que mais sobra em cada uma (DISTINCT ON).

[SQL](consultas/10_benford_por_unidade.sql)

| unidade_gestora | unidade | compras | mad | percentil | conformidade | digito_que_sobra | sobra_pp |
|---|---|---|---|---|---|---|---|
| 200394 | SUPERINTENDENCIA REGIONAL NO ESTADO DO R | 393 | 0,04847 | 100 | não conformidade | 8 | 9,9 |
| 155904 | HOSPITAL DAS CLINICAS DA UFG | 330 | 0,03866 | 95 | não conformidade | 2 | 11,8 |
| 373030 | SUPERINT.REG.DO NORDESTE DO PARA - SR(01 | 3979 | 0,03638 | 91 | não conformidade | 1 | 5,7 |
| 275057 | CIA.BRASILEIRA DE TRENS URBANOS-STU/REC | 809 | 0,02745 | 86 | não conformidade | 1 | 8,8 |
| 254448 | INSTITUTO NAC. DE CONTROLE E QUALID. EM | 340 | 0,02637 | 82 | não conformidade | 2 | 9,7 |
| 400067 | SUPERINTENDENCIA REGIONAL DO TRABALHO/GO | 313 | 0,02540 | 77 | não conformidade | 2 | 9,5 |
| 155903 | HOSPITAL UNIVERSITARIO DA UFJF | 507 | 0,02467 | 73 | não conformidade | 2 | 5,9 |
| 170109 | DELEGACIA DA RFB EM CAMPO GRANDE | 599 | 0,02148 | 68 | não conformidade | 1 | 4,1 |
| 193099 | IBAMA-INST.BRAS.DO MEIO AMB.E DOS REC.NA | 876 | 0,02072 | 64 | não conformidade | 1 | 8,8 |
| 742050 | CENTRO DE INTEND. TECNOL. DA MARINHA EM | 579 | 0,01877 | 59 | não conformidade | 1 | 2,9 |
| 130094 | SUPERINT.DE AGRICULTURA E PECUARIA - SFA | 311 | 0,01804 | 55 | não conformidade | 2 | 4,6 |
| 114618 | SUPERINTENDENCIA ESTADUAL IBGE MINAS GER | 3055 | 0,01798 | 50 | não conformidade | 1 | 2,9 |

## 11 rede_de_fornecedores

Pergunta: há grupos de unidades ligadas pelos mesmos fornecedores com compras acima do limite ou fracionadas? Por que importa: se o mesmo fornecedor aparece em sinais de várias unidades, o assunto pode ser o fornecedor ou um jeito de comprar do órgão, e não um servidor isolado. Técnica: componente conexo por CTE recursiva (componentes(), em camadas/40_rede.sql), sem fornecedor ligado a mais de 2 unidades (as redes nacionais juntariam tudo). Os 5 maiores grupos, com o órgão que mais aparece em cada um (DISTINCT ON sobre a contagem).

[SQL](consultas/11_rede_de_fornecedores.sql)

| grupo | unidades | fornecedores | orgao_mais_comum | unidades_do_orgao |
|---|---|---|---|---|
| 1 | 1 | 34 | Ministério do Desenvolvimento Agrário e | 1 |
| 2 | 1 | 28 | Ministério do Meio Ambiente e Mudança do | 1 |
| 3 | 1 | 25 | Ministério da Justiça e Segurança Públic | 1 |
| 4 | 1 | 16 | Ministério de Minas e Energia | 1 |
| 5 | 1 | 15 | Ministério da Justiça e Segurança Públic | 1 |

## 12 onde_olhar_primeiro

Pergunta: se um auditor tivesse tempo para dez unidades, quais seriam? Por que importa: cada regra sozinha tem falso positivo. Unidade que aparece em várias regras ao mesmo tempo é onde a chance de achar algo é maior, e é isso que uma fila de auditoria precisa. Técnica: taxa de cada sinal por 100 compras da unidade, convertida em percentil entre as unidades (percent_rank), e a média dos percentis. Percentil e não a taxa crua, para uma regra com taxa alta (fim de semana) não engolir as outras. Fim de semana pesa metade: é o sinal mais fraco. Só unidade com 200 ou mais compras abertas.

[SQL](consultas/12_onde_olhar_primeiro.sql)

| unidade_gestora | unidade | compras | acima_pct | fracionada_pct | atipica_pct | fim_de_semana_pct | nota |
|---|---|---|---|---|---|---|---|
| 130094 | SUPERINT.DE AGRICULTURA E PECUARIA - S | 311 | 3,9 | 4,2 | 1 | 4,2 | 90 |
| 742050 | CENTRO DE INTEND. TECNOL. DA MARINHA E | 579 | 0,3 | 6,7 | 0,7 | 2,2 | 78 |
| 113204 | COMISSAO NACIONAL DE ENERGIA NUCLEAR-I | 653 | 1,2 | 0,3 | 0,9 | 3,8 | 72 |
| 495110 | COMPANHIA DE PESQUISA DE RECURSOS MINE | 1862 | 1,5 | 0,4 | 0,1 | 5,5 | 71 |
| 154045 | FUNDACAO UNIVERSIDADE FEDERAL DE MATO | 400 | 0,8 | 2 | 0,3 | 0,3 | 68 |
| 160049 | 10º DEPOSITO DE SUPRIMENTO | 226 | 3,1 | 10,6 | 0 | 5,8 | 65 |
| 193099 | IBAMA-INST.BRAS.DO MEIO AMB.E DOS REC. | 876 | 1,5 | 11,2 | 0 | 8,9 | 64 |
| 200382 | SUPERINTENDENCIA REGIONAL NO ESTADO DO | 605 | 11,2 | 2,8 | 0 | 5,5 | 64 |
| 114618 | SUPERINTENDENCIA ESTADUAL IBGE MINAS G | 3055 | 0 | 0,4 | 0 | 1 | 55 |
| 200117 | SUPERINTENDENCIA DA PRF EM SAO PAULO | 357 | 2,5 | 1,7 | 0 | 3,1 | 55 |
