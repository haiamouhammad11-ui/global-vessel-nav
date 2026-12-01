import streamlit as st
import pandas as pd
import numpy as np
import joblib
import folium
import streamlit.components.v1 as components

# استخدام مكتبة المسارات البحرية الحقيقية
try:
    from searoute import searoute
    HAS_SEAROUTE = True
except ImportError:
    HAS_SEAROUTE = False

# 1. إعدادات الصفحة والتصميم
st.set_page_config(
    page_title="Global Vessel Nav - ETA System",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- لمسات التصميم البصري الاحترافي (Custom CSS) ---
st.markdown("""
    <style>
    /* خلفية وتصميم بطاقات الحسابات */
    [data-testid="stMetric"] {
        background: rgba(30, 62, 98, 0.35);
        border: 1px solid rgba(0, 229, 255, 0.35);
        border-radius: 12px;
        padding: 15px 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border-color: #00E5FF;
        box-shadow: 0 6px 20px rgba(0, 229, 255, 0.4);
    }
    
    /* تحسين القائمة الجانبية */
    section[data-testid="stSidebar"] {
        background-color: #0E1621;
        border-right: 1px solid rgba(0, 229, 255, 0.1);
    }
    
    /* أيقونة ملاحية احترافية بدون صور خارجية */
    .nav-icon-container {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        background: rgba(0, 229, 255, 0.1);
        border: 2px solid #00E5FF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 40px;
        margin: 0 auto 10px auto;
        box-shadow: 0 0 15px rgba(0, 229, 255, 0.4);
    }
    </style>
""", unsafe_allow_html=True)

# 2. قاعدة بيانات الموانئ مع عرض الإحداثيات في الاسم
RAW_PORTS = {
    "Alexandria, Egypt (الإسكندرية)": (31.20, 29.91),
    "Port Said, Egypt (بورسعيد)": (31.26, 32.30),
    "Damietta, Egypt (دمياط)": (31.45, 31.75),
    "Lattakia, Syria (اللاذقية)": (35.53, 35.78),
    "Tartous, Syria (طرطوس)": (34.88, 35.88),
    "Beirut, Lebanon (بيروت)": (33.90, 35.52),
    "Aqaba, Jordan (العقبة)": (29.52, 35.00),
    "Jeddah, Saudi Arabia (جدة)": (21.48, 39.17),
    "Jebel Ali, UAE (جبل علي - دبي)": (25.01, 55.06),
    "Salalah, Oman (صلالة)": (16.94, 54.00),
    "Piraeus, Greece (بيرايوس - اليونان)": (37.94, 23.64),
    "Rotterdam, Netherlands (روتردام)": (51.95, 4.14),
    "Hamburg, Germany (هامبورغ)": (53.54, 9.99),
    "Antwerp, Belgium (أنتويرب)": (51.23, 4.40),
    "Barcelona, Spain (برشلونة)": (41.35, 2.17),
    "Valencia, Spain (فالنسيا)": (39.45, -0.32),
    "Gibraltar (جبل طارق)": (36.14, -5.35),
    "Istanbul, Turkey (إسطنبول)": (41.01, 28.97),
    "Singapore (سنغافورة)": (1.28, 103.85),
    "Shanghai, China (شانغهاي)": (31.23, 121.47),
    "Hong Kong (هونغ كونغ)": (22.32, 114.17),
    "Busan, South Korea (بوسان)": (35.10, 129.04),
    "Los Angeles, USA (لوس أنجلوس)": (33.74, -118.27),
    "New York, USA (نيويورك)": (40.66, -74.13),
    "Durban, South Africa (دوربان)": (-29.87, 31.02),
    "Sydney, Australia (سيدني)": (-33.86, 151.21)
}

PORTS = {f"{name} [{lat:.2f}°, {lon:.2f}°]": (lat, lon) for name, (lat, lon) in RAW_PORTS.items()}

# دالة حساب المسار والمسافة البحرية
@st.cache_data
def get_real_sea_route(origin_lat, origin_lon, dest_lat, dest_lon):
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
    phi1, phi2 = np.radians(origin_lat), np.radians(dest_lat)
    delta_phi = np.radians(dest_lat - origin_lat)
    delta_lambda = np.radians(dest_lon - origin_lon)
    a = np.sin(delta_phi / 2.0)**2 + np.cos(phi1) * np.cos(phi2) * np.sin(delta_lambda / 2.0)**2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    return [(origin_lat, origin_lon), (dest_lat, dest_lon)], R * c * 1.3

# --- الهيدر الزجاجي الفخم في أعلى الواجهة ---
st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(11, 25, 44, 0.85), rgba(30, 62, 98, 0.85)), 
                    url('https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=1200');
        background-size: cover;
        background-position: center;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        border: 1px solid rgba(255, 255, 255, 0.18);
        text-align: center;
        margin-bottom: 25px;">
        <h1 style="color: #00E5FF; font-weight: 800; font-size: 32px; margin: 0; text-shadow: 0 0 10px rgba(0,229,255,0.5);">
            🚢 NAVI-ETA | Dynamic Maritime Intelligence Platform
        </h1>
        <p style="color: #E0E0E0; font-size: 16px; margin-top: 10px; font-weight: 500;">
            AI-Powered Dynamic Vessel Tracking & Precision Remaining ETA Analytics
        </p>
    </div>
""", unsafe_allow_html=True)

# --- الشريط الجانبي ---
with st.sidebar:
    st.markdown("""
        <div style="text-align: center; margin-bottom: 15px;">
            <div class="nav-icon-container">🚢</div>
            <p style="color: #00E5FF; font-weight: bold; margin-top: 5px; font-size: 12px; letter-spacing: 1px;">LIVE MARITIME MONITOR</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.header("⚙️ Vessel Parameters")
    mmsi = st.text_input("Vessel MMSI (ID):", "235012345")
    sog = st.slider("Speed Over Ground (SOG - Knots):", 1.0, 35.0, 14.0)
    cog = st.number_input("Course Over Ground (COG - Degrees):", 0.0, 360.0, 280.0)
    wind_speed = st.slider("Wind Speed (kph):", 0.0, 100.0, 12.5)
    
    st.divider()
    st.header("📍 Route Selection")
    orig_selection = st.selectbox("Origin Port (ميناء المغادرة):", list(PORTS.keys()), index=0)
    dest_selection = st.selectbox("Destination Port (ميناء الوصول):", list(PORTS.keys()), index=23)
    
    orig_lat, orig_lon = PORTS[orig_selection]
    dest_lat, dest_lon = PORTS[dest_selection]

    st.divider()
    st.header("🛰️ Live Vessel Position")
    st.caption("أدخل إحداثيات السفينة الحالية في منتصف البحر:")
    vessel_lat = st.number_input("Current Latitude (خط العرض):", value=float(orig_lat), format="%.4f")
    vessel_lon = st.number_input("Current Longitude (خط الطول):", value=float(orig_lon), format="%.4f")

# الحسابات الملاحية
total_route_points, total_dist_km = get_real_sea_route(orig_lat, orig_lon, dest_lat, dest_lon)
# تم تعديل هذا السطر ليضمن حساب المسار البحري المتعرج الحقيقي بدقة للمتبقي من موقع السفينة الحالي للوجهة
rem_route_points, rem_dist_km = get_real_sea_route(vessel_lat, vessel_lon, dest_lat, dest_lon)

speed_kph = sog * 1.852
weather_delay_factor = 1.0 + (wind_speed / 200.0)

total_hours = (total_dist_km / speed_kph if speed_kph > 0 else 0) * weather_delay_factor + (24.0 if total_dist_km > 3000 else 6.0)
total_days = total_hours / 24.0

rem_hours = (rem_dist_km / speed_kph if speed_kph > 0 else 0) * weather_delay_factor + (12.0 if rem_dist_km > 1000 else 4.0)
rem_days = rem_hours / 24.0

# عرض البطاقات الحسابية
st.markdown("### 📊 Journey Metrics Summary")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "⏳ Remaining ETA (الوقت المتبقي)", 
        f"{rem_days:.1f} Days" if rem_days >= 2 else f"{rem_hours:.1f} Hours",
        f"Total Voyage: {total_days:.1f} Days"
    )

with col2:
    st.metric(
        "📍 Remaining Distance (المسافة المتبقية)", 
        f"{rem_dist_km:,.0f} km",
        f"Total Distance: {total_dist_km:,.0f} km"
    )

with col3:
    st.metric("🛥️ Sailing Speed", f"{sog} Knots", f"({speed_kph:.1f} km/h)")

with col4:
    if wind_speed >= 40:
        st.metric("🌪️ Weather Status", f"{wind_speed} kph", "⚠️ Severe Storm", delta_color="inverse")
    elif wind_speed >= 25:
        st.metric("⚡ Weather Status", f"{wind_speed} kph", "⚠️ Moderate Wind", delta_color="off")
    else:
        st.metric("🌤️ Weather Status", f"{wind_speed} kph", "✅ Clear Sea", delta_color="normal")

st.divider()

# الخريطة التفاعلية
st.subheader("🗺️ Live Interactive Maritime Navigation Map")

# اللون الأخضر الملاحي النيون للطقس الآمن
line_color = "#e74c3c" if wind_speed >= 40 else ("#f39c12" if wind_speed >= 25 else "#2ecc71")

m = folium.Map(
    location=[vessel_lat, vessel_lon], 
    zoom_start=3, 
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri"
)

folium.Marker(
    location=[orig_lat, orig_lon], 
    popup=f"<b>Origin Port:</b><br>{orig_selection}", 
    icon=folium.Icon(color="gray", icon="anchor", prefix="fa")
).add_to(m)

folium.Marker(
    location=[vessel_lat, vessel_lon], 
    popup=f"<b>Live Vessel Position:</b><br>Lat: {vessel_lat:.4f}, Lon: {vessel_lon:.4f}", 
    icon=folium.Icon(color="blue", icon="ship", prefix="fa")
).add_to(m)

folium.Marker(
    location=[dest_lat, dest_lon], 
    popup=f"<b>Destination Port:</b><br>{dest_selection}", 
    icon=folium.Icon(color="red", icon="flag", prefix="fa")
).add_to(m)

folium.PolyLine(
    rem_route_points, 
    color=line_color, 
    weight=5, 
    opacity=0.85,
    tooltip=f"Remaining Sea Route to Destination"
).add_to(m)

m.save("st_map.html")
with open("st_map.html", "r", encoding="utf-8") as f:
    html_data = f.read()

components.html(html_data, height=520, scrolling=False)