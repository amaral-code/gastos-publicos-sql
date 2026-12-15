# Perguntas de entrevista sobre este projeto

As perguntas que um entrevistador costuma fazer sobre um projeto assim,
com a resposta que o projeto sustenta. Treine em voz alta, sem ler.

## O problema

**Em uma frase, o que o projeto faz?**
Ordena 441 mil compras do cartão corporativo federal numa fila de
auditoria: aplica regras de risco tiradas da lei, estatística robusta e
Lei de Benford, e diz por quais unidades um auditor deveria começar.

**Por que "sinal" e não "irregularidade"?**
Porque toda regra tem caso legítimo. A maior fonte de fracionamento no
mesmo dia é passagem aérea da Polícia Federal: cada bilhete é uma
transação, e cinco policiais no mesmo voo viram cinco compras que somam
acima do limite. Quem decide se é irregular é quem tem o processo.

**De onde vem o limite de R$ 3.274,60?**
Da Portaria Normativa MF 1.344/2023: cada despesa de pequeno vulto pode
ir até 5% do valor do art. 75, II da Lei 14.133, e esse valor é
atualizado todo ano por decreto (R$ 65.492,11 em 2026). Por isso o
limite é uma tabela com vigência, e não uma constante.

## SQL

**Como você achou fracionamento em dias seguidos?**
Ilhas (gaps and islands). Para cada unidade e fornecedor, ordeno as
compras por data e calculo, com `LAG`, a distância para a anterior.
Distância maior que 2 dias começa uma ilha nova; uma soma acumulada
desses começos dá o número da ilha. Agrupo por ilha e fico com as que
têm cada compra abaixo do limite e a soma acima. Achou 776 casos que a
regra do mesmo dia não pega.

**Explique a CTE recursiva.**
Ela acha componentes conexos num grafo de unidades e fornecedores. A
parte âncora começa cada nó em si mesmo; a recursiva anda pelas arestas
nos dois sentidos. Cada nó termina com todos os nós que alcança, e o
componente é o menor deles. O `UNION` (sem `ALL`) é o que faz parar num
grafo com ciclo: um par (raiz, nó) já visto não entra de novo, e quando
nada novo entra a recursão acaba.

**E o custo dela?**
Quadrático no tamanho do maior componente, porque cada nó visita o
componente inteiro. Com as arestas só dos sinais de limite, roda em
cerca de 7 segundos. Com todas as compras, um componente gigante
tornaria isso inviável; aí eu usaria union-find fora do banco ou
pgRouting.

**Por que mediana e MAD em vez de média e desvio padrão?**
Porque o valor que eu quero achar puxa a média e o desvio na direção
dele. Uma compra de R$ 36 mil num fornecedor de R$ 565 aumenta os dois e
parece menos estranha. A mediana e o MAD não se mexem com um ponto. O
fator 1,4826 faz o MAD valer um desvio padrão numa normal, então um z
robusto de 6 tem o sentido que todo mundo conhece.

**Como pôs quatro regras de escalas diferentes numa nota só?**
Converti a taxa de cada regra em percentil entre as unidades com
`percent_rank` e tirei a média. Com a taxa crua, a regra de fim de
semana (que chega a 20% numa unidade) mandaria na nota, e a de valor
atípico (que raramente passa de 3%) não contaria.

**Para que serve o `GROUPING SETS` no Benford?**
Para contar os dígitos por unidade e no total numa passada só. Sem ele
seriam duas consultas, ou um `UNION ALL` lendo a tabela duas vezes.

## Estatística

**O que é a Lei de Benford e quando ela vale?**
Em conjuntos que crescem por multiplicação e cobrem várias ordens de
grandeza, o primeiro dígito d aparece com frequência log10(1 + 1/d):
30,1% começam com 1, e 4,6% com 9. Não vale quando há teto ou preço
fixo, e compra de cartão tem os dois.

**Então por que usar?**
Porque o conjunto inteiro passa no primeiro dígito (MAD 0,0059), e isso
torna a comparação entre unidades informativa. O que eu não faço é
julgar uma unidade pela régua absoluta de Nigrini: por ela, 115 de 234
unidades seriam "não conformidade", o que não diz nada. A consulta 10
ranqueia pelo percentil do MAD entre unidades.

**Por que não o qui-quadrado?**
Com 290 mil valores, ele rejeita qualquer desvio, por menor que seja. O
MAD não depende do tamanho da amostra, e tem faixas de referência de
auditoria.

**O que os dois primeiros dígitos mostraram?**
Excesso de 30, 50, 20 e 80, e de 60% a 80% dessas compras são valores
redondos. O valor mais comum de todos é R$ 1.000,00. É o comportamento
de serviço combinado e diária, não de fraude.

## Dados e engenharia

**Como você trata a republicação de um mês?**
O arquivo do mês é o mês completo, e a fonte não tem id de transação.
Então a carga compara o SHA-256: igual, não lê; diferente, apaga o mês e
insere de novo numa transação, e registra na `carga_log`. Não dá para
fazer `MERGE` linha a linha sem chave estável.

**Como garante que a carga não perdeu nada?**
Antes do COMMIT, três conferências: toda linha é do mês do nome do
arquivo, o número de linhas no fato é o do arquivo (pega linha perdida
num JOIN) e a soma é a mesma. Se uma falha, o mês volta ao que era; há
teste que planta uma linha de abril num arquivo de março.

**E as linhas idênticas?**
12.137 linhas repetem outra do mesmo mês em tudo. Não apaguei: dois
almoços de R$ 35 no mesmo restaurante e no mesmo dia são duas compras.
A chave do fato é o mês mais a linha do arquivo.

**O que é um intermediário de pagamento, e por que importa?**
É a maquininha de um subcredenciador (Pagar.me, Mercado Pago). Quando a
loja usa uma, o extrato mostra o intermediário como favorecido. Sem
tratar, dois pagamentos ao Pagar.me no mesmo dia viravam fracionamento,
e o Pagar.me ligava 59 unidades na rede. Marquei pelo nome, conferindo a
lista à mão, e tirei das regras que olham o fornecedor.

**Como lidou com dado pessoal?**
O Portal publica o nome de quem usou o cartão. Nenhuma consulta
seleciona nome ou CPF (há um teste que lê o SQL e falha se aparecer), a
amostra no git troca portador por "PORTADOR 1" e os arquivos completos
ficam fora do git.

**E se o download for bloqueado?**
Foi: depois de uns 70 pedidos, o firewall da CGU passou a pedir
captcha. O script espera 10 segundos entre arquivos, grava o progresso
a cada um e, diante de captcha, para e continua de onde parou na
próxima vez. Contornar o captcha não é opção.

## Testes e CI

**Como testa uma regra de risco?**
Com um mês escrito à mão no formato da CGU: um caso que a regra tem que
achar e um vizinho que ela não pode achar. No fracionamento: duas
compras de R$ 2.000 no mesmo dia (acha), o mesmo fornecedor em outra
unidade (não soma), dois dias diferentes (não é desta regra) e o
intermediário de pagamento (fica de fora).

**O que o CI faz?**
Sobe um PostgreSQL 18, carrega a amostra (10% das unidades,
pseudonimizada, 1 MB no repositório), roda os 71 testes e regera as
respostas da amostra. Se o arquivo mudar, o CI falha: prova que o SQL
publicado é o que produz o arquivo publicado.

**Por que amostra por unidade e não por linha?**
Porque as regras olham grupos (mesma unidade, mesmo fornecedor, mesmo
dia). Linhas soltas desmanchariam os grupos, e o fracionamento sumiria
da amostra. Com unidades inteiras, as quatro regras disparam (há teste).

## Para fechar

**O que faria a seguir?**
Tratar companhia aérea à parte no fracionamento, ligar fornecedores
pelo quadro societário da Receita (empresas do mesmo dono parecendo
diferentes) e cruzar com o calendário de feriados por município.

**Qual foi a maior surpresa?**
Que a fila de auditoria é, quase toda, de unidades militares na
Amazônia. O que ela mostra, mais do que suspeita, é que a regra do
cartão foi pensada para uma unidade urbana.
