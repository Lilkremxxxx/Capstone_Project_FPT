#!/bin/sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=~/miniconda3/envs/capstone/bin/python
$PY neural2.py --fold Fval F2023 F2024 --encoder groups_only gru itransformer --head cls
$PY neural2.py --fold F2023 F2024 Fval --encoder groups_only --head cls --variant no_macro
