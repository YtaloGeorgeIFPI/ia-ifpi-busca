"""Interface abstrata para formulação de problemas de busca."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional


class ProblemaBusca(ABC):
    """Classe base abstrata que define o contrato unificado de um problema de busca."""

    @property
    @abstractmethod
    def estado_inicial(self) -> Any:
        """Retorna o estado inicial do problema."""

    @abstractmethod
    def eh_objetivo(self, estado: Any) -> bool:
        """Verifica se ``estado`` satisfaz a condição de parada (objetivo)."""

    @abstractmethod
    def sucessores(self, estado: Any) -> list[tuple[str, Any, float]]:
        """Gera os sucessores válidos de ``estado`` no formato ``(acao, proximo_estado, custo_passo)``."""

    @abstractmethod
    def heuristica(self, estado: Any, nome_heuristica: Optional[str] = None) -> float:
        """Calcula a estimativa heurística ``h(n)`` de ``estado`` até o objetivo."""
