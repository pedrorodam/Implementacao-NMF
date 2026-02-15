# Simulações no cluster Titânio

Esta pasta contém os **scripts** e **resultados** das simulações NMF executadas no cluster Titânio (gerenciamento de jobs com **SLURM**).

## Estrutura

- **Scripts shell/** — Scripts Bash (SLURM) e Python dos experimentos.
- **Resultados em CSV/** — Saídas (Recall, função de custo, etc.) em CSV.
- **Ambiente python/** — Pasta do ambiente virtual (`numpy_env`). **Não é versionada**; use o `requirements.txt` na raiz do projeto para recriar o ambiente.

## Pré-requisitos no cluster

1. Módulo Python (ex.: `python/3.9.13-intel-2021.6.0-fm7yyiv`).
2. Ambiente virtual com numpy, pandas (e matplotlib se necessário). Exemplo:
   - `python -m venv ~/venvs/numpy_env`
   - `source ~/venvs/numpy_env/bin/activate`
   - `pip install -r requirements.txt` (a partir da raiz do projeto).
3. Arquivo **DrugVirus.csv** no mesmo diretório dos scripts ao submeter o job (os scripts copiam esse arquivo de `$SLURM_SUBMIT_DIR`).

## Como submeter

1. Coloque os arquivos `.sh` e `.py` de **Scripts shell/** no diretório de submissão.
2. Copie **DrugVirus.csv** (de **Dados/**) para esse mesmo diretório, ou ajuste os scripts para o caminho correto.
3. Submeta, por exemplo:  
   `sbatch run_loo_maxiter_1000x.sh`  
   (ou o script correspondente ao experimento desejado).

## Scripts principais

| Script | Descrição |
|--------|-----------|
| `run_loo_maxiter_1000x.sh` | LOO com critério de parada por número máximo de iterações (1000 réplicas). |
| `run_loo_convergencia_1000x.sh` | LOO com critério de parada por convergência. |
| `run_funcao_custo_1000x.sh` | Experimento da função de custo. |
| `run_array.sh` | Configuração de array jobs. |
| `scriptpy_loo_maxiter.py` / `scriptpy_loo_convergencia.py` / `scriptpy_função_custo.py` | Scripts Python executados pelos jobs. |

## Resultados

Os CSVs em **Resultados em CSV/** correspondem às saídas desses experimentos (Recall por critério, função de custo, etc.). Use-os para análises e para documentar metodologia e resultados no **docs/** do projeto.
