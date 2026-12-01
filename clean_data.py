import pandas as pd

def clean_maritime_dataset(input_file, output_file):
    df = pd.read_csv(input_file)
    
    # الأعمدة المطلوبة فقط للنموذج (الفيزياء والطقس الملاحي)
    keep_cols = ['SOG', 'dist_km', 'COG', 'weather_wind_kph', 'LAT', 'LON', 'ETA_hours']
    
    # الاحتفاظ فقط بالأعمدة الموجودة منها
    df_cleaned = df[[col for col in keep_cols if col in df.columns]].copy()
    
    # تحويل كل الأعمدة إلى أرقام وحذف الصفوف الناقصة
    for col in df_cleaned.columns:
        df_cleaned[col] = pd.to_numeric(df_cleaned[col], errors='coerce')
        
    df_cleaned = df_cleaned.dropna()
    df_cleaned.to_csv(output_file, index=False)
    print("✅ تم تنظيف البيانات وحذف تسريب البيانات (ETA_min) بنجاح!")

if __name__ == "__main__":
    clean_maritime_dataset('ais_data_complete_weather.csv', 'cleaned_vessel_data.csv')