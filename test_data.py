import pandas as pd
import numpy as np
import joblib

def test_model_prediction():
    print("🧪 جاري اختبار النموذج المحدث على عينات جديدة...")
    
    # 1. تحميل النموذج المحدث
    model = joblib.load('best_eta_model.pkl')
    
    # 2. تجهيز بيانات اختبار افتراضية (نفس المتغيرات الفيزيائية المطلوبة)
    # [SOG, dist_km, COG, weather_wind_kph, LAT, LON]
    sample_data = pd.DataFrame([{
        'SOG': 12.5,                  # السرعة بالعقدة
        'dist_km': 150.0,             # المسافة بالكم
        'COG': 180.0,                 # الاتجاه
        'weather_wind_kph': 25.0,     # سرعة الرياح
        'LAT': 28.5,                  # خط العرض
        'LON': 34.2                   # خط الطول
    }])
    
    # 3. التنبؤ بالزمن المتوقع للوصول (ETA)
    predicted_eta = model.predict(sample_data)[0]
    
    print("--------------------------------------------------")
    print(f"🚢 بيانات السفينة للاختبار: مسافة 150 كم بسرعة 12.5 عقدة")
    print(f"⏱️ الوقت المتوقع للوصول (ETA): {predicted_eta:.2f} ساعة")
    print("--------------------------------------------------")
    print("✅ تم اختبار النموذج بنجاح وبدون أي أخطاء!")

if __name__ == "__main__":
    test_model_prediction()