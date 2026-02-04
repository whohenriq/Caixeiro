# Estrutura de Dados Não Linear

Grafos são estruturas não lineares nas quais elementos (vértices) se conectam por arestas. Aqui modelamos rotas com pesos nas arestas representando custos/distâncias.

## Problema do Caixeiro Viajante (TSP)

Determina a menor rota que visita todas as cidades e retorna à origem. É um problema de otimização NP-Completo, inspirado em vendedores que precisam percorrer múltiplos locais com o menor caminho possível. Neste projeto, o modo “TSP” encontra um caminho Hamiltoniano de custo mínimo entre nós inicial e final, visitando todos os nós.

## Algoritmo de Dijkstra (Caminhos mínimos)

Para um grafo orientado ou não, ponderado com pesos não negativos, Dijkstra calcula os caminhos de menor custo a partir de um vértice origem para todos os demais. O “caminho mínimo” é aquele cuja soma dos custos das arestas no percurso é mínima. No projeto, o modo “Caminho mínimo” usa Dijkstra para achar a menor rota entre o nó inicial e o final, sem exigir visitar todos os nós.

## Arquivos principais

- `main.py`: interface gráfica, seleção de grafo, modo e execução.
- `tsp_solver.py`: busca em profundidade com backtracking para TSP.
- `shortest_path.py`: algoritmo de Dijkstra para caminho mínimo.
- `graph_renderer.py`: desenho dos grafos e destaque do caminho no Canvas.
- `matrices.py`: matrizes de adjacência usadas como exemplos (5 e 18 nós).

## Requisitos

- Python 3.10+.
- Depende apenas da biblioteca padrão (tkinter, threading, heapq, etc.). Em Windows o Tk já vem incluído.

## Como executar

```bash
python main.py
```

A janela abre com o grafo de 18 nós selecionado. Escolha:

1. Grafo (5 ou 18 nós).
2. Nó inicial e final (comboboxes).
3. Modo: `TSP` (visita todos os nós) ou `Caminho mínimo` (não precisa visitar todos).
4. Clique em "Calcular Melhor Caminho".

Durante o cálculo a UI mostra progresso (permutations ou nós explorados) e, ao concluir, destaca o caminho no Canvas.

## Observações

- `TSP` é exaustivo e cresce rapidamente; para grafos grandes pode demorar.
- `Caminho mínimo` usa Dijkstra e é eficiente para os tamanhos de exemplo.
- Pesos 0 indicam ausência de aresta; pesos >0 são considerados no custo.
