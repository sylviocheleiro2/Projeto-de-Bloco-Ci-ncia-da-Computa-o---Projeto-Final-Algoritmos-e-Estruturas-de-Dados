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
    pasta_in = input(f"Pasta de destino [{pasta_padrao}]: ").strip().strip('"').strip("'")
    pasta = Path(pasta_in).expanduser() if pasta_in else pasta_padrao

    qtd_h = int(input("Registros históricos [2000000]: ").strip() or 2_000_000)
    qtd_c = int(input("Consultas [500000]: ").strip() or 500_000)
    prop = float((input("% desconhecidos da consulta.txt [90]: ").strip() or "90").replace(",", ".")) / 100.0

    tempo = gerar_arquivos_teste(pasta / "historico.txt", pasta / "consultas.txt", qtd_h, qtd_c, prop)
    print(f"Arquivos gerados em {pasta} ({tempo:.2f}s).")
