import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

def train_eta_model():
    print("⏳ جاري تحميل البيانات المنظفة...")
    
    # 1. قراءة البيانات المنظفة
    df = pd.read_csv('cleaned_vessel_data.csv')
    
    # تحسين السرعة: تسريع العملية بأخذ عينة بحد أقصى 50 ألف صف إن كانت البيانات أضخم من ذلك
    if len(df) > 50000:
        df = df.sample(n=50000, random_state=42)
        print(f"⚡ تم أخذ عينة عشوائية بـ 50,000 صف لتسريع التدريب.")
    
    # 2. تحديد الهدف (Target) والمتغيرات (Features)
    X = df.drop(columns=['ETA_hours', 'ETA'], errors='ignore') 
    y = df['ETA_hours'] if 'ETA_hours' in df.columns else df['ETA']
    
    # 3. تقسيم البيانات (80% تدريب - 20% اختبار)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print(f"📊 عدد عينات التدريب: {len(X_train)} | عدد عينات الاختبار: {len(X_test)}")
    print("🚀 جاري تدريب نموذج Random Forest السريع...")
    
    # 4. بناء الموديل مع تسريع التدريب باستخ
    model = RandomForestRegressor(n_estimators=50, max_depth=15, n_jobs=-1, random_state=42)
    model.fit(X_train, y_train)
    
    # 5. تقييم الأداء
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    
    print("--------------------------------------------------")
    print(f"✅ تم التدريب بنجاح وحساب الدقة!")
    print(f"🎯 متوسط الخطأ المطلق (MAE): {mae:.2f} ساعة")
    print(f"📈 دقة النموذج (R² Score): {r2 * 100:.1f}%")
    print("--------------------------------------------------")
    
    # 6. حفظ الموديل
    joblib.dump(model, 'best_eta_model.pkl')
    print("💾 تم حفظ النموذج المحدث بنجاح في ملف: best_eta_model.pkl")

if __name__ == "__main__":
    train_eta_model()