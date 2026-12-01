import hashlib
import math
import sys
import time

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
        self.painel = bytearray(math.ceil(self.num_bits / 8))
        self.carregado = False

    def _calcular_hashes(self, identificador):
        codigo_hex = hashlib.md5(identificador.encode("utf-8")).hexdigest()
        h1 = int(codigo_hex[:16], 16)
        h2 = int(codigo_hex[16:], 16) or 1
        return h1, h2

    def _ligar_bit(self, posicao):
        self.painel[posicao // 8] |= 1 << (posicao % 8)

    def _ler_bit(self, posicao):
        return (self.painel[posicao // 8] & (1 << (posicao % 8))) != 0

    def adicionar(self, identificador):
        h1, h2 = self._calcular_hashes(identificador)
        for i in range(self.num_hashes):
            self._ligar_bit((h1 + i * h2) % self.num_bits)

    def consultar(self, identificador):
        h1, h2 = self._calcular_hashes(identificador)
        for i in range(self.num_hashes):
            if not self._ler_bit((h1 + i * h2) % self.num_bits):
                return DEFINITIVAMENTE_DESCONHECIDO
        return POSSIVELMENTE_CONHECIDO

    def carregar_arquivo(self, caminho_txt):
        self.painel = bytearray(math.ceil(self.num_bits / 8))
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
        return sys.getsizeof(self.painel) / (1024 * 1024)
