"""Implementação dos algoritmos clássicos de busca em grafos."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import heapq
from itertools import count
import time
from typing import Any, Optional

from busca.no import No
from busca.problema import ProblemaBusca


@dataclass
class ResultadoBusca:
    """Armazena métricas e caminho resultante da execução de um algoritmo de busca."""

    algoritmo: str
    encontrou: bool
    custo_total: Optional[float]
    profundidade: Optional[int]
    nos_expandidos: int
    nos_gerados: int
    tempo_ms: float
    caminho: list[Any]
    acoes: list[str]
    heuristica_usada: Optional[str] = None


def _montar_resultado_sucesso(
    algoritmo: str,
    no_objetivo: No,
    nos_expandidos: int,
    nos_gerados: int,
    inicio_ns: int,
    heuristica_usada: Optional[str] = None,
) -> ResultadoBusca:
    tempo_ms = (time.perf_counter_ns() - inicio_ns) / 1_000_000.0
    return ResultadoBusca(
        algoritmo=algoritmo,
        encontrou=True,
        custo_total=no_objetivo.g,
        profundidade=no_objetivo.profundidade,
        nos_expandidos=nos_expandidos,
        nos_gerados=nos_gerados,
        tempo_ms=tempo_ms,
        caminho=no_objetivo.caminho_estados(),
        acoes=no_objetivo.caminho_acoes(),
        heuristica_usada=heuristica_usada,
    )


def _montar_resultado_falha(
    algoritmo: str,
    nos_expandidos: int,
    nos_gerados: int,
    inicio_ns: int,
    heuristica_usada: Optional[str] = None,
) -> ResultadoBusca:
    tempo_ms = (time.perf_counter_ns() - inicio_ns) / 1_000_000.0
    return ResultadoBusca(
        algoritmo=algoritmo,
        encontrou=False,
        custo_total=None,
        profundidade=None,
        nos_expandidos=nos_expandidos,
        nos_gerados=nos_gerados,
        tempo_ms=tempo_ms,
        caminho=[],
        acoes=[],
        heuristica_usada=heuristica_usada,
    )


def busca_largura(problema: ProblemaBusca) -> ResultadoBusca:
    """Executa Busca em Largura (BFS) utilizando fila FIFO (``deque``) e controle de visitados."""
    inicio_ns = time.perf_counter_ns()
    estado_inicial = problema.estado_inicial
    no_inicial = No(estado=estado_inicial, g=0.0, h=0.0, profundidade=0)

    fronteira: deque[No] = deque([no_inicial])
    visitados: set[Any] = {estado_inicial}
    nos_expandidos = 0
    nos_gerados = 1

    while fronteira:
        no_atual = fronteira.popleft()
        if problema.eh_objetivo(no_atual.estado):
            return _montar_resultado_sucesso(
                "BFS", no_atual, nos_expandidos, nos_gerados, inicio_ns
            )

        nos_expandidos += 1
        for acao, prox_estado, custo_passo in problema.sucessores(no_atual.estado):
            if prox_estado not in visitados:
                visitados.add(prox_estado)
                nos_gerados += 1
                filho = No(
                    estado=prox_estado,
                    pai=no_atual,
                    acao=acao,
                    g=no_atual.g + custo_passo,
                    h=0.0,
                    profundidade=no_atual.profundidade + 1,
                )
                fronteira.append(filho)

    return _montar_resultado_falha("BFS", nos_expandidos, nos_gerados, inicio_ns)


def busca_profundidade(
    problema: ProblemaBusca,
    limite_profundidade: Optional[int] = None,
) -> ResultadoBusca:
    """Executa Busca em Profundidade (DFS) iterativa com pilha LIFO e controle de visitados em grafo."""
    inicio_ns = time.perf_counter_ns()
    estado_inicial = problema.estado_inicial
    no_inicial = No(estado=estado_inicial, g=0.0, h=0.0, profundidade=0)

    pilha: list[No] = [no_inicial]
    visitados: set[Any] = set()
    nos_expandidos = 0
    nos_gerados = 1

    while pilha:
        no_atual = pilha.pop()
        if no_atual.estado in visitados:
            continue

        if problema.eh_objetivo(no_atual.estado):
            return _montar_resultado_sucesso(
                "DFS", no_atual, nos_expandidos, nos_gerados, inicio_ns
            )

        visitados.add(no_atual.estado)
        nos_expandidos += 1

        if limite_profundidade is not None and no_atual.profundidade >= limite_profundidade:
            continue

        # Empilha em ordem reversa para manter a ordem natural de expansão dos sucessores.
        for acao, prox_estado, custo_passo in reversed(problema.sucessores(no_atual.estado)):
            if prox_estado not in visitados:
                nos_gerados += 1
                filho = No(
                    estado=prox_estado,
                    pai=no_atual,
                    acao=acao,
                    g=no_atual.g + custo_passo,
                    h=0.0,
                    profundidade=no_atual.profundidade + 1,
                )
                pilha.append(filho)

    return _montar_resultado_falha("DFS", nos_expandidos, nos_gerados, inicio_ns)


def busca_gulosa(
    problema: ProblemaBusca,
    nome_heuristica: Optional[str] = None,
) -> ResultadoBusca:
    """Executa Busca Gulosa (Best-First) priorizando exclusivamente ``h(n)``."""
    inicio_ns = time.perf_counter_ns()
    estado_inicial = problema.estado_inicial
    h_inicial = problema.heuristica(estado_inicial, nome_heuristica)
    no_inicial = No(estado=estado_inicial, g=0.0, h=h_inicial, profundidade=0)

    contador = count()
    fronteira: list[tuple[float, int, No]] = [(h_inicial, next(contador), no_inicial)]
    visitados: set[Any] = {estado_inicial}
    nos_expandidos = 0
    nos_gerados = 1

    while fronteira:
        _, _, no_atual = heapq.heappop(fronteira)
        if problema.eh_objetivo(no_atual.estado):
            return _montar_resultado_sucesso(
                "Busca Gulosa",
                no_atual,
                nos_expandidos,
                nos_gerados,
                inicio_ns,
                heuristica_usada=nome_heuristica,
            )

        nos_expandidos += 1
        for acao, prox_estado, custo_passo in problema.sucessores(no_atual.estado):
            if prox_estado not in visitados:
                visitados.add(prox_estado)
                nos_gerados += 1
                h_filho = problema.heuristica(prox_estado, nome_heuristica)
                filho = No(
                    estado=prox_estado,
                    pai=no_atual,
                    acao=acao,
                    g=no_atual.g + custo_passo,
                    h=h_filho,
                    profundidade=no_atual.profundidade + 1,
                )
                heapq.heappush(fronteira, (filho.h, next(contador), filho))

    return _montar_resultado_falha(
        "Busca Gulosa",
        nos_expandidos,
        nos_gerados,
        inicio_ns,
        heuristica_usada=nome_heuristica,
    )


def busca_a_estrela(
    problema: ProblemaBusca,
    nome_heuristica: Optional[str] = None,
) -> ResultadoBusca:
    """Executa o algoritmo A* priorizando ``f(n) = g(n) + h(n)`` com atualização de menor ``g(n)``."""
    inicio_ns = time.perf_counter_ns()
    estado_inicial = problema.estado_inicial
    h_inicial = problema.heuristica(estado_inicial, nome_heuristica)
    no_inicial = No(estado=estado_inicial, g=0.0, h=h_inicial, profundidade=0)

    contador = count()
    fronteira: list[tuple[float, float, int, No]] = [
        (no_inicial.f, no_inicial.h, next(contador), no_inicial)
    ]
    melhor_g: dict[Any, float] = {estado_inicial: 0.0}
    explorados: set[Any] = set()
    nos_expandidos = 0
    nos_gerados = 1

    while fronteira:
        _, _, _, no_atual = heapq.heappop(fronteira)

        # Descarta entradas obsoletas que foram superadas por um caminho de menor custo g(n).
        if no_atual.g > melhor_g.get(no_atual.estado, float("inf")):
            continue
        if no_atual.estado in explorados:
            continue

        if problema.eh_objetivo(no_atual.estado):
            return _montar_resultado_sucesso(
                "A*",
                no_atual,
                nos_expandidos,
                nos_gerados,
                inicio_ns,
                heuristica_usada=nome_heuristica,
            )

        explorados.add(no_atual.estado)
        nos_expandidos += 1

        for acao, prox_estado, custo_passo in problema.sucessores(no_atual.estado):
            novo_g = no_atual.g + custo_passo
            if novo_g < melhor_g.get(prox_estado, float("inf")):
                melhor_g[prox_estado] = novo_g
                explorados.discard(prox_estado)
                nos_gerados += 1
                h_filho = problema.heuristica(prox_estado, nome_heuristica)
                filho = No(
                    estado=prox_estado,
                    pai=no_atual,
                    acao=acao,
                    g=novo_g,
                    h=h_filho,
                    profundidade=no_atual.profundidade + 1,
                )
                heapq.heappush(fronteira, (filho.f, filho.h, next(contador), filho))

    return _montar_resultado_falha(
        "A*",
        nos_expandidos,
        nos_gerados,
        inicio_ns,
        heuristica_usada=nome_heuristica,
    )
