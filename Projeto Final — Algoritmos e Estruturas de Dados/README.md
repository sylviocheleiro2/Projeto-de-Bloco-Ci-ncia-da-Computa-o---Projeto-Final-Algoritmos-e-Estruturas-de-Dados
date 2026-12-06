# Projeto Final - Algoritmos e Estruturas de Dados

## Configuracao do ambiente

Na raiz do projeto:

```bash
python -m venv .venv
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

---

## Questao 1

Gerar arquivos de teste (`<historico> <consultas> [pct_desconhecidos] [--pasta]`):

```bash
python gerador_dados.py 2000000 500000 90 --pasta dados
```

Executar verificacao (`<arq_historico> <arq_consultas> <qtd_esperada> <taxa_fp_pct>`):

```bash
python main.py dados/historico.txt dados/consultas.txt 2000000 1
```

---

## Questao 2

Gerar rede conectada (`<municipios> <conexoes> [--arquivo]`):

```bash
python gerador_redes.py 100 500 --arquivo dados/rede.txt
```

Gerar rede desconectada:

```bash
python gerador_redes.py 100 200 --desconectada --arquivo dados/rede_desc.txt
```

Executar e salvar historico:

```bash
python main.py dados/rede.txt --historico saida/historico.txt
```

Executar sem gerar arquivo de historico (`--nologs` ou `--noarchive`):

```bash
python main.py dados/rede.txt --nologs
```

Consultar se dois municipios estao conectados:

```bash
python main.py dados/rede.txt --consultar 1 2
```
