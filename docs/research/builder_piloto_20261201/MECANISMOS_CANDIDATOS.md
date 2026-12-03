# Mecanismos candidatos extraídos del Builder SQX

- Corridas nulas comparadas: `5` | Umbral correlación OOS: `0.60` | Lift mínimo vs max(nulos): `2.0x`

| Firma de mecanismo | Clústeres real (raw) | Freq real | Max freq nulo | Lift vs max | Sharpe OOS real | Max Sharpe nulo | Delta OOS | Veredicto | Ejemplos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `STOP|ATR+BB_BAND+BREAKOUT_HL|TP_AMPLIO|SIMETRICA` | 21 (21) | 0.021 | 0.004 | **6.01x** | 0.80 | -0.04 | +0.84 | **PROMOVER** | Strategy 2.11.114, Strategy 2.13.153, Strategy 2.15.167 |
| `STOP|ATR+BREAKOUT_HL+PSAR|EOD_TIME|SIMETRICA` | 3 (3) | 0.003 | 0.001 | **6.01x** | -0.04 | — | -0.04 | **PROMOVER** | Strategy 1.13.180, Strategy 1.8.197, Strategy 1.9.124 |
| `STOP|ATR+BB_BAND+RANGE_EXP|TRAILING|SIMETRICA` | 3 (3) | 0.003 | 0.001 | **6.01x** | -0.60 | — | -0.60 | **PROMOVER** | Strategy 3.12.177, Strategy 3.15.184, Strategy 3.17.164 |
| `STOP|BB_BAND+BREAKOUT_HL+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 7 (7) | 0.007 | 0.002 | **4.67x** | 0.27 | -0.49 | +0.76 | **PROMOVER** | Strategy 2.12.102, Strategy 2.16.102, Strategy 2.16.151 |
| `STOP|ATR+BREAKOUT_HL+PSAR|TP_AMPLIO|SIMETRICA` | 2 (2) | 0.002 | 0.001 | **4.00x** | 0.40 | — | +0.40 | **PROMOVER** | Strategy 1.12.173, Strategy 1.19.104 |
| `STOP|ATR+BB_BAND+RANGE_EXP|EOD_TIME|SIMETRICA` | 2 (2) | 0.002 | 0.001 | **4.00x** | -0.94 | — | -0.94 | **PROMOVER** | Strategy 3.16.143, Strategy 3.19.152 |
| `STOP|BB_BAND+KC_CHANNEL|EOD_TIME|SIMETRICA` | 33 (33) | 0.033 | 0.009 | **3.48x** | 0.16 | -0.06 | +0.22 | **PROMOVER** | Strategy 1.15.129, Strategy 1.19.197, Strategy 1.2.117 |
| `STOP|BB_BAND+BREAKOUT_HL+RANGE_EXP|TRAILING|SIMETRICA` | 12 (12) | 0.012 | 0.004 | **3.43x** | 0.17 | -0.82 | +0.98 | **PROMOVER** | Strategy 2.12.108, Strategy 2.13.115, Strategy 2.14.186 |
| `STOP|ATR+BREAKOUT_HL+MACD|TP_AMPLIO|SIMETRICA` | 8 (8) | 0.008 | 0.003 | **3.20x** | 0.86 | -0.43 | +1.29 | **PROMOVER** | Strategy 1.16.126, Strategy 1.17.161, Strategy 1.18.105 |
| `STOP|ATR+BREAKOUT_HL+KC_CHANNEL|TP_AMPLIO|SIMETRICA` | 10 (10) | 0.010 | 0.004 | **2.86x** | 0.61 | -0.49 | +1.10 | **PROMOVER** | Strategy 1.14.163, Strategy 1.15.174, Strategy 1.16.184 |
| `STOP|ATR+BB_BAND+BREAKOUT_HL|TRAILING|SIMETRICA` | 10 (10) | 0.010 | 0.004 | **2.86x** | 0.39 | -0.47 | +0.85 | **PROMOVER** | Strategy 2.10.114, Strategy 2.16.172, Strategy 2.17.176 |
| `STOP|ATR+BB_BAND+BREAKOUT_HL|EOD_TIME|SIMETRICA` | 17 (17) | 0.017 | 0.006 | **2.62x** | 0.38 | -0.34 | +0.72 | **PROMOVER** | Strategy 2.12.116, Strategy 2.16.138, Strategy 2.18.101 |
| `STOP|ATR+MACD|EOD_TIME|SIMETRICA` | 38 (38) | 0.038 | 0.015 | **2.45x** | 0.24 | -0.17 | +0.41 | **PROMOVER** | Strategy 1.1.140, Strategy 1.11.114, Strategy 1.12.175 |
| `STOP|BB_BAND|EOD_TIME|SIMETRICA` | 49 (49) | 0.049 | 0.021 | **2.28x** | 0.17 | 0.07 | +0.10 | **PROMOVER** | Strategy 2.10.166, Strategy 2.20.173, Strategy 2.20.99 |
| `STOP|ATR+BB_BAND+KC_CHANNEL|TRAILING|SIMETRICA` | 7 (7) | 0.007 | 0.004 | **2.00x** | 0.19 | 0.05 | +0.14 | **PROMOVER** | Strategy 1.1.179, Strategy 2.11.135, Strategy 2.12.127 |
| `STOP|BB_BAND+BREAKOUT_HL|EOD_TIME|SIMETRICA` | 7 (7) | 0.007 | 0.004 | **2.00x** | 0.09 | -0.27 | +0.36 | **PROMOVER** | Strategy 1.4.176, Strategy 2.21.134, Strategy 2.9.141 |
| `STOP|ATR+BREAKOUT_HL+MACD|TRAILING|SIMETRICA` | 5 (5) | 0.005 | 0.003 | **2.00x** | 0.22 | -0.01 | +0.23 | **PROMOVER** | Strategy 1.13.161, Strategy 1.14.124, Strategy 1.14.138 |
| `STOP|BB_BAND+BREAKOUT_HL+RANGE_EXP|EOD_TIME|SIMETRICA` | 64 (64) | 0.064 | 0.003 | **25.63x** | -0.19 | 0.01 | -0.20 | **REVISAR** | Strategy 2.10.101, Strategy 2.10.116, Strategy 2.10.167 |
| `STOP|ATR+BB_BAND|EOD_TIME|SIMETRICA` | 54 (54) | 0.054 | 0.013 | **4.00x** | -0.23 | 0.11 | -0.34 | **REVISAR** | Strategy 2.12.193, Strategy 2.13.194, Strategy 2.14.152 |
| `STOP|ATR+BB_BAND+MACD|EOD_TIME|SIMETRICA` | 10 (10) | 0.010 | 0.003 | **4.00x** | 0.14 | 0.22 | -0.07 | **REVISAR** | Strategy 1.13.156, Strategy 4.10.99, Strategy 4.13.130 |
| `STOP|ATR+BB_BAND|TRAILING|SIMETRICA` | 28 (28) | 0.028 | 0.009 | **3.30x** | 0.17 | 0.49 | -0.33 | **REVISAR** | Strategy 2.14.104, Strategy 2.14.115, Strategy 2.15.190 |
| `STOP|ATR+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 4 (4) | 0.004 | 0.002 | **2.67x** | -0.07 | 0.01 | -0.09 | **REVISAR** | Strategy 3.13.115, Strategy 3.5.126, Strategy 3.6.103 |
| `STOP|BB_BAND+KC_CHANNEL+RANGE_EXP|EOD_TIME|SIMETRICA` | 13 (13) | 0.013 | 0.005 | **2.37x** | -0.20 | 0.12 | -0.32 | **REVISAR** | Strategy 1.19.124, Strategy 2.21.164, Strategy 3.3.141 |
| `STOP|ATR+KC_CHANNEL+MACD|TRAILING|SIMETRICA` | 8 (8) | 0.008 | 0.004 | **2.29x** | 0.01 | 0.72 | -0.71 | **REVISAR** | Strategy 4.10.163, Strategy 4.17.117, Strategy 4.18.138 |
| `STOP|BB_BAND+RANGE_EXP|TRAILING|SIMETRICA` | 23 (23) | 0.023 | 0.011 | **2.19x** | -0.40 | 0.48 | -0.88 | **REVISAR** | Strategy 2.14.140, Strategy 2.14.189, Strategy 2.17.169 |
| `STOP|ATR+BREAKOUT_HL+KC_CHANNEL|EOD_TIME|SIMETRICA` | 18 (18) | 0.018 | 0.009 | **2.12x** | 0.65 | 0.65 | -0.00 | **REVISAR** | Strategy 1.11.120, Strategy 1.11.168, Strategy 1.12.152 |
| `STOP|ATR+KC_CHANNEL|TRAILING|SIMETRICA` | 39 (39) | 0.039 | 0.021 | **1.82x** | -0.23 | 0.07 | -0.30 | **REVISAR** | Strategy 1.11.111, Strategy 1.12.164, Strategy 1.13.104 |
| `STOP|ATR+BREAKOUT_HL+MACD|EOD_TIME|SIMETRICA` | 8 (8) | 0.008 | 0.004 | **1.78x** | 0.00 | -0.07 | +0.07 | **REVISAR** | Strategy 1.13.159, Strategy 1.15.148, Strategy 1.16.128 |
| `STOP|BB_BAND+RANGE_EXP|EOD_TIME|SIMETRICA` | 16 (16) | 0.016 | 0.009 | **1.69x** | -0.17 | 0.17 | -0.34 | **REVISAR** | Strategy 2.10.129, Strategy 2.10.156, Strategy 2.11.127 |
| `STOP|ATR+KC_CHANNEL|EOD_TIME|SIMETRICA` | 71 (71) | 0.071 | 0.043 | **1.63x** | 0.09 | 0.14 | -0.06 | **REVISAR** | Strategy 1.1.157, Strategy 1.10.105, Strategy 1.10.107 |
| `STOP|ATR+BREAKOUT_HL+KC_CHANNEL|TRAILING|SIMETRICA` | 7 (7) | 0.007 | 0.004 | **1.56x** | 0.92 | 0.41 | +0.51 | **REVISAR** | Strategy 1.12.118, Strategy 1.14.157, Strategy 1.17.162 |
| `STOP|PSAR+RANGE_EXP|EOD_TIME|SIMETRICA` | 5 (5) | 0.005 | 0.004 | **1.43x** | -0.60 | 0.43 | -1.03 | **REVISAR** | Strategy 1.12.187, Strategy 1.18.173, Strategy 1.19.118 |
| `STOP|BB_BAND|TRAILING|SIMETRICA` | 30 (30) | 0.030 | 0.021 | **1.40x** | -0.07 | 0.09 | -0.16 | **REVISAR** | Strategy 1.9.176, Strategy 2.1.110, Strategy 2.11.141 |
| `STOP|BB_BAND+MA_TREND+RANGE_EXP|TRAILING|SIMETRICA` | 2 (2) | 0.002 | 0.002 | **1.33x** | -0.23 | -1.27 | +1.03 | **REVISAR** | Strategy 2.14.117, Strategy 4.2.155 |
| `STOP|ATR+MACD|TRAILING|SIMETRICA` | 16 (16) | 0.016 | 0.013 | **1.28x** | 0.24 | -0.33 | +0.56 | **REVISAR** | Strategy 1.10.174, Strategy 1.12.177, Strategy 1.16.151 |
| `STOP|BB_BAND+MA_TREND+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 3 (3) | 0.003 | 0.003 | **1.20x** | 0.58 | 0.12 | +0.46 | **REVISAR** | Strategy 2.5.147, Strategy 2.6.118, Strategy 2.6.151 |
| `STOP|ATR+PSAR|EOD_TIME|SIMETRICA` | 5 (5) | 0.005 | 0.004 | **1.11x** | -0.15 | 0.30 | -0.45 | **REVISAR** | Strategy 1.11.192, Strategy 1.12.190, Strategy 1.14.196 |
| `STOP|ATR+BB_BAND|TP_AMPLIO|SIMETRICA` | 21 (21) | 0.021 | 0.021 | **1.03x** | -0.16 | 0.18 | -0.34 | **REVISAR** | Strategy 1.10.189, Strategy 1.9.115, Strategy 2.14.157 |
| `STOP|ATR+BB_BAND+MACD|TP_AMPLIO|SIMETRICA` | 6 (6) | 0.006 | 0.006 | **0.92x** | -0.15 | -0.13 | -0.03 | **REVISAR** | Strategy 4.10.181, Strategy 4.11.102, Strategy 4.12.174 |
| `STOP|BB_BAND+KC_CHANNEL|TP_AMPLIO|SIMETRICA` | 21 (21) | 0.021 | 0.025 | **0.86x** | -0.15 | -0.06 | -0.09 | **REVISAR** | Strategy 1.11.165, Strategy 1.13.122, Strategy 1.2.100 |
| `STOP|BB_BAND+PSAR|EOD_TIME|SIMETRICA` | 3 (3) | 0.003 | 0.004 | **0.86x** | -0.28 | 0.80 | -1.07 | **REVISAR** | Strategy 1.10.115, Strategy 1.13.148, Strategy 1.14.131 |
| `STOP|ATR+RANGE_EXP|EOD_TIME|SIMETRICA` | 2 (2) | 0.002 | 0.003 | **0.80x** | 0.06 | -0.34 | +0.41 | **REVISAR** | Strategy 3.17.147, Strategy 3.20.193 |
| `STOP|ATR+BB_BAND+MA_TREND|TRAILING|SIMETRICA` | 5 (5) | 0.005 | 0.006 | **0.77x** | 0.51 | -0.78 | +1.29 | **REVISAR** | Strategy 2.7.165, Strategy 2.7.184, Strategy 4.6.128 |
| `STOP|ATR+MACD|TP_AMPLIO|SIMETRICA` | 11 (11) | 0.011 | 0.017 | **0.67x** | 0.18 | 0.29 | -0.11 | **REVISAR** | Strategy 1.13.146, Strategy 1.15.127, Strategy 1.17.132 |
| `STOP|KC_CHANNEL+MACD+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 5 (5) | 0.005 | 0.007 | **0.67x** | -0.04 | 0.77 | -0.81 | **REVISAR** | Strategy 1.5.144, Strategy 4.15.161, Strategy 4.16.145 |
| `STOP|ATR+PSAR|TP_AMPLIO|SIMETRICA` | 3 (3) | 0.003 | 0.004 | **0.67x** | 0.13 | -0.07 | +0.20 | **REVISAR** | Strategy 1.13.189, Strategy 1.14.119, Strategy 1.21.121 |
| `STOP|BB_BAND+BREAKOUT_HL|TRAILING|SIMETRICA` | 3 (3) | 0.003 | 0.004 | **0.67x** | -0.26 | -0.03 | -0.23 | **REVISAR** | Strategy 3.14.129, Strategy 3.20.125, Strategy 4.3.179 |
| `STOP|BB_BAND+MACD+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 3 (3) | 0.003 | 0.004 | **0.67x** | -0.30 | -0.23 | -0.07 | **REVISAR** | Strategy 4.14.149, Strategy 4.14.191, Strategy 4.17.134 |
| `STOP|BREAKOUT_HL+KC_CHANNEL+RANGE_EXP|EOD_TIME|SIMETRICA` | 3 (3) | 0.003 | 0.005 | **0.55x** | -0.11 | -0.08 | -0.03 | **REVISAR** | Strategy 1.17.191, Strategy 1.18.186, Strategy 3.14.117 |
| `STOP|BB_BAND|TP_AMPLIO|SIMETRICA` | 24 (24) | 0.024 | 0.044 | **0.54x** | 0.18 | 0.27 | -0.09 | **REVISAR** | Strategy 1.10.183, Strategy 1.9.107, Strategy 2.18.169 |
| `STOP|BB_BAND+KC_CHANNEL+MACD|TRAILING|SIMETRICA` | 2 (2) | 0.002 | 0.004 | **0.44x** | 0.82 | -0.04 | +0.86 | **REVISAR** | Strategy 3.1.182, Strategy 4.16.170 |
| `STOP|KC_CHANNEL+RANGE_EXP|EOD_TIME|SIMETRICA` | 21 (21) | 0.021 | 0.049 | **0.43x** | -0.41 | -0.16 | -0.25 | **REVISAR** | Strategy 1.15.111, Strategy 1.16.178, Strategy 1.17.177 |
| `STOP|ATR+BB_BAND+KC_CHANNEL|EOD_TIME|SIMETRICA` | 8 (8) | 0.008 | 0.030 | **0.26x** | 0.34 | 0.18 | +0.16 | **REVISAR** | Strategy 2.12.106, Strategy 2.13.171, Strategy 2.14.196 |
| `STOP|BB_BAND+MACD|EOD_TIME|SIMETRICA` | 5 (5) | 0.005 | 0.019 | **0.26x** | 0.24 | -0.31 | +0.55 | **REVISAR** | Strategy 1.10.181, Strategy 1.6.139, Strategy 3.9.154 |
| `STOP|BREAKOUT_HL+PSAR+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | 0.42 | — | +0.42 | **DESCARTAR** | Strategy 1.15.182 |
| `STOP|BB_BAND+BREAKOUT_HL+PSAR|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | -0.23 | — | -0.23 | **DESCARTAR** | Strategy 1.16.156 |
| `STOP|BB_BAND+BREAKOUT_HL+PSAR|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | -0.16 | — | -0.16 | **DESCARTAR** | Strategy 2.5.140 |
| `STOP|ATR+BB_BAND+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | -0.37 | — | -0.37 | **DESCARTAR** | Strategy 3.10.120 |
| `STOP|ATR+MA_TREND+PSAR|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | 0.55 | — | +0.55 | **DESCARTAR** | Strategy 3.2.154 |
| `STOP|ATR+MACD+OSC_RSI|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | 0.07 | — | +0.07 | **DESCARTAR** | Strategy 4.3.145 |
| `STOP|ATR+MACD+MA_TREND+OSC_RSI|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.001 | **2.00x** | 0.64 | — | +0.64 | **DESCARTAR** | Strategy 4.4.172 |
| `STOP|BB_BAND+BREAKOUT_HL+KC_CHANNEL|TP_AMPLIO|SIMETRICA` | 2 (2) | 0.002 | 0.002 | **1.33x** | -0.52 | 0.66 | -1.18 | **DESCARTAR** | Strategy 1.14.194, Strategy 4.3.139 |
| `STOP|KC_CHANNEL+PSAR+RANGE_EXP|TRAILING|SIMETRICA` | 2 (2) | 0.002 | 0.002 | **1.33x** | -0.14 | -0.26 | +0.12 | **DESCARTAR** | Strategy 2.5.99, Strategy 2.6.148 |
| `STOP|ATR+KC_CHANNEL+MACD|TP_AMPLIO|SIMETRICA` | 4 (4) | 0.004 | 0.004 | **1.14x** | -0.34 | 0.33 | -0.68 | **DESCARTAR** | Strategy 1.20.102, Strategy 4.19.119, Strategy 4.7.194 |
| `STOP|BB_BAND+KC_CHANNEL+RANGE_EXP|TRAILING|SIMETRICA` | 4 (4) | 0.004 | 0.004 | **1.14x** | -0.17 | -0.01 | -0.16 | **DESCARTAR** | Strategy 2.20.101, Strategy 2.21.183, Strategy 4.14.166 |
| `STOP|BB_BAND+KC_CHANNEL|TRAILING|SIMETRICA` | 8 (8) | 0.008 | 0.009 | **0.94x** | 0.25 | 0.16 | +0.09 | **DESCARTAR** | Strategy 1.12.113, Strategy 1.16.100, Strategy 3.15.189 |
| `STOP|ATR+BREAKOUT_HL+PSAR|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.002 | **0.67x** | 1.34 | 0.15 | +1.19 | **DESCARTAR** | Strategy 1.14.135 |
| `STOP|OSC_RSI|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.002 | **0.67x** | -0.51 | -0.74 | +0.23 | **DESCARTAR** | Strategy 3.6.116 |
| `STOP|ATR+BB_BAND+MACD|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.002 | **0.67x** | -0.72 | 0.08 | -0.80 | **DESCARTAR** | Strategy 4.6.163 |
| `STOP|BB_BAND+KC_CHANNEL+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 4 (4) | 0.004 | 0.006 | **0.62x** | 0.43 | -0.28 | +0.71 | **DESCARTAR** | Strategy 3.10.147, Strategy 3.2.125, Strategy 3.3.124 |
| `STOP|ATR+KC_CHANNEL|TP_AMPLIO|SIMETRICA` | 23 (23) | 0.023 | 0.050 | **0.46x** | 0.22 | 0.09 | +0.13 | **DESCARTAR** | Strategy 1.10.100, Strategy 1.10.172, Strategy 1.11.164 |
| `STOP|ATR|TRAILING|SIMETRICA` | 17 (17) | 0.017 | 0.037 | **0.45x** | 0.14 | 0.01 | +0.14 | **DESCARTAR** | Strategy 1.6.168, Strategy 1.7.107, Strategy 1.7.179 |
| `STOP|ATR+BB_BAND+KC_CHANNEL|TP_AMPLIO|SIMETRICA` | 5 (5) | 0.005 | 0.011 | **0.44x** | 0.02 | 0.00 | +0.02 | **DESCARTAR** | Strategy 2.1.131, Strategy 2.22.116, Strategy 2.4.154 |
| `STOP|KC_CHANNEL+MACD+RANGE_EXP|EOD_TIME|SIMETRICA` | 2 (2) | 0.002 | 0.004 | **0.44x** | -0.21 | -0.01 | -0.20 | **DESCARTAR** | Strategy 1.20.190, Strategy 4.21.116 |
| `STOP|BB_BAND+KC_CHANNEL+PSAR|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.003 | **0.40x** | -0.23 | -0.42 | +0.19 | **DESCARTAR** | Strategy 2.7.137 |
| `STOP|ATR+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.003 | **0.40x** | -0.73 | -0.96 | +0.23 | **DESCARTAR** | Strategy 3.5.181 |
| `STOP|BB_BAND+KC_CHANNEL+MACD|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.003 | **0.40x** | -0.88 | -0.08 | -0.80 | **DESCARTAR** | Strategy 4.11.118 |
| `STOP|BB_BAND+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 5 (5) | 0.005 | 0.013 | **0.37x** | 0.18 | 0.43 | -0.25 | **DESCARTAR** | Strategy 2.15.123, Strategy 2.16.142, Strategy 2.16.165 |
| `STOP|ATR+MACD+MA_TREND|EOD_TIME|SIMETRICA` | 3 (3) | 0.003 | 0.009 | **0.35x** | 0.05 | 0.21 | -0.16 | **DESCARTAR** | Strategy 1.18.122, Strategy 1.19.144, Strategy 1.19.190 |
| `STOP|MA_TREND+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 3 (3) | 0.003 | 0.009 | **0.35x** | -0.39 | -0.31 | -0.08 | **DESCARTAR** | Strategy 4.13.127, Strategy 4.8.134, Strategy 4.9.102 |
| `STOP|ATR|TP_AMPLIO|SIMETRICA` | 10 (10) | 0.010 | 0.032 | **0.32x** | 0.09 | -0.03 | +0.12 | **DESCARTAR** | Strategy 1.8.106, Strategy 1.9.122, Strategy 3.12.159 |
| `STOP|BB_BAND+BREAKOUT_HL|TP_AMPLIO|SIMETRICA` | 2 (2) | 0.002 | 0.006 | **0.31x** | 0.15 | 0.28 | -0.12 | **DESCARTAR** | Strategy 3.15.100, Strategy 3.17.161 |
| `STOP|BB_BAND+KC_CHANNEL+MA_TREND+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.004 | **0.29x** | 0.41 | -0.40 | +0.81 | **DESCARTAR** | Strategy 1.3.181 |
| `STOP|ATR+KC_CHANNEL+PSAR|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.004 | **0.29x** | -0.10 | 0.60 | -0.70 | **DESCARTAR** | Strategy 2.9.171 |
| `STOP|RANGE_EXP|TRAILING|SIMETRICA` | 8 (8) | 0.008 | 0.035 | **0.23x** | -0.39 | 0.07 | -0.45 | **DESCARTAR** | Strategy 2.2.119, Strategy 2.5.168, Strategy 2.6.101 |
| `STOP|MACD+RANGE_EXP|TRAILING|SIMETRICA` | 4 (4) | 0.004 | 0.018 | **0.23x** | -0.15 | 0.09 | -0.24 | **DESCARTAR** | Strategy 1.10.117, Strategy 1.11.137, Strategy 1.15.153 |
| `STOP|BB_BAND+MA_TREND|EOD_TIME|SIMETRICA` | 4 (4) | 0.004 | 0.018 | **0.23x** | 0.22 | 0.07 | +0.15 | **DESCARTAR** | Strategy 3.18.118, Strategy 3.18.167, Strategy 3.20.166 |
| `STOP|PSAR+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.004 | **0.22x** | 0.44 | -0.01 | +0.45 | **DESCARTAR** | Strategy 2.6.122 |
| `STOP|BB_BAND+PSAR|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.004 | **0.22x** | -1.08 | 0.12 | -1.20 | **DESCARTAR** | Strategy 3.17.136 |
| `STOP|BREAKOUT_HL+MA_TREND|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.004 | **0.22x** | -0.21 | -0.20 | -0.01 | **DESCARTAR** | Strategy 3.4.131 |
| `STOP|ATR+KC_CHANNEL+MACD|EOD_TIME|SIMETRICA` | 2 (2) | 0.002 | 0.009 | **0.21x** | -0.90 | 0.18 | -1.07 | **DESCARTAR** | Strategy 1.21.164, Strategy 4.10.172 |
| `STOP|BB_BAND+MA_TREND|TRAILING|SIMETRICA` | 2 (2) | 0.002 | 0.009 | **0.21x** | -0.18 | 0.23 | -0.41 | **DESCARTAR** | Strategy 2.8.159, Strategy 4.2.100 |
| `STOP|MACD+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 5 (5) | 0.005 | 0.025 | **0.20x** | 0.29 | -0.13 | +0.42 | **DESCARTAR** | Strategy 1.11.138, Strategy 1.19.178, Strategy 1.8.147 |
| `STOP|MACD+RANGE_EXP|EOD_TIME|SIMETRICA` | 8 (8) | 0.008 | 0.043 | **0.18x** | -0.30 | 0.43 | -0.73 | **DESCARTAR** | Strategy 1.12.123, Strategy 1.13.109, Strategy 1.17.105 |
| `STOP|BB_BAND+MA_TREND+RANGE_EXP|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.005 | **0.18x** | -0.94 | -0.14 | -0.80 | **DESCARTAR** | Strategy 2.16.162 |
| `STOP|BREAKOUT_HL+MA_TREND|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.005 | **0.18x** | -1.72 | 1.14 | -2.86 | **DESCARTAR** | Strategy 3.8.184 |
| `STOP|MACD+MA_TREND+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.005 | **0.18x** | -0.75 | -0.30 | -0.45 | **DESCARTAR** | Strategy 4.8.181 |
| `STOP|ATR+KC_CHANNEL+MA_TREND|TP_AMPLIO|SIMETRICA` | 4 (4) | 0.004 | 0.025 | **0.16x** | -0.07 | 0.62 | -0.69 | **DESCARTAR** | Strategy 1.15.166, Strategy 2.2.135, Strategy 2.4.103 |
| `STOP|ATR+KC_CHANNEL+PSAR|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.006 | **0.15x** | 0.36 | -0.28 | +0.64 | **DESCARTAR** | Strategy 3.1.100 |
| `STOP|KC_CHANNEL+MACD+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.006 | **0.15x** | -1.34 | 0.22 | -1.56 | **DESCARTAR** | Strategy 4.11.103 |
| `STOP|RANGE_EXP|EOD_TIME|SIMETRICA` | 5 (5) | 0.005 | 0.035 | **0.14x** | -0.13 | 0.22 | -0.35 | **DESCARTAR** | Strategy 1.20.158, Strategy 2.8.186, Strategy 3.15.194 |
| `STOP|ATR+BB_BAND+MA_TREND|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.007 | **0.13x** | -0.72 | -0.36 | -0.36 | **DESCARTAR** | Strategy 2.22.145 |
| `STOP|KC_CHANNEL+RANGE_EXP|TRAILING|SIMETRICA` | 6 (6) | 0.006 | 0.049 | **0.12x** | 0.09 | 0.30 | -0.21 | **DESCARTAR** | Strategy 4.16.146, Strategy 4.2.142, Strategy 4.3.187 |
| `STOP|OSC_RSI+RANGE_EXP|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.009 | **0.12x** | -1.59 | -0.45 | -1.14 | **DESCARTAR** | Strategy 4.7.151 |
| `STOP|BB_BAND+MA_TREND|TP_AMPLIO|SIMETRICA` | 2 (2) | 0.002 | 0.018 | **0.11x** | -0.16 | 0.17 | -0.34 | **DESCARTAR** | Strategy 1.1.120, Strategy 1.4.175 |
| `STOP|MACD|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.011 | **0.10x** | -0.08 | 0.04 | -0.12 | **DESCARTAR** | Strategy 1.13.134 |
| `STOP|ATR+MACD+MA_TREND|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.011 | **0.10x** | 0.06 | -0.07 | +0.14 | **DESCARTAR** | Strategy 4.16.187 |
| `STOP|BB_BAND+MACD|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.011 | **0.09x** | -0.11 | 0.51 | -0.62 | **DESCARTAR** | Strategy 3.7.189 |
| `STOP|BREAKOUT_HL+KC_CHANNEL+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.013 | **0.08x** | 0.56 | 0.10 | +0.46 | **DESCARTAR** | Strategy 1.18.178 |
| `STOP|ATR+MA_TREND|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.013 | **0.08x** | -0.26 | 0.07 | -0.33 | **DESCARTAR** | Strategy 2.2.102 |
| `STOP|ATR|EOD_TIME|SIMETRICA` | 3 (3) | 0.003 | 0.043 | **0.07x** | 0.57 | -0.01 | +0.58 | **DESCARTAR** | Strategy 1.7.114, Strategy 3.10.179, Strategy 3.15.130 |
| `STOP|KC_CHANNEL+MA_TREND|TRAILING|SIMETRICA` | 2 (2) | 0.002 | 0.028 | **0.07x** | -0.21 | 0.23 | -0.45 | **DESCARTAR** | Strategy 4.1.133, Strategy 4.16.160 |
| `STOP|BB_BAND+MACD|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.013 | **0.07x** | -0.29 | -0.12 | -0.17 | **DESCARTAR** | Strategy 1.9.159 |
| `STOP|KC_CHANNEL+MA_TREND+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 1 (1) | 0.001 | 0.017 | **0.06x** | 0.37 | 0.41 | -0.04 | **DESCARTAR** | Strategy 1.20.155 |
| `STOP|KC_CHANNEL+RANGE_EXP|TP_AMPLIO|SIMETRICA` | 4 (4) | 0.004 | 0.077 | **0.05x** | 0.06 | -0.08 | +0.14 | **DESCARTAR** | Strategy 1.20.152, Strategy 4.16.110, Strategy 4.21.123 |
| `STOP|MA_TREND|TP_AMPLIO|SIMETRICA` | 2 (2) | 0.002 | 0.043 | **0.05x** | -0.24 | 0.04 | -0.28 | **DESCARTAR** | Strategy 3.2.114, Strategy 3.3.186 |
| `STOP|ATR+MA_TREND|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.021 | **0.05x** | -0.59 | 0.59 | -1.18 | **DESCARTAR** | Strategy 1.7.106 |
| `STOP|RANGE_EXP|TP_AMPLIO|SIMETRICA` | 3 (3) | 0.003 | 0.074 | **0.04x** | -0.71 | -0.38 | -0.33 | **DESCARTAR** | Strategy 3.3.176, Strategy 4.1.159, Strategy 4.17.185 |
| `STOP|ATR+KC_CHANNEL+MA_TREND|EOD_TIME|SIMETRICA` | 2 (2) | 0.002 | 0.053 | **0.04x** | -0.60 | -0.18 | -0.42 | **DESCARTAR** | Strategy 1.17.101, Strategy 4.4.156 |
| `STOP|PRECIO_PURO|TRAILING|SIMETRICA` | 1 (1) | 0.001 | 0.043 | **0.02x** | 0.86 | 0.09 | +0.77 | **DESCARTAR** | Strategy 3.5.124 |
| `STOP|KC_CHANNEL+MA_TREND|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.048 | **0.02x** | -0.81 | 0.39 | -1.20 | **DESCARTAR** | Strategy 4.19.178 |
| `STOP|PRECIO_PURO|EOD_TIME|SIMETRICA` | 1 (1) | 0.001 | 0.045 | **0.02x** | 0.26 | -0.04 | +0.30 | **DESCARTAR** | Strategy 4.5.145 |
