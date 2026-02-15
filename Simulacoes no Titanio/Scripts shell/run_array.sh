#!/bin/bash
#SBATCH --job-name=simulacaoNMF_paralell
#SBATCH --output=saida_%A_%a.out
#SBATCH --error=erro_%A_%a.err
#SBATCH --array=0-999
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=01:00:00
#SBATCH --mem=2G
#SBATCH --partition=medium

module purge
module load python/3.9.13-intel-2021.6.0-fm7yyiv

source ~/venvs/numpy_env/bin/activate

WRKDIR=/scratch/global/$USER/job_$SLURM_ARRAY_TASK_ID

mkdir -p $WRKDIR

cp $SLURM_SUBMIT_DIR/ScriptPY_LOO_paralelo.py /$WRKDIR/
cp $SLURM_SUBMIT_DIR/DrugVirus.csv $WRKDIR/

cd $WRKDIR

python3 ScriptPY_LOO_paralelo.py

cp resultado_*.txt $SLURM_SUBMIT_DIR/

rm -rf $WRKDIR
