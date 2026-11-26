"""Script principal para execução dos experimentos comparativos e exportação de métricas."""

from __future__ import annotations

import csv
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import Any

from busca.algoritmos import (
    ResultadoBusca,
    busca_a_estrela,
    busca_gulosa,
    busca_largura,
    busca_profundidade,
)
from dominios.oito_puzzle import (
    OitoPuzzle,
    formatar_tabuleiro,
    gerar_instancias_por_profundidade,
)
from dominios.rotas_piaui import RotasPiaui


def _formatar_tabela(cabecalhos: list[str], linhas: list[list[str]]) -> str:
    larguras = [len(c) for c in cabecalhos]
    for linha in linhas:
        for i, celula in enumerate(linha):
            larguras[i] = max(larguras[i], len(celula))

    separador = "+-" + "-+-".join("-" * l for l in larguras) + "-+"
    formato = "| " + " | ".join(f"{{:<{l}}}" for l in larguras) + " |"

    partes = [separador, formato.format(*cabecalhos), separador]
    for linha in linhas:
        partes.append(formato.format(*linha))
    partes.append(separador)
    return "\n".join(partes)


def _registro_resultado(
    dominio: str,
    instancia: str,
    nome_exibicao: str,
    resultado: ResultadoBusca,
) -> dict[str, Any]:
    dados = asdict(resultado)
    dados["dominio"] = dominio
    dados["instancia"] = instancia
    dados["nome_exibicao"] = nome_exibicao
    dados["caminho_serializado"] = [
        list(estado) if isinstance(estado, tuple) else estado
        for estado in resultado.caminho
    ]
    del dados["caminho"]
    return dados


def executar_dominio_rotas() -> tuple[list[dict[str, Any]], list[tuple[str, ResultadoBusca]]]:
    problema = RotasPiaui(origem="São Raimundo Nonato", destino="Parnaíba")
    admissivel, inconsistencias = problema.verificar_admissibilidade()
    if not admissivel:
        raise RuntimeError(f"Falha de admissibilidade em RotasPiaui: {inconsistencias}")

    execucoes: list[tuple[str, ResultadoBusca]] = [
        ("BFS", busca_largura(problema)),
        ("DFS", busca_profundidade(problema)),
        ("Busca Gulosa (h_reta)", busca_gulosa(problema)),
        ("A* (h_reta)", busca_a_estrela(problema)),
    ]

    registros = [
        _registro_resultado("Rotas Piauí", "São Raimundo Nonato -> Parnaíba", nome, res)
        for nome, res in execucoes
    ]
    return registros, execucoes


def executar_dominio_oito_puzzle(
    semente: int = 42,
) -> tuple[dict[int, tuple[int, ...]], list[dict[str, Any]], dict[int, list[tuple[str, ResultadoBusca]]]]:
    instancias = gerar_instancias_por_profundidade(
        profundidades=(5, 10, 15),
        semente=semente,
        confirmar_com_a_estrela=True,
    )

    registros: list[dict[str, Any]] = []
    resumo_por_d: dict[int, list[tuple[str, ResultadoBusca]]] = {}

    for profundidade, estado_inicial in instancias.items():
        problema = OitoPuzzle(estado_inicial)
        execucoes: list[tuple[str, ResultadoBusca]] = [
            ("BFS", busca_largura(problema)),
            ("DFS", busca_profundidade(problema)),
            ("Busca Gulosa (h1)", busca_gulosa(problema, nome_heuristica="h1")),
            ("Busca Gulosa (h2)", busca_gulosa(problema, nome_heuristica="h2")),
            ("A* (h1)", busca_a_estrela(problema, nome_heuristica="h1")),
            ("A* (h2)", busca_a_estrela(problema, nome_heuristica="h2")),
        ]
        resumo_por_d[profundidade] = execucoes
        for nome, res in execucoes:
            registros.append(
                _registro_resultado("8-Puzzle", f"d={profundidade}", nome, res)
            )

    return instancias, registros, resumo_por_d


def salvar_resultados(
    registros: list[dict[str, Any]],
    instancias_puzzle: dict[int, tuple[int, ...]],
    diretorio_saida: Path,
) -> None:
    caminho_json = diretorio_saida / "resultados_experimentos.json"
    payload = {
        "instancias_oito_puzzle": {
            f"d={d}": list(estado) for d, estado in instancias_puzzle.items()
        },
        "resultados": registros,
    }
    caminho_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    caminho_csv = diretorio_saida / "resultados_experimentos.csv"
    colunas = [
        "dominio",
        "instancia",
        "nome_exibicao",
        "algoritmo",
        "heuristica_usada",
        "encontrou",
        "custo_total",
        "profundidade",
        "nos_expandidos",
        "nos_gerados",
        "tempo_ms",
    ]
    with caminho_csv.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        for reg in registros:
            escritor.writerow({col: reg.get(col) for col in colunas})


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    diretorio_base = Path(__file__).resolve().parent

    print("=" * 86)
    print("DOMÍNIO 1: ROTEAMENTO RODOVIÁRIO NO PIAUÍ (São Raimundo Nonato -> Parnaíba)")
    print("=" * 86)
    registros_rotas, execucoes_rotas = executar_dominio_rotas()
    print("Verificação matemática da heurística geodésica: ADMISSÍVEL (h(n) <= custo real ótimo)")
    print()

    linhas_rotas = []
    for nome, res in execucoes_rotas:
        linhas_rotas.append(
            [
                nome,
                "Sim" if res.encontrou else "Não",
                f"{res.custo_total:.1f} km" if res.custo_total is not None else "-",
                str(res.profundidade) if res.profundidade is not None else "-",
                str(res.nos_expandidos),
                str(res.nos_gerados),
                f"{res.tempo_ms:.4f}",
            ]
        )

    print(
        _formatar_tabela(
            ["Algoritmo", "Solução", "Custo Total", "Saltos", "Expandidos", "Gerados", "Tempo (ms)"],
            linhas_rotas,
        )
    )
    print("\nRotas encontradas:")
    for nome, res in execucoes_rotas:
        print(f"  - {nome}: {' -> '.join(res.caminho)} ({res.custo_total:.1f} km)")

    print("\n" + "=" * 86)
    print("DOMÍNIO 2: JOGO DOS 8 NÚMEROS (8-PUZZLE) — PROFUNDIDADES ÓTIMAS d=5, d=10, d=15")
    print("=" * 86)
    instancias_puzzle, registros_puzzle, resumo_puzzle = executar_dominio_oito_puzzle(semente=42)

    for d, estado in instancias_puzzle.items():
        print(f"\n[Instância d={d}] Estado inicial: {estado} | Tabuleiro: {formatar_tabuleiro(estado)}")
        linhas_d = []
        for nome, res in resumo_puzzle[d]:
            linhas_d.append(
                [
                    nome,
                    "Sim" if res.encontrou else "Não",
                    f"{int(res.custo_total)}" if res.custo_total is not None else "-",
                    str(res.nos_expandidos),
                    str(res.nos_gerados),
                    f"{res.tempo_ms:.4f}",
                ]
            )
        print(
            _formatar_tabela(
                ["Algoritmo", "Solução", "Custo (passos)", "Expandidos", "Gerados", "Tempo (ms)"],
                linhas_d,
            )
        )

    todos_registros = registros_rotas + registros_puzzle
    salvar_resultados(todos_registros, instancias_puzzle, diretorio_base)
    print("\nArquivos salvos com sucesso:")
    print(f"  - {diretorio_base / 'resultados_experimentos.json'}")
    print(f"  - {diretorio_base / 'resultados_experimentos.csv'}")


if __name__ == "__main__":
    main()
