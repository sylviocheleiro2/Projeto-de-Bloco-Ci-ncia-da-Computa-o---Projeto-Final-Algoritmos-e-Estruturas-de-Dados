from banco_sqlite import BancoSQLite
from bloom_filter import FiltroBloom
from menu import (
    exibir_menu,
    opcao_carregar_historico,
    opcao_configurar,
    opcao_consultar_individual,
    opcao_consultar_lote,
    opcao_gerar_relatorio,
    opcao_limpar_relatorios,
)


def main():
    filtro = FiltroBloom()
    banco = BancoSQLite()
    metricas = {}

    try:
        while True:
            exibir_menu(filtro)
            try:
                opcao = input("Escolha: ").strip()
            except EOFError:
                break

            if opcao == "1":
                opcao_configurar(filtro)
            elif opcao == "2":
                opcao_carregar_historico(filtro, banco, metricas)
            elif opcao == "3":
                opcao_consultar_lote(filtro, banco, metricas)
            elif opcao == "4":
                opcao_consultar_individual(filtro, banco)
            elif opcao == "5":
                opcao_gerar_relatorio(banco, metricas)
            elif opcao == "6":
                opcao_limpar_relatorios(banco)
            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
    except KeyboardInterrupt:
        print("\nInterrompido.")
    finally:
        banco.fechar()


if __name__ == "__main__":
    main()
