# Algoritmos de Busca em Inteligência Artificial — IFPI

Projeto prático desenvolvido para a disciplina de **Inteligência Artificial** do curso de **Licenciatura em Computação (IFPI)**, implementando uma arquitetura unificada de busca em espaço de estados em Python 3 para dois domínios clássicos:

1. **Roteamento Rodoviário no Piauí**: busca de rota entre **São Raimundo Nonato** e **Parnaíba**, passando por corredores viários reais do estado (Canto do Buriti, Itaueira, Floriano, Oeiras, Picos, Amarante, Valença do Piauí, Teresina, Campo Maior, Piripiri, Piracuruca, entre outros), com heurística geodésica admissível baseada na distância em linha reta (Haversine) até Parnaíba.
2. **Jogo dos 8 Números (8-Puzzle)**: tabuleiro $3 \times 3$ com ações válidas (`Cima`, `Baixo`, `Esquerda`, `Direita`), geração e validação automática de instâncias solucionáveis nas profundidades ótimas $d = 5$, $d = 10$ e $d = 15$, e duas heurísticas admissíveis ($h_1$: peças fora do lugar; $h_2$: distância de Manhattan).

## Estrutura do Projeto

```text
ia_ifpi_busca/
├── busca/
│   ├── __init__.py
│   ├── no.py              # Classe No (estado, pai, acao, g, h, f, profundidade e reconstrução de caminho)
│   ├── problema.py        # Classe abstrata ProblemaBusca
│   └── algoritmos.py      # BFS, DFS, Busca Gulosa e A*
├── dominios/
│   ├── __init__.py
│   ├── rotas_piaui.py     # Domínio 1: malha rodoviária do Piauí e heurística Haversine admissível
│   └── oito_puzzle.py     # Domínio 2: 8-Puzzle, heurísticas h1/h2 e gerador por profundidade ótima
├── experimentos.py        # Execução comparativa, exibição de tabelas e exportação JSON/CSV
├── resultados_experimentos.json
├── resultados_experimentos.csv
├── relatorio_tecnico.md   # Relatório técnico com os resultados reais obtidos
└── README.md
```

## Requisitos

- **Python 3.10+** (utiliza apenas a biblioteca padrão do Python, sem dependências externas).

## Como Executar

Na raiz do projeto, execute:

```bash
python experimentos.py
```

O script executará automaticamente:
- A verificação de admissibilidade da heurística geodésica do Piauí;
- Os 4 algoritmos (`BFS`, `DFS`, `Busca Gulosa` e `A*`) no problema **São Raimundo Nonato $\rightarrow$ Parnaíba**;
- A geração e validação automática de instâncias do **8-Puzzle** com profundidades ótimas $d=5$, $d=10$ e $d=15$;
- Os algoritmos `BFS`, `DFS`, `Busca Gulosa (h1 e h2)` e `A* (h1 e h2)` nas três instâncias do 8-Puzzle;
- A gravação dos resultados completos em `resultados_experimentos.json` e `resultados_experimentos.csv`.

## Algoritmos Implementados

| Algoritmo | Estrutura de Fronteira | Função de Prioridade | Controle de Visitados |
| :--- | :--- | :--- | :--- |
| **BFS** (Busca em Largura) | Fila FIFO (`collections.deque`) | Ordem de geração | Conjunto `visitados` |
| **DFS** (Busca em Profundidade) | Pilha LIFO (`list`) | Último inserido | Conjunto `visitados` (grafo) |
| **Busca Gulosa** | Fila de prioridade (`heapq`) | $f(n) = h(n)$ | Conjunto `visitados` |
| **A\*** | Fila de prioridade (`heapq`) | $f(n) = g(n) + h(n)$ | Dicionário `melhor_g` + `explorados` (relaxamento de custo) |
