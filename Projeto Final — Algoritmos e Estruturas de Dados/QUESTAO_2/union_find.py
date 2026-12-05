class UnionFind:
    def __init__(self, quantidade):
        self.pai = list(range(quantidade + 1))
        self.tamanho = [1] * (quantidade + 1)
        self.grupos = quantidade

    def find(self, elemento):
        if self.pai[elemento] != elemento:
            self.pai[elemento] = self.find(self.pai[elemento])
        return self.pai[elemento]

    def union(self, elemento_a, elemento_b):
        raiz_a = self.find(elemento_a)
        raiz_b = self.find(elemento_b)

        if raiz_a == raiz_b:
            return False

        if self.tamanho[raiz_a] < self.tamanho[raiz_b]:
            self.pai[raiz_a] = raiz_b
            self.tamanho[raiz_b] += self.tamanho[raiz_a]
        else:
            self.pai[raiz_b] = raiz_a
            self.tamanho[raiz_a] += self.tamanho[raiz_b]

        self.grupos -= 1
        return True

    def conectados(self, elemento_a, elemento_b):
        return self.find(elemento_a) == self.find(elemento_b)
