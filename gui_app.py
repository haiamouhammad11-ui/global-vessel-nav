import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import pandas as pd
import numpy as np
import joblib
import folium
import webbrowser
import os

try:
    from searoute import searoute
    HAS_SEAROUTE = True
except ImportError:
    HAS_SEAROUTE = False

# 1. تحميل النموذج
try:
    loaded_data = joblib.load('best_eta_model.pkl')
    if isinstance(loaded_data, dict):
        model = loaded_data.get('model', loaded_data)
    else:
        model = loaded_data
except Exception as e:
    messagebox.showerror("خطأ", f"تعذر تحميل الموديل: {e}")

# 2. قاموس شامل لأهم موانئ العالم (إمكانية الذهاب والإياد بين أي مينائين)
PORTS = {
    # --- الشرق الأوسط والبحر المتوسط ---
    "Alexandria, Egypt (الإسكندرية)": (31.20, 29.91),
    "Port Said, Egypt (بورسعيد)": (31.26, 32.30),
    "Damietta, Egypt (دمياط)": (31.45, 31.75),
    "Lattakia, Syria (اللاذقية)": (35.53, 35.78),
    "Tartous, Syria (طرطوس)": (34.88, 35.88),
    "Beirut, Lebanon (بيروت)": (33.90, 35.52),
    "Aqaba, Jordan (العقبة)": (29.52, 35.00),
    "Jeddah, Saudi Arabia (جدة)": (21.48, 39.17),
    "King Abdullah Port, KSA (ميناء الملك عبد الله)": (22.51, 39.06),
    "Dammam, Saudi Arabia (الدمام)": (26.43, 50.10),
    "Jebel Ali, UAE (جبل علي - دبي)": (25.01, 55.06),
    "Khalifa Port, UAE (ميناء خليفة - أبوظبي)": (24.80, 54.64),
    "Salalah, Oman (صلالة)": (16.94, 54.00),
    "Sohar, Oman (صحار)": (24.36, 56.71),
    "Hamad Port, Qatar (ميناء حمد)": (25.01, 51.61),
    "Shuwaikh, Kuwait (الشويخ)": (29.35, 47.93),
    "Mina Sulman, Bahrain (ميناء سلمان)": (26.20, 50.60),
    "Piraeus, Greece (بيرايوس - اليونان)": (37.94, 23.64),
    "Istanbul, Turkey (إسطنبول)": (41.01, 28.97),
    "Mersin, Turkey (مرسين)": (36.80, 34.63),
    "Izmir, Turkey (إزمير)": (38.44, 27.14),
    "Limassol, Cyprus (ليماسول)": (34.66, 33.03),
    "Genoa, Italy (جينوا - إيطاليا)": (44.41, 8.92),
    "Trieste, Italy (ترييستي)": (45.65, 13.78),
    "Marseille, France (مارسيليا)": (43.30, 5.37),
    "Barcelona, Spain (برشلونة)": (41.35, 2.17),
    "Valencia, Spain (فالنسيا)": (39.45, -0.32),
    "Algeciras, Spain (الجزيرة الخضراء)": (36.13, -5.44),
    "Gibraltar (جبل طارق)": (36.14, -5.35),
    "Tangier Med, Morocco (طنجة المتوسط)": (35.89, -5.50),

    # --- شمال أوروبا والبحر الأسود ---
    "Rotterdam, Netherlands (روتردام)": (51.95, 4.14),
    "Antwerp, Belgium (أنتويرب)": (51.23, 4.40),
    "Hamburg, Germany (هامبورغ)": (53.54, 9.99),
    "Bremerhaven, Germany (بريمرهافن)": (53.55, 8.57),
    "Felixstowe, UK (فيليكسستو - بريطانيا)": (51.96, 1.35),
    "Le Havre, France (لو هافر)": (49.48, 0.11),
    "Gothenburg, Sweden (غوتنبرغ)": (57.70, 11.96),
    "Gdansk, Poland (غدانسك)": (54.38, 18.66),
    "Constanta, Romania (كونستانتا)": (44.16, 28.66),
    "Odessa, Ukraine (أوديسا)": (46.49, 30.74),

    # --- آسيا والشرق الأقصى ---
    "Singapore (سنغافورة)": (1.28, 103.85),
    "Shanghai, China (شانغهاي)": (31.23, 121.47),
    "Ningbo-Zhoushan, China (نينغبو)": (29.87, 121.55),
    "Shenzhen, China (شينزين)": (22.54, 114.05),
    "Guangzhou, China (غوانزو)": (23.13, 113.26),
    "Qingdao, China (تشينغداو)": (36.07, 120.38),
    "Hong Kong (هونغ كونغ)": (22.32, 114.17),
    "Busan, South Korea (بوسان)": (35.10, 129.04),
    "Tokyo, Japan (طوكيو)": (35.65, 139.77),
    "Yokohama, Japan (يوكوهاما)": (35.44, 139.64),
    "Port Klang, Malaysia (بورت كلانغ)": (3.00, 101.40),
    "Tanjung Pelepas, Malaysia (تانيونغ بيليباس)": (1.36, 103.55),
    "Laem Chabang, Thailand (لايم شابانغ)": (13.08, 100.88),
    "Mundra, India (موندرا - الهند)": (22.84, 69.70),
    "Jawaharlal Nehru (Nhava Sheva), India (مومباي)": (18.95, 72.95),
    "Colombo, Sri Lanka (كولومبو)": (6.94, 79.85),
    "Karachi, Pakistan (كراتشي)": (24.84, 66.98),

    # --- الأمريكتان وأفريقيا وأستراليا ---
    "Los Angeles, USA (لوس أنجلوس)": (33.74, -118.27),
    "Long Beach, USA (لونغ بيتش)": (33.75, -118.19),
    "New York / New Jersey, USA (نيويورك)": (40.66, -74.13),
    "Savannah, USA (سافانا)": (32.08, -81.09),
    "Houston, USA (هيوستن)": (29.76, -95.36),
    "Santos, Brazil (سانتوس - البرازيل)": (-23.96, -46.30),
    "Buenos Aires, Argentina (بوينس آيرس)": (-34.60, -58.37),
    "Durban, South Africa (دوربان - جنوب أفريقيا)": (-29.87, 31.02),
    "Mombasa, Kenya (مومباسا)": (-4.04, 39.66),
    "Sydney, Australia (سيدني)": (-33.86, 151.21),
    "Melbourne, Australia (ملبورن)": (-37.81, 144.96)
}

root = ttk.Window(themename="darkly")
root.title("⚓ Global Vessel ETA & Marine Route System")
root.geometry("660x860")

title_label = ttk.Label(
    root, 
    text="🚢 Global Vessel Navigation & Port Selector", 
    font=("Helvetica", 15, "bold"), 
    bootstyle="primary"
)
title_label.pack(pady=12)

frame = ttk.Frame(root, padding=12)
frame.pack(fill=BOTH, expand=True)

entries = {}

# حقول البيانات الأساسية
fields = [
    ('Vessel MMSI (ID):', 'MMSI', '235012345'),
    ('Speed Over Ground (SOG - knots):', 'SOG', '20.0'),
    ('Course Over Ground (COG - deg):', 'COG', '270.0'),
    ('Wind Speed (weather_wind_kph):', 'weather_wind_kph', '25.0')
]

row_idx = 0
for label_text, key, default_val in fields:
    lbl = ttk.Label(frame, text=label_text, font=("Helvetica", 9, "bold"))
    lbl.grid(row=row_idx, column=0, sticky=W, pady=4)
    ent = ttk.Entry(frame, width=32)
    ent.insert(0, default_val)
    ent.grid(row=row_idx, column=1, sticky=E, pady=4)
    entries[key] = ent
    row_idx += 1

# --- اختيار ميناء المغادرة (الذهاب) ---
lbl_orig = ttk.Label(frame, text="Origin Port (ميناء المغادرة):", font=("Helvetica", 9, "bold"), bootstyle="info")
lbl_orig.grid(row=row_idx, column=0, sticky=W, pady=6)
combo_origin = ttk.Combobox(frame, values=list(PORTS.keys()), width=32, state="readonly")
combo_origin.set("Alexandria, Egypt (الإسكندرية)")
combo_origin.grid(row=row_idx, column=1, sticky=E, pady=6)
row_idx += 1

# --- اختيار ميناء الوصول (الإياد) ---
lbl_dest = ttk.Label(frame, text="Destination Port (ميناء الوصول):", font=("Helvetica", 9, "bold"), bootstyle="info")
lbl_dest.grid(row=row_idx, column=0, sticky=W, pady=6)
combo_dest = ttk.Combobox(frame, values=list(PORTS.keys()), width=32, state="readonly")
combo_dest.set("Rotterdam, Netherlands (روتردام)")
combo_dest.grid(row=row_idx, column=1, sticky=E, pady=6)
row_idx += 1

# دالة حساب المسار والمسافة البحرية
def get_real_sea_route_and_dist(origin_lat, origin_lon, dest_lat, dest_lon):
    if HAS_SEAROUTE:
        try:
            origin = [origin_lon, origin_lat]
            destination = [dest_lon, dest_lat]
            route = searoute(origin, destination, units='km')
            coords = [(pt[1], pt[0]) for pt in route['geometry']['coordinates']]
            dist_km = route['properties']['length']
            return coords, dist_km
        except Exception:
            pass
            
    R = 6371.0
    lat1, lon1 = np.radians(origin_lat), np.radians(origin_lon)
    lat2, lon2 = np.radians(dest_lat), np.radians(dest_lon)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = np.sin(dlat / 2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2)**2
    dist_km = R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    return [(origin_lat, origin_lon), (dest_lat, dest_lon)], dist_km

# دالة رسم الخريطة
def generate_map(mmsi, route_points, wind_speed, eta_val, dist_km, orig_name, dest_name):
    if wind_speed >= 40:
        line_color = "#e74c3c"
        status_text = "⚠️ Danger: Severe Storm!"
    elif wind_speed >= 25:
        line_color = "#f39c12"
        status_text = "⚡ Warning: Moderate Winds"
    else:
        line_color = "#2ecc71"
        status_text = "✅ Safe Navigation Conditions"

    vessel_pos = route_points[0]
    port_pos = route_points[-1]

    m = folium.Map(
        location=[(vessel_pos[0] + port_pos[0])/2, (vessel_pos[1] + port_pos[1])/2], 
        zoom_start=3, 
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Esri, USGS, NOAA"
    )
    
    folium.Marker(
        location=vessel_pos, 
        popup=f"<b>Origin:</b> {orig_name}<br><b>MMSI:</b> {mmsi}<br><b>ETA:</b> {eta_val:.1f} Hours ({eta_val/24:.1f} Days)", 
        icon=folium.Icon(color="blue", icon="ship", prefix="fa")
    ).add_to(m)
    
    folium.Marker(
        location=port_pos, 
        popup=f"<b>Destination:</b> {dest_name}<br><b>Distance:</b> {dist_km:.0f} km", 
        icon=folium.Icon(color="red", icon="anchor", prefix="fa")
    ).add_to(m)
    
    folium.PolyLine(
        route_points, 
        color=line_color, 
        weight=5, 
        opacity=0.85,
        tooltip=f"Route: {orig_name} ➔ {dest_name} | {dist_km:.0f} km"
    ).add_to(m)
    
    m.save("vessel_live_map.html")

# دالة التنبؤ
def predict_eta():
    try:
        mmsi = entries['MMSI'].get()
        sog = float(entries['SOG'].get())
        cog = float(entries['COG'].get())
        wind = float(entries['weather_wind_kph'].get())
        
        orig_selection = combo_origin.get()
        dest_selection = combo_dest.get()
        
        orig_coords = PORTS.get(orig_selection)
        dest_coords = PORTS.get(dest_selection)
        
        if not orig_coords or not dest_coords:
            messagebox.showerror("خطأ", "يرجى اختيار موانئ صالحة من القائمة.")
            return

        lat, lon = orig_coords
        dest_lat, dest_lon = dest_coords

        # 1. حساب المسافة البحرية الفعلية
        route_points, calc_dist_km = get_real_sea_route_and_dist(lat, lon, dest_lat, dest_lon)

        # 2. التنبؤ بالنموذج
        input_data = pd.DataFrame([{
            'SOG': sog, 
            'dist_km': calc_dist_km, 
            'COG': cog,
            'weather_wind_kph': wind, 
            'LAT': lat, 
            'LON': lon
        }])
        
        pred_val = model.predict(input_data)
        prediction = float(pred_val[0])
        
        days = prediction / 24.0
        result_label.config(
            text=f"⏱️ ETA: {prediction:.1f} Hours (~{days:.1f} Days) | Distance: {calc_dist_km:.0f} km", 
            bootstyle="success"
        )
        
        generate_map(mmsi, route_points, wind, prediction, calc_dist_km, orig_selection, dest_selection)
        
    except Exception as err:
        messagebox.showerror("خطأ في الإدخال", f"يرجى التأكد من صحة البيانات:\n{err}")

def open_live_map():
    if os.path.exists("vessel_live_map.html"):
        webbrowser.open("vessel_live_map.html")
    else:
        messagebox.showwarning("تنبيه", "يرجى ضغط Predict ETA لتوليد الخريطة أولاً.")

btn_predict = ttk.Button(root, text="🔮 Predict ETA & Draw Route", bootstyle="success", command=predict_eta, width=28)
btn_predict.pack(pady=10)

result_label = ttk.Label(root, text="⏱️ Estimated Time of Arrival: -- Hours", font=("Helvetica", 11, "bold"))
result_label.pack(pady=6)

btn_map = ttk.Button(root, text="🗺️ Open Live Map", bootstyle="info", command=open_live_map, width=20)
btn_map.pack(pady=8)

root.mainloop()