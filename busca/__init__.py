"""Pacote de algoritmos e estruturas base para busca em espaço de estados."""

from busca.algoritmos import (
    ResultadoBusca,
    busca_a_estrela,
    busca_gulosa,
    busca_largura,
    busca_profundidade,
)
from busca.no import No
from busca.problema import ProblemaBusca

__all__ = [
    "No",
    "ProblemaBusca",
    "ResultadoBusca",
    "busca_largura",
    "busca_profundidade",
    "busca_gulosa",
    "busca_a_estrela",
]
