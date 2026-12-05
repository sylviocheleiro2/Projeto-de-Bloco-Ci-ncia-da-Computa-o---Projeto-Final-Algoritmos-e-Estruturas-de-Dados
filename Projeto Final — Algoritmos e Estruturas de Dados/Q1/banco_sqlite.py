from datetime import datetime
from pathlib import Path
import sqlite3
import time
import pandas as pd

DB_PADRAO = Path(__file__).resolve().parent / "saida" / "historico.db"

COLUNAS_RELATORIO = (
    "taxa_falso_positivo_alvo",
    "qtd_esperada",
    "e",
    "memoria_filtro_bloom_mb",
    "tempo_carga_bloom",
    "tempo_carga_sqlite",
    "tempo_consulta_lote",
    "qtd_consultas",
    "qtd_consultas_dispensadas",
    "qtd_consultas_banco",
    "qtd_consultas_banco_conhecido",
    "qtd_consultas_banco_desconhecido",
    "taxa_falso_positivo_observada",
)


class BancoSQLite:
    def __init__(self, caminho_db=None):
        caminho = Path(caminho_db) if caminho_db else DB_PADRAO
        caminho.parent.mkdir(parents=True, exist_ok=True)
        self.conexao = sqlite3.connect(caminho)
        self.conexao.execute(
            """CREATE TABLE IF NOT EXISTS relatorios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_execucao TEXT,
                taxa_falso_positivo_alvo REAL,
                qtd_esperada INTEGER,
                qtd_elementos INTEGER,
                memoria_filtro_bloom_mb REAL,
                tempo_carga_bloom REAL,
                tempo_carga_sqlite REAL,
                tempo_consulta_lote REAL,
                qtd_consultas INTEGER,
                qtd_consultas_dispensadas INTEGER,
                qtd_consultas_banco INTEGER,
                qtd_consultas_banco_conhecido INTEGER,
                qtd_consultas_banco_desconhecido INTEGER,
                taxa_falso_positivo_observada REAL
            )"""
        )
        self.conexao.commit()

    def carregar_arquivo(self, caminho_txt):
        inicio = time.perf_counter()
        cursor = self.conexao.cursor()
        cursor.execute("DROP TABLE IF EXISTS historico")
        cursor.execute("CREATE TABLE historico (id TEXT)")
        with open(caminho_txt, "r", encoding="utf-8") as arq:
            cursor.executemany(
                "INSERT INTO historico VALUES (?)",
                ((linha.strip(),) for linha in arq if linha.strip()),
            )
        cursor.execute("CREATE INDEX idx_historico_id ON historico (id)")
        self.conexao.commit()
        cursor.close()
        return time.perf_counter() - inicio

    def existe(self, identificador):
        linha = self.conexao.execute(
            "SELECT 1 FROM historico WHERE id = ? LIMIT 1", (identificador,)
        ).fetchone()
        return linha is not None

    # Relatorio:

    def salvar_relatorio(self, metricas):
        colunas = ("data_execucao",) + COLUNAS_RELATORIO
        valores = [datetime.now().strftime("%Y-%m-%d %H:%M")] + [metricas[c] for c in COLUNAS_RELATORIO]
        marcadores = ", ".join("?" for _ in colunas)
        self.conexao.execute(
            f"INSERT INTO relatorios ({', '.join(colunas)}) VALUES ({marcadores})", valores
        )
        self.conexao.commit()

    def listar_relatorios(self):
        return pd.read_sql_query("SELECT * FROM relatorios ORDER BY id", self.conexao, index_col="id")

    def limpar_relatorios(self):
        self.conexao.execute("DELETE FROM relatorios")
        try:
            self.conexao.execute("DELETE FROM sqlite_sequence WHERE name = 'relatorios'")
        except sqlite3.OperationalError:
            pass
        self.conexao.commit()

    def fechar(self):
        if self.conexao:
            self.conexao.close()
            self.conexao = None
