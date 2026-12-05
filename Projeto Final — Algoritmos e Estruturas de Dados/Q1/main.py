import sys

from banco_sqlite import BancoSQLite
from bloom_filter import FiltroBloom
from menu import *

def main():

    # === MODO TERMINAL ===
    arq_historico = sys.argv[1]
    arq_consultas = sys.argv[2]
    qtd_elementos = int(sys.argv[3])
    taxa_pct = float(sys.argv[4])

    filtro = FiltroBloom(qtd_elementos, taxa_pct)
    banco = BancoSQLite()
    filtro.carregar_arquivo(arq_historico)
    banco.carregar_arquivo(arq_historico)

    with open(arq_consultas, "r", encoding="utf-8") as entrada, open(ARQUIVO_SAIDA, "w", encoding="utf-8") as saida:
        for linha in entrada:
            ident = linha.strip()
            if not ident:
                continue
            classificacao, verificacao = classificar_identificador(ident, filtro, banco)
            bloco = f"{ident}\nClassificação: {classificacao}\nVerificação definitiva: {verificacao}\n\n"
            print(bloco, end="")
            saida.write(bloco)

    banco.fechar()

    # === MODO MENU INTERATIVO ===
    # filtro = FiltroBloom()
    # banco = BancoSQLite()
    # metricas = {}
    #
    # try:
    #     while True:
    #         exibir_menu(filtro)
    #         try:
    #             opcao = input("Escolha: ").strip()
    #         except EOFError:
    #             break
    #
    #         if opcao == "1":
    #             opcao_configurar(filtro)
    #         elif opcao == "2":
    #             opcao_carregar_historico(filtro, banco, metricas)
    #         elif opcao == "3":
    #             opcao_consultar_lote(filtro, banco, metricas)
    #         elif opcao == "4":
    #             opcao_consultar_individual(filtro, banco)
    #         elif opcao == "5":
    #             opcao_gerar_relatorio(banco, metricas)
    #         elif opcao == "6":
    #             opcao_limpar_relatorios(banco)
    #         elif opcao == "0":
    #             break
    #         else:
    #             print("Opção inválida.")
    # except KeyboardInterrupt:
    #     print("\nInterrompido.")
    # finally:
    #     banco.fechar()

if __name__ == "__main__":
    main()

# Comandos

# python gerador_dados.py 2000000 500000 90 --pasta dados (elementos, consultar, % desconhecidos)

# python main.py dados/historico.txt dados/consultas.txt 2000000 1 (elementos % falsos positivos 0 a 100)

