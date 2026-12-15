# Decisões

Por que cada escolha, e o que ficou de fora. Cada item diz o problema,
o que foi feito e o que isso custa.

## 1. Sinal, não acusação

O projeto produz uma fila (onde olhar primeiro), não uma lista de
irregularidades. Toda regra tem um caso legítimo que ela também pega:
compra acima do limite autorizada pelo ordenador de despesa, compra no
sábado numa operação de fiscalização, saque numa região sem
maquininha. Por isso:

- as consultas mostram unidade gestora e fornecedor, nunca portador;
- o detalhe de cada sinal diz o que a regra viu ("2 compras somando
  R$ 4000,00, limite R$ 3274,60"), para quem for conferir;
- as conclusões dizem quando uma explicação é suposição.

## 2. O limite legal é uma tabela com vigência

O teto de cada despesa é 5% do valor do art. 75, II da Lei 14.133
(Portaria Normativa MF 1.344/2023), e esse valor muda todo ano por
decreto. Uma constante no código acertaria um ano e erraria os outros:
3.200 reais passa do limite de 2025 (3.136,27) e não passa do de 2026
(3.274,60). A tabela `limite_pequeno_vulto` tem início e fim de
vigência, e a compra pega o limite do dia em que aconteceu (há teste
com essa compra nos dois anos).

O limite é calculado na própria tabela (coluna gerada,
`trunc(art75_ii * 0.05, 2)`), e não digitado: o número digitado é o do
decreto, que é o que se confere. O resultado de 2026 bate com o guia do
Ministério (R$ 3.274,60).

Compra anterior a 1/12/2023 (1.937 linhas, nos extratos do começo de
2024) caía na regra antiga, da Portaria MF 95/2002, e fica sem limite.
Elas saem das regras de limite, mas não do resto.

## 3. O mês é a unidade de carga

A CGU publica um arquivo por mês do extrato e pode republicá-lo. Não há
id de transação na fonte, então não há como fazer `MERGE` linha a
linha: uma compra que mudou de valor e uma compra que sumiu e outra que
apareceu são indistinguíveis. O arquivo do mês é o mês completo, então
a carga substitui o mês inteiro (`DELETE` + `INSERT` numa transação). O
que foi substituído e quando fica na `carga_log`.

Diferente do projeto do Comex Stat, aqui não há histórico de versões
(SCD2): sem chave estável, "versão anterior desta transação" não existe.

## 4. A linha do arquivo é a identidade

2,7% das linhas (12.137) repetem outra do mesmo mês em tudo (unidade,
portador, fornecedor, tipo, data e valor). Não são duplicatas: dois
almoços de R$ 35,00 no mesmo restaurante e no mesmo dia são duas
compras. A chave do fato é (mês, linha do arquivo). A checagem q10
conta esses grupos sem apagar nada.

## 5. Conferir antes do COMMIT, não depois

A carga confere três coisas antes de confirmar o mês: toda linha é do
mês que o nome do arquivo diz, nenhuma linha se perdeu nos JOINs com as
dimensões e a soma do fato é a soma do arquivo. Se uma falha, a
transação é desfeita e o mês fica como estava (há teste que tenta
carregar um arquivo com uma linha de abril dentro de março). As views
q01 e q02 repetem as duas últimas depois da carga, para provar que o
banco continua fechando.

## 6. Portador pela dupla (CPF mascarado, nome)

O CPF vem mascarado (`***.562.861-**`), e 71 máscaras aparecem com mais
de um nome: são pessoas diferentes com os mesmos seis dígitos do meio.
A chave do portador é o par. Pelo mesmo motivo, o favorecido pessoa
física entra com o nome na chave.

## 7. Intermediário de pagamento marcado e tirado das regras de grupo

Quando a loja usa uma maquininha de subcredenciador (Pagar.me,
Mercado Pago, iFood Pago), o extrato mostra o intermediário como
favorecido. Sem tratar isso:

- dois pagamentos ao Pagar.me no mesmo dia viravam "fracionamento",
  mesmo sendo duas lojas;
- a "mediana do Pagar.me" misturava milhares de lojas, e qualquer
  compra parecia atípica;
- na rede, o Pagar.me (com compras acima do limite em 59 unidades) ligava todas elas entre si.

A coluna `intermediario` marca esses favorecidos pelo nome (padrões
conferidos à mão contra a lista inteira; havia "STONE ROCHAS
ORNAMENTAIS", que não é maquininha). Eles continuam nas regras de valor
(acima do limite, fim de semana), porque ali o valor é o valor.

## 8. Mediana e MAD, não média e desvio padrão

Para achar o valor fora da curva de um fornecedor, a média e o desvio
padrão são puxados pelo próprio valor que se quer achar: uma compra de
R$ 36 mil num fornecedor de R$ 500 aumenta a média e o desvio, e fica
menos "fora". Mediana e MAD (desvio absoluto mediano) não se mexem com
um ponto só. O z robusto é `(valor - mediana) / (1,4826 * MAD)`; o
1,4826 faz o MAD valer um desvio padrão numa normal, então o corte de 6
tem o sentido usual. Exige 20 compras do fornecedor e MAD acima de zero.

## 9. Benford: MAD de Nigrini, e comparação entre unidades

O qui-quadrado não decide nada aqui: com 290 mil valores, ele rejeita
qualquer desvio. O MAD (desvio absoluto médio entre a proporção
observada e a esperada) com as faixas de Nigrini é o padrão de
auditoria.

Compra de cartão tem teto (o limite) e preço de prateleira, e os dois
tiram a distribuição de Benford sem fraude nenhuma: o conjunto inteiro
passa no primeiro dígito e falha nos dois primeiros, por excesso de
valores redondos. Por isso a consulta 10 ranqueia unidades pelo
percentil do MAD entre elas, e não pela classificação absoluta.

Os dígitos saem do texto do valor, e não de `floor(log(valor))`: em
`numeric`, `log(1000)` pode sair 2,999... e o primeiro dígito de
R$ 1.000 viraria 10.

## 10. Rede: raiz do CNPJ e corte de redes nacionais

A CTE recursiva liga unidade a fornecedor quando há sinal de limite
entre eles, e acha os componentes conexos. Duas escolhas:

- o nó do fornecedor é a raiz do CNPJ (8 primeiros dígitos), para a
  mesma empresa em cidades diferentes ser um nó só;
- `componentes(max_unidades)` tira fornecedor ligado a mais unidades do
  que o corte. Sem corte, home centers e papelarias nacionais juntam 184
  unidades num componente só, que não diz nada. A consulta 11 usa 2.

O custo é quadrático no tamanho do maior componente (cada nó visita o
componente inteiro). Com as arestas só dos sinais de limite, roda em
segundos; com todas as compras, não rodaria. Para um grafo grande, o
caminho seria um algoritmo de union-find fora do SQL, ou a extensão
pgRouting.

## 11. A nota é média de percentis

Cada regra tem uma escala: 20% das compras de uma unidade podem ser no
fim de semana, e 0,5% serem atípicas. Somar as taxas cruas deixaria o
fim de semana decidir tudo. A consulta 12 converte cada taxa em
percentil entre as unidades (`percent_rank`) e tira a média, com peso
metade para o fim de semana, o sinal mais fraco. Só unidade com 200
compras ou mais: com 10 compras, uma compra acima do limite vira 10%.

## 12. Amostra por unidade, pseudonimizada

A amostra do CI tem 10% das unidades gestoras inteiras, escolhidas pelo
MD5 do código. Por unidade e não por linha, porque as regras olham
grupos (mesma unidade, mesmo fornecedor, mesmo dia), e linhas soltas
desmanchariam o que elas procuram. Todas as quatro regras disparam na
amostra (há teste).

Portador e favorecido pessoa física viram "PORTADOR 1" e "PESSOA FISICA
1", com CPF mascarado sequencial. A numeração segue a ordem de aparição,
e o `.gz` é escrito com `mtime=0`: gerar de novo dá o mesmo arquivo.

## 13. Download devagar, e sem contornar o captcha

O servidor da CGU fica atrás de um firewall que, depois de uma rajada
(foram uns 70 pedidos para conferir tamanhos), passa a responder 405 com
desafio de captcha por alguns minutos. O `extrair/cgu.py` espera 10
segundos entre arquivos, grava o registro de versões a cada arquivo e,
diante do captcha, para com uma mensagem e continua de onde parou na
próxima execução. Contornar o captcha não é opção.

## 14. O que não foi feito

- **Feriados.** A regra de fim de semana não olha feriado: exigiria um
  calendário por município, e a unidade gestora não diz onde a compra
  foi feita.
- **Itens da compra.** O limite legal é por item de despesa da mesma
  natureza, e o extrato só tem a transação. Uma compra de R$ 5.000 com
  três itens diferentes pode estar dentro da regra.
- **Sócios dos fornecedores.** Ligar fornecedores pelo quadro societário
  (base de CNPJ da Receita) mostraria empresas do mesmo dono em
  "fornecedores diferentes". É o próximo passo natural da rede, e são
  dezenas de GB.
- **Sigilosas.** 43% do valor não tem data, portador nem fornecedor.
  Nenhuma regra alcança; o README diz isso logo no começo.
