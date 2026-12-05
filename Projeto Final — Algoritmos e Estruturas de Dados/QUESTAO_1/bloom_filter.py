import math
import sys
import time
import mmh3

DEFINITIVAMENTE_DESCONHECIDO = "DEFINITIVAMENTE_DESCONHECIDO"
POSSIVELMENTE_CONHECIDO = "POSSIVELMENTE_CONHECIDO"


class FiltroBloom:
    def __init__(self, qtd_esperada=2_000_000, taxa_pct=1.0):
        self.configurar(qtd_esperada, taxa_pct)

    def configurar(self, qtd_esperada, taxa_pct):
        if not (0.0 < taxa_pct < 100.0):
            raise ValueError("A taxa deve ser maior que 0% e menor que 100%.")
        if qtd_esperada <= 0:
            raise ValueError("A quantidade esperada deve ser maior que zero.")

        self.qtd_esperada = qtd_esperada
        self.taxa_pct = taxa_pct
        taxa_erro = taxa_pct / 100.0
        ln2 = math.log(2)

        self.num_bits = max(8, math.ceil(-(qtd_esperada * math.log(taxa_erro)) / (ln2 ** 2)))
        self.num_hashes = max(1, round((self.num_bits / qtd_esperada) * ln2))

        self.bits = bytearray(self.num_bits)
        self.carregado = False

    def _gerar_posicoes(self, identificador):
        posicoes = []
        for i in range(self.num_hashes):
            numero_hash = mmh3.hash(identificador, seed=i, signed=False)
            posicao = numero_hash % self.num_bits
            posicoes.append(posicao)
        return posicoes

    def adicionar(self, identificador):
        for posicao in self._gerar_posicoes(identificador):
            self.bits[posicao] = 1

    def consultar(self, identificador):
        for posicao in self._gerar_posicoes(identificador):
            if self.bits[posicao] == 0:  # Basta um zero para ter certeza que não existe
                return DEFINITIVAMENTE_DESCONHECIDO
        return POSSIVELMENTE_CONHECIDO

    def carregar_arquivo(self, caminho_txt):
        self.bits = bytearray(self.num_bits)
        inicio = time.perf_counter()
        qtd_lidos = 0
        with open(caminho_txt, "r", encoding="utf-8") as arq:
            for linha in arq:
                ident = linha.strip()
                if ident:
                    self.adicionar(ident)
                    qtd_lidos += 1
        tempo = time.perf_counter() - inicio
        self.carregado = qtd_lidos > 0
        return qtd_lidos, tempo

    def memoria_mb(self):
        return sys.getsizeof(self.bits) / (1024 * 1024)
