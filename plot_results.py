import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import joblib

plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(10, 5), facecolor='#222222')
ax.set_facecolor('#222222')

# قراءة البيانات المنظفة والموديل
df = pd.read_csv('cleaned_vessel_data.csv')
X = df.drop(columns=['ETA_hours', 'ETA', 'ETA_min'], errors='ignore')

loaded_object = joblib.load('best_eta_model.pkl')
model = loaded_object.get('model', loaded_object) if isinstance(loaded_object, dict) else loaded_object

importances = model.feature_importances_
feature_names = X.columns
indices = np.argsort(importances)

plt.title("⚓ Physical Feature Importances for Vessel ETA Prediction", fontsize=13, pad=15, color='white', fontweight='bold')
plt.barh(range(len(indices)), importances[indices], color='#375a7f', align='center', edgecolor='#00bc8c', linewidth=1)
plt.yticks(range(len(indices)), [feature_names[i] for i in indices], color='white', fontsize=11)
plt.xlabel("Relative Importance", color='white', fontsize=11)

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.grid(axis='x', linestyle='--', alpha=0.3)

plt.tight_layout()
plt.savefig('feature_importance.png', dpi=300, facecolor=fig.get_facecolor())
plt.show()