# -*- coding: utf-8 -*-
import os
import numpy as np
import pandas as pd

# Parametros do experimento
max_iter = 200 # Numero maximo de iteracoes
tol = 1e-5     # Tolerancia para o criterio de convergencia
k = 5          # dimensao latente
alfas = {"A": 1, "B": 0.16, "C": 0.27, "D": 0.71, "E": 0.01}
alfa_Z = 2

# Usa SLURM_ARRAY_TASK_ID para seed e nome de saida
# Se nao estiver em um ambiente SLURM, id_execucao sera 0
id_execucao = int(os.environ.get("SLURM_ARRAY_TASK_ID", 0))
np.random.seed(id_execucao)

# Carrega dados
dados = pd.read_csv("DrugVirus.csv", encoding="Windows-1252")
lista_drogas = sorted(list(set(dados["Drug"]))) # Ordena para garantir ordem consistente
lista_virus = sorted(list(set(dados["Virus"])))   # Ordena para garantir ordem consistente
num_drogas, num_virus = len(lista_drogas), len(lista_virus)
id_drogas = {droga: i for i, droga in enumerate(lista_drogas)}
id_virus  = {virus:  i for i, virus  in enumerate(lista_virus)}

# Monta matrizes de fases e interacoes
dicionario_fases = {
    "A": ["Phase IV", "Approved"],
    "D": ["Phase III"],
    "C": ["Phase II"],
    "B": ["Phase I"],
    "E": ["Cell lines", "Primary cells/organoids", "Animal model"]
}
fases = ["A", "D", "C", "B", "E"]

M_fases = {fase: np.zeros((num_drogas, num_virus)) for fase in fases}
M_interacoes = np.zeros((num_drogas, num_virus))

for i in range(len(dados)):
    droga = dados["Drug"][i]
    virus = dados["Virus"][i]
    achou_fase = False
    for fase_key, fases_valida in dicionario_fases.items():
        if dados["Phase"][i] in fases_valida:
            M_fases[fase_key][id_drogas[droga], id_virus[virus]] = 1
            achou_fase = True
            break
    if not achou_fase:
        print(f"Aviso: Fase '{dados['Phase'][i]}' para {droga}-{virus} nao encontrada nas fases predefinidas.")
    M_interacoes[id_drogas[droga], id_virus[virus]] = 1


# --- Funcao para calcular o erro (Funcao de Custo) ---
# Esta funcao calcula o erro de reconstrucao e os termos de regularizacao
def calcular_erro(M_treino_calc, P_calc, Q_calc, M_fases_calc, alfas_calc, alfa_Z_calc):
    cost_value = 0.0
    M_predicao_calc = np.dot(P_calc, Q_calc)

    # Termos de erro de reconstrucao ponderados pelas fases (conforme original scriptpy_funcao_custo.py)
    for fase_key in fases:
        if fase_key in M_fases_calc and isinstance(M_fases_calc[fase_key], np.ndarray):
            cost_value += alfas_calc[fase_key] * np.sum((M_fases_calc[fase_key] * (M_treino_calc - M_predicao_calc))**2)

    # Termos de regularizacao de P e Q (conforme original scriptpy_funcao_custo.py)
    cost_value += alfa_Z_calc * (np.sum(P_calc**2) + np.sum(Q_calc**2))
    
    return 0.5 * cost_value


# --- Funcao para atualizar P e Q (retorna P, Q e iteracoes de convergencia) ---
def atualizar_PQ(P, Q, M_fases_arg, M_treino_arg, alfas_arg, alfa_Z_arg, max_iter_arg, tol_arg):
    P_atual = P.copy()
    Q_atual = Q.copy()

    erro_anterior = calcular_erro(M_treino_arg, P_atual, Q_atual, M_fases_arg, alfas_arg, alfa_Z_arg)

    for iter_count in range(max_iter_arg):
        produto_PQ = np.dot(P_atual, Q_atual)

        # Atualizacao P (conforme original scriptpy_funcao_custo.py)
        num_P = np.zeros_like(P_atual)
        den_P = np.zeros_like(P_atual)
        
        for fase_key in fases:
            if fase_key in alfas_arg and isinstance(M_fases_arg[fase_key], np.ndarray):
                num_P += alfas_arg[fase_key] * (M_fases_arg[fase_key] * M_treino_arg) @ Q_atual.T
                den_P += alfas_arg[fase_key] * (M_fases_arg[fase_key] * produto_PQ) @ Q_atual.T
        
        den_P += alfa_Z_arg * P_atual 
        P_atual *= num_P / (den_P + 1e-9)

        # Atualizacao Q (conforme original scriptpy_funcao_custo.py)
        num_Q = np.zeros_like(Q_atual)
        den_Q = np.zeros_like(Q_atual)
        
        for fase_key in fases:
            if fase_key in alfas_arg and isinstance(M_fases_arg[fase_key], np.ndarray):
                num_Q += alfas_arg[fase_key] * (P_atual.T @ (M_fases_arg[fase_key] * M_treino_arg))
                den_Q += alfas_arg[fase_key] * (P_atual.T @ (M_fases_arg[fase_key] * produto_PQ))
        
        den_Q += alfa_Z_arg * Q_atual
        Q_atual *= num_Q / (den_Q + 1e-9)

        custo_atual = calcular_erro(M_treino_arg, P_atual, Q_atual, M_fases_arg, alfas_arg, alfa_Z_arg)

        # Criterio de convergencia
        if abs(erro_anterior - custo_atual) / abs(erro_anterior) < tol_arg:
            print(f"  Convergencia atingida na iteracao {iter_count + 1}.")
            return P_atual, Q_atual, iter_count + 1
        erro_anterior = custo_atual
    
    print(f"  Maximo de iteracoes ({max_iter_arg}) atingido sem convergencia.")
    return P_atual, Q_atual, max_iter_arg


# --- Inicio da Execucao do Treinamento ---
print(f"[Execucao {id_execucao}] Iniciando treinamento no conjunto de dados completo...")

# Inicializa P e Q uma unica vez para esta execucao
np.random.seed(id_execucao)
P0 = np.random.rand(num_drogas, k) * 0.0009
Q0 = np.random.rand(k, num_virus) * 0.0009

# Treina o modelo no conjunto de dados completo
# M_interacoes é o conjunto de treino completo aqui
P_final, Q_final, iters_converged = atualizar_PQ(P0, Q0, M_fases, M_interacoes, alfas, alfa_Z, max_iter, tol)

print(f"[Execucao {id_execucao}] Treinamento concluido. A otimizacao levou {iters_converged} iteracoes.")

# --- BLOCO DE SAIDA: Salvar apenas o valor da Funcao de Custo Final ---
final_cost_value = calcular_erro(M_interacoes, P_final, Q_final, M_fases, alfas, alfa_Z)

# Define o nome do arquivo de saida com base no ID da execucao SLURM
output_cost_filename = f"funcao_custo_resultado_run_{id_execucao}.txt"
with open(output_cost_filename, "w") as f:
    f.write(f"Execucao: {id_execucao}\n")
    f.write(f"Custo Final: {final_cost_value:.8f}\n")
    f.write(f"Iteracoes Realizadas: {iters_converged}\n")
    f.write(f"Max Iter Configurado: {max_iter}\n")
    f.write(f"Tolerancia Configurada: {tol}\n")

print(f"[Execucao {id_execucao}] Valor da funcao de custo final salvo em {output_cost_filename}")
print(f"[Execucao {id_execucao}] Custo Final = {final_cost_value:.8f}") # Imprime tambem no log do SLURM

# As linhas para salvar o DataFrame de sumario e a matriz de predicoes em Excel foram removidas.