# PDPD — Implementação NMF

Implementação em Python de um sistema de recomendação baseado em NMF para predição de medicamentos contra doenças virais. Uso de **Pandas** e **NumPy** com **NMF** aplicado à associação droga–vírus (base DrugVirus).

## O que tem aqui

- **Algoritmos/** — Código NMF: matrizes de fases, validação LOO, critérios de parada e um notebook com NMF básico e plot da função de custo.
- **Dados/** — Entrada principal: `DrugVirus.csv`.
- **Simulacoes no Titanio/** — Scripts e resultados das rodadas no cluster (SLURM); o passo a passo está no [README da pasta](Simulacoes%20no%20Titanio/README.md).
- **docs/** — [ESTRUTURA.md](docs/ESTRUTURA.md) descreve as pastas e como tudo se encaixa.
- **Imagens/** — Figuras (função de custo, Recall, etc.).

## Como rodar

1. **Ambiente** — Python 3.9+ e `pip install -r requirements.txt`.
2. **Dados** — Os scripts esperam `DrugVirus.csv` (encoding Windows-1252). Deixe em **Dados/** ou ajuste o caminho no código.
3. **Algoritmos** — Rode os scripts em **Algoritmos/** a partir da raiz ou de um diretório onde o CSV esteja acessível.
4. **Cluster** — Detalhes em [Simulacoes no Titanio/README.md](Simulacoes%20no%20Titanio/README.md).

Para mais detalhes da organização do projeto, veja [docs/ESTRUTURA.md](docs/ESTRUTURA.md).
