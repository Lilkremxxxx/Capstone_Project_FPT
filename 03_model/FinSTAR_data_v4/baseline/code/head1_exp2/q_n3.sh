#!/bin/sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
~/miniconda3/envs/capstone/bin/python neural2.py --fold F2023 F2024 --encoder gru --head cls_heavy
