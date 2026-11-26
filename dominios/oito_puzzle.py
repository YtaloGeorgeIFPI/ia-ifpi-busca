"""Domínio 2: Jogo dos 8 Números (8-Puzzle) com geração e validação por profundidade ótima."""

from __future__ import annotations

from collections import deque
import random
from typing import Optional

from busca.algoritmos import busca_a_estrela
from busca.problema import ProblemaBusca

EstadoPuzzle = tuple[int, ...]

OBJETIVO_OITO_PUZZLE: EstadoPuzzle = (1, 2, 3, 4, 5, 6, 7, 8, 0)
ACOES_VALIDAS: tuple[str, ...] = ("Cima", "Baixo", "Esquerda", "Direita")

_POSICOES_OBJETIVO: dict[int, tuple[int, int]] = {
    valor: divmod(indice, 3)
    for indice, valor in enumerate(OBJETIVO_OITO_PUZZLE)
    if valor != 0
}


def contar_inversoes(estado: EstadoPuzzle) -> int:
    """Conta o número de inversões no tabuleiro ignorando o espaço vazio (0)."""
    pecas = [peca for peca in estado if peca != 0]
    inversoes = 0
    for i in range(len(pecas)):
        for j in range(i + 1, len(pecas)):
            if pecas[i] > pecas[j]:
                inversoes += 1
    return inversoes


def eh_solucionavel(estado: EstadoPuzzle) -> bool:
    """Retorna True se ``estado`` pertence à componente alcançável do objetivo padrão."""
    if len(estado) != 9 or set(estado) != set(range(9)):
        return False
    return contar_inversoes(estado) % 2 == 0


def formatar_tabuleiro(estado: EstadoPuzzle) -> str:
    """Formata o tabuleiro 3x3 para exibição legível."""
    linhas = []
    for i in range(0, 9, 3):
        linha = " ".join("_" if v == 0 else str(v) for v in estado[i : i + 3])
        linhas.append(f"[{linha}]")
    return " ".join(linhas)


def _movimentos_possiveis(estado: EstadoPuzzle) -> list[tuple[str, EstadoPuzzle, float]]:
    idx_zero = estado.index(0)
    linha, coluna = divmod(idx_zero, 3)
    sucessores: list[tuple[str, EstadoPuzzle, float]] = []

    deslocamentos = [
        ("Cima", -1, 0),
        ("Baixo", 1, 0),
        ("Esquerda", 0, -1),
        ("Direita", 0, 1),
    ]

    for acao, dl, dc in deslocamentos:
        nova_linha, nova_coluna = linha + dl, coluna + dc
        if 0 <= nova_linha < 3 and 0 <= nova_coluna < 3:
            novo_idx = nova_linha * 3 + nova_coluna
            lista = list(estado)
            lista[idx_zero], lista[novo_idx] = lista[novo_idx], lista[idx_zero]
            sucessores.append((acao, tuple(lista), 1.0))

    return sucessores


class OitoPuzzle(ProblemaBusca):
    """Formulação do 8-Puzzle com heurísticas admissíveis h1 (peças fora) e h2 (Manhattan)."""

    def __init__(
        self,
        estado_inicial: EstadoPuzzle,
        heuristica_padrao: str = "h2",
    ) -> None:
        estado_tupla = tuple(estado_inicial)
        if not eh_solucionavel(estado_tupla):
            raise ValueError(
                f"Estado inicial inválido ou insolucionável para o 8-Puzzle: {estado_tupla}"
            )
        if heuristica_padrao not in ("h1", "h2"):
            raise ValueError(
                f"Heurística inválida: {heuristica_padrao!r}. Use 'h1' ou 'h2'."
            )

        self._estado_inicial = estado_tupla
        self._heuristica_padrao = heuristica_padrao

    @property
    def estado_inicial(self) -> EstadoPuzzle:
        return self._estado_inicial

    def eh_objetivo(self, estado: EstadoPuzzle) -> bool:
        return estado == OBJETIVO_OITO_PUZZLE

    def sucessores(self, estado: EstadoPuzzle) -> list[tuple[str, EstadoPuzzle, float]]:
        return _movimentos_possiveis(estado)

    def heuristica(
        self,
        estado: EstadoPuzzle,
        nome_heuristica: Optional[str] = None,
    ) -> float:
        escolha = nome_heuristica or self._heuristica_padrao
        if escolha == "h1":
            return float(self.heuristica_pecas_fora(estado))
        if escolha == "h2":
            return float(self.heuristica_manhattan(estado))
        raise ValueError(f"Heurística desconhecida para 8-Puzzle: {escolha!r}")

    @staticmethod
    def heuristica_pecas_fora(estado: EstadoPuzzle) -> int:
        """h1: quantidade de peças (1 a 8) fora de suas posições no estado objetivo."""
        return sum(
            1
            for indice, valor in enumerate(estado)
            if valor != 0 and valor != OBJETIVO_OITO_PUZZLE[indice]
        )

    @staticmethod
    def heuristica_manhattan(estado: EstadoPuzzle) -> int:
        """h2: soma das distâncias de Manhattan das peças (1 a 8) até o estado objetivo."""
        distancia = 0
        for indice, valor in enumerate(estado):
            if valor == 0:
                continue
            linha_atual, coluna_atual = divmod(indice, 3)
            linha_obj, coluna_obj = _POSICOES_OBJETIVO[valor]
            distancia += abs(linha_atual - linha_obj) + abs(coluna_atual - coluna_obj)
        return distancia


def gerar_instancias_por_profundidade(
    profundidades: tuple[int, ...] = (5, 10, 15),
    semente: int = 42,
    confirmar_com_a_estrela: bool = True,
) -> dict[int, EstadoPuzzle]:
    """Gera estados solucionáveis com profundidades ótimas exatas via BFS reversa.

    Como o grafo de transições do 8-Puzzle é simétrico e possui custo unitário,
    todo estado alcançado pela primeira vez na camada ``d`` de uma BFS iniciada
    no estado objetivo tem distância ótima exatamente igual a ``d``.
    """
    alvo_max = max(profundidades)
    alvos = set(profundidades)
    por_camada: dict[int, list[EstadoPuzzle]] = {d: [] for d in profundidades}

    fila: deque[tuple[EstadoPuzzle, int]] = deque([(OBJETIVO_OITO_PUZZLE, 0)])
    visitados: set[EstadoPuzzle] = {OBJETIVO_OITO_PUZZLE}

    while fila:
        estado, dist = fila.popleft()
        if dist in alvos:
            por_camada[dist].append(estado)
        if dist >= alvo_max:
            continue

        for _, prox_estado, _ in _movimentos_possiveis(estado):
            if prox_estado not in visitados:
                visitados.add(prox_estado)
                fila.append((prox_estado, dist + 1))

    rng = random.Random(semente)
    instancias: dict[int, EstadoPuzzle] = {}

    for d in sorted(profundidades):
        candidatos = sorted(por_camada[d])
        if not candidatos:
            raise RuntimeError(f"Nenhum estado encontrado na profundidade {d}.")
        escolhido = rng.choice(candidatos)

        if not eh_solucionavel(escolhido):
            raise AssertionError(f"Estado gerado em d={d} não é solucionável: {escolhido}")

        if confirmar_com_a_estrela:
            resultado = busca_a_estrela(OitoPuzzle(escolhido), nome_heuristica="h2")
            if not resultado.encontrou or resultado.profundidade != d:
                raise AssertionError(
                    f"Validação A* falhou para d={d}: obteve profundidade {resultado.profundidade}"
                )

        instancias[d] = escolhido

    return instancias
