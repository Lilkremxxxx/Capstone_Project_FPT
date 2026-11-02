#!/bin/sh
PY=~/miniconda3/envs/capstone/bin/python
$PY lgbm2.py --fold Fval --head cls rawreg_l2 rawreg_huber
$PY lgbm2.py --fold F2023 F2024 --head cls
$PY lgbm2.py --fold F2023 F2024 Fval --head cls --variant no_macro
