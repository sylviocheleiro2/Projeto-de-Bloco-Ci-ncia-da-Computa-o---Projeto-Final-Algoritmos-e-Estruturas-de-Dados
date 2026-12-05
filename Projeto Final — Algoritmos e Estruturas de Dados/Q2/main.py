import argparse
from pathlib import Path

from kruskal import executar_kruskal

def ler_rede(caminho):
    conexoes = []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        primeira = arquivo.readline().split()
        total_municipios = int(primeira[0])
        for linha in arquivo:
            partes = linha.split()
            if partes:
                origem = int(partes[0])
                destino = int(partes[1])
                custo = int(partes[2])
                conexoes.append((custo, origem, destino))
    return total_municipios, conexoes


def salvar_historico(caminho, selecionadas):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        for indice, (origem, destino, custo, grupos_restantes) in enumerate(selecionadas):
            if indice > 0:
                arquivo.write("\n")
            arquivo.write(
                f"Conexão: {origem} - {destino}\n"
                f"Custo: {custo}\n"
                f"Grupos independentes restantes: {grupos_restantes}\n"
            )

def obter_grupos_isolados(uf, total_municipios):
    grupos_por_raiz = {}
    for municipio in range(1, total_municipios + 1):
        raiz = uf.find(municipio)
        if raiz not in grupos_por_raiz:
            grupos_por_raiz[raiz] = []
        grupos_por_raiz[raiz].append(str(municipio))
    return list(grupos_por_raiz.values())

def imprimir_relatorio(total_municipios, conexoes, selecionadas, custo_total, uf):
    print("=== CONECTA BRASIL ===\n")
    print(f"Municípios analisados: {total_municipios}")
    print(f"Conexões disponíveis: {len(conexoes)}\n")
    print("Conexões selecionadas:\n")

    for origem, destino, custo, grupos_restantes in selecionadas:
        print(f"{origem} - {destino} | Custo: {custo}")

    print("\n----------------------------\n")
    print(f"Total de conexões: {len(selecionadas)}")
    print(f"Custo total: {custo_total}\n")

    if uf.grupos == 1:
        custo_todas = 0
        for custo, origem, destino in conexoes:
            custo_todas += custo
        economia = custo_todas - custo_total
        if custo_todas > 0:
            percentual = (economia / custo_todas) * 100.0
        else:
            percentual = 0.0
        percentual_str = f"{percentual:.2f}".replace(".", ",")
        print(f"Custo de todas as conexões: {custo_todas}")
        print(f"Economia obtida: {economia}")
        print(f"Economia percentual: {percentual_str}%\n")
        print("Situação: REDE COMPLETAMENTE CONECTADA")
    else:
        grupos = obter_grupos_isolados(uf, total_municipios)
        print("Situação: PROJETO INVIÁVEL")
        print(f"Grupos isolados: {len(grupos)}")
        for numero, grupo in enumerate(grupos, start=1):
            print(f"Grupo {numero}: {', '.join(grupo)}")


def main():
    parser = argparse.ArgumentParser(description="Conecta Brasil - Seleção de rede de fibra óptica")
    parser.add_argument("arquivo", nargs="?", default="rede.txt", help="Arquivo de entrada (padrão: rede.txt)")
    parser.add_argument("--historico", default="historico.txt", help="Arquivo de histórico (padrão: historico.txt)")
    parser.add_argument("--noarchive", "--nologs", action="store_true", help="Não gera o arquivo historico.txt")
    parser.add_argument("--consultar", nargs=2, type=int, metavar=("A", "B"), help="Consulta se A e B estão conectados")
    args = parser.parse_args()

    total_municipios, conexoes = ler_rede(args.arquivo)
    selecionadas, custo_total, uf = executar_kruskal(total_municipios, conexoes)

    if args.consultar:
        a, b = args.consultar
        if not (1 <= a <= total_municipios and 1 <= b <= total_municipios):
            parser.error(f"Municípios devem estar entre 1 e {total_municipios}.")
        if uf.conectados(a, b):
            print(f"Municípios {a} e {b}: CONECTADOS")
        else:
            print(f"Municípios {a} e {b}: NÃO CONECTADOS")
        return

    imprimir_relatorio(total_municipios, conexoes, selecionadas, custo_total, uf)
    if not args.noarchive:
        salvar_historico(args.historico, selecionadas)


if __name__ == "__main__":
    main()


# Comandos

# python gerador_redes.py n m --desconectada --arquivo dados/rede.txt

#python main.py dados/rede.txt --historico saida/historico.txt

# python main.py dados/rede.txt --consultar x y
