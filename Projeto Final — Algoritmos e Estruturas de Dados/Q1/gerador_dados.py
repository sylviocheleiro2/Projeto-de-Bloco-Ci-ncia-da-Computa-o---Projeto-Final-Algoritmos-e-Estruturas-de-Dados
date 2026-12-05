import argparse
from pathlib import Path
import random
import time

def gerar_id(indice):
    valor = ((indice * 2654435761) + 0x8F31A92C) & 0xFFFFFFFF
    return f"USR-{valor:08X}"

def gerar_arquivos_teste(
    caminho_historico,
    caminho_consultas,
    qtd_historico,
    qtd_consultas,
    proporcao_desconhecidos=0.90,
    semente=42,
):
    Path(caminho_historico).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho_consultas).parent.mkdir(parents=True, exist_ok=True)
    inicio = time.perf_counter()

    with open(caminho_historico, "w", encoding="utf-8") as arq:
        for i in range(qtd_historico):
            arq.write(gerar_id(i) + "\n")

    rng = random.Random(semente)
    with open(caminho_consultas, "w", encoding="utf-8") as arq:
        for j in range(qtd_consultas):
            idx = qtd_historico + j + 1 if rng.random() < proporcao_desconhecidos else rng.randrange(0, qtd_historico)
            arq.write(gerar_id(idx) + "\n")

    return time.perf_counter() - inicio


if __name__ == "__main__":
    pasta_padrao = Path(__file__).resolve().parent / "dados"
    parser = argparse.ArgumentParser(description="Gerador de dados de teste (Operação Sentinela)")
    parser.add_argument("historico", type=int, help="Quantidade de registros históricos")
    parser.add_argument("consultas", type=int, help="Quantidade de consultas")
    parser.add_argument("desconhecidos", nargs="?", type=float, default=90.0, help="Percentual de desconhecidos nas consultas (padrão: 90)")
    parser.add_argument("--pasta", default=str(pasta_padrao), help="Pasta de destino (padrão: dados/)")
    args = parser.parse_args()

    pasta = Path(args.pasta)
    tempo = gerar_arquivos_teste(
        pasta / "historico.txt",
        pasta / "consultas.txt",
        args.historico,
        args.consultas,
        args.desconhecidos / 100.0,
    )
    print(
        f"Arquivos gerados em '{pasta}' ({tempo:.2f}s): "
        f"{args.historico} históricos, {args.consultas} consultas ({args.desconhecidos:g}% desconhecidos)."
    )
