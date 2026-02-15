# Estrutura do projeto

O projeto aplica **NMF** a dados de associação droga–vírus (DrugVirus): implementações em Python, experimentos no cluster Titânio e saídas em CSV.

## Pastas

```
Implementacao NMF/
├── README.md
├── requirements.txt
├── .gitignore
│
├── docs/
│   └── ESTRUTURA.md
│
├── Algoritmos/
│   ├── NMF Santos et al.py
│   ├── NMF com validação e ambos critérios de parada.py
│   └── nmf&plot.ipynb
│
├── Dados/
│   └── DrugVirus.csv
│
├── Simulacoes no Titanio/
│   ├── Scripts shell/          # .sh e .py dos jobs
│   ├── Resultados em CSV/
│   └── README.md
│
└── Imagens/
```

**Algoritmos/** — Scripts e notebook com NMF (matrizes de fases, LOO, critérios de parada, plot de custo).

**Dados/** — `DrugVirus.csv` (Windows-1252). Os scripts assumem esse arquivo no diretório de trabalho ou em caminho que você configurar; no cluster, os `.sh` copiam o CSV de `$SLURM_SUBMIT_DIR`.

**Simulacoes no Titanio/** — Jobs SLURM e Python, resultados em CSV. O ambiente virtual (`Ambiente python/numpy_env`) não é versionado; use o `requirements.txt` na raiz para recriar.

**Imagens/** — Gráficos dos resultados obtidos, demonstrando compação de critérios de parada e decaimento da função de custo.

## Ambiente

`requirements.txt` na raiz: numpy, pandas, matplotlib. Ative um venv e rode `pip install -r requirements.txt`.

## Dica

O script `NMF Santos et al.py` usa o nome `DrugVirus (1).csv`. Para padronizar, use `DrugVirus.csv` e ajuste essa linha no código se precisar.
