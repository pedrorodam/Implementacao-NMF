#!/bin/bash
#SBATCH --job-name=LOO_Conv_Array
#SBATCH --array=0-999             # Cria 1000 jobs, com SLURM_ARRAY_TASK_ID de 0 a 999
#SBATCH --time=0-04:00:00         # Tempo de execução (Dias-HH:MM:SS) - Ajuste conforme a necessidade
#SBATCH --ntasks=1                # Número de tarefas (processos/núcleos) por array job
#SBATCH --mem=4G                  # Memória RAM a ser alocada por array job (ajuste conforme a necessidade)
#SBATCH --output=loo_convergencia_output_%A_%a.txt # %A é o Job ID, %a é o Array Task ID
#SBATCH --error=loo_convergencia_error_%A_%a.txt   # Garante nomes de arquivos de saída únicos

# Carrega o módulo Python (ajuste a versão se necessário)
# Consulte 'module avail' no Titânio para as versões disponíveis.
# Por exemplo, se tiver python/3.8
# module load python/3.8 

module purge
module load python/3.9.13-intel-2021.6.0-fm7yyiv

source ~/venvs/numpy_env/bin/activate

WRKDIR=/scratch/global/$USER/job_$SLURM_ARRAY_TASK_ID

mkdir -p $WRKDIR

cp $SLURM_SUBMIT_DIR/run_loo_convergencia_1000x.sh /$WRKDIR/
cp $SLURM_SUBMIT_DIR/DrugVirus.csv $WRKDIR/

cd $WRKDIR

python3 scriptpy_loo_convergencia.py

cp resultado_*.txt $SLURM_SUBMIT_DIR/

rm -rf $WRKDIR
