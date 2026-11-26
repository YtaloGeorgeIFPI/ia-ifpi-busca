# Relatório Técnico — Algoritmos de Busca em Inteligência Artificial

**Instituição:** Instituto Federal do Piauí (IFPI) — Licenciatura em Computação  
**Tema:** Análise Comparativa de Algoritmos de Busca Cega e Heurística em Espaço de Estados  

---

## 1. Visão Geral da Arquitetura

O projeto foi estruturado sob uma arquitetura unificada orientada a objetos, separando o motor genérico de busca da modelagem específica de cada domínio:

- [`ProblemaBusca`](busca/problema.py): classe abstrata que define `estado_inicial`, `eh_objetivo(estado)`, `sucessores(estado)` e `heuristica(estado, nome_heuristica)`.
- [`No`](busca/no.py): estrutura de nó contendo `estado`, `pai`, `acao`, `g` (custo acumulado), `h` (estimativa heurística), `f` ($g + h$), `profundidade` e reconstrução de caminho (`reconstruir_caminho()`, `caminho_estados()`, `caminho_acoes()`).
- [`algoritmos.py`](busca/algoritmos.py): implementação em grafo dos quatro algoritmos obrigatórios — **BFS** (`deque` FIFO), **DFS** (pilha LIFO com controle de visitados), **Busca Gulosa** ($f(n) = h(n)$) e **A\*** ($f(n) = g(n) + h(n)$ com relaxamento via dicionário `melhor_g` para atualização de menor custo acumulado).

---

## 2. Domínio 1 — Roteamento Rodoviário no Piauí (`São Raimundo Nonato -> Parnaíba`)

### 2.1 Modelagem do Grafo e Heurística

A malha rodoviária foi modelada como um grafo não-direcionado com 23 municípios piauienses (incluindo São Raimundo Nonato, Canto do Buriti, Itaueira, São João do Piauí, Simplício Mendes, Paulistana, Floriano, Oeiras, Picos, Amarante, Valença do Piauí, Elesbão Veloso, Água Branca, Teresina, Altos, Campo Maior, José de Freitas, Barras, Piripiri, Esperantina, Piracuruca, Buriti dos Lopes e Parnaíba), conectados por 32 trechos rodoviários bidirecionais com distâncias aproximadas em quilômetros.

A heurística $h(n)$ corresponde à distância geodésica em linha reta (fórmula de Haversine) entre cada município e **Parnaíba**. A validação automática implementada em `RotasPiaui.verificar_admissibilidade()` (via Dijkstra reverso a partir do destino e checagem aresta a aresta) confirmou **100% de admissibilidade** ($h(n) \le h^*(n)$ para todos os municípios e custo rodoviário $\ge$ distância em linha reta em todas as arestas).

### 2.2 Resultados Experimentais (Domínio 1)

| Algoritmo | Solução | Custo Total (km) | Saltos (Arestas) | Nós Expandidos | Nós Gerados | Tempo (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **BFS** | Sim | 900,0 km | 11 | 22 | 23 | 0,1834 |
| **DFS** | Sim | 942,0 km | 12 | 19 | 31 | 0,1411 |
| **Busca Gulosa ($h_{\text{reta}}$)** | Sim | 903,0 km | 11 | 11 | 19 | 0,1205 |
| **A\* ($h_{\text{reta}}$)** | Sim | 900,0 km | 11 | 22 | 25 | 0,2037 |

#### Rotas Encontradas
- **BFS (900,0 km):** `São Raimundo Nonato -> Canto do Buriti -> Itaueira -> Floriano -> Amarante -> Água Branca -> Teresina -> Altos -> Campo Maior -> Piripiri -> Piracuruca -> Parnaíba`
- **DFS (942,0 km):** `São Raimundo Nonato -> Canto do Buriti -> Itaueira -> Floriano -> Amarante -> Água Branca -> Teresina -> Altos -> Campo Maior -> Barras -> Esperantina -> Buriti dos Lopes -> Parnaíba`
- **Busca Gulosa (903,0 km):** `São Raimundo Nonato -> Canto do Buriti -> Itaueira -> Floriano -> Amarante -> Água Branca -> Teresina -> José de Freitas -> Barras -> Esperantina -> Buriti dos Lopes -> Parnaíba`
- **A\* (900,0 km):** `São Raimundo Nonato -> Canto do Buriti -> Itaueira -> Floriano -> Amarante -> Água Branca -> Teresina -> Altos -> Campo Maior -> Piripiri -> Piracuruca -> Parnaíba`

### 2.3 Análise do Domínio 1

- **Eficiência vs. Otimalidade na Busca Gulosa:** A Busca Gulosa expandiu apenas **11 nós** (metade das expansões do A\*), seguindo diretamente os municípios com menor distância em linha reta para Parnaíba. Contudo, ao sair de Teresina, ela escolheu `José de Freitas -> Barras -> Esperantina -> Buriti dos Lopes` por estarem ligeiramente mais ao norte, resultando em uma rota subótima de **903,0 km**.
- **Otimalidade do A\*:** O A\* considerou o custo acumulado real $g(n)$ somado à heurística admissível $h(n)$, provando que o corredor pela BR-343 via `Altos -> Campo Maior -> Piripiri -> Piracuruca` totaliza **900,0 km** (menor distância rodoviária possível na malha).
- **Comportamento da BFS e DFS:** Em grafos ponderados, a BFS minimiza apenas o **número de saltos** (11 arestas), coincidindo neste caso com a rota de 900,0 km — porém sem garantia geral de otimalidade em custo ponderado. Já a DFS seguiu um desvio em `Campo Maior -> Barras -> Esperantina -> Buriti dos Lopes`, atingindo **942,0 km** em 12 saltos.

---

## 3. Domínio 2 — Jogo dos 8 Números (8-Puzzle)

### 3.1 Instâncias Geradas e Validadas

Por meio de BFS reversa a partir do estado objetivo `(1, 2, 3, 4, 5, 6, 7, 8, 0)` com semente fixa (`semente=42`) e validação dupla por paridade de inversões (`eh_solucionavel`) e A\* com $h_2$, foram selecionadas três instâncias de profundidades ótimas exatas:

- **$d = 5$:** `(1, 2, 3, 4, 6, 8, 7, 0, 5)` — `[1 2 3] [4 6 8] [7 _ 5]`
- **$d = 10$:** `(0, 1, 3, 4, 7, 6, 5, 2, 8)` — `[_ 1 3] [4 7 6] [5 2 8]`
- **$d = 15$:** `(2, 8, 3, 5, 6, 0, 1, 4, 7)` — `[2 8 3] [5 6 _] [1 4 7]`

### 3.2 Tabelas Comparativas ($d=5$, $d=10$ e $d=15$)

#### Instância $d = 5$

| Algoritmo | Solução | Custo (passos) | Nós Expandidos | Nós Gerados | Tempo (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **BFS** | Sim | 5 | 58 | 101 | 0,6276 |
| **DFS** | Sim | 94.239 | 159.924 | 227.607 | 1.516,2338 |
| **Busca Gulosa ($h_1$)** | Sim | 5 | 7 | 17 | 0,2695 |
| **Busca Gulosa ($h_2$)** | Sim | 5 | 5 | 12 | 0,1987 |
| **A\* ($h_1$)** | Sim | 5 | 7 | 17 | 0,2353 |
| **A\* ($h_2$)** | Sim | 5 | 5 | 12 | 0,1866 |

#### Instância $d = 10$

| Algoritmo | Solução | Custo (passos) | Nós Expandidos | Nós Gerados | Tempo (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **BFS** | Sim | 10 | 508 | 825 | 3,1228 |
| **DFS** | Sim | 108.724 | 119.716 | 190.493 | 1.230,2821 |
| **Busca Gulosa ($h_1$)** | Sim | 34 | 1.151 | 1.874 | 14,4195 |
| **Busca Gulosa ($h_2$)** | Sim | 34 | 321 | 536 | 4,5799 |
| **A\* ($h_1$)** | Sim | 10 | 41 | 73 | 0,4854 |
| **A\* ($h_2$)** | Sim | 10 | 17 | 32 | 0,2405 |

#### Instância $d = 15$

| Algoritmo | Solução | Custo (passos) | Nós Expandidos | Nós Gerados | Tempo (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **BFS** | Sim | 15 | 8.399 | 12.579 | 92,1380 |
| **DFS** | Sim | 65.995 | 174.171 | 237.079 | 1.949,3429 |
| **Busca Gulosa ($h_1$)** | Sim | 39 | 462 | 751 | 7,1694 |
| **Busca Gulosa ($h_2$)** | Sim | 19 | 51 | 91 | 1,9442 |
| **A\* ($h_1$)** | Sim | 15 | 275 | 458 | 5,5779 |
| **A\* ($h_2$)** | Sim | 15 | 51 | 89 | 1,2216 |

### 3.3 Comparação Direta: A\* com $h_1$ vs. $h_2$

Em todas as profundidades testadas, o A\* com $h_2$ (distância de Manhattan) superou expressivamente o A\* com $h_1$ (peças fora do lugar), mantendo exatamente o custo ótimo:

- Em **$d = 5$**: $h_2$ reduziu as expansões de **7 para 5** (redução de 28,6%) e os nós gerados de **17 para 12**.
- Em **$d = 10$**: $h_2$ reduziu as expansões de **41 para 17** (redução de 58,5%) e o tempo de **0,4854 ms para 0,2405 ms**.
- Em **$d = 15$**: $h_2$ reduziu as expansões de **275 para 51** (redução de **81,5%**), os nós gerados de **458 para 89** e o tempo de **5,5779 ms para 1,2216 ms**. Em comparação à BFS ($8.399$ nós expandidos e $92,1380\text{ ms}$), o **A\* com $h_2$ expandiu 164,7 vezes menos nós** e foi **75,4 vezes mais rápido**.

---

## 4. Discussão Técnica: Completude, Admissibilidade e Otimalidade

### 4.1 Completude
- **BFS:** É completa em grafos finitos e em espaços infinitos com fator de ramificação finito e custos positivos, pois explora todas as camadas por profundidade crescente.
- **DFS em grafo:** Com o controle explícito de estados `visitados`, a DFS evita ciclos infinitos e torna-se completa em **grafos finitos** (como a malha rodoviária de 23 cidades e a componente conexa de $9!/2 = 181.440$ estados do 8-Puzzle). Entretanto, como evidenciado pelos testes no 8-Puzzle, ela percorre dezenas de milhares de estados ($119.716$ a $174.171$ expansões) antes de atingir a solução. Em espaços infinitos, a DFS sem limite não seria completa.
- **Busca Gulosa em grafo:** Por manter conjunto de `visitados` em um espaço de estados finito, é completa nestes dois domínios; porém, sem controle de visitados ou em espaços infinitos, pode ficar presa em laços ou ramos sem saída.
- **A\*:** É completo sempre que o espaço de busca possui fator de ramificação finito e os custos de passo são estritamente positivos ($\epsilon > 0$), condições satisfeitas tanto pelas distâncias em km ($\ge 36\text{ km}$) quanto pelos movimentos unitários ($1$) do 8-Puzzle.

### 4.2 Admissibilidade e Dominância das Heurísticas
Uma heurística $h(n)$ é **admissível** se nunca superestima o custo real mínimo $h^*(n)$ do estado $n$ até o objetivo ($0 \le h(n) \le h^*(n)$).

1. **Distância geodésica em linha reta ($h_{\text{reta}}$ no Piauí):** Pela desigualdade triangular na superfície terrestre e pelo fato de qualquer traçado rodoviário real ser igual ou mais longo que o segmento geodésico entre dois pontos, $h_{\text{reta}}(n) \le h^*(n)$ é garantido. Além disso, satisfaz a **consistência (monotonicidade)**: $h(u) \le c(u, v) + h(v)$.
2. **Peças fora do lugar ($h_1$ no 8-Puzzle):** Cada peça fora de sua posição final necessita de **pelo menos 1 movimento** para alcançá-la. Logo, $h_1(n) \le h^*(n)$.
3. **Distância de Manhattan ($h_2$ no 8-Puzzle):** Cada peça precisa percorrer, no mínimo, $|\Delta \text{linha}| + |\Delta \text{coluna}|$ movimentos ortogonais, ignorando colisões com outras peças. Logo, $h_2(n) \le h^*(n)$ (também consistente, pois cada passo altera a coordenada de uma única peça em $\pm 1$, variando $h_2$ em no máximo $1$).
4. **Dominância ($h_2 \ge h_1$):** Toda peça fora do lugar contribui com $1$ em $h_1$ e com pelo menos $1$ em $h_2$; peças na posição correta contribuem com $0$ em ambas. Assim, $h_1(n) \le h_2(n) \le h^*(n)$ para todo estado $n$. Pela teoria de busca heurística, $h_2$ **domina** $h_1$, o que explica diretamente a drástica redução no número de nós expandidos pelo A\* com $h_2$ conforme a profundidade cresce ($d=5 \rightarrow 10 \rightarrow 15$).

### 4.3 Otimalidade dos Caminhos Encontrados
- **BFS:** É ótima apenas quando todos os custos de passo são iguais (ou função não-decrescente da profundidade). Por isso, garantiu otimalidade no **8-Puzzle** ($5$, $10$ e $15$ passos), mas **não possui garantia geral de otimalidade** em grafos rodoviários com pesos heterogêneos.
- **DFS:** Não é ótima. No 8-Puzzle, gerou soluções extremamente longas (**94.239**, **108.724** e **65.995** passos para instâncias de profundidades ótimas 5, 10 e 15, respectivamente). Nas rotas do Piauí, produziu o maior trajeto (**942,0 km**).
- **Busca Gulosa:** Não é ótima, pois ignora o custo já percorrido $g(n)$ e toma decisões míopes baseadas apenas em $h(n)$. Isso ficou demonstrado nos dois domínios: no Piauí, escolheu a rota de **903,0 km** em vez de **900,0 km**; no 8-Puzzle, gerou **34 passos** em $d=10$ (tanto com $h_1$ quanto com $h_2$) e **39** ($h_1$) ou **19 passos** ($h_2$) em $d=15$.
- **A\*:** Com heurística admissível (e ainda mais com heurística consistente e tratamento correto de relaxamento de $g(n)$), o A\* é **provadamente ótimo**. Em todos os experimentos executados, o A\* encontrou o menor custo possível: **900,0 km** no roteamento do Piauí e exatamente **5**, **10** e **15** passos nas instâncias do 8-Puzzle, utilizando apenas uma fração mínima da memória e do tempo exigidos pela busca cega.
