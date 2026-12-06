# Head 1 v4_1: model chuỗi thời gian so với LightGBM cùng đầu vào

AUC UP/DOWN trên dòng chấm của từng fold (trung bình các seed). Fold = 2023 / 2024 / val, chọn epoch trên inner.

|                                          |   F2023 |   F2024 |   Fval |   mean3 |
|:-----------------------------------------|--------:|--------:|-------:|--------:|
| ('gru', 'cls', 'orig')                   |   0.567 |   0.523 |  0.546 |   0.545 |
| ('patchtst', 'cls', 'orig')              |   0.568 |   0.517 |  0.547 |   0.544 |
| ('patchtst', 'cls_heavy', 'orig')        |   0.553 |   0.526 |  0.553 |   0.544 |
| ('groups_only', 'cls_heavy', 'orig')     |   0.56  |   0.514 |  0.554 |   0.543 |
| ('gru', 'cls_heavy', 'orig')             |   0.547 |   0.522 |  0.552 |   0.54  |
| ('lstm', 'cls_heavy', 'orig')            |   0.565 |   0.514 |  0.539 |   0.539 |
| ('gru', 'cls', 'ob_lag1')                |   0.558 |   0.513 |  0.539 |   0.537 |
| ('groups_only', 'cls', 'orig')           |   0.561 |   0.515 |  0.536 |   0.537 |
| ('lstm', 'cls', 'orig')                  |   0.555 |   0.512 |  0.544 |   0.537 |
| ('groups_only', 'cls_heavy', 'ob_lag1')  |   0.556 |   0.505 |  0.549 |   0.537 |
| ('lstm', 'cls_heavy', 'ob_lag1')         |   0.562 |   0.508 |  0.539 |   0.536 |
| ('itransformer', 'cls', 'orig')          |   0.558 |   0.505 |  0.546 |   0.536 |
| ('groups_only', 'cls', 'ob_lag1')        |   0.559 |   0.508 |  0.537 |   0.535 |
| ('patchtst', 'cls_heavy', 'ob_lag1')     |   0.544 |   0.51  |  0.548 |   0.534 |
| ('patchtst', 'cls', 'ob_lag1')           |   0.545 |   0.509 |  0.544 |   0.533 |
| ('lstm', 'cls', 'ob_lag1')               |   0.551 |   0.508 |  0.532 |   0.53  |
| ('itransformer', 'cls_heavy', 'orig')    |   0.545 |   0.506 |  0.539 |   0.53  |
| ('gru', 'cls_heavy', 'ob_lag1')          |   0.537 |   0.509 |  0.543 |   0.53  |
| ('itransformer', 'cls_heavy', 'ob_lag1') |   0.532 |   0.497 |  0.54  |   0.523 |
| ('itransformer', 'cls', 'ob_lag1')       |   0.537 |   0.508 |  0.52  |   0.522 |
| ('lstm', 'cls_heavy', 'no_ob')           |   0.532 |   0.508 |  0.525 |   0.522 |
| ('tcn', 'cls_heavy', 'orig')             |   0.532 |   0.509 |  0.522 |   0.521 |
| ('gru', 'cls_heavy', 'no_ob')            |   0.531 |   0.506 |  0.52  |   0.519 |
| ('tcn', 'cls', 'orig')                   |   0.541 |   0.501 |  0.516 |   0.519 |
| ('patchtst', 'cls', 'no_ob')             |   0.545 |   0.499 |  0.505 |   0.516 |
| ('patchtst', 'cls_heavy', 'no_ob')       |   0.509 |   0.507 |  0.526 |   0.514 |
| ('itransformer', 'cls_heavy', 'no_ob')   |   0.525 |   0.5   |  0.515 |   0.513 |
| ('lstm', 'cls', 'no_ob')                 |   0.522 |   0.504 |  0.513 |   0.513 |
| ('tcn', 'cls_heavy', 'ob_lag1')          |   0.528 |   0.495 |  0.513 |   0.512 |
| ('gru', 'cls', 'no_ob')                  |   0.528 |   0.506 |  0.503 |   0.512 |
| ('tcn', 'cls', 'ob_lag1')                |   0.527 |   0.491 |  0.512 |   0.51  |
| ('groups_only', 'cls_heavy', 'no_ob')    |   0.504 |   0.504 |  0.519 |   0.509 |
| ('itransformer', 'cls', 'no_ob')         |   0.514 |   0.498 |  0.511 |   0.508 |
| ('groups_only', 'cls', 'no_ob')          |   0.505 |   0.5   |  0.512 |   0.506 |
| ('tcn', 'cls', 'no_ob')                  |   0.542 |   0.483 |  0.488 |   0.504 |
| ('tcn', 'cls_heavy', 'no_ob')            |   0.53  |   0.489 |  0.491 |   0.503 |

## So cặp (xác suất trung bình các seed) với LightGBM cùng biến thể

`win` / `lose`: khoảng tin cậy 95% của ΔAUC nằm hẳn trên / dưới 0.

| encoder      | head      | variant   | fold   |   seeds |   auc_ens |   auc_lgbm | d_auc                   | win   | lose   |
|:-------------|:----------|:----------|:-------|--------:|----------:|-----------:|:------------------------|:------|:-------|
| groups_only  | cls       | no_ob     | F2023  |       3 |     0.486 |      0.581 | -0.095 [-0.135; -0.055] | False | True   |
| groups_only  | cls       | no_ob     | F2024  |       3 |     0.497 |      0.515 | -0.018 [-0.038; +0.005] | False | False  |
| groups_only  | cls       | no_ob     | Fval   |       3 |     0.513 |      0.497 | +0.016 [-0.045; +0.080] | False | False  |
| groups_only  | cls       | ob_lag1   | F2023  |       3 |     0.562 |      0.579 | -0.017 [-0.042; +0.008] | False | False  |
| groups_only  | cls       | ob_lag1   | F2024  |       3 |     0.51  |      0.523 | -0.013 [-0.037; +0.010] | False | False  |
| groups_only  | cls       | ob_lag1   | Fval   |       3 |     0.546 |      0.5   | +0.046 [-0.013; +0.106] | False | False  |
| groups_only  | cls       | orig      | F2023  |       3 |     0.565 |      0.58  | -0.015 [-0.040; +0.010] | False | False  |
| groups_only  | cls       | orig      | F2024  |       3 |     0.517 |      0.533 | -0.017 [-0.038; +0.003] | False | False  |
| groups_only  | cls       | orig      | Fval   |       3 |     0.544 |      0.502 | +0.042 [-0.014; +0.100] | False | False  |
| groups_only  | cls_heavy | no_ob     | F2023  |       3 |     0.483 |      0.581 | -0.097 [-0.134; -0.061] | False | True   |
| groups_only  | cls_heavy | no_ob     | F2024  |       3 |     0.506 |      0.515 | -0.009 [-0.037; +0.022] | False | False  |
| groups_only  | cls_heavy | no_ob     | Fval   |       3 |     0.523 |      0.497 | +0.026 [-0.033; +0.091] | False | False  |
| groups_only  | cls_heavy | ob_lag1   | F2023  |       3 |     0.563 |      0.579 | -0.016 [-0.043; +0.011] | False | False  |
| groups_only  | cls_heavy | ob_lag1   | F2024  |       3 |     0.505 |      0.523 | -0.018 [-0.042; +0.005] | False | False  |
| groups_only  | cls_heavy | ob_lag1   | Fval   |       3 |     0.554 |      0.5   | +0.054 [-0.003; +0.117] | False | False  |
| groups_only  | cls_heavy | orig      | F2023  |       3 |     0.568 |      0.58  | -0.012 [-0.038; +0.013] | False | False  |
| groups_only  | cls_heavy | orig      | F2024  |       3 |     0.513 |      0.533 | -0.020 [-0.043; +0.001] | False | False  |
| groups_only  | cls_heavy | orig      | Fval   |       3 |     0.557 |      0.502 | +0.055 [-0.006; +0.120] | False | False  |
| gru          | cls       | no_ob     | F2023  |       3 |     0.523 |      0.581 | -0.058 [-0.085; -0.031] | False | True   |
| gru          | cls       | no_ob     | F2024  |       3 |     0.504 |      0.515 | -0.011 [-0.034; +0.013] | False | False  |
| gru          | cls       | no_ob     | Fval   |       3 |     0.498 |      0.497 | +0.002 [-0.054; +0.063] | False | False  |
| gru          | cls       | ob_lag1   | F2023  |       3 |     0.56  |      0.579 | -0.019 [-0.045; +0.007] | False | False  |
| gru          | cls       | ob_lag1   | F2024  |       3 |     0.511 |      0.523 | -0.012 [-0.034; +0.011] | False | False  |
| gru          | cls       | ob_lag1   | Fval   |       3 |     0.544 |      0.5   | +0.044 [-0.016; +0.106] | False | False  |
| gru          | cls       | orig      | F2023  |       3 |     0.569 |      0.58  | -0.011 [-0.036; +0.014] | False | False  |
| gru          | cls       | orig      | F2024  |       3 |     0.525 |      0.533 | -0.008 [-0.033; +0.014] | False | False  |
| gru          | cls       | orig      | Fval   |       3 |     0.549 |      0.502 | +0.048 [-0.016; +0.114] | False | False  |
| gru          | cls_heavy | no_ob     | F2023  |       3 |     0.517 |      0.581 | -0.063 [-0.093; -0.032] | False | True   |
| gru          | cls_heavy | no_ob     | F2024  |       3 |     0.509 |      0.515 | -0.006 [-0.036; +0.027] | False | False  |
| gru          | cls_heavy | no_ob     | Fval   |       3 |     0.524 |      0.497 | +0.027 [-0.028; +0.084] | False | False  |
| gru          | cls_heavy | ob_lag1   | F2023  |       3 |     0.524 |      0.579 | -0.056 [-0.084; -0.028] | False | True   |
| gru          | cls_heavy | ob_lag1   | F2024  |       3 |     0.513 |      0.523 | -0.010 [-0.034; +0.012] | False | False  |
| gru          | cls_heavy | ob_lag1   | Fval   |       3 |     0.548 |      0.5   | +0.048 [-0.008; +0.105] | False | False  |
| gru          | cls_heavy | orig      | F2023  |       3 |     0.539 |      0.58  | -0.041 [-0.068; -0.014] | False | True   |
| gru          | cls_heavy | orig      | F2024  |       3 |     0.524 |      0.533 | -0.009 [-0.032; +0.012] | False | False  |
| gru          | cls_heavy | orig      | Fval   |       3 |     0.556 |      0.502 | +0.054 [-0.007; +0.115] | False | False  |
| itransformer | cls       | no_ob     | F2023  |       3 |     0.5   |      0.581 | -0.081 [-0.111; -0.052] | False | True   |
| itransformer | cls       | no_ob     | F2024  |       3 |     0.494 |      0.515 | -0.021 [-0.050; +0.008] | False | False  |
| itransformer | cls       | no_ob     | Fval   |       3 |     0.511 |      0.497 | +0.015 [-0.038; +0.073] | False | False  |
| itransformer | cls       | ob_lag1   | F2023  |       3 |     0.542 |      0.579 | -0.037 [-0.061; -0.012] | False | True   |
| itransformer | cls       | ob_lag1   | F2024  |       3 |     0.509 |      0.523 | -0.014 [-0.042; +0.014] | False | False  |
| itransformer | cls       | ob_lag1   | Fval   |       3 |     0.523 |      0.5   | +0.023 [-0.021; +0.065] | False | False  |
| itransformer | cls       | orig      | F2023  |       3 |     0.561 |      0.58  | -0.019 [-0.040; +0.003] | False | False  |
| itransformer | cls       | orig      | F2024  |       3 |     0.506 |      0.533 | -0.027 [-0.050; -0.003] | False | True   |
| itransformer | cls       | orig      | Fval   |       3 |     0.56  |      0.502 | +0.058 [+0.018; +0.096] | True  | False  |
| itransformer | cls_heavy | no_ob     | F2023  |       3 |     0.526 |      0.581 | -0.054 [-0.075; -0.031] | False | True   |
| itransformer | cls_heavy | no_ob     | F2024  |       3 |     0.501 |      0.515 | -0.014 [-0.040; +0.015] | False | False  |
| itransformer | cls_heavy | no_ob     | Fval   |       3 |     0.517 |      0.497 | +0.020 [-0.032; +0.075] | False | False  |
| itransformer | cls_heavy | ob_lag1   | F2023  |       3 |     0.537 |      0.579 | -0.043 [-0.072; -0.012] | False | True   |
| itransformer | cls_heavy | ob_lag1   | F2024  |       3 |     0.503 |      0.523 | -0.020 [-0.046; +0.004] | False | False  |
| itransformer | cls_heavy | ob_lag1   | Fval   |       3 |     0.546 |      0.5   | +0.046 [+0.001; +0.093] | True  | False  |
| itransformer | cls_heavy | orig      | F2023  |       3 |     0.557 |      0.58  | -0.023 [-0.045; -0.002] | False | True   |
| itransformer | cls_heavy | orig      | F2024  |       3 |     0.506 |      0.533 | -0.027 [-0.051; -0.003] | False | True   |
| itransformer | cls_heavy | orig      | Fval   |       3 |     0.549 |      0.502 | +0.047 [+0.001; +0.089] | True  | False  |
| lstm         | cls       | no_ob     | F2023  |       3 |     0.493 |      0.581 | -0.087 [-0.123; -0.051] | False | True   |
| lstm         | cls       | no_ob     | F2024  |       3 |     0.504 |      0.515 | -0.011 [-0.034; +0.012] | False | False  |
| lstm         | cls       | no_ob     | Fval   |       3 |     0.514 |      0.497 | +0.018 [-0.039; +0.078] | False | False  |
| lstm         | cls       | ob_lag1   | F2023  |       3 |     0.555 |      0.579 | -0.025 [-0.050; +0.000] | False | False  |
| lstm         | cls       | ob_lag1   | F2024  |       3 |     0.51  |      0.523 | -0.013 [-0.037; +0.008] | False | False  |
| lstm         | cls       | ob_lag1   | Fval   |       3 |     0.535 |      0.5   | +0.035 [-0.013; +0.087] | False | False  |
| lstm         | cls       | orig      | F2023  |       3 |     0.559 |      0.58  | -0.021 [-0.046; +0.004] | False | False  |
| lstm         | cls       | orig      | F2024  |       3 |     0.514 |      0.533 | -0.019 [-0.041; +0.002] | False | False  |
| lstm         | cls       | orig      | Fval   |       3 |     0.552 |      0.502 | +0.050 [+0.005; +0.095] | True  | False  |
| lstm         | cls_heavy | no_ob     | F2023  |       3 |     0.517 |      0.581 | -0.064 [-0.096; -0.030] | False | True   |
| lstm         | cls_heavy | no_ob     | F2024  |       3 |     0.51  |      0.515 | -0.006 [-0.036; +0.026] | False | False  |
| lstm         | cls_heavy | no_ob     | Fval   |       3 |     0.531 |      0.497 | +0.034 [-0.021; +0.094] | False | False  |
| lstm         | cls_heavy | ob_lag1   | F2023  |       3 |     0.566 |      0.579 | -0.014 [-0.038; +0.011] | False | False  |
| lstm         | cls_heavy | ob_lag1   | F2024  |       3 |     0.508 |      0.523 | -0.016 [-0.040; +0.006] | False | False  |
| lstm         | cls_heavy | ob_lag1   | Fval   |       3 |     0.541 |      0.5   | +0.041 [-0.013; +0.099] | False | False  |
| lstm         | cls_heavy | orig      | F2023  |       3 |     0.57  |      0.58  | -0.011 [-0.035; +0.014] | False | False  |
| lstm         | cls_heavy | orig      | F2024  |       3 |     0.513 |      0.533 | -0.020 [-0.043; +0.000] | False | False  |
| lstm         | cls_heavy | orig      | Fval   |       3 |     0.543 |      0.502 | +0.041 [-0.017; +0.104] | False | False  |
| patchtst     | cls       | no_ob     | F2023  |       3 |     0.549 |      0.581 | -0.032 [-0.057; -0.007] | False | True   |
| patchtst     | cls       | no_ob     | F2024  |       3 |     0.497 |      0.515 | -0.018 [-0.038; +0.004] | False | False  |
| patchtst     | cls       | no_ob     | Fval   |       3 |     0.505 |      0.497 | +0.008 [-0.046; +0.069] | False | False  |
| patchtst     | cls       | ob_lag1   | F2023  |       3 |     0.54  |      0.579 | -0.040 [-0.065; -0.013] | False | True   |
| patchtst     | cls       | ob_lag1   | F2024  |       3 |     0.511 |      0.523 | -0.013 [-0.035; +0.009] | False | False  |
| patchtst     | cls       | ob_lag1   | Fval   |       3 |     0.55  |      0.5   | +0.050 [-0.002; +0.103] | False | False  |
| patchtst     | cls       | orig      | F2023  |       3 |     0.571 |      0.58  | -0.009 [-0.035; +0.016] | False | False  |
| patchtst     | cls       | orig      | F2024  |       3 |     0.519 |      0.533 | -0.014 [-0.036; +0.006] | False | False  |
| patchtst     | cls       | orig      | Fval   |       3 |     0.552 |      0.502 | +0.050 [-0.001; +0.105] | False | False  |
| patchtst     | cls_heavy | no_ob     | F2023  |       3 |     0.493 |      0.581 | -0.088 [-0.125; -0.050] | False | True   |
| patchtst     | cls_heavy | no_ob     | F2024  |       3 |     0.509 |      0.515 | -0.006 [-0.034; +0.024] | False | False  |
| patchtst     | cls_heavy | no_ob     | Fval   |       3 |     0.53  |      0.497 | +0.033 [-0.022; +0.092] | False | False  |
| patchtst     | cls_heavy | ob_lag1   | F2023  |       3 |     0.544 |      0.579 | -0.035 [-0.061; -0.010] | False | True   |
| patchtst     | cls_heavy | ob_lag1   | F2024  |       3 |     0.516 |      0.523 | -0.007 [-0.037; +0.023] | False | False  |
| patchtst     | cls_heavy | ob_lag1   | Fval   |       3 |     0.555 |      0.5   | +0.055 [-0.000; +0.112] | False | False  |
| patchtst     | cls_heavy | orig      | F2023  |       3 |     0.556 |      0.58  | -0.024 [-0.049; +0.002] | False | False  |
| patchtst     | cls_heavy | orig      | F2024  |       3 |     0.532 |      0.533 | -0.001 [-0.027; +0.026] | False | False  |
| patchtst     | cls_heavy | orig      | Fval   |       3 |     0.562 |      0.502 | +0.060 [+0.004; +0.116] | True  | False  |
| tcn          | cls       | no_ob     | F2023  |       3 |     0.541 |      0.581 | -0.039 [-0.066; -0.011] | False | True   |
| tcn          | cls       | no_ob     | F2024  |       3 |     0.483 |      0.515 | -0.032 [-0.058; -0.007] | False | True   |
| tcn          | cls       | no_ob     | Fval   |       3 |     0.487 |      0.497 | -0.010 [-0.061; +0.042] | False | False  |
| tcn          | cls       | ob_lag1   | F2023  |       3 |     0.528 |      0.579 | -0.051 [-0.081; -0.022] | False | True   |
| tcn          | cls       | ob_lag1   | F2024  |       3 |     0.49  |      0.523 | -0.033 [-0.058; -0.009] | False | True   |
| tcn          | cls       | ob_lag1   | Fval   |       3 |     0.512 |      0.5   | +0.012 [-0.034; +0.057] | False | False  |
| tcn          | cls       | orig      | F2023  |       3 |     0.542 |      0.58  | -0.038 [-0.066; -0.010] | False | True   |
| tcn          | cls       | orig      | F2024  |       3 |     0.502 |      0.533 | -0.031 [-0.056; -0.009] | False | True   |
| tcn          | cls       | orig      | Fval   |       3 |     0.518 |      0.502 | +0.016 [-0.031; +0.063] | False | False  |
| tcn          | cls_heavy | no_ob     | F2023  |       3 |     0.533 |      0.581 | -0.048 [-0.076; -0.018] | False | True   |
| tcn          | cls_heavy | no_ob     | F2024  |       3 |     0.494 |      0.515 | -0.022 [-0.049; +0.005] | False | False  |
| tcn          | cls_heavy | no_ob     | Fval   |       3 |     0.487 |      0.497 | -0.010 [-0.064; +0.046] | False | False  |
| tcn          | cls_heavy | ob_lag1   | F2023  |       3 |     0.527 |      0.579 | -0.052 [-0.084; -0.017] | False | True   |
| tcn          | cls_heavy | ob_lag1   | F2024  |       3 |     0.497 |      0.523 | -0.026 [-0.050; -0.002] | False | True   |
| tcn          | cls_heavy | ob_lag1   | Fval   |       3 |     0.511 |      0.5   | +0.011 [-0.040; +0.061] | False | False  |
| tcn          | cls_heavy | orig      | F2023  |       3 |     0.53  |      0.58  | -0.050 [-0.084; -0.016] | False | True   |
| tcn          | cls_heavy | orig      | F2024  |       3 |     0.51  |      0.533 | -0.023 [-0.047; -0.000] | False | True   |
| tcn          | cls_heavy | orig      | Fval   |       3 |     0.518 |      0.502 | +0.016 [-0.036; +0.067] | False | False  |
