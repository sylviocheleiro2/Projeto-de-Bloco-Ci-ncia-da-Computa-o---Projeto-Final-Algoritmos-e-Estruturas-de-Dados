import argparse
from pathlib import Path
import random

def gerar_rede_conectada(caminho, n, m, seed=42):
    if m < n - 1:
        raise ValueError("Para rede conectada, conexoes deve ser >= municipios - 1.")
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    nos = list(range(1, n + 1))
    rng.shuffle(nos)

    with open(caminho, "w", encoding="utf-8") as arq:
        arq.write(f"{n} {m}\n")
        for i in range(1, n):
            arq.write(f"{nos[i]} {nos[rng.randrange(0, i)]} {rng.randint(1, 100)}\n")
        for _ in range(m - (n - 1)):
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            while b == a:
                b = rng.randint(1, n)
            arq.write(f"{a} {b} {rng.randint(1, 100)}\n")


def gerar_rede_desconectada(caminho, n, m, qtd_grupos=2, seed=42):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    tamanho = n // qtd_grupos
    blocos = []
    for g in range(qtd_grupos):
        ini = g * tamanho + 1
        fim = n if g == qtd_grupos - 1 else (g + 1) * tamanho
        blocos.append((ini, fim))

    with open(caminho, "w", encoding="utf-8") as arq:
        arq.write(f"{n} {m}\n")
        for _ in range(m):
            ini, fim = rng.choice(blocos)
            a = rng.randint(ini, fim)
            b = rng.randint(ini, fim)
            if fim > ini:
                while b == a:
                    b = rng.randint(ini, fim)
            arq.write(f"{a} {b} {rng.randint(1, 100)}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gerador de arquivos de rede (N M)")
    parser.add_argument("municipios", type=int, help="Quantidade de municípios (N)")
    parser.add_argument("conexoes", type=int, help="Quantidade de conexões (M)")
    parser.add_argument("--arquivo", default="rede.txt", help="Arquivo de saída (padrão: rede.txt)")
    parser.add_argument("--desconectada", action="store_true", help="Gera uma rede desconectada")
    args = parser.parse_args()

    if args.desconectada:
        gerar_rede_desconectada(args.arquivo, args.municipios, args.conexoes)
    else:
        gerar_rede_conectada(args.arquivo, args.municipios, args.conexoes)
    print(f"Arquivo '{args.arquivo}' gerado ({args.municipios} municípios, {args.conexoes} conexões).")
