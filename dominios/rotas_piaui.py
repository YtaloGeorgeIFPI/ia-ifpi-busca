"""Domínio 1: Roteamento rodoviário no Estado do Piauí (São Raimundo Nonato -> Parnaíba)."""

from __future__ import annotations

import math
from typing import Optional

from busca.problema import ProblemaBusca

# Coordenadas geográficas aproximadas (latitude, longitude) dos municípios piauienses.
COORDENADAS_PIAUI: dict[str, tuple[float, float]] = {
    "São Raimundo Nonato": (-9.0153, -42.6994),
    "São João do Piauí": (-8.3581, -42.2467),
    "Canto do Buriti": (-8.1100, -42.9444),
    "Itaueira": (-7.6033, -43.0256),
    "Simplício Mendes": (-7.8539, -41.9103),
    "Paulistana": (-8.1406, -41.1381),
    "Floriano": (-6.7669, -43.0225),
    "Oeiras": (-7.0253, -42.1311),
    "Picos": (-7.0769, -41.4669),
    "Amarante": (-6.2408, -42.8547),
    "Valença do Piauí": (-6.4075, -41.7456),
    "Elesbão Veloso": (-6.2019, -42.1403),
    "Água Branca": (-5.8919, -42.6361),
    "Teresina": (-5.0892, -42.8019),
    "Altos": (-5.0389, -42.4606),
    "Campo Maior": (-4.8278, -42.1686),
    "José de Freitas": (-4.7558, -42.5756),
    "Barras": (-4.2444, -42.2944),
    "Piripiri": (-4.2733, -41.7769),
    "Esperantina": (-3.9017, -42.2336),
    "Piracuruca": (-3.9281, -41.7092),
    "Buriti dos Lopes": (-3.1750, -41.8669),
    "Parnaíba": (-2.9056, -41.7767),
}

# Conexões rodoviárias bidirecionais com distâncias aproximadas em km (rodovias BR e PIs).
CONEXOES_RODOVIARIAS_PIAUI: list[tuple[str, str, float]] = [
    ("São Raimundo Nonato", "Canto do Buriti", 128.0),      # PI-140 / PI-141
    ("São Raimundo Nonato", "São João do Piauí", 102.0),    # PI-140 / BR-020
    ("Canto do Buriti", "Itaueira", 72.0),                  # PI-140
    ("Canto do Buriti", "São João do Piauí", 92.0),         # PI-141
    ("Itaueira", "Floriano", 108.0),                        # PI-140 / BR-230
    ("São João do Piauí", "Simplício Mendes", 76.0),        # BR-020
    ("São João do Piauí", "Paulistana", 138.0),             # PI-459
    ("Simplício Mendes", "Oeiras", 112.0),                  # PI-245 / BR-230
    ("Simplício Mendes", "Picos", 118.0),                   # BR-020 / PI-245
    ("Paulistana", "Picos", 144.0),                         # BR-407
    ("Floriano", "Oeiras", 115.0),                          # BR-230
    ("Floriano", "Amarante", 96.0),                         # BR-343
    ("Oeiras", "Picos", 90.0),                              # BR-230 / BR-316
    ("Oeiras", "Valença do Piauí", 114.0),                  # PI-120 / BR-316
    ("Picos", "Valença do Piauí", 98.0),                    # BR-316
    ("Amarante", "Água Branca", 66.0),                      # BR-343
    ("Valença do Piauí", "Elesbão Veloso", 54.0),           # BR-316
    ("Elesbão Veloso", "Água Branca", 70.0),                # BR-316
    ("Água Branca", "Teresina", 96.0),                      # BR-316 / BR-343
    ("Teresina", "Altos", 42.0),                            # BR-343
    ("Teresina", "José de Freitas", 48.0),                  # PI-113
    ("Altos", "Campo Maior", 43.0),                         # BR-343
    ("José de Freitas", "Barras", 76.0),                    # PI-113 / PI-110
    ("Campo Maior", "Barras", 78.0),                        # PI-111
    ("Campo Maior", "Piripiri", 80.0),                      # BR-343
    ("Barras", "Esperantina", 62.0),                        # PI-211 / PI-110
    ("Piripiri", "Esperantina", 78.0),                      # PI-110
    ("Piripiri", "Piracuruca", 44.0),                       # BR-343
    ("Esperantina", "Buriti dos Lopes", 115.0),             # PI-211 / PI-309
    ("Piracuruca", "Buriti dos Lopes", 98.0),               # BR-343 / PI-309
    ("Piracuruca", "Parnaíba", 125.0),                      # BR-343 / BR-402
    ("Buriti dos Lopes", "Parnaíba", 36.0),                 # BR-343
]


def distancia_linha_reta_km(cidade_a: str, cidade_b: str) -> float:
    """Calcula a distância geodésica (Haversine) em km entre dois municípios."""
    lat1, lon1 = COORDENADAS_PIAUI[cidade_a]
    lat2, lon2 = COORDENADAS_PIAUI[cidade_b]
    raio_terra_km = 6371.0

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return raio_terra_km * c


def _construir_grafo() -> dict[str, list[tuple[str, float]]]:
    grafo: dict[str, list[tuple[str, float]]] = {cidade: [] for cidade in COORDENADAS_PIAUI}
    for origem, destino, distancia in CONEXOES_RODOVIARIAS_PIAUI:
        grafo[origem].append((destino, distancia))
        grafo[destino].append((origem, distancia))
    for cidade in grafo:
        grafo[cidade].sort(key=lambda item: item[0])
    return grafo


class RotasPiaui(ProblemaBusca):
    """Problema de roteamento rodoviário no Piauí com heurística geodésica admissível."""

    def __init__(
        self,
        origem: str = "São Raimundo Nonato",
        destino: str = "Parnaíba",
    ) -> None:
        if origem not in COORDENADAS_PIAUI:
            raise ValueError(f"Município de origem desconhecido: {origem!r}")
        if destino not in COORDENADAS_PIAUI:
            raise ValueError(f"Município de destino desconhecido: {destino!r}")

        self._origem = origem
        self._destino = destino
        self._grafo = _construir_grafo()
        self._heuristicas: dict[str, float] = {
            cidade: round(distancia_linha_reta_km(cidade, destino), 2)
            for cidade in COORDENADAS_PIAUI
        }

    @property
    def estado_inicial(self) -> str:
        return self._origem

    @property
    def destino(self) -> str:
        return self._destino

    def eh_objetivo(self, estado: str) -> bool:
        return estado == self._destino

    def sucessores(self, estado: str) -> list[tuple[str, str, float]]:
        return [
            (f"{estado} -> {vizinho}", vizinho, custo)
            for vizinho, custo in self._grafo[estado]
        ]

    def heuristica(self, estado: str, nome_heuristica: Optional[str] = None) -> float:
        """Retorna a distância em linha reta (km) do município até o destino."""
        return self._heuristicas[estado]

    def verificar_admissibilidade(self) -> tuple[bool, list[str]]:
        """Verifica se todas as arestas e valores heurísticos respeitam a admissibilidade."""
        import heapq

        inconsistencias: list[str] = []
        for origem, destino, custo_rodoviario in CONEXOES_RODOVIARIAS_PIAUI:
            reta = distancia_linha_reta_km(origem, destino)
            if custo_rodoviario < reta:
                inconsistencias.append(
                    f"Aresta {origem} <-> {destino} ({custo_rodoviario} km) menor que linha reta ({reta:.2f} km)."
                )

        # Dijkstra reverso a partir do destino para confirmar h(n) <= custo real ótimo até o destino.
        dist_otima: dict[str, float] = {self._destino: 0.0}
        fila: list[tuple[float, str]] = [(0.0, self._destino)]
        while fila:
            dist_atual, cidade = heapq.heappop(fila)
            if dist_atual > dist_otima[cidade]:
                continue
            for vizinho, peso in self._grafo[cidade]:
                nova_dist = dist_atual + peso
                if nova_dist < dist_otima.get(vizinho, float("inf")):
                    dist_otima[vizinho] = nova_dist
                    heapq.heappush(fila, (nova_dist, vizinho))

        for cidade, h_val in self._heuristicas.items():
            real_val = dist_otima.get(cidade, float("inf"))
            if h_val > real_val + 1e-9:
                inconsistencias.append(
                    f"Heurística em {cidade} ({h_val:.2f} km) excede menor caminho real ({real_val:.2f} km)."
                )

        return len(inconsistencias) == 0, inconsistencias
