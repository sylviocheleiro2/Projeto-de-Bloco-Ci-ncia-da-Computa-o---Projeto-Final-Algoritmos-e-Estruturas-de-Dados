from pathlib import Path
import time

from bloom_filter import DEFINITIVAMENTE_DESCONHECIDO

PASTA_DADOS = Path(__file__).resolve().parent / "dados"
ARQUIVO_SAIDA = Path(__file__).resolve().parent / "saida" / "saida_consultas.txt"

ROTULOS_COMPARATIVO = {
    "data_execucao": "Data",
    "taxa_falso_positivo_alvo": "FP alvo (%)",
    "qtd_esperada": "Capacidade esperada",
    "qtd_elementos": "Elementos carregados",
    "memoria_filtro_bloom_mb": "Memória RAM do filtro (MB)",
    "tempo_carga_bloom": "Tempo carga Bloom (s)",
    "tempo_carga_sqlite": "Tempo carga SQLite (s)",
    "tempo_consulta_lote": "Tempo consulta lote (s)",
    "qtd_consultas": "Consultas",
    "qtd_consultas_dispensadas": "Consultas dispensadas",
    "qtd_consultas_banco": "Idas ao banco",
    "qtd_consultas_banco_conhecido": "Banco: conhecidos",
    "qtd_consultas_banco_desconhecido": "Banco: falsos positivos",
    "taxa_falso_positivo_observada": "FP observado (%)",
}


def escolher_arquivo_dados(padrao, descricao):
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
    arquivos = sorted(p.name for p in PASTA_DADOS.glob("*.txt"))
    if not arquivos:
        print(f"Nenhum arquivo .txt encontrado em '{PASTA_DADOS}'. Coloque os arquivos na pasta dados/ e tente novamente.")
        return None

    print(f"Arquivos disponíveis em dados/: {', '.join(arquivos)}")
    nome = input(f"Digite o nome do arquivo de {descricao} [Enter usa '{padrao}']: ").strip() or padrao
    caminho = PASTA_DADOS / nome
    if not caminho.is_file():
        print(f"Arquivo '{nome}' não localizado em dados/.")
        return None
    return caminho


def exibir_menu(filtro):
    status = "Base carregada" if filtro.carregado else "Base não carregada"
    print("\n=== OPERAÇÃO SENTINELA ===")
    print(f"Status: {status} | Falso positivo máx.: {filtro.taxa_pct:g}% | Capacidade esperada: {filtro.qtd_esperada:,}")
    print("[1] Configurar taxa de falso positivo (de 0 a 100 (%)) e capacidade")
    print("[2] Carregar base histórica em lote (historico.txt)")
    print("[3] Consultar arquivo em lote (consultas.txt)")
    print("[4] Consultar identificador individual")
    print("[5] Exibir relatório e comparar execuções salvas")
    print("[6] Excluir histórico de execuções")
    print("[0] Sair")


def opcao_configurar(filtro):
    estava_carregado = filtro.carregado
    t = input(
        f"Taxa máxima de falso positivo de 0 a 100 (%) — ex: 5, 1, 0.1 [Enter mantém {filtro.taxa_pct:g}%]: "
    ).strip()
    q = input(
        f"Quantidade esperada de registros (inteiro > 0) — ex: 2000000 [Enter mantém {filtro.qtd_esperada:,}]: "
    ).strip()
    try:
        taxa = float(t.replace("%", "").replace(",", ".")) if t else filtro.taxa_pct
        qtd = int(q.replace(".", "").replace("_", "")) if q else filtro.qtd_esperada
        filtro.configurar(qtd, taxa)
        print(
            f"Configurado com sucesso: falso positivo máx.={taxa:g}% | "
            f"capacidade={qtd:,} | RAM prevista={filtro.memoria_mb():.2f} MB"
        )
        if estava_carregado:
            print("Atenção: os parâmetros mudaram. Execute a opção [2] novamente para recarregar os dados no novo filtro.")
    except ValueError as erro:
        print(f"Entrada inválida: {erro}")


def opcao_carregar_historico(filtro, banco, metricas):
    caminho = escolher_arquivo_dados("historico.txt", "histórico")
    if caminho is None:
        return

    print(f"Carregando registros históricos de '{caminho.name}'...")
    qtd, tempo_bloom = filtro.carregar_arquivo(caminho)
    if qtd == 0:
        print("Arquivo histórico vazio.")
        return

    arquivo_sqlite = metricas.get("arquivo_sqlite")
    if arquivo_sqlite != str(caminho):
        print("Indexando base definitiva no SQLite...")
        tempo_sqlite = banco.carregar_arquivo(caminho)
        arquivo_sqlite = str(caminho)
    else:
        tempo_sqlite = 0.0

    metricas.clear()
    metricas.update({
        "arquivo_sqlite": arquivo_sqlite,
        "taxa_falso_positivo_alvo": filtro.taxa_pct,
        "qtd_esperada": filtro.qtd_esperada,
        "qtd_elementos": qtd,
        "memoria_filtro_bloom_mb": filtro.memoria_mb(),
        "tempo_carga_bloom": tempo_bloom,
        "tempo_carga_sqlite": tempo_sqlite,
    })
    print(f"Base carregada: {qtd:,} IDs | RAM: {filtro.memoria_mb():.2f} MB | Bloom: {tempo_bloom:.3f}s | SQLite: {tempo_sqlite:.3f}s")


def classificar_identificador(identificador, filtro, banco):
    classificacao = filtro.consultar(identificador)
    if classificacao == DEFINITIVAMENTE_DESCONHECIDO:
        return classificacao, "DISPENSADA"
    verificacao = "ENCONTRADO" if banco.existe(identificador) else "NÃO_ENCONTRADO"
    return classificacao, verificacao


def opcao_consultar_lote(filtro, banco, metricas):
    if not filtro.carregado:
        print("Base ainda não carregada. Execute a opção [2] primeiro.")
        return
    caminho = escolher_arquivo_dados("consultas.txt", "consultas")
    if caminho is None:
        return

    print(f"Processando consultas em lote de '{caminho.name}'...")
    ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    total = dispensadas = conhecidos = desconhecidos_banco = 0
    amostra = []

    inicio = time.perf_counter()
    with open(caminho, "r", encoding="utf-8") as arq_in, open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arq_out:
        for linha in arq_in:
            ident = linha.strip()
            if not ident:
                continue
            total += 1
            classificacao, verificacao = classificar_identificador(ident, filtro, banco)
            if verificacao == "DISPENSADA":
                dispensadas += 1
            elif verificacao == "ENCONTRADO":
                conhecidos += 1
            else:
                desconhecidos_banco += 1

            bloco = f"{ident}\nClassificação: {classificacao}\nVerificação definitiva: {verificacao}\n\n"
            arq_out.write(bloco)
            if len(amostra) < 5:
                amostra.append(bloco)
    tempo_consultas = time.perf_counter() - inicio

    total_desconhecidos = dispensadas + desconhecidos_banco
    taxa_obs = (desconhecidos_banco / total_desconhecidos) * 100.0 if total_desconhecidos else 0.0
    metricas.update({
        "tempo_consulta_lote": tempo_consultas,
        "qtd_consultas": total,
        "qtd_consultas_dispensadas": dispensadas,
        "qtd_consultas_banco": conhecidos + desconhecidos_banco,
        "qtd_consultas_banco_conhecido": conhecidos,
        "qtd_consultas_banco_desconhecido": desconhecidos_banco,
        "taxa_falso_positivo_observada": taxa_obs,
    })
    banco.salvar_relatorio(metricas)

    print("\nAmostra das 5 primeiras consultas:")
    print("".join(amostra), end="")
    print(f"Resultado completo salvo em: {ARQUIVO_SAIDA}")
    print(
        f"Resumo: {total:,} consultas em {tempo_consultas:.3f}s | "
        f"Dispensadas: {dispensadas:,} | Falsos positivos: {desconhecidos_banco:,} ({taxa_obs:.3f}%)"
    )
    print("Relatório desta execução salvo no SQLite (tabela 'relatorios').")


def opcao_consultar_individual(filtro, banco):
    if not filtro.carregado:
        print("Base ainda não carregada. Execute a opção [2] primeiro.")
        return
    ident = input("Digite o identificador para consulta (ex: USR-92AC110F): ").strip()
    if not ident:
        print("Nenhum identificador informado.")
        return
    classificacao, verificacao = classificar_identificador(ident, filtro, banco)
    print(f"\n{ident}\nClassificação: {classificacao}\nVerificação definitiva: {verificacao}")


def _exibir_relatorio_atual(m):
    print("\n=== RELATÓRIO DA ÚLTIMA EXECUÇÃO ===")
    print(f"taxa_falso_positivo_alvo         : {m['taxa_falso_positivo_alvo']:g}%")
    print(f"qtd_elementos                    : {m['qtd_elementos']:,} (capacidade esperada: {m['qtd_esperada']:,})")
    print(f"memoria_filtro_bloom             : {m['memoria_filtro_bloom_mb']:.2f} MB (RAM)")
    print(f"tempo_carga_bloom                : {m['tempo_carga_bloom']:.3f}s")
    print(f"tempo_carga_sqlite               : {m['tempo_carga_sqlite']:.3f}s")
    print(f"tempo_consulta_lote              : {m['tempo_consulta_lote']:.3f}s ({m['qtd_consultas']:,} consultas)")
    print(f"qtd_consultas_dispensadas        : {m['qtd_consultas_dispensadas']:,}")
    print(f"qtd_consultas_banco              : {m['qtd_consultas_banco']:,}")
    print(f"qtd_consultas_banco_conhecido    : {m['qtd_consultas_banco_conhecido']:,} (ID estava no histórico)")
    print(f"qtd_consultas_banco_desconhecido : {m['qtd_consultas_banco_desconhecido']:,} (falsos positivos)")
    print(f"taxa_falso_positivo_observada    : {m['taxa_falso_positivo_observada']:.3f}%")


def _exibir_comparativo(relatorios):
    print("\n=== COMPARATIVO DAS EXECUÇÕES SALVAS ===")
    tabela = relatorios.round(3).rename(columns=ROTULOS_COMPARATIVO).T
    tabela.columns = [f"#{i}" for i in tabela.columns]
    print(tabela.to_string())


def opcao_gerar_relatorio(banco, metricas):
    if "qtd_consultas" in metricas:
        _exibir_relatorio_atual(metricas)
    else:
        print("\nNenhuma consulta em lote nesta sessão. Use a opção [3] para gerar um novo relatório.")

    relatorios = banco.listar_relatorios()
    if relatorios.empty:
        print("Nenhum relatório salvo no SQLite ainda.")
    else:
        _exibir_comparativo(relatorios)


def opcao_limpar_relatorios(banco):
    resposta = input("Confirmar exclusão de todas as execuções salvas? (s/N): ").strip().lower()
    if resposta in ("s", "sim"):
        banco.limpar_relatorios()
        print("Histórico de execuções excluído com sucesso.")
    else:
        print("Operação cancelada.")
