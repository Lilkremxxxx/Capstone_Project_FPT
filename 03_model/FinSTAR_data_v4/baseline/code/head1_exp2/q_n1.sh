#!/bin/sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=~/miniconda3/envs/capstone/bin/python
$PY neural2.py --fold Fval --encoder groups_only gru itransformer --head rawreg cls_heavy
