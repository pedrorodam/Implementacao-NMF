# -*- coding: utf-8 -*-
import os
import numpy as np
import pandas as pd

# parametros do experimento
K_values = [1, 5, 10, 15, 20, 25, 30]
max_iter = 200 # Numero maximo de iteracoes
tol = 1e-5     # Tolerancia para o criterio de convergencia (IGNORADA neste caso)
k = 5          # dimensao latente
alfas = {"A": 1, "B": 0.16, "C": 0.27, "D": 0.71, "E": 0.01}
alfa_Z = 2

# usa SLURM_ARRAY_TASK_ID para seed e nome de saida
id_execucao = int(os.environ.get("SLURM_ARRAY_TASK_ID", 0))
np.random.seed(id_execucao)

# carrega dados
dados = pd.read_csv("DrugVirus.csv", encoding="Windows-1252")
lista_drogas = list(set(dados["Drug"]))
lista_virus = list(set(dados["Virus"]))
num_drogas, num_virus = len(lista_drogas), len(lista_virus)
id_drogas = {droga: i for i, droga in enumerate(lista_drogas)}
id_virus  = {virus:  i for i, virus  in enumerate(lista_virus)}

# monta matrizes de fases e interacoes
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

for idx in range(len(dados)):
    droga = dados["Drug"][idx]
    virus = dados["Virus"][idx]
    i = id_drogas[droga]
    j = id_virus[virus]
    achou = False
    for fase in fases:
        for col in dicionario_fases[fase]:
            if dados[col][idx] == "*":
                M_interacoes[i, j] = 1
                if not achou:
                    M_fases[fase][i, j] = 1
                    achou = True

# funcao de atualizacao P, Q (Conforme o exemplo fornecido pelo usuario)
def atualizar_PQ(P, Q, M_fases_atual, M_interacoes_atual, alfas, alfa_Z, max_iter_arg, tol_arg):
    custo_anterior = None
    for it in range(max_iter_arg):
        produto_PQ = P.dot(Q)

        # update P
        num_P = (M_fases_atual["A"] * M_interacoes_atual) @ Q.T
        den_P = (M_fases_atual["A"] * produto_PQ) @ Q.T
        for fase in ["B","C","D","E"]:
            num_P += alfas[fase] * (M_fases_atual[fase] * M_interacoes_atual) @ Q.T
            den_P += alfas[fase] * (M_fases_atual[fase] * produto_PQ) @ Q.T
        den_P += alfa_Z * (M_fases_atual["E"] * produto_PQ) @ Q.T
        P *= num_P / (den_P + 1e-9)

        # update Q
        num_Q = P.T @ (M_fases_atual["A"] * M_interacoes_atual)
        den_Q = P.T @ (M_fases_atual["A"] * produto_PQ)
        for fase in ["B","C","D","E"]:
            num_Q += alfas[fase] * (P.T @ (M_fases_atual[fase] * M_interacoes_atual))
            den_Q += alfas[fase] * (P.T @ (M_fases_atual[fase] * produto_PQ))
        den_Q += alfa_Z * (P.T @ (M_fases_atual["E"] * produto_PQ))
        Q *= num_Q / (den_Q + 1e-9)

        # custo e criterio de parada. ADAPTACAO: IGNORA TOLERANCIA se tol_arg == 0
        custo = 0.5 * np.sum((M_fases_atual["A"] * (M_interacoes_atual - P.dot(Q)))**2)
        if custo_anterior is not None and abs(custo_anterior - custo)/abs(custo_anterior) < tol_arg and tol_arg > 0:
            break # So para por tolerancia se tol_arg for > 0
        custo_anterior = custo

    return P, Q

# container de resultados
resultados_recall = []

print(f"[Execucao {id_execucao}] Iniciando validacao LOO para Ks={K_values} (Modo: Max Iter)")

# validacao Leave-One-Out para cada K
for K_avaliacao in K_values:
    total_acertos = 0
    total_assoc = 0

    for i in range(num_drogas):
        for j in range(num_virus):
            if M_fases["A"][i, j] == 1:
                # remove interacao
                M_treino = M_interacoes.copy()
                M_treino[i, j] = 0
                M_fases_treino = {fase: M_fases[fase].copy() for fase in fases}
                M_fases_treino["A"][i, j] = 0

                # inicializa P e Q
                np.random.seed(0) # Semente fixa para cada LOO-fold, conforme o exemplo
                P0 = np.random.rand(num_drogas, k) * 0.0009
                Q0 = np.random.rand(k, num_virus) * 0.0009

                # treina modelo sem o exemplo (i,j)
                # Passa max_iter e tol do script principal para a funcao atualizar_PQ
                P_t, Q_t = atualizar_PQ(P0, Q0, M_fases_treino, M_treino, alfas, alfa_Z, max_iter, tol)

                # predicao e top-K
                scores = P_t.dot(Q_t)
                num_top_k_to_select = min(K_avaliacao, num_drogas) # Garante que K nao excede o numero de drogas
                top_k = np.argsort(scores[:, j])[-num_top_k_to_select:]
                if i in top_k:
                    total_acertos += 1
                total_assoc += 1

    recall_k = total_acertos / total_assoc if total_assoc > 0 else 0.0
    resultados_recall.append((K_avaliacao, recall_k))
    print(f"[Exec {id_execucao}] Recall@{K_avaliacao} = {recall_k:.4f}")

# grava resultados
output_filename = f"recall_maxiter_resultado_{id_execucao}.txt"
with open(output_filename, "w") as f:
    f.write(f"Execucao {id_execucao}\n")
    f.write(f"Modo: Maximo de Iteracoes ({max_iter}), Tolerancia Ignorada ({tol})\n")
    for K_val, rec in resultados_recall:
        f.write(f"Recall@{K_val}: {rec:.4f}\n")

print(f"[Execucao {id_execucao}] Resultados salvos em {output_filename}")