from union_find import UnionFind

def executar_kruskal(total_municipios, conexoes):
    conexoes.sort()

    uf = UnionFind(total_municipios)
    selecionadas = []
    custo_total = 0

    for custo, origem, destino in conexoes:
        if uf.union(origem, destino):
            selecionadas.append((origem, destino, custo, uf.grupos))
            custo_total += custo
            if uf.grupos == 1:
                break

    return selecionadas, custo_total, uf
