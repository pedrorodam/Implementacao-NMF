#!/bin/bash
#SBATCH --job-name=Custo_Output_Array
#SBATCH --array=0-999             # Cria 1000 jobs, com SLURM_ARRAY_TASK_ID de 0 a 999
#SBATCH --time=0-01:00:00         # Tempo de execução (Dias-HH:MM:SS) - Ajuste se necessário
#SBATCH --ntasks=1                # Número de tarefas (processos/núcleos) por array job
#SBATCH --mem=2G                  # Memória RAM a ser alocada por array job (ajuste se necessário)
#SBATCH --output=custo_output_log_%A_%a.txt # Saída de log padrão do SLURM (para prints do Python)
#SBATCH --error=custo_error_log_%A_%a.txt   # Erros padrão do SLURM

# Carrega o módulo Python (ajuste a versão se necessário)
# Exemplo: module load python/3.8

module purge
module load python/3.9.13-intel-2021.6.0-fm7yyiv

source ~/venvs/numpy_env/bin/activate

WRKDIR=/scratch/global/$USER/job_$SLURM_ARRAY_TASK_ID

mkdir -p $WRKDIR

cp $SLURM_SUBMIT_DIR/run_funcao_custo_1000x.sh /$WRKDIR/
cp $SLURM_SUBMIT_DIR/DrugVirus.csv $WRKDIR/

cd $WRKDIR

python3 scriptpy_função_custo.py

cp resultado_*.txt $SLURM_SUBMIT_DIR/

rm -rf $WRKDIR
