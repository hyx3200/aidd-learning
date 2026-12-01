import numpy as np

y_true = np.array([0.0, 1.0, 2.0])
y_pred = np.array([0.0, 2.0, 1.0])

# TODO 3.1-1：用 numpy 算 mae / rmse / r2 并打印
err = y_true - y_pred                      # [0, -1, 1]

mae = np.mean(np.abs(err))                 # mean(|err|)
rmse = np.sqrt(np.mean(err ** 2))          # sqrt(mean(err²))

ss_res = np.sum(err ** 2)                  # SS_res = Σ(y_true - y_pred)²
ss_tot = np.sum((y_true - y_true.mean()) ** 2)   # SS_tot = Σ(y_true - ȳ)²
r2 = 1 - ss_res / ss_tot

print(f"MAE  = {mae}")    # 0.6666666666666666
print(f"RMSE = {rmse}")   # 0.816496580927726
print(f"R2   = {r2}")     # 0.0
