"""Representação de um nó na árvore/grafo de busca."""

from __future__ import annotations

from typing import Any, Optional


class No:
    """Nó de busca armazenando estado, custo acumulado, heurística e ancestralidade."""

    __slots__ = ("estado", "pai", "acao", "g", "h", "f", "profundidade")

    def __init__(
        self,
        estado: Any,
        pai: Optional[No] = None,
        acao: Optional[str] = None,
        g: float = 0.0,
        h: float = 0.0,
        profundidade: int = 0,
    ) -> None:
        self.estado = estado
        self.pai = pai
        self.acao = acao
        self.g = float(g)
        self.h = float(h)
        self.f = self.g + self.h
        self.profundidade = profundidade

    def reconstruir_caminho(self) -> list[tuple[Optional[str], Any]]:
        """Reconstrói a sequência completa de passos ``(acao, estado)`` da raiz até este nó."""
        passos: list[tuple[Optional[str], Any]] = []
        atual: Optional[No] = self
        while atual is not None:
            passos.append((atual.acao, atual.estado))
            atual = atual.pai
        passos.reverse()
        return passos

    def caminho_estados(self) -> list[Any]:
        """Retorna apenas a lista ordenada de estados do início até este nó."""
        return [estado for _, estado in self.reconstruir_caminho()]

    def caminho_acoes(self) -> list[str]:
        """Retorna apenas a lista ordenada de ações executadas até este nó."""
        return [acao for acao, _ in self.reconstruir_caminho() if acao is not None]

    def __lt__(self, outro: No) -> bool:
        """Critério de ordenação padrão para desempate em filas de prioridade."""
        return (self.f, self.h, self.profundidade) < (outro.f, outro.h, outro.profundidade)

    def __repr__(self) -> str:
        return (
            f"No(estado={self.estado!r}, acao={self.acao!r}, "
            f"g={self.g:.2f}, h={self.h:.2f}, f={self.f:.2f}, "
            f"profundidade={self.profundidade})"
        )
