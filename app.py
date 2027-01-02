import html
import re
import folium
from streamlit_folium import st_folium
import streamlit.components.v1 as components
import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.express as px
import plotly.graph_objects as go


AIR = "https://air-quality-api.open-meteo.com/v1/air-quality"
GEO = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER = "https://api.open-meteo.com/v1/forecast"

POLLUTANTS = {
    "pm2_5": ("PM2.5", "Fine airborne particles"),
    "pm10": ("PM10", "Coarse airborne particles"),
    "carbon_monoxide": ("CO", "Combustion gas"),
    "nitrogen_dioxide": ("NO2", "Traffic pollution"),
    "sulphur_dioxide": ("SO2", "Industrial emissions"),
    "ozone": ("O3", "Ground-level ozone"),
    "dust": ("Dust", "Mineral particles")
}

WEATHER_FIELDS = [
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation",
    "surface_pressure"
]
import plotly.express as px
import plotly.graph_objects as go


AIR = "https://air-quality-api.open-meteo.com/v1/air-quality"
GEO = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER = "https://api.open-meteo.com/v1/forecast"

POLLUTANTS = {
    "pm2_5": ("PM2.5", "Fine airborne particles"),
    "pm10": ("PM10", "Coarse airborne particles"),
    "carbon_monoxide": ("CO", "Combustion gas"),
    "nitrogen_dioxide": ("NO2", "Traffic pollution"),
    "sulphur_dioxide": ("SO2", "Industrial emissions"),
    "ozone": ("O3", "Ground-level ozone"),
    "dust": ("Dust", "Mineral particles")
}

WEATHER_FIELDS = [
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation",
    "surface_pressure"
]
st.set_page_config(
    page_title="AirSense AI | Atmosphere Lab",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp {
    background: radial-gradient(ellipse at 15% 0%, #29292e 0%, #19191d 38%, #111114 82%);
    color: #f2f2f3;
}
[data-testid="stHeader"] { background: rgba(17,17,20,.9); }
[data-testid="stSidebar"] { background: #1b1b1f; border-right: 1px solid #39393f; }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #29292f, #202025);
    border: 1px solid #3b3b43; border-radius: 19px; padding: 16px;
    box-shadow: 0 10px 25px #0002;
}
h1, h2, h3 { color: #f2f2f3 !important; letter-spacing: -.02em; }
[data-testid="stCaptionContainer"] { color: #b6b6bd; }
.hero {
    padding: 30px 32px; border-radius: 24px;
    background: linear-gradient(115deg, #2a2a30, #1d1d21 70%);
    border: 1px solid #46464e; border-top: 3px solid #df7076;
    margin-bottom: 24px;
}
.hero p { color: #c5c5ca; margin: 0; }
.stButton > button { border-radius: 12px; border: 1px solid #62626a; color: #f4f4f5; }
.stButton > button[kind="primary"] { background: #a63f48; border-color: #d56b73; }
[data-testid="stSelectbox"] label, [data-testid="stTextInput"] label {
    color: #c8c8ce; font-weight: 600;
}
.nav-brand { display:flex; align-items: baseline; gap:12px; flex-wrap:wrap;
    margin: 0 0 16px; padding: 0 0 14px; border-bottom: 1px solid #414149; }
.nav-brand strong { color:#fafafa; font-size: 28px; letter-spacing:.06em; }
.nav-brand span { color:#b8b8c0; font-size:12px; text-transform:uppercase; letter-spacing:.16em; }
.nav-brand i { color:#df7076; font-style:normal; }
.map-country-card { position:relative; isolation:isolate; overflow:hidden; min-height:172px;
    padding:26px 30px; border:1px solid #53535b; border-radius:22px;
    background:#242429; margin:18px 0 24px; }
.map-country-card .map-flag { position:absolute; z-index:-2; inset:0; width:100%; height:100%;
    object-fit:fill; opacity:.52; transform:scale(1); animation:flag-wave 7s ease-in-out infinite;
    transform-origin:center; pointer-events:none; }
.map-country-card::before { content:""; position:absolute; inset:0; z-index:-1;
    background:linear-gradient(90deg,rgba(20,20,24,.90) 0%, rgba(20,20,24,.43) 45%, rgba(20,20,24,.15) 100%); }
.map-country-card .eyebrow { color:#dfb5b8; font-size:12px; letter-spacing:.19em; font-weight:700; }
.map-country-card h2 { font-size: clamp(24px,4vw,34px); margin:7px 0 5px; }
.map-country-card p { margin:0 0 10px; color:#ededee; text-shadow:0 1px 4px #000; }
.map-country-card .reading { display:inline-flex; padding:6px 11px; border-radius:99px;
    border:1px solid #bdbdc6; background:#161619c9; color:#f5f5f6; font-size:13px; }
@keyframes flag-wave { 0%,100% { transform:scale(1) skewY(-.22deg); }
   50% { transform:scale(1) skewY(.22deg); } }
.map-country-card.motion-paused .map-flag { animation:none !important; }
@media (max-width:640px) { .hero, .map-country-card { padding:20px; } }
/* Decorative atmospheric rails: independent of content and controls. */
.stApp { --air-tone:#a8b4bb; --air-haze:.22; --air-drift:14s; }
.stApp:has(.airscape-state[data-air="good"]) { --air-tone:#88c6b3; --air-haze:.13; --air-drift:17s; }
.stApp:has(.airscape-state[data-air="moderate"]) { --air-tone:#d0af77; --air-haze:.35; --air-drift:13s; }
.stApp:has(.airscape-state[data-air="poor"]) { --air-tone:#e28478; --air-haze:.68; --air-drift:9s; }
.airscape { position:fixed; top:60px; bottom:0; width:clamp(90px,9.5vw,156px); pointer-events:none;
    overflow:hidden; z-index:1; color:var(--air-tone); }
.airscape.left { left:0; background:linear-gradient(90deg,#141417,transparent); }
.airscape.right { right:0; background:linear-gradient(270deg,#141417,transparent); }
.airscape .rail-label { position:absolute; top:5%; left:50%; transform:translateX(-50%);
    font-size:9px; font-weight:700; letter-spacing:.23em; color:var(--air-tone);
    white-space:nowrap; opacity:.8; }
.airscape .rail-grid { position:absolute; inset:0; opacity:.24;
    background:repeating-linear-gradient(0deg,transparent 0 62px,#81818c22 62px 63px); }
.airscape .rail-orbit { position:absolute; left:50%; top:21%; width:105px; height:105px;
    transform:translate(-50%,-50%); border:1px solid color-mix(in srgb,var(--air-tone) 35%,transparent);
    border-radius:50%; background:radial-gradient(circle,color-mix(in srgb,var(--air-tone) 13%,transparent),transparent 67%); }
.airscape .rail-orbit::before, .airscape .rail-orbit::after { content:""; position:absolute; inset:12px;
    border:1px dashed currentColor; opacity:.5; border-radius:50%; animation:rail-spin 22s linear infinite; }
.airscape .rail-orbit::after { inset:25px; animation-direction:reverse; animation-duration:12s; opacity:.35; }
.airscape .rail-orbit span {position:absolute; inset:0; display:grid; place-items:center; font-size:10px; letter-spacing:.12em; }
.airscape .rail-scene {position:absolute; bottom:0; width:100%; height:45%; min-height:190px; opacity:.8;}
.airscape .haze {opacity:var(--air-haze); animation:rail-haze 8s ease-in-out infinite alternate; transform-origin:center;}
.airscape .flow {stroke-dasharray:9 12; animation:rail-flow 13s linear infinite;}
.airscape .bubble {position:absolute; top:var(--top); left:var(--left); width:var(--size); height:var(--size);
    border:1px solid currentColor; border-radius:50%; box-shadow:inset 0 0 7px currentColor,0 0 9px currentColor;
    opacity:.22; animation:rail-bubble var(--air-drift) linear infinite; animation-delay:var(--delay);}
.airscape .bubble:nth-child(3n) {background:currentColor;width:3px;height:3px;box-shadow:0 0 9px currentColor;}
.airscape .rail-index{position:absolute; bottom:5%; left:50%; transform:translateX(-50%);
    font-size:9px;letter-spacing:.12em;white-space:nowrap;opacity:.6;}
@keyframes rail-spin {to{transform:rotate(360deg);}}
@keyframes rail-flow {to{stroke-dashoffset:-160;}}
@keyframes rail-haze {0%{transform:translate(-5px,8px) scale(.93);}100%{transform:translate(8px,-14px) scale(1.1);}}
@keyframes rail-bubble {0%{transform:translate(0,60px) scale(.65);opacity:0;}20%{opacity:.42;}
    80%{opacity:.32;}100%{transform:translate(24px,-210px) scale(1.15);opacity:0;}}
.stApp:has(.airscape-state[data-motion="off"]) .airscape * {animation-play-state:paused !important;}
@media(min-width:1180px) {
    [data-testid="stMainBlockContainer"] { padding-left:clamp(110px,10.5vw,174px); padding-right:clamp(110px,10.5vw,174px); }
}
@media(max-width:1179px) {
    .airscape { width:30px; opacity:.64; } .airscape .rail-label,.airscape .rail-orbit,.airscape .rail-index,.airscape .rail-scene {display:none;}
}
@media(max-width:640px) {.airscape{display:none;}}

/* One continuous illustrated strip, scrolling with the page instead of viewport. */
[data-testid="stMainBlockContainer"] { position:relative; isolation:isolate; }
[data-testid="stMainBlockContainer"] :has(.airscape):not(.airscape) { position:static !important; }
.airscape { position:absolute; top:0; bottom:0; height:auto; z-index:0; overflow:hidden; }
.airscape .rail-label { top:32px; }
.airscape .rail-orbit { top:145px; }
.airscape .rail-scene { top: min(250px,18%); bottom:auto; height:min(270px,22%); min-height:0; }
.airscape .rail-vista { position:absolute; left:0; width:100%; height:min(230px,19%); opacity:.84; }
.airscape .rail-vista.mid { top:47%; }
.airscape .rail-vista.end { top:77%; }

.airscape .rail-orbit {top:4%; }
.airscape .rail-scene {top:9%;height:min(245px,12%);}
.airscape .rail-vista {height:min(190px,10%);}
.airscape .rail-vista.extra-a {top:23%;}
.airscape .rail-vista.extra-b {top:35%;}
.airscape .rail-vista.mid {top:47%;}
.airscape .rail-vista.extra-c {top:60%;}
.airscape .rail-vista.end {top:73%;}
.airscape .rail-vista.extra-d {top:86%;}

.airscape .rail-grid {opacity:.4;background:repeating-linear-gradient(0deg, transparent 0 62px,currentColor 62px 63px);
    mask-image:linear-gradient(90deg,transparent,#0007,transparent);}
.airscape .rail-vista {opacity:1;filter:drop-shadow(0 0 7px color-mix(in srgb,var(--air-tone) 24%,transparent));}
.airscape .rail-vista text {font-weight:700;font-size:9px;}
.airscape .rail-scene {opacity:.93;}
.airscape .bubble {opacity:.35; border-width:1.5px;}
.airscape .rail-beacon {position:absolute; left:50%; top:var(--at); width:42px; height:42px; margin-left:-21px;
    border:1px solid currentColor; opacity:.5; border-radius:50%;
    background:radial-gradient(circle,currentColor 0 1.5px,transparent 2.5px);
    animation:rail-beacon 5s ease-in-out infinite;}
.airscape .rail-beacon::before {content:"";position:absolute;inset:7px;border:1px dashed currentColor;border-radius:50%;animation:rail-spin 18s linear infinite;}
@keyframes rail-beacon {0%,100% {transform:scale(.95);opacity:.35;}50%{transform:scale(1.14);opacity:.68;}}
@media(max-width:1179px){.airscape .rail-beacon{display:none;}}
.stApp:has(.welcome) .rail-beacon{display:none}

.airscape .rail-vista .soft-spin {transform-origin:75px 75px;animation:rail-spin 13s linear infinite;}
.airscape .rail-vista .float-art {transform-origin:center;animation:rail-haze 6s ease-in-out infinite alternate;}
.stApp:has(.welcome) .rail-vista{display:none}
.stApp:has(.welcome) .rail-scene{top:35%;height:48%}
.stApp:has(.welcome) .rail-orbit{top:18%}

.airscape .rail-current { position:absolute; top:220px; left:0; width:100%; height:calc(100% - 260px);
    opacity:.30; pointer-events:none; }
.airscape .rail-current path {stroke-dasharray:3 10; animation:rail-flow 25s linear infinite;}
.airscape .rail-index { bottom:35px; }
@media(max-width:1179px){.airscape .rail-vista,.airscape .rail-current{display:none;}}

[data-testid="stHeader"] { background:linear-gradient(90deg,#171719ee,#202024d9,#171719ee); }
[data-testid="stMetric"] { transition:transform .22s ease,border-color .22s ease; }
[data-testid="stMetric"]:hover {transform:translateY(-3px);border-color:#888891;}
.hero { background:linear-gradient(120deg,#313137,#232329 55%,#2e272b); }
/* Graphite liquid-glass inspired surfaces: layered translucency and light refraction. */
.stApp {
  background:radial-gradient(ellipse at 8% 5%,#43434a77,transparent 38%),
    radial-gradient(ellipse at 92% 30%,#48424e4d,transparent 41%),
    linear-gradient(150deg,#1c1d21 0%,#15161a 52%,#25252a 100%);
}
.stApp [data-testid="stMetric"], .hero, [data-testid="stAlert"], [data-testid="stExpander"] {
  background:linear-gradient(140deg,#ffffff17 0%,#ffffff07 47%,#aeb5c00d 100%) !important;
  border:1px solid #ffffff29 !important;
  border-radius:23px !important;
  box-shadow:inset 0 1.5px 0 #ffffff26,inset 0 -1px 0 #ffffff0c,0 10px 30px #0003 !important;
  backdrop-filter:blur(15px) saturate(1.2);
}
[data-testid="stMetric"] {padding:18px!important;}
[data-testid="stMetric"]:hover {border-color:#ffffff65!important;background:#ffffff12!important;}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stTextInput"] [data-baseweb="input"],
.stApp [data-testid="stNumberInput"] [data-baseweb="input"],
.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
.stApp [data-testid="stDateInput"] [data-baseweb="input"] {
  background:linear-gradient(135deg,#ffffff18,#ffffff06)!important;
  border:1px solid #ffffff28!important;border-radius:18px!important;
  box-shadow:inset 0 1px 0 #ffffff22,0 5px 14px #0002;
  backdrop-filter:blur(12px);
}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover,
.stApp [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {border-color:#eeeeee6b!important;}
.stApp .stButton > button, .stApp [data-testid="stDownloadButton"] > button {
  border-radius:99px!important;border:1px solid #ffffff30!important;
  background:linear-gradient(145deg,#ffffff19,#ffffff08)!important;
  box-shadow:inset 0 1px 0 #ffffff32,0 6px 16px #0003;
  backdrop-filter:blur(12px);transition:transform .18s, border-color .18s,background .18s;
}
.stApp .stButton > button:hover,.stApp [data-testid="stDownloadButton"] > button:hover{
  transform:translateY(-1px);border-color:#ffffff70!important;background:#ffffff1b!important;
}
.stApp .stButton > button[kind="primary"]{background:linear-gradient(145deg,#d07980,#934752)!important;}
.stApp [data-testid="stPlotlyChart"] {padding:12px 10px 7px;border:1px solid #ffffff16;border-radius:23px;
  background:linear-gradient(145deg,#ffffff08,#ffffff02);box-shadow:inset 0 1px 0 #ffffff15,0 10px 24px #0002;}
.stApp [data-testid="stDataFrame"] {border-radius:19px;overflow:hidden;}
.nav-brand {padding:17px 22px;margin:0 0 15px;border:1px solid #ffffff20;border-radius:25px;
  background:linear-gradient(115deg,#ffffff16,#ffffff06);box-shadow:inset 0 1px 0 #ffffff30,0 9px 22px #0002;}
.map-country-card {border-radius:26px;border-color:#ffffff44;box-shadow:inset 0 1px 0 #ffffff40,0 10px 29px #0005;}
.airscape .rail-leaf {position:absolute;left:var(--lx);top:var(--ly);width:37px;height:46px;opacity:.52;
  animation:leaf-sway 9s ease-in-out infinite;animation-delay:var(--lag);transform-origin:50% 84%;}
.airscape .rail-leaf svg {overflow:visible;width:100%;height:100%;}
.airscape .rail-leaf path:first-child {fill:currentColor;fill-opacity:.28;stroke:currentColor;stroke-width:1.2;}
.airscape .rail-leaf path:nth-child(2){fill:none;stroke:currentColor;stroke-width:.9;stroke-opacity:.85;}
@keyframes leaf-sway {0%,100%{transform:translate(-5px,3px) rotate(-22deg);}50%{transform:translate(10px,-13px) rotate(18deg);}}
.stApp:has(.airscape-state[data-air="poor"]) .rail-leaf {opacity:.35;}
.stApp:has(.airscape-state[data-air="good"]) .rail-leaf {opacity:.83;}
@media(max-width:1179px){.airscape .rail-leaf{display:none;}}

/* High-definition liquid glass: a visibly refractive rim over a luminous graphite backdrop. */
.stApp {
  background: radial-gradient(ellipse at 9% 17%,#7776806b,transparent 37%),
    radial-gradient(ellipse at 84% 8%,#77727d52,transparent 32%),
    radial-gradient(ellipse at 64% 48%,#5d536174,transparent 48%),
    radial-gradient(ellipse at 18% 90%,#777a8152,transparent 35%),
    linear-gradient(145deg,#24252b,#15161b 48%,#323139 100%);
}
.nav-brand, .hero, .stApp [data-testid="stMetric"], .stApp [data-testid="stAlert"],
.stApp [data-testid="stExpander"], .stApp [data-testid="stPlotlyChart"] {
  position:relative;
  background:radial-gradient(ellipse at 15% 0%,#ffffff26,transparent 47%),
      radial-gradient(ellipse at 100% 95%,#d8dbe31a,transparent 42%),
      linear-gradient(145deg,#90909e40,#b7b9c11a 44%,#3d3e4870)!important;
  border:1px solid #f1f2f55c!important;border-radius:30px!important;
  box-shadow:inset 0 2px 1px #ffffff52,inset 1px 0 1px #ffffff25,
      inset 0 -2px 2px #ffffff17,0 5px 0 #0000000b,0 14px 30px #0005!important;
  backdrop-filter:blur(22px) saturate(1.4);
}
.nav-brand {overflow:hidden;border-radius:38px!important;padding:20px 28px;}
.nav-brand::after,.hero::after {
  content:"";position:absolute;inset:-22% -18%;pointer-events:none;
  border-radius:45% 55% 55% 45% / 48% 65% 35% 52%;
  border-top:2px solid #ffffff35;background:linear-gradient(115deg,transparent 35%,#ffffff0c 47%,#ffffff18 49%,transparent 59%);
  transform:rotate(-10deg);animation:glass-sweep 11s ease-in-out infinite alternate;
}
.hero {overflow:hidden;border-radius:44px 32px 44px 32px!important;}
.hero h1,.hero p,.nav-brand strong,.nav-brand span{position:relative;z-index:1;}
@keyframes glass-sweep{0%{transform:translateX(-15%) rotate(-10deg);}100%{transform:translateX(15%) rotate(4deg);}}
.stApp [data-testid="stMetric"] {padding:20px!important;border-radius:31px!important;}
.stApp [data-testid="stMetric"]:hover {transform:translateY(-3px);border-color:#fafafa9c!important;}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stTextInput"] [data-baseweb="input"],
.stApp [data-testid="stNumberInput"] [data-baseweb="input"],
.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
.stApp [data-testid="stDateInput"] [data-baseweb="input"] {
   min-height:48px;border-radius:999px!important;
   background:radial-gradient(ellipse at 23% 0%,#ffffff35,transparent 58%),
      linear-gradient(160deg,#85859452,#41434f96 65%,#77798645)!important;
   border:1px solid #f4f5f65e!important;
   box-shadow:inset 0 2px 1px #ffffff56,inset 0 -1px 2px #ffffff26,0 8px 18px #0005!important;
}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
.stApp [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {
   border-color:#ffffffbd!important;box-shadow:0 0 0 3px #f4f4f422,inset 0 2px 1px #ffffff6a,0 8px 20px #0005!important;
}
.stApp .stButton > button,.stApp [data-testid="stDownloadButton"] > button {
   min-height:43px;padding:10px 22px!important;border:1px solid #ffffff70!important;
   background:radial-gradient(ellipse at 22% 0%,#ffffff45,transparent 56%),
       linear-gradient(155deg,#9696a45c,#47495680 62%,#a9a9b43b)!important;
   box-shadow:inset 0 2px 1px #ffffff64,inset 0 -1px 1px #ffffff29,0 7px 19px #0005!important;
}
.stApp .stButton > button[kind="primary"]{
   background:radial-gradient(ellipse at 25% 0%,#ffdce16c,transparent 55%),linear-gradient(150deg,#bc717c,#81434c)!important;
}

/* Current Streamlit uses React Aria inputs, not only BaseWeb. */
.stApp [data-testid="stSelectbox"] .react-aria-ComboBox > [role="group"],
.stApp [data-testid="stTextInputRootElement"],
.stApp [data-testid="stNumberInput"] [role="group"],
.stApp [data-testid="stMultiSelect"] [role="group"],
.stApp [data-testid="stDateInput"] [role="group"] {
  min-height:51px!important; border-radius:999px!important;
  border:1px solid #f4f5ff85!important;
  background:radial-gradient(ellipse at 14% 0%,#ffffff48,transparent 55%),
    linear-gradient(155deg,#9c9cad66 0%,#5c5e6c96 58%,#999baa4d)!important;
  box-shadow:inset 0 2px 1px #ffffff77,inset 0 -2px 2px #ffffff25,0 7px 19px #0005!important;
  backdrop-filter:blur(25px) saturate(1.4);
  transition:box-shadow .2s ease,border-color .2s ease;
}
.stApp [data-testid="stSelectbox"] .react-aria-ComboBox > [role="group"]:hover,
.stApp [data-testid="stTextInputRootElement"]:focus-within {
  border-color:#ffffffd9!important;
  box-shadow:inset 0 2px 1px #ffffff84,0 0 0 3px #ffffff24,0 10px 22px #0005!important;
}
.stApp [data-testid="stSelectbox"] input[role="combobox"],.stApp [data-testid="stTextInputField"] {
  padding-left:17px!important;background:transparent!important;font-weight:600;color:#f5f5f7!important;
}
.stApp [data-testid="stSelectbox"] [role="group"] button {
  margin:5px!important; width:36px!important; height:36px!important;border-radius:50%!important;
  background:linear-gradient(145deg,#ffffff25,#ffffff09)!important;
  border:1px solid #ffffff27!important;box-shadow:inset 0 1px 0 #ffffff45;
}
.react-aria-Popover:has([role="listbox"]), [role="listbox"][data-rac] {
  border-radius:24px!important;border:1px solid #ffffff55!important;
  background:linear-gradient(145deg,#5f606bf2,#2c2e36f5)!important;
  backdrop-filter:blur(22px) saturate(1.3);box-shadow:inset 0 1px 0 #ffffff40,0 14px 35px #0008!important;
  overflow:hidden;
}
[role="listbox"][data-rac] [role="option"] {border-radius:13px!important;margin:3px!important;}


/* Typography: modern system type, no external font requests. */
.stApp, .stApp input, .stApp textarea, .stApp button, .stApp select,
.stApp [data-testid="stMarkdownContainer"], .stApp [role="option"] {
  font-family:"Segoe UI Variable Text","Segoe UI",Arial,sans-serif!important;
  font-variant-numeric:tabular-nums;
}
.stApp h1,.stApp h2,.stApp h3,.nav-brand strong {
  font-family:"Segoe UI Variable Display","Segoe UI",Arial,sans-serif!important;
  font-weight:700!important;letter-spacing:-.025em!important;line-height:1.18!important;
}
.stApp h1 {font-size:clamp(30px,3.2vw,47px)!important;}
.stApp h2 {font-size:clamp(25px,2.4vw,36px)!important;}
.stApp h3 {font-size:clamp(21px,1.9vw,28px)!important;}
.nav-brand strong {font-size:30px!important;letter-spacing:.035em!important;}
.nav-brand span {font-size:12px!important;letter-spacing:.16em!important;color:#d5d5dd!important;}
.stApp [data-testid="stWidgetLabel"] p {font-size:14px!important;font-weight:600!important;color:#e2e2ea!important;letter-spacing:.012em;}
.stApp input[role="combobox"],.stApp [data-testid="stTextInputField"] {font-size:15px!important;}
.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stCaptionContainer"] p {font-size:13px!important;color:#c7c9d3!important;line-height:1.55!important;}
.stApp [data-testid="stMetricValue"] {font-family:"Segoe UI Variable Display","Segoe UI",Arial,sans-serif!important;font-weight:650!important;letter-spacing:-.04em;}
.stApp [data-testid="stMetricLabel"] {color:#e1e1ea!important;font-weight:600!important;}
.stApp p {line-height:1.55;}
.stApp .welcome h1 {font-size:clamp(44px,6.7vw,84px)!important;letter-spacing:.055em!important;}


/* Matte air currents through the central content; deliberately no glow, glare or rays. */
[data-testid="stMainBlockContainer"] :has(.midfield-flow):not(.midfield-flow) {position:static!important;}
.midfield-flow {
  position:absolute;top:0;bottom:0;left:10%;right:10%;pointer-events:none;
  z-index:2;overflow:hidden;color:var(--air-tone);opacity:.42;
}
.midfield-ribbon {position:absolute;top:var(--where);left:0;width:100%;height:126px;overflow:visible;opacity:.65;}
.midfield-ribbon .wind-faint {fill:none;stroke:currentColor;stroke-width:1;stroke-opacity:.32;vector-effect:non-scaling-stroke;}
.midfield-ribbon .wind-dots {fill:none;stroke:currentColor;stroke-width:1.4;stroke-opacity:.7;stroke-dasharray:2 16;
  animation:midfield-drift 16s linear infinite;vector-effect:non-scaling-stroke;}
.midfield-ribbon .wind-dots.reverse {animation-direction:reverse;animation-duration:20s;stroke-dasharray:9 40;}
.midfield-ribbon .leaf-fly {animation:midfield-leaf 14s linear infinite;transform-origin:0 0;opacity:.65;}
.midfield-ribbon .leaf-fly.delay {animation-delay:-7s;}
.midfield-flow,.midfield-flow * {box-shadow:none!important;text-shadow:none!important;filter:none!important;background-image:none!important;}
@keyframes midfield-drift {to{stroke-dashoffset:-420;}}
@keyframes midfield-leaf {0%{transform:translate(0px,0px) rotate(-8deg);opacity:0;}15%{opacity:.65;}
  50%{transform:translate(500px,-24px) rotate(12deg);}85%{opacity:.65;}100%{transform:translate(1020px,8px) rotate(-12deg);opacity:0;}}
.midfield-ribbon:nth-child(even){transform:scaleX(-1);}

/* Continuous illustrated bridges join the side forests and city to the center. Matte only. */
.midfield-flow {left:0;right:0;opacity:.55;}
.midfield-ribbon {height:145px;opacity:.76;}
.midfield-ribbon .bridge-detail {fill:none;stroke:currentColor;stroke-width:1.15;stroke-opacity:.75;stroke-linecap:round;stroke-linejoin:round;}
.midfield-flow {opacity:.68;}
.midfield-ribbon {height:min(145px,12%);opacity:.82;}
.midfield-ribbon .bridge-detail {stroke-width:1.6;stroke-opacity:.88;}
.midfield-ribbon .bridge-fill {fill-opacity:.24;}
@media(max-width:800px){.midfield-flow{opacity:.32;}}
.midfield-ribbon .bridge-fill {fill:currentColor;fill-opacity:.12;stroke:currentColor;stroke-width:1;stroke-opacity:.7;}
.midfield-ribbon .bridge-sway {transform-box:fill-box;transform-origin:center;animation:bridge-motion 9s ease-in-out infinite alternate;}
.midfield-ribbon .bridge-particles {animation:midfield-drift 19s linear infinite;stroke-dasharray:2 10;}
@keyframes bridge-motion {from{transform:translateY(-4px) rotate(-3deg);}to{transform:translateY(5px) rotate(3deg);}}
@media(max-width:800px){.midfield-flow{left:2%;right:2%;opacity:.32;}.midfield-ribbon{height:90px;}}

.stApp:has(.welcome) .midfield-ribbon:nth-child(n+3){display:none;}
@media(max-width:800px){.midfield-flow{left:3%;right:3%;opacity:.32;}.midfield-ribbon{height:90px;}}


/* Explicit decorative rows occupy their own space, never layer over content. */
.midfield-flow {display:none!important;}
.atmosphere-divider {width:100%;height:66px;position:relative;overflow:hidden;pointer-events:none;
    color:var(--air-tone);opacity:.85;margin:0;isolation:isolate;}
.atmosphere-divider svg {display:block;width:100%;height:66px;overflow:hidden;}
.atmosphere-divider .divider-line {fill:none;stroke:currentColor;stroke-width:1.1;stroke-opacity:.45;}
.atmosphere-divider .divider-line.secondary {stroke-opacity:.24;}

.atmosphere-scenes {position:relative;width:100%;height:105px;overflow:hidden;pointer-events:none;color:var(--air-tone);opacity:.87;}
.atmosphere-scenes svg {display:block;width:100%;height:100%;overflow:hidden;}
.atmosphere-scenes.compact {height:64px;}
.atmosphere-scenes .scene-dash {stroke-dasharray:6 10;animation:rail-flow 14s linear infinite;}
.atmosphere-scenes .scene-float {transform-box:fill-box;transform-origin:center;animation:scene-float 5.5s ease-in-out infinite alternate;}
.atmosphere-scenes .scene-rotate {transform-origin:0 0;animation:rail-spin 18s linear infinite;}
@keyframes scene-float {from{transform:translateY(-2px);}to{transform:translateY(4px);}}
.atmosphere-scenes,.atmosphere-scenes * {box-shadow:none!important;filter:none!important;text-shadow:none!important;}
@media(max-width:640px){.atmosphere-scenes{height:70px;}.atmosphere-scenes.compact{height:52px;}}

.atmosphere-divider,.atmosphere-divider svg {height:84px;}
.atmosphere-divider.compact,.atmosphere-divider.compact svg {height:44px;}
.atmosphere-divider .divider-line.thin {stroke-opacity:.25;stroke-dasharray:4 9;}
.atmosphere-divider .divider-symbol {stroke-width:1.6;fill-opacity:.2;}

.atmosphere-divider .divider-dots {fill:none;stroke:currentColor;stroke-width:1.8;stroke-opacity:.8;
    stroke-dasharray:2 17;animation:midfield-drift 14s linear infinite;}
.atmosphere-divider .divider-symbol {fill:currentColor;fill-opacity:.13;stroke:currentColor;stroke-width:1.4;
    stroke-linecap:round;stroke-linejoin:round;stroke-opacity:.88;}
.atmosphere-divider,.atmosphere-divider * {box-shadow:none!important;text-shadow:none!important;filter:none!important;}
.airscape .rail-label {top:82px;}
.airscape .rail-orbit {top:160px;}
.airscape .rail-top-ornament {position:absolute;top:225px;left:18%;width:64%;height:70px;opacity:.81;}
.airscape .rail-top-ornament .top-wave {stroke-dasharray:5 8;animation:rail-flow 10s linear infinite;}
@media(max-width:1179px){.airscape .rail-top-ornament{display:none;}}
@media(max-width:640px){.atmosphere-divider,.atmosphere-divider svg{height:48px;}}


.stApp [class*="st-key-select_india_region"] button,.stApp [class*="st-key-select_world_region"] button {
    min-height:60px!important;font-size:18px!important;font-weight:700!important;letter-spacing:.02em;
    border-radius:30px!important;
}
.stApp [class*="st-key-select_india_region"] button[kind="primary"],
.stApp [class*="st-key-select_world_region"] button[kind="primary"]{
    border-color:#f3d4d7a1!important;
}

.stApp [data-testid="stAlert"]{border-radius:999px!important;}
.stApp [data-testid="stExpander"]{border-radius:28px!important;}
.stApp [data-testid="stPlotlyChart"]{border-radius:34px!important; padding:17px!important;}
.map-country-card {border-radius:36px!important; border:1px solid #ffffff62!important;
   box-shadow:inset 0 2px 1px #ffffff60,0 12px 30px #0006!important;}
.map-country-card::after {content:"";position:absolute;inset:0;pointer-events:none;border-radius:inherit;
   box-shadow:inset 0 2px 1px #ffffff75,inset 0 -2px 1px #ffffff24;
   background:linear-gradient(135deg,#ffffff2b,transparent 28%,transparent 72%,#ffffff17);}



/* Performance: only render decoration when it is near the viewport.
   Explicit row heights already define the space, so scrolling does not jump. */
.atmosphere-divider, .atmosphere-scenes {
  content-visibility:auto;
  contain-intrinsic-size:auto 72px;
}
.airscape .rail-vista, .airscape .rail-scene, .airscape .rail-top-ornament {
  contain:paint;
}

/* AIRSENSE_LIQUID_WALLPAPER: background only. Existing designs and controls untouched. */
[data-testid="stMainBlockContainer"]::before {
  content:""; position:absolute; top:0; bottom:0; left:0;
  width:100%; z-index:-1; pointer-events:none;
  background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%221600%22%20height%3D%221120%22%20viewBox%3D%220%200%201600%201120%22%3E%3Cdefs%3E%3ClinearGradient%20id%3D%22base%22%20x1%3D%220%22%20y1%3D%220%22%20x2%3D%221%22%20y2%3D%221%22%3E%3Cstop%20stop-color%3D%22%2317181b%22%2F%3E%3Cstop%20offset%3D%22.48%22%20stop-color%3D%22%2322252a%22%2F%3E%3Cstop%20offset%3D%221%22%20stop-color%3D%22%23101114%22%2F%3E%3C%2FlinearGradient%3E%3ClinearGradient%20id%3D%22satin%22%20x1%3D%220%22%20y1%3D%220%22%20x2%3D%221%22%20y2%3D%220%22%3E%3Cstop%20stop-color%3D%22%23111216%22%2F%3E%3Cstop%20offset%3D%22.14%22%20stop-color%3D%22%2333363c%22%2F%3E%3Cstop%20offset%3D%22.31%22%20stop-color%3D%22%23656b73%22%2F%3E%3Cstop%20offset%3D%22.42%22%20stop-color%3D%22%2333373e%22%2F%3E%3Cstop%20offset%3D%22.62%22%20stop-color%3D%22%231c1d22%22%2F%3E%3Cstop%20offset%3D%22.86%22%20stop-color%3D%22%23555960%22%2F%3E%3Cstop%20offset%3D%221%22%20stop-color%3D%22%2317191c%22%2F%3E%3C%2FlinearGradient%3E%3ClinearGradient%20id%3D%22sheen%22%20x1%3D%220%22%20y1%3D%220%22%20x2%3D%221%22%20y2%3D%220%22%3E%3Cstop%20stop-color%3D%22%2322242a%22%2F%3E%3Cstop%20offset%3D%22.43%22%20stop-color%3D%22%237e858c%22%2F%3E%3Cstop%20offset%3D%22.56%22%20stop-color%3D%22%23a5a9ae%22%2F%3E%3Cstop%20offset%3D%22.64%22%20stop-color%3D%22%2352565d%22%2F%3E%3Cstop%20offset%3D%221%22%20stop-color%3D%22%23191b1f%22%2F%3E%3C%2FlinearGradient%3E%3Cfilter%20id%3D%22soft%22%3E%3CfeGaussianBlur%20stdDeviation%3D%225%22%2F%3E%3C%2Ffilter%3E%3C%2Fdefs%3E%3Crect%20width%3D%221600%22%20height%3D%221120%22%20fill%3D%22url%28%23base%29%22%2F%3E%3Cpath%20d%3D%22M-361.5%2C-140%20L-358.5%2C-126%20L-354.1%2C-112%20L-348.0%2C-98%20L-339.7%2C-84%20L-329.2%2C-70%20L-316.4%2C-56%20L-301.2%2C-42%20L-283.9%2C-28%20L-264.7%2C-14%20L-243.9%2C0%20L-222.0%2C14%20L-199.5%2C28%20L-176.9%2C42%20L-154.9%2C56%20L-133.8%2C70%20L-114.4%2C84%20L-97.0%2C98%20L-82.0%2C112%20L-69.7%2C126%20L-60.3%2C140%20L-53.8%2C154%20L-50.2%2C168%20L-49.3%2C182%20L-50.7%2C196%20L-54.3%2C210%20L-59.4%2C224%20L-65.8%2C238%20L-72.9%2C252%20L-80.3%2C266%20L-87.6%2C280%20L-94.4%2C294%20L-100.5%2C308%20L-105.7%2C322%20L-110.0%2C336%20L-113.3%2C350%20L-115.8%2C364%20L-117.8%2C378%20L-119.5%2C392%20L-121.3%2C406%20L-123.7%2C420%20L-126.9%2C434%20L-131.3%2C448%20L-137.4%2C462%20L-145.4%2C476%20L-155.4%2C490%20L-167.6%2C504%20L-182.0%2C518%20L-198.4%2C532%20L-216.6%2C546%20L-236.3%2C560%20L-257.1%2C574%20L-278.4%2C588%20L-299.8%2C602%20L-320.8%2C616%20L-340.7%2C630%20L-359.2%2C644%20L-375.7%2C658%20L-389.9%2C672%20L-401.6%2C686%20L-410.6%2C700%20L-416.8%2C714%20L-420.3%2C728%20L-421.4%2C742%20L-420.2%2C756%20L-417.1%2C770%20L-412.6%2C784%20L-407.0%2C798%20L-400.8%2C812%20L-394.4%2C826%20L-388.2%2C840%20L-382.5%2C854%20L-377.6%2C868%20L-373.5%2C882%20L-370.4%2C896%20L-368.2%2C910%20L-366.6%2C924%20L-365.6%2C938%20L-364.6%2C952%20L-363.4%2C966%20L-361.5%2C980%20L-358.5%2C994%20L-354.1%2C1008%20L-348.0%2C1022%20L-339.7%2C1036%20L-329.2%2C1050%20L-316.4%2C1064%20L-301.2%2C1078%20L-283.9%2C1092%20L-264.7%2C1106%20L-243.9%2C1120%20L-222.0%2C1134%20L-199.5%2C1148%20L-176.9%2C1162%20L-154.9%2C1176%20L-133.8%2C1190%20L-114.4%2C1204%20L-97.0%2C1218%20L-82.0%2C1232%20L-69.7%2C1246%20L-60.3%2C1260%20L-53.8%2C1274%20L345.2%2C1274%20L351.5%2C1260%20L353.4%2C1246%20L350.3%2C1232%20L341.8%2C1218%20L327.6%2C1204%20L307.7%2C1190%20L282.1%2C1176%20L251.2%2C1162%20L215.4%2C1148%20L175.5%2C1134%20L132.4%2C1120%20L87.0%2C1106%20L40.5%2C1092%20L-5.9%2C1078%20L-50.9%2C1064%20L-93.5%2C1050%20L-132.4%2C1036%20L-166.7%2C1022%20L-195.5%2C1008%20L-218.1%2C994%20L-234.2%2C980%20L-243.4%2C966%20L-245.9%2C952%20L-241.8%2C938%20L-231.6%2C924%20L-216.0%2C910%20L-195.8%2C896%20L-171.9%2C882%20L-145.4%2C868%20L-117.3%2C854%20L-88.6%2C840%20L-60.4%2C826%20L-33.6%2C812%20L-9.0%2C798%20L12.7%2C784%20L31.3%2C770%20L46.2%2C756%20L57.4%2C742%20L65.0%2C728%20L69.3%2C714%20L70.5%2C700%20L69.1%2C686%20L65.7%2C672%20L60.8%2C658%20L55.1%2C644%20L49.2%2C630%20L43.5%2C616%20L38.5%2C602%20L34.7%2C588%20L32.2%2C574%20L31.2%2C560%20L31.9%2C546%20L34.1%2C532%20L37.7%2C518%20L42.7%2C504%20L48.8%2C490%20L55.7%2C476%20L63.3%2C462%20L71.3%2C448%20L79.7%2C434%20L88.3%2C420%20L97.0%2C406%20L106.0%2C392%20L115.2%2C378%20L124.9%2C364%20L135.2%2C350%20L146.2%2C336%20L158.2%2C322%20L171.3%2C308%20L185.6%2C294%20L201.1%2C280%20L217.6%2C266%20L235.1%2C252%20L253.2%2C238%20L271.5%2C224%20L289.5%2C210%20L306.5%2C196%20L322.0%2C182%20L335.1%2C168%20L345.2%2C154%20L351.5%2C140%20L353.4%2C126%20L350.3%2C112%20L341.8%2C98%20L327.6%2C84%20L307.7%2C70%20L282.1%2C56%20L251.2%2C42%20L215.4%2C28%20L175.5%2C14%20L132.4%2C0%20L87.0%2C-14%20L40.5%2C-28%20L-5.9%2C-42%20L-50.9%2C-56%20L-93.5%2C-70%20L-132.4%2C-84%20L-166.7%2C-98%20L-195.5%2C-112%20L-218.1%2C-126%20L-234.2%2C-140%20Z%22%20fill%3D%22url%28%23satin%29%22%20opacity%3D%22.82%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M-246.2%2C-140%20L-232.3%2C-126%20L-215.2%2C-112%20L-195.0%2C-98%20L-172.1%2C-84%20L-146.8%2C-70%20L-119.6%2C-56%20L-91.1%2C-42%20L-61.9%2C-28%20L-32.7%2C-14%20L-4.0%2C0%20L23.3%2C14%20L48.8%2C28%20L71.9%2C42%20L92.1%2C56%20L109.2%2C70%20L122.8%2C84%20L132.8%2C98%20L139.3%2C112%20L142.3%2C126%20L142.0%2C140%20L138.9%2C154%20L133.1%2C168%20L125.3%2C182%20L115.8%2C196%20L105.0%2C210%20L93.6%2C224%20L81.7%2C238%20L69.9%2C252%20L58.4%2C266%20L47.4%2C280%20L37.1%2C294%20L27.6%2C308%20L18.7%2C322%20L10.6%2C336%20L3.0%2C350%20L-4.3%2C364%20L-11.4%2C378%20L-18.6%2C392%20L-26.0%2C406%20L-33.8%2C420%20L-42.1%2C434%20L-51.1%2C448%20L-60.7%2C462%20L-71.0%2C476%20L-81.8%2C490%20L-93.0%2C504%20L-104.5%2C518%20L-116.1%2C532%20L-127.4%2C546%20L-138.4%2C560%20L-148.8%2C574%20L-158.4%2C588%20L-167.0%2C602%20L-174.7%2C616%20L-181.2%2C630%20L-186.7%2C644%20L-191.3%2C658%20L-195.0%2C672%20L-198.0%2C686%20L-200.7%2C700%20L-203.1%2C714%20L-205.5%2C728%20L-208.2%2C742%20L-211.3%2C756%20L-215.1%2C770%20L-219.5%2C784%20L-224.7%2C798%20L-230.5%2C812%20L-236.9%2C826%20L-243.5%2C840%20L-250.2%2C854%20L-256.6%2C868%20L-262.2%2C882%20L-266.7%2C896%20L-269.5%2C910%20L-270.3%2C924%20L-268.7%2C938%20L-264.3%2C952%20L-256.8%2C966%20L-246.2%2C980%20L-232.3%2C994%20L-215.2%2C1008%20L-195.0%2C1022%20L-172.1%2C1036%20L-146.8%2C1050%20L-119.6%2C1064%20L-91.1%2C1078%20L-61.9%2C1092%20L-32.7%2C1106%20L-4.0%2C1120%20L23.3%2C1134%20L48.8%2C1148%20L71.9%2C1162%20L92.1%2C1176%20L109.2%2C1190%20L122.8%2C1204%20L132.8%2C1218%20L139.3%2C1232%20L142.3%2C1246%20L142.0%2C1260%20L138.9%2C1274%20L230.6%2C1274%20L238.2%2C1260%20L242.5%2C1246%20L242.8%2C1232%20L238.9%2C1218%20L230.5%2C1204%20L217.5%2C1190%20L199.9%2C1176%20L177.8%2C1162%20L151.7%2C1148%20L122.0%2C1134%20L89.4%2C1120%20L54.6%2C1106%20L18.5%2C1092%20L-18.1%2C1078%20L-54.2%2C1064%20L-89.0%2C1050%20L-121.6%2C1036%20L-151.2%2C1022%20L-177.3%2C1008%20L-199.3%2C994%20L-216.8%2C980%20L-229.6%2C966%20L-237.8%2C952%20L-241.5%2C938%20L-240.9%2C924%20L-236.5%2C910%20L-228.9%2C896%20L-218.6%2C882%20L-206.3%2C868%20L-192.6%2C854%20L-178.4%2C840%20L-164.1%2C826%20L-150.4%2C812%20L-137.7%2C798%20L-126.4%2C784%20L-116.7%2C770%20L-108.8%2C756%20L-102.6%2C742%20L-98.1%2C728%20L-95.0%2C714%20L-93.1%2C700%20L-92.1%2C686%20L-91.6%2C672%20L-91.2%2C658%20L-90.6%2C644%20L-89.4%2C630%20L-87.5%2C616%20L-84.5%2C602%20L-80.5%2C588%20L-75.3%2C574%20L-69.0%2C560%20L-61.7%2C546%20L-53.5%2C532%20L-44.6%2C518%20L-35.3%2C504%20L-25.9%2C490%20L-16.4%2C476%20L-7.2%2C462%20L1.8%2C448%20L10.2%2C434%20L18.3%2C420%20L25.9%2C406%20L33.2%2C392%20L40.3%2C378%20L47.5%2C364%20L55.1%2C350%20L63.1%2C336%20L71.9%2C322%20L81.7%2C308%20L92.6%2C294%20L104.6%2C280%20L117.8%2C266%20L132.0%2C252%20L147.0%2C238%20L162.6%2C224%20L178.2%2C210%20L193.4%2C196%20L207.6%2C182%20L220.2%2C168%20L230.6%2C154%20L238.2%2C140%20L242.5%2C126%20L242.8%2C112%20L238.9%2C98%20L230.5%2C84%20L217.5%2C70%20L199.9%2C56%20L177.8%2C42%20L151.7%2C28%20L122.0%2C14%20L89.4%2C0%20L54.6%2C-14%20L18.5%2C-28%20L-18.1%2C-42%20L-54.2%2C-56%20L-89.0%2C-70%20L-121.6%2C-84%20L-151.2%2C-98%20L-177.3%2C-112%20L-199.3%2C-126%20L-216.8%2C-140%20Z%22%20fill%3D%22url%28%23sheen%29%22%20opacity%3D%22.62%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M333.0%2C-140%20L349.6%2C-126%20L363.3%2C-112%20L373.6%2C-98%20L380.1%2C-84%20L382.8%2C-70%20L381.5%2C-56%20L376.7%2C-42%20L368.5%2C-28%20L357.6%2C-14%20L344.4%2C0%20L329.7%2C14%20L314.1%2C28%20L298.3%2C42%20L283.0%2C56%20L268.6%2C70%20L255.6%2C84%20L244.4%2C98%20L234.9%2C112%20L227.3%2C126%20L221.4%2C140%20L216.8%2C154%20L213.2%2C168%20L210.0%2C182%20L206.6%2C196%20L202.5%2C210%20L197.0%2C224%20L189.7%2C238%20L180.2%2C252%20L168.2%2C266%20L153.4%2C280%20L136.1%2C294%20L116.2%2C308%20L94.2%2C322%20L70.7%2C336%20L46.2%2C350%20L21.4%2C364%20L-2.7%2C378%20L-25.4%2C392%20L-45.9%2C406%20L-63.4%2C420%20L-77.2%2C434%20L-86.8%2C448%20L-91.8%2C462%20L-92.2%2C476%20L-87.8%2C490%20L-78.9%2C504%20L-65.9%2C518%20L-49.3%2C532%20L-29.8%2C546%20L-8.3%2C560%20L14.5%2C574%20L37.6%2C588%20L60.1%2C602%20L81.3%2C616%20L100.5%2C630%20L117.1%2C644%20L130.7%2C658%20L141.3%2C672%20L148.6%2C686%20L153.0%2C700%20L154.7%2C714%20L154.2%2C728%20L152.2%2C742%20L149.4%2C756%20L146.5%2C770%20L144.3%2C784%20L143.4%2C798%20L144.5%2C812%20L148.0%2C826%20L154.4%2C840%20L163.7%2C854%20L176.1%2C868%20L191.3%2C882%20L209.0%2C896%20L228.8%2C910%20L249.8%2C924%20L271.6%2C938%20L293.2%2C952%20L313.9%2C966%20L333.0%2C980%20L349.6%2C994%20L363.3%2C1008%20L373.6%2C1022%20L380.1%2C1036%20L382.8%2C1050%20L381.5%2C1064%20L376.7%2C1078%20L368.5%2C1092%20L357.6%2C1106%20L344.4%2C1120%20L329.7%2C1134%20L314.1%2C1148%20L298.3%2C1162%20L283.0%2C1176%20L268.6%2C1190%20L255.6%2C1204%20L244.4%2C1218%20L234.9%2C1232%20L227.3%2C1246%20L221.4%2C1260%20L216.8%2C1274%20L501.9%2C1274%20L533.5%2C1260%20L564.9%2C1246%20L595.5%2C1232%20L625.0%2C1218%20L652.9%2C1204%20L678.9%2C1190%20L702.5%2C1176%20L723.4%2C1162%20L741.2%2C1148%20L755.6%2C1134%20L766.4%2C1120%20L773.4%2C1106%20L776.4%2C1092%20L775.4%2C1078%20L770.3%2C1064%20L761.1%2C1050%20L748.0%2C1036%20L731.3%2C1022%20L711.1%2C1008%20L687.8%2C994%20L661.9%2C980%20L633.8%2C966%20L604.1%2C952%20L573.5%2C938%20L542.4%2C924%20L511.6%2C910%20L481.7%2C896%20L453.3%2C882%20L426.9%2C868%20L403.2%2C854%20L382.5%2C840%20L365.1%2C826%20L351.4%2C812%20L341.6%2C798%20L335.5%2C784%20L333.1%2C770%20L334.3%2C756%20L338.8%2C742%20L346.0%2C728%20L355.6%2C714%20L366.9%2C700%20L379.5%2C686%20L392.5%2C672%20L405.5%2C658%20L417.8%2C644%20L428.7%2C630%20L437.9%2C616%20L444.8%2C602%20L449.1%2C588%20L450.6%2C574%20L449.1%2C560%20L444.5%2C546%20L437.1%2C532%20L426.9%2C518%20L414.3%2C504%20L399.6%2C490%20L383.4%2C476%20L366.2%2C462%20L348.4%2C448%20L330.7%2C434%20L313.7%2C420%20L297.9%2C406%20L283.9%2C392%20L272.0%2C378%20L262.9%2C364%20L256.8%2C350%20L253.9%2C336%20L254.6%2C322%20L258.8%2C308%20L266.7%2C294%20L278.1%2C280%20L293.0%2C266%20L311.1%2C252%20L332.2%2C238%20L356.0%2C224%20L382.1%2C210%20L410.2%2C196%20L439.8%2C182%20L470.6%2C168%20L501.9%2C154%20L533.5%2C140%20L564.9%2C126%20L595.5%2C112%20L625.0%2C98%20L652.9%2C84%20L678.9%2C70%20L702.5%2C56%20L723.4%2C42%20L741.2%2C28%20L755.6%2C14%20L766.4%2C0%20L773.4%2C-14%20L776.4%2C-28%20L775.4%2C-42%20L770.3%2C-56%20L761.1%2C-70%20L748.0%2C-84%20L731.3%2C-98%20L711.1%2C-112%20L687.8%2C-126%20L661.9%2C-140%20Z%22%20fill%3D%22url%28%23satin%29%22%20opacity%3D%22.82%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M522.9%2C-140%20L537.8%2C-126%20L549.4%2C-112%20L557.4%2C-98%20L561.8%2C-84%20L562.4%2C-70%20L559.4%2C-56%20L553.0%2C-42%20L543.4%2C-28%20L531.1%2C-14%20L516.6%2C0%20L500.3%2C14%20L482.7%2C28%20L464.2%2C42%20L445.4%2C56%20L426.6%2C70%20L408.1%2C84%20L390.1%2C98%20L372.8%2C112%20L356.3%2C126%20L340.5%2C140%20L325.3%2C154%20L310.7%2C168%20L296.4%2C182%20L282.4%2C196%20L268.4%2C210%20L254.4%2C224%20L240.2%2C238%20L225.8%2C252%20L211.3%2C266%20L196.7%2C280%20L182.3%2C294%20L168.3%2C308%20L154.9%2C322%20L142.6%2C336%20L131.7%2C350%20L122.5%2C364%20L115.4%2C378%20L110.7%2C392%20L108.6%2C406%20L109.2%2C420%20L112.7%2C434%20L119.0%2C448%20L127.8%2C462%20L139.1%2C476%20L152.3%2C490%20L167.1%2C504%20L183.0%2C518%20L199.4%2C532%20L215.7%2C546%20L231.5%2C560%20L246.1%2C574%20L259.2%2C588%20L270.4%2C602%20L279.4%2C616%20L286.1%2C630%20L290.5%2C644%20L292.6%2C658%20L292.8%2C672%20L291.4%2C686%20L288.8%2C700%20L285.6%2C714%20L282.4%2C728%20L279.7%2C742%20L278.1%2C756%20L278.2%2C770%20L280.5%2C784%20L285.2%2C798%20L292.8%2C812%20L303.2%2C826%20L316.6%2C840%20L332.7%2C854%20L351.2%2C868%20L371.8%2C882%20L394.0%2C896%20L417.0%2C910%20L440.4%2C924%20L463.3%2C938%20L485.1%2C952%20L505.2%2C966%20L522.9%2C980%20L537.8%2C994%20L549.4%2C1008%20L557.4%2C1022%20L561.8%2C1036%20L562.4%2C1050%20L559.4%2C1064%20L553.0%2C1078%20L543.4%2C1092%20L531.1%2C1106%20L516.6%2C1120%20L500.3%2C1134%20L482.7%2C1148%20L464.2%2C1162%20L445.4%2C1176%20L426.6%2C1190%20L408.1%2C1204%20L390.1%2C1218%20L372.8%2C1232%20L356.3%2C1246%20L340.5%2C1260%20L325.3%2C1274%20L387.0%2C1274%20L407.2%2C1260%20L427.9%2C1246%20L448.9%2C1232%20L470.2%2C1218%20L491.5%2C1204%20L512.9%2C1190%20L533.9%2C1176%20L554.4%2C1162%20L573.9%2C1148%20L592.2%2C1134%20L608.8%2C1120%20L623.3%2C1106%20L635.2%2C1092%20L644.3%2C1078%20L650.2%2C1064%20L652.5%2C1050%20L651.1%2C1036%20L645.9%2C1022%20L636.9%2C1008%20L624.2%2C994%20L608.0%2C980%20L588.8%2C966%20L566.8%2C952%20L542.8%2C938%20L517.3%2C924%20L491.0%2C910%20L464.6%2C896%20L438.8%2C882%20L414.2%2C868%20L391.5%2C854%20L371.2%2C840%20L353.7%2C826%20L339.4%2C812%20L328.4%2C798%20L320.7%2C784%20L316.3%2C770%20L314.9%2C756%20L316.1%2C742%20L319.6%2C728%20L324.8%2C714%20L331.0%2C700%20L337.7%2C686%20L344.3%2C672%20L350.1%2C658%20L354.7%2C644%20L357.5%2C630%20L358.2%2C616%20L356.6%2C602%20L352.5%2C588%20L345.8%2C574%20L336.9%2C560%20L325.7%2C546%20L312.8%2C532%20L298.4%2C518%20L283.1%2C504%20L267.4%2C490%20L251.8%2C476%20L236.8%2C462%20L223.0%2C448%20L210.7%2C434%20L200.3%2C420%20L192.2%2C406%20L186.5%2C392%20L183.5%2C378%20L183.0%2C364%20L185.2%2C350%20L189.9%2C336%20L196.9%2C322%20L206.0%2C308%20L217.1%2C294%20L229.8%2C280%20L243.9%2C266%20L259.2%2C252%20L275.5%2C238%20L292.6%2C224%20L310.4%2C210%20L328.8%2C196%20L347.7%2C182%20L367.1%2C168%20L387.0%2C154%20L407.2%2C140%20L427.9%2C126%20L448.9%2C112%20L470.2%2C98%20L491.5%2C84%20L512.9%2C70%20L533.9%2C56%20L554.4%2C42%20L573.9%2C28%20L592.2%2C14%20L608.8%2C0%20L623.3%2C-14%20L635.2%2C-28%20L644.3%2C-42%20L650.2%2C-56%20L652.5%2C-70%20L651.1%2C-84%20L645.9%2C-98%20L636.9%2C-112%20L624.2%2C-126%20L608.0%2C-140%20Z%22%20fill%3D%22url%28%23sheen%29%22%20opacity%3D%22.62%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M611.6%2C-140%20L603.5%2C-126%20L597.5%2C-112%20L593.5%2C-98%20L591.3%2C-84%20L590.5%2C-70%20L590.6%2C-56%20L591.1%2C-42%20L591.4%2C-28%20L590.8%2C-14%20L588.9%2C0%20L585.0%2C14%20L578.7%2C28%20L569.8%2C42%20L558.0%2C56%20L543.3%2C70%20L525.9%2C84%20L506.2%2C98%20L484.5%2C112%20L461.6%2C126%20L438.1%2C140%20L414.8%2C154%20L392.6%2C168%20L372.3%2C182%20L354.7%2C196%20L340.6%2C210%20L330.6%2C224%20L325.1%2C238%20L324.6%2C252%20L329.0%2C266%20L338.4%2C280%20L352.5%2C294%20L371.0%2C308%20L393.2%2C322%20L418.4%2C336%20L446.0%2C350%20L474.9%2C364%20L504.4%2C378%20L533.7%2C392%20L561.9%2C406%20L588.4%2C420%20L612.6%2C434%20L634.1%2C448%20L652.6%2C462%20L667.9%2C476%20L680.3%2C490%20L689.7%2C504%20L696.6%2C518%20L701.3%2C532%20L704.4%2C546%20L706.4%2C560%20L707.7%2C574%20L708.9%2C588%20L710.5%2C602%20L712.7%2C616%20L715.9%2C630%20L720.1%2C644%20L725.3%2C658%20L731.5%2C672%20L738.4%2C686%20L745.7%2C700%20L752.9%2C714%20L759.7%2C728%20L765.5%2C742%20L769.9%2C756%20L772.5%2C770%20L772.9%2C784%20L771.0%2C798%20L766.5%2C812%20L759.6%2C826%20L750.2%2C840%20L738.6%2C854%20L725.2%2C868%20L710.4%2C882%20L694.7%2C896%20L678.6%2C910%20L662.8%2C924%20L647.8%2C938%20L634.0%2C952%20L621.9%2C966%20L611.6%2C980%20L603.5%2C994%20L597.5%2C1008%20L593.5%2C1022%20L591.3%2C1036%20L590.5%2C1050%20L590.6%2C1064%20L591.1%2C1078%20L591.4%2C1092%20L590.8%2C1106%20L588.9%2C1120%20L585.0%2C1134%20L578.7%2C1148%20L569.8%2C1162%20L558.0%2C1176%20L543.3%2C1190%20L525.9%2C1204%20L506.2%2C1218%20L484.5%2C1232%20L461.6%2C1246%20L438.1%2C1260%20L414.8%2C1274%20L652.9%2C1274%20L652.0%2C1260%20L653.5%2C1246%20L657.6%2C1232%20L664.5%2C1218%20L674.4%2C1204%20L687.3%2C1190%20L703.4%2C1176%20L722.7%2C1162%20L745.2%2C1148%20L770.7%2C1134%20L799.2%2C1120%20L830.2%2C1106%20L863.4%2C1092%20L898.1%2C1078%20L933.9%2C1064%20L970.0%2C1050%20L1005.6%2C1036%20L1040.0%2C1022%20L1072.3%2C1008%20L1101.8%2C994%20L1127.7%2C980%20L1149.4%2C966%20L1166.4%2C952%20L1178.1%2C938%20L1184.5%2C924%20L1185.4%2C910%20L1181.0%2C896%20L1171.5%2C882%20L1157.4%2C868%20L1139.4%2C854%20L1118.1%2C840%20L1094.4%2C826%20L1069.3%2C812%20L1043.7%2C798%20L1018.6%2C784%20L994.9%2C770%20L973.4%2C756%20L954.9%2C742%20L940.0%2C728%20L929.0%2C714%20L922.2%2C700%20L919.7%2C686%20L921.4%2C672%20L926.9%2C658%20L935.8%2C644%20L947.4%2C630%20L961.2%2C616%20L976.3%2C602%20L991.8%2C588%20L1007.0%2C574%20L1021.1%2C560%20L1033.3%2C546%20L1042.9%2C532%20L1049.6%2C518%20L1052.7%2C504%20L1052.1%2C490%20L1047.7%2C476%20L1039.5%2C462%20L1027.7%2C448%20L1012.5%2C434%20L994.3%2C420%20L973.6%2C406%20L950.8%2C392%20L926.6%2C378%20L901.5%2C364%20L876.0%2C350%20L850.6%2C336%20L825.7%2C322%20L801.8%2C308%20L779.1%2C294%20L757.8%2C280%20L738.3%2C266%20L720.6%2C252%20L704.8%2C238%20L691.0%2C224%20L679.2%2C210%20L669.4%2C196%20L661.8%2C182%20L656.2%2C168%20L652.9%2C154%20L652.0%2C140%20L653.5%2C126%20L657.6%2C112%20L664.5%2C98%20L674.4%2C84%20L687.3%2C70%20L703.4%2C56%20L722.7%2C42%20L745.2%2C28%20L770.7%2C14%20L799.2%2C0%20L830.2%2C-14%20L863.4%2C-28%20L898.1%2C-42%20L933.9%2C-56%20L970.0%2C-70%20L1005.6%2C-84%20L1040.0%2C-98%20L1072.3%2C-112%20L1101.8%2C-126%20L1127.7%2C-140%20Z%22%20fill%3D%22url%28%23satin%29%22%20opacity%3D%22.82%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M803.1%2C-140%20L787.9%2C-126%20L773.3%2C-112%20L759.2%2C-98%20L745.8%2C-84%20L733.1%2C-70%20L720.8%2C-56%20L709.0%2C-42%20L697.4%2C-28%20L685.8%2C-14%20L674.0%2C0%20L661.8%2C14%20L649.1%2C28%20L635.8%2C42%20L621.9%2C56%20L607.5%2C70%20L592.7%2C84%20L577.8%2C98%20L563.1%2C112%20L549.2%2C126%20L536.3%2C140%20L525.2%2C154%20L516.1%2C168%20L509.8%2C182%20L506.5%2C196%20L506.7%2C210%20L510.6%2C224%20L518.5%2C238%20L530.3%2C252%20L546.0%2C266%20L565.4%2C280%20L587.9%2C294%20L613.2%2C308%20L640.7%2C322%20L669.6%2C336%20L699.2%2C350%20L728.7%2C364%20L757.4%2C378%20L784.6%2C392%20L809.6%2C406%20L831.7%2C420%20L850.7%2C434%20L866.2%2C448%20L878.1%2C462%20L886.3%2C476%20L891.0%2C490%20L892.5%2C504%20L891.2%2C518%20L887.7%2C532%20L882.4%2C546%20L876.0%2C560%20L869.2%2C574%20L862.6%2C588%20L856.6%2C602%20L851.9%2C616%20L848.7%2C630%20L847.3%2C644%20L847.9%2C658%20L850.5%2C672%20L854.9%2C686%20L860.9%2C700%20L868.3%2C714%20L876.5%2C728%20L885.0%2C742%20L893.5%2C756%20L901.3%2C770%20L908.1%2C784%20L913.3%2C798%20L916.7%2C812%20L917.8%2C826%20L916.7%2C840%20L913.1%2C854%20L907.2%2C868%20L899.0%2C882%20L888.8%2C896%20L876.8%2C910%20L863.4%2C924%20L849.0%2C938%20L833.9%2C952%20L818.5%2C966%20L803.1%2C980%20L787.9%2C994%20L773.3%2C1008%20L759.2%2C1022%20L745.8%2C1036%20L733.1%2C1050%20L720.8%2C1064%20L709.0%2C1078%20L697.4%2C1092%20L685.8%2C1106%20L674.0%2C1120%20L661.8%2C1134%20L649.1%2C1148%20L635.8%2C1162%20L621.9%2C1176%20L607.5%2C1190%20L592.7%2C1204%20L577.8%2C1218%20L563.1%2C1232%20L549.2%2C1246%20L536.3%2C1260%20L525.2%2C1274%20L582.6%2C1274%20L587.0%2C1260%20L593.6%2C1246%20L602.2%2C1232%20L612.5%2C1218%20L624.4%2C1204%20L637.5%2C1190%20L651.7%2C1176%20L667.0%2C1162%20L683.2%2C1148%20L700.2%2C1134%20L717.9%2C1120%20L736.5%2C1106%20L755.6%2C1092%20L775.4%2C1078%20L795.7%2C1064%20L816.5%2C1050%20L837.4%2C1036%20L858.4%2C1022%20L879.3%2C1008%20L899.6%2C994%20L919.1%2C980%20L937.5%2C966%20L954.5%2C952%20L969.6%2C938%20L982.7%2C924%20L993.3%2C910%20L1001.3%2C896%20L1006.6%2C882%20L1009.1%2C868%20L1008.7%2C854%20L1005.7%2C840%20L1000.2%2C826%20L992.5%2C812%20L983.1%2C798%20L972.3%2C784%20L960.7%2C770%20L948.8%2C756%20L937.2%2C742%20L926.3%2C728%20L916.7%2C714%20L908.7%2C700%20L902.8%2C686%20L899.2%2C672%20L897.9%2C658%20L899.0%2C644%20L902.3%2C630%20L907.7%2C616%20L914.7%2C602%20L923.0%2C588%20L931.9%2C574%20L941.0%2C560%20L949.5%2C546%20L956.9%2C532%20L962.6%2C518%20L966.1%2C504%20L966.8%2C490%20L964.5%2C476%20L958.8%2C462%20L949.6%2C448%20L937.0%2C434%20L921.0%2C420%20L901.9%2C406%20L880.0%2C392%20L855.8%2C378%20L829.9%2C364%20L802.8%2C350%20L775.1%2C336%20L747.5%2C322%20L720.7%2C308%20L695.1%2C294%20L671.3%2C280%20L649.7%2C266%20L630.8%2C252%20L614.8%2C238%20L601.8%2C224%20L591.9%2C210%20L585.2%2C196%20L581.5%2C182%20L580.7%2C168%20L582.6%2C154%20L587.0%2C140%20L593.6%2C126%20L602.2%2C112%20L612.5%2C98%20L624.4%2C84%20L637.5%2C70%20L651.7%2C56%20L667.0%2C42%20L683.2%2C28%20L700.2%2C14%20L717.9%2C0%20L736.5%2C-14%20L755.6%2C-28%20L775.4%2C-42%20L795.7%2C-56%20L816.5%2C-70%20L837.4%2C-84%20L858.4%2C-98%20L879.3%2C-112%20L899.6%2C-126%20L919.1%2C-140%20Z%22%20fill%3D%22url%28%23sheen%29%22%20opacity%3D%22.62%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M930.9%2C-140%20L926.1%2C-126%20L919.7%2C-112%20L911.9%2C-98%20L903.1%2C-84%20L893.7%2C-70%20L884.1%2C-56%20L874.9%2C-42%20L866.6%2C-28%20L859.5%2C-14%20L854.3%2C0%20L851.4%2C14%20L850.9%2C28%20L853.4%2C42%20L858.8%2C56%20L867.3%2C70%20L878.8%2C84%20L893.3%2C98%20L910.5%2C112%20L930.0%2C126%20L951.6%2C140%20L974.7%2C154%20L999.0%2C168%20L1024.0%2C182%20L1049.2%2C196%20L1074.1%2C210%20L1098.3%2C224%20L1121.5%2C238%20L1143.2%2C252%20L1163.2%2C266%20L1181.4%2C280%20L1197.5%2C294%20L1211.6%2C308%20L1223.4%2C322%20L1233.1%2C336%20L1240.6%2C350%20L1246.1%2C364%20L1249.6%2C378%20L1251.2%2C392%20L1251.0%2C406%20L1249.1%2C420%20L1245.4%2C434%20L1240.1%2C448%20L1233.2%2C462%20L1224.6%2C476%20L1214.5%2C490%20L1202.9%2C504%20L1189.7%2C518%20L1175.0%2C532%20L1158.9%2C546%20L1141.4%2C560%20L1122.8%2C574%20L1103.2%2C588%20L1082.9%2C602%20L1062.1%2C616%20L1041.1%2C630%20L1020.3%2C644%20L1000.0%2C658%20L980.6%2C672%20L962.4%2C686%20L945.8%2C700%20L931.1%2C714%20L918.5%2C728%20L908.2%2C742%20L900.4%2C756%20L895.0%2C770%20L892.0%2C784%20L891.3%2C798%20L892.7%2C812%20L895.7%2C826%20L900.2%2C840%20L905.6%2C854%20L911.6%2C868%20L917.7%2C882%20L923.4%2C896%20L928.3%2C910%20L932.1%2C924%20L934.4%2C938%20L935.1%2C952%20L933.9%2C966%20L930.9%2C980%20L926.1%2C994%20L919.7%2C1008%20L911.9%2C1022%20L903.1%2C1036%20L893.7%2C1050%20L884.1%2C1064%20L874.9%2C1078%20L866.6%2C1092%20L859.5%2C1106%20L854.3%2C1120%20L851.4%2C1134%20L850.9%2C1148%20L853.4%2C1162%20L858.8%2C1176%20L867.3%2C1190%20L878.8%2C1204%20L893.3%2C1218%20L910.5%2C1232%20L930.0%2C1246%20L951.6%2C1260%20L974.7%2C1274%20L1334.3%2C1274%20L1295.9%2C1260%20L1259.6%2C1246%20L1226.2%2C1232%20L1196.4%2C1218%20L1170.4%2C1204%20L1148.6%2C1190%20L1130.9%2C1176%20L1117.2%2C1162%20L1107.4%2C1148%20L1101.0%2C1134%20L1097.5%2C1120%20L1096.6%2C1106%20L1097.6%2C1092%20L1100.2%2C1078%20L1103.9%2C1064%20L1108.3%2C1050%20L1113.2%2C1036%20L1118.4%2C1022%20L1123.8%2C1008%20L1129.5%2C994%20L1135.7%2C980%20L1142.4%2C966%20L1150.0%2C952%20L1158.6%2C938%20L1168.5%2C924%20L1179.9%2C910%20L1192.9%2C896%20L1207.5%2C882%20L1223.6%2C868%20L1241.2%2C854%20L1259.8%2C840%20L1279.1%2C826%20L1298.7%2C812%20L1317.9%2C798%20L1336.2%2C784%20L1353.0%2C770%20L1367.7%2C756%20L1379.8%2C742%20L1388.9%2C728%20L1394.7%2C714%20L1397.0%2C700%20L1395.9%2C686%20L1391.5%2C672%20L1384.2%2C658%20L1374.5%2C644%20L1363.1%2C630%20L1350.7%2C616%20L1338.2%2C602%20L1326.4%2C588%20L1316.4%2C574%20L1308.9%2C560%20L1304.6%2C546%20L1304.3%2C532%20L1308.4%2C518%20L1317.1%2C504%20L1330.4%2C490%20L1348.3%2C476%20L1370.4%2C462%20L1395.9%2C448%20L1424.1%2C434%20L1454.1%2C420%20L1484.7%2C406%20L1514.9%2C392%20L1543.4%2C378%20L1569.2%2C364%20L1591.1%2C350%20L1608.2%2C336%20L1619.8%2C322%20L1625.2%2C308%20L1624.1%2C294%20L1616.5%2C280%20L1602.3%2C266%20L1582.0%2C252%20L1556.2%2C238%20L1525.5%2C224%20L1490.9%2C210%20L1453.4%2C196%20L1414.1%2C182%20L1374.1%2C168%20L1334.3%2C154%20L1295.9%2C140%20L1259.6%2C126%20L1226.2%2C112%20L1196.4%2C98%20L1170.4%2C84%20L1148.6%2C70%20L1130.9%2C56%20L1117.2%2C42%20L1107.4%2C28%20L1101.0%2C14%20L1097.5%2C0%20L1096.6%2C-14%20L1097.6%2C-28%20L1100.2%2C-42%20L1103.9%2C-56%20L1108.3%2C-70%20L1113.2%2C-84%20L1118.4%2C-98%20L1123.8%2C-112%20L1129.5%2C-126%20L1135.7%2C-140%20Z%22%20fill%3D%22url%28%23satin%29%22%20opacity%3D%22.82%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M1048.4%2C-140%20L1043.1%2C-126%20L1036.7%2C-112%20L1029.7%2C-98%20L1022.3%2C-84%20L1014.9%2C-70%20L1008.1%2C-56%20L1002.3%2C-42%20L998.1%2C-28%20L996.0%2C-14%20L996.4%2C0%20L999.9%2C14%20L1006.6%2C28%20L1016.8%2C42%20L1030.7%2C56%20L1048.1%2C70%20L1069.0%2C84%20L1092.9%2C98%20L1119.6%2C112%20L1148.3%2C126%20L1178.6%2C140%20L1209.7%2C154%20L1240.9%2C168%20L1271.5%2C182%20L1300.6%2C196%20L1327.7%2C210%20L1352.1%2C224%20L1373.3%2C238%20L1391.0%2C252%20L1404.8%2C266%20L1414.5%2C280%20L1420.3%2C294%20L1422.1%2C308%20L1420.3%2C322%20L1415.1%2C336%20L1407.0%2C350%20L1396.5%2C364%20L1384.1%2C378%20L1370.2%2C392%20L1355.5%2C406%20L1340.3%2C420%20L1325.1%2C434%20L1310.2%2C448%20L1295.9%2C462%20L1282.4%2C476%20L1269.8%2C490%20L1258.1%2C504%20L1247.1%2C518%20L1236.9%2C532%20L1227.3%2C546%20L1218.0%2C560%20L1208.9%2C574%20L1199.7%2C588%20L1190.4%2C602%20L1180.8%2C616%20L1170.8%2C630%20L1160.5%2C644%20L1149.9%2C658%20L1139.0%2C672%20L1128.0%2C686%20L1117.1%2C700%20L1106.6%2C714%20L1096.6%2C728%20L1087.4%2C742%20L1079.2%2C756%20L1072.1%2C770%20L1066.2%2C784%20L1061.7%2C798%20L1058.5%2C812%20L1056.5%2C826%20L1055.6%2C840%20L1055.5%2C854%20L1056.1%2C868%20L1057.0%2C882%20L1057.9%2C896%20L1058.5%2C910%20L1058.5%2C924%20L1057.6%2C938%20L1055.7%2C952%20L1052.7%2C966%20L1048.4%2C980%20L1043.1%2C994%20L1036.7%2C1008%20L1029.7%2C1022%20L1022.3%2C1036%20L1014.9%2C1050%20L1008.1%2C1064%20L1002.3%2C1078%20L998.1%2C1092%20L996.0%2C1106%20L996.4%2C1120%20L999.9%2C1134%20L1006.6%2C1148%20L1016.8%2C1162%20L1030.7%2C1176%20L1048.1%2C1190%20L1069.0%2C1204%20L1092.9%2C1218%20L1119.6%2C1232%20L1148.3%2C1246%20L1178.6%2C1260%20L1209.7%2C1274%20L1296.1%2C1274%20L1262.9%2C1260%20L1230.7%2C1246%20L1199.9%2C1232%20L1171.4%2C1218%20L1145.5%2C1204%20L1122.7%2C1190%20L1103.3%2C1176%20L1087.4%2C1162%20L1074.9%2C1148%20L1065.8%2C1134%20L1059.8%2C1120%20L1056.7%2C1106%20L1056.0%2C1092%20L1057.2%2C1078%20L1060.1%2C1064%20L1064.1%2C1050%20L1068.8%2C1036%20L1073.8%2C1022%20L1079.0%2C1008%20L1084.1%2C994%20L1088.8%2C980%20L1093.3%2C966%20L1097.4%2C952%20L1101.4%2C938%20L1105.2%2C924%20L1109.1%2C910%20L1113.2%2C896%20L1117.8%2C882%20L1123.0%2C868%20L1128.8%2C854%20L1135.5%2C840%20L1143.0%2C826%20L1151.3%2C812%20L1160.3%2C798%20L1169.8%2C784%20L1179.7%2C770%20L1189.6%2C756%20L1199.5%2C742%20L1208.9%2C728%20L1217.7%2C714%20L1225.6%2C700%20L1232.5%2C686%20L1238.4%2C672%20L1243.1%2C658%20L1246.8%2C644%20L1249.6%2C630%20L1251.8%2C616%20L1253.6%2C602%20L1255.4%2C588%20L1257.5%2C574%20L1260.4%2C560%20L1264.5%2C546%20L1270.1%2C532%20L1277.6%2C518%20L1287.1%2C504%20L1298.7%2C490%20L1312.6%2C476%20L1328.6%2C462%20L1346.4%2C448%20L1365.7%2C434%20L1386.1%2C420%20L1407.0%2C406%20L1427.7%2C392%20L1447.6%2C378%20L1466.0%2C364%20L1482.0%2C350%20L1495.2%2C336%20L1504.7%2C322%20L1510.2%2C308%20L1511.3%2C294%20L1507.7%2C280%20L1499.3%2C266%20L1486.1%2C252%20L1468.4%2C238%20L1446.6%2C224%20L1421.0%2C210%20L1392.5%2C196%20L1361.6%2C182%20L1329.2%2C168%20L1296.1%2C154%20L1262.9%2C140%20L1230.7%2C126%20L1199.9%2C112%20L1171.4%2C98%20L1145.5%2C84%20L1122.7%2C70%20L1103.3%2C56%20L1087.4%2C42%20L1074.9%2C28%20L1065.8%2C14%20L1059.8%2C0%20L1056.7%2C-14%20L1056.0%2C-28%20L1057.2%2C-42%20L1060.1%2C-56%20L1064.1%2C-70%20L1068.8%2C-84%20L1073.8%2C-98%20L1079.0%2C-112%20L1084.1%2C-126%20L1088.8%2C-140%20Z%22%20fill%3D%22url%28%23sheen%29%22%20opacity%3D%22.62%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M1465.8%2C-140%20L1458.5%2C-126%20L1451.4%2C-112%20L1444.9%2C-98%20L1439.9%2C-84%20L1436.8%2C-70%20L1436.3%2C-56%20L1438.7%2C-42%20L1444.4%2C-28%20L1453.4%2C-14%20L1465.9%2C0%20L1481.6%2C14%20L1500.2%2C28%20L1521.3%2C42%20L1544.3%2C56%20L1568.5%2C70%20L1593.3%2C84%20L1617.8%2C98%20L1641.2%2C112%20L1662.9%2C126%20L1682.0%2C140%20L1698.1%2C154%20L1710.5%2C168%20L1718.9%2C182%20L1723.0%2C196%20L1722.8%2C210%20L1718.2%2C224%20L1709.5%2C238%20L1696.9%2C252%20L1680.8%2C266%20L1661.7%2C280%20L1640.2%2C294%20L1616.7%2C308%20L1591.9%2C322%20L1566.4%2C336%20L1540.5%2C350%20L1514.8%2C364%20L1489.7%2C378%20L1465.5%2C392%20L1442.3%2C406%20L1420.5%2C420%20L1399.9%2C434%20L1380.7%2C448%20L1362.8%2C462%20L1346.2%2C476%20L1330.8%2C490%20L1316.5%2C504%20L1303.2%2C518%20L1291.0%2C532%20L1279.8%2C546%20L1269.7%2C560%20L1260.8%2C574%20L1253.2%2C588%20L1247.1%2C602%20L1242.8%2C616%20L1240.3%2C630%20L1240.0%2C644%20L1241.9%2C658%20L1246.3%2C672%20L1253.2%2C686%20L1262.5%2C700%20L1274.2%2C714%20L1288.2%2C728%20L1304.1%2C742%20L1321.7%2C756%20L1340.4%2C770%20L1359.8%2C784%20L1379.4%2C798%20L1398.5%2C812%20L1416.7%2C826%20L1433.5%2C840%20L1448.2%2C854%20L1460.7%2C868%20L1470.4%2C882%20L1477.4%2C896%20L1481.4%2C910%20L1482.7%2C924%20L1481.3%2C938%20L1477.7%2C952%20L1472.4%2C966%20L1465.8%2C980%20L1458.5%2C994%20L1451.4%2C1008%20L1444.9%2C1022%20L1439.9%2C1036%20L1436.8%2C1050%20L1436.3%2C1064%20L1438.7%2C1078%20L1444.4%2C1092%20L1453.4%2C1106%20L1465.9%2C1120%20L1481.6%2C1134%20L1500.2%2C1148%20L1521.3%2C1162%20L1544.3%2C1176%20L1568.5%2C1190%20L1593.3%2C1204%20L1617.8%2C1218%20L1641.2%2C1232%20L1662.9%2C1246%20L1682.0%2C1260%20L1698.1%2C1274%20L2056.9%2C1274%20L2069.4%2C1260%20L2076.4%2C1246%20L2077.6%2C1232%20L2072.8%2C1218%20L2061.8%2C1204%20L2045.0%2C1190%20L2022.8%2C1176%20L1995.6%2C1162%20L1964.4%2C1148%20L1929.9%2C1134%20L1893.3%2C1120%20L1855.5%2C1106%20L1817.7%2C1092%20L1780.9%2C1078%20L1746.0%2C1064%20L1714.1%2C1050%20L1685.8%2C1036%20L1661.6%2C1022%20L1642.0%2C1008%20L1627.2%2C994%20L1617.1%2C980%20L1611.4%2C966%20L1610.0%2C952%20L1612.1%2C938%20L1617.2%2C924%20L1624.6%2C910%20L1633.4%2C896%20L1643.0%2C882%20L1652.6%2C868%20L1661.5%2C854%20L1669.2%2C840%20L1675.2%2C826%20L1679.2%2C812%20L1681.1%2C798%20L1680.8%2C784%20L1678.5%2C770%20L1674.3%2C756%20L1668.6%2C742%20L1661.7%2C728%20L1654.3%2C714%20L1646.6%2C700%20L1639.1%2C686%20L1632.3%2C672%20L1626.6%2C658%20L1622.1%2C644%20L1619.0%2C630%20L1617.5%2C616%20L1617.6%2C602%20L1619.0%2C588%20L1621.8%2C574%20L1625.5%2C560%20L1630.1%2C546%20L1635.1%2C532%20L1640.5%2C518%20L1645.8%2C504%20L1651.1%2C490%20L1656.2%2C476%20L1661.1%2C462%20L1666.0%2C448%20L1670.9%2C434%20L1676.2%2C420%20L1682.2%2C406%20L1689.3%2C392%20L1697.8%2C378%20L1708.1%2C364%20L1720.6%2C350%20L1735.5%2C336%20L1753.1%2C322%20L1773.3%2C308%20L1796.1%2C294%20L1821.3%2C280%20L1848.5%2C266%20L1877.2%2C252%20L1906.8%2C238%20L1936.5%2C224%20L1965.6%2C210%20L1993.0%2C196%20L2017.9%2C182%20L2039.5%2C168%20L2056.9%2C154%20L2069.4%2C140%20L2076.4%2C126%20L2077.6%2C112%20L2072.8%2C98%20L2061.8%2C84%20L2045.0%2C70%20L2022.8%2C56%20L1995.6%2C42%20L1964.4%2C28%20L1929.9%2C14%20L1893.3%2C0%20L1855.5%2C-14%20L1817.7%2C-28%20L1780.9%2C-42%20L1746.0%2C-56%20L1714.1%2C-70%20L1685.8%2C-84%20L1661.6%2C-98%20L1642.0%2C-112%20L1627.2%2C-126%20L1617.1%2C-140%20Z%22%20fill%3D%22url%28%23satin%29%22%20opacity%3D%22.82%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cpath%20d%3D%22M1579.2%2C-140%20L1581.5%2C-126%20L1586.1%2C-112%20L1593.3%2C-98%20L1603.1%2C-84%20L1615.6%2C-70%20L1630.7%2C-56%20L1648.3%2C-42%20L1667.8%2C-28%20L1689.1%2C-14%20L1711.4%2C0%20L1734.2%2C14%20L1756.8%2C28%20L1778.7%2C42%20L1799.2%2C56%20L1817.6%2C70%20L1833.5%2C84%20L1846.4%2C98%20L1855.8%2C112%20L1861.6%2C126%20L1863.6%2C140%20L1861.7%2C154%20L1856.1%2C168%20L1847.0%2C182%20L1834.6%2C196%20L1819.3%2C210%20L1801.6%2C224%20L1781.9%2C238%20L1760.6%2C252%20L1738.3%2C266%20L1715.5%2C280%20L1692.4%2C294%20L1669.6%2C308%20L1647.2%2C322%20L1625.6%2C336%20L1605.0%2C350%20L1585.3%2C364%20L1566.7%2C378%20L1549.2%2C392%20L1532.8%2C406%20L1517.4%2C420%20L1502.9%2C434%20L1489.3%2C448%20L1476.6%2C462%20L1464.8%2C476%20L1453.8%2C490%20L1443.8%2C504%20L1434.8%2C518%20L1427.0%2C532%20L1420.5%2C546%20L1415.4%2C560%20L1412.0%2C574%20L1410.4%2C588%20L1410.8%2C602%20L1413.1%2C616%20L1417.5%2C630%20L1424.0%2C644%20L1432.4%2C658%20L1442.6%2C672%20L1454.4%2C686%20L1467.4%2C700%20L1481.5%2C714%20L1496.0%2C728%20L1510.7%2C742%20L1525.2%2C756%20L1538.9%2C770%20L1551.5%2C784%20L1562.7%2C798%20L1572.1%2C812%20L1579.7%2C826%20L1585.3%2C840%20L1589.0%2C854%20L1590.7%2C868%20L1590.9%2C882%20L1589.7%2C896%20L1587.5%2C910%20L1584.8%2C924%20L1582.2%2C938%20L1580.0%2C952%20L1578.9%2C966%20L1579.2%2C980%20L1581.5%2C994%20L1586.1%2C1008%20L1593.3%2C1022%20L1603.1%2C1036%20L1615.6%2C1050%20L1630.7%2C1064%20L1648.3%2C1078%20L1667.8%2C1092%20L1689.1%2C1106%20L1711.4%2C1120%20L1734.2%2C1134%20L1756.8%2C1148%20L1778.7%2C1162%20L1799.2%2C1176%20L1817.6%2C1190%20L1833.5%2C1204%20L1846.4%2C1218%20L1855.8%2C1232%20L1861.6%2C1246%20L1863.6%2C1260%20L1861.7%2C1274%20L1941.4%2C1274%20L1950.4%2C1260%20L1955.1%2C1246%20L1955.1%2C1232%20L1950.5%2C1218%20L1941.2%2C1204%20L1927.7%2C1190%20L1910.1%2C1176%20L1889.1%2C1162%20L1865.3%2C1148%20L1839.4%2C1134%20L1812.2%2C1120%20L1784.5%2C1106%20L1757.2%2C1092%20L1730.9%2C1078%20L1706.4%2C1064%20L1684.2%2C1050%20L1664.8%2C1036%20L1648.7%2C1022%20L1635.8%2C1008%20L1626.3%2C994%20L1620.0%2C980%20L1616.7%2C966%20L1616.0%2C952%20L1617.4%2C938%20L1620.3%2C924%20L1624.2%2C910%20L1628.3%2C896%20L1632.3%2C882%20L1635.4%2C868%20L1637.2%2C854%20L1637.4%2C840%20L1635.8%2C826%20L1632.1%2C812%20L1626.3%2C798%20L1618.6%2C784%20L1609.1%2C770%20L1598.2%2C756%20L1586.2%2C742%20L1573.6%2C728%20L1560.8%2C714%20L1548.3%2C700%20L1536.5%2C686%20L1525.9%2C672%20L1516.7%2C658%20L1509.2%2C644%20L1503.6%2C630%20L1499.9%2C616%20L1498.3%2C602%20L1498.5%2C588%20L1500.5%2C574%20L1504.0%2C560%20L1508.9%2C546%20L1514.8%2C532%20L1521.6%2C518%20L1529.0%2C504%20L1536.9%2C490%20L1545.2%2C476%20L1553.8%2C462%20L1562.6%2C448%20L1571.8%2C434%20L1581.6%2C420%20L1592.0%2C406%20L1603.4%2C392%20L1615.9%2C378%20L1629.7%2C364%20L1645.0%2C350%20L1662.0%2C336%20L1680.8%2C322%20L1701.2%2C308%20L1723.3%2C294%20L1746.7%2C280%20L1771.2%2C266%20L1796.4%2C252%20L1821.6%2C238%20L1846.5%2C224%20L1870.2%2C210%20L1892.2%2C196%20L1911.8%2C182%20L1928.4%2C168%20L1941.4%2C154%20L1950.4%2C140%20L1955.1%2C126%20L1955.1%2C112%20L1950.5%2C98%20L1941.2%2C84%20L1927.7%2C70%20L1910.1%2C56%20L1889.1%2C42%20L1865.3%2C28%20L1839.4%2C14%20L1812.2%2C0%20L1784.5%2C-14%20L1757.2%2C-28%20L1730.9%2C-42%20L1706.4%2C-56%20L1684.2%2C-70%20L1664.8%2C-84%20L1648.7%2C-98%20L1635.8%2C-112%20L1626.3%2C-126%20L1620.0%2C-140%20Z%22%20fill%3D%22url%28%23sheen%29%22%20opacity%3D%22.62%22%20filter%3D%22url%28%23soft%29%22%2F%3E%3Cdefs%3E%3ClinearGradient%20id%3D%22crossRibbon%22%3E%3Cstop%20stop-color%3D%22%231f2228%22%2F%3E%3Cstop%20offset%3D%22.34%22%20stop-color%3D%22%23717780%22%2F%3E%3Cstop%20offset%3D%22.55%22%20stop-color%3D%22%239b9fa4%22%2F%3E%3Cstop%20offset%3D%22.79%22%20stop-color%3D%22%23454a50%22%2F%3E%3Cstop%20offset%3D%221%22%20stop-color%3D%22%23191b20%22%2F%3E%3C%2FlinearGradient%3E%3C%2Fdefs%3E%0A%3Cg%20fill%3D%22none%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%0A%3Cpath%20d%3D%22M-120%20180%20C155%2045%20360%20440%20634%20315%20S1060%2075%201330%20290%20S1585%20450%201710%20212%22%20stroke%3D%22%23111216%22%20stroke-width%3D%2279%22%20opacity%3D%22.45%22%20filter%3D%22url%28%23soft%29%22%2F%3E%0A%3Cpath%20d%3D%22M-120%20180%20C155%2045%20360%20440%20634%20315%20S1060%2075%201330%20290%20S1585%20450%201710%20212%22%20stroke%3D%22url%28%23crossRibbon%29%22%20stroke-width%3D%2255%22%20opacity%3D%22.62%22%20filter%3D%22url%28%23soft%29%22%2F%3E%0A%0A%3Cpath%20d%3D%22M-120%20745%20C160%20550%20420%20865%20687%20785%20S1025%20556%201250%20730%20S1580%20990%201710%20820%22%20stroke%3D%22%23121316%22%20stroke-width%3D%2285%22%20opacity%3D%22.45%22%20filter%3D%22url%28%23soft%29%22%2F%3E%0A%3Cpath%20d%3D%22M-120%20745%20C160%20550%20420%20865%20687%20785%20S1025%20556%201250%20730%20S1580%20990%201710%20820%22%20stroke%3D%22url%28%23crossRibbon%29%22%20stroke-width%3D%2248%22%20opacity%3D%22.63%22%20filter%3D%22url%28%23soft%29%22%2F%3E%0A%0A%3C%2Fg%3E%3C%2Fsvg%3E");
  background-size: 108% 1120px; background-position:50% 0%; background-repeat: repeat-y;
  opacity:.76; transform:none;
  animation:airsense-wallpaper-flow 26s ease-in-out infinite alternate !important;
}
@keyframes airsense-wallpaper-flow {
  from { transform:scaleX(.973); opacity:.79; }
  to { transform:scaleX(1); opacity:.86; }
}


/* AIRSENSE_GLASS_REFINEMENT: coherent glossy graphite surfaces, no layout changes. */
.stApp {
  --glass-card:radial-gradient(ellipse at 13% 0%,rgba(255,255,255,.28),transparent 48%),radial-gradient(ellipse at 99% 100%,rgba(189,201,219,.15),transparent 45%),linear-gradient(145deg,rgba(83,91,104,.66),rgba(25,30,40,.66) 52%,rgba(58,65,77,.68));
  --glass-control:linear-gradient(180deg,rgba(247,249,255,.29),rgba(173,181,195,.12) 26%,rgba(33,39,51,.42) 73%,rgba(211,222,239,.19)),linear-gradient(115deg,rgba(81,91,104,.72),rgba(31,38,49,.62));
  --glass-rim:inset 0 1.8px 1px #ffffff88,inset 1px 0 1px #f2f6ff35,inset 0 -1.5px 2px #d8e2f15c,0 9px 22px #0006;
}
.stApp .nav-brand,.stApp .hero,.stApp [data-testid="stMetric"],.stApp [data-testid="stExpander"],.stApp [data-testid="stPlotlyChart"],.stApp [data-testid="stDataFrame"],.stApp [data-testid="stAlert"]{
  background:var(--glass-card)!important;border:1px solid #eef3ff86!important;
  box-shadow:var(--glass-rim)!important;backdrop-filter:blur(16px) saturate(1.18)!important;
}
.stApp [data-testid="stAlert"] [data-testid="stAlertContainer"],.stApp [data-testid="stAlert"] [role="alert"]{
  background:transparent!important;border-radius:inherit!important;
}
.stApp [data-testid="stSelectbox"] [role="group"],.stApp [data-testid="stTextInputRootElement"],.stApp [data-testid="stNumberInput"] [role="group"],.stApp [data-testid="stMultiSelect"] [role="group"],.stApp [data-testid="stDateInput"] [role="group"],.stApp [data-testid="stTextArea"] textarea,
.stApp .stButton > button,.stApp [data-testid="stDownloadButton"] > button{
  background:var(--glass-control)!important;border:1px solid #eef4ffb3!important;
  box-shadow:var(--glass-rim)!important;backdrop-filter:blur(14px) saturate(1.18)!important;
}
.stApp .stButton > button[kind="primary"]{
  background:linear-gradient(180deg,#f4bbc384,#b66b78b3 37%,#72333eb3 76%,#dba7b36a),linear-gradient(120deg,#ad616f,#703943)!important;border-color:#f8dce1b9!important;
}
.stApp [data-testid="stSelectbox"] [role="group"] button{
  background:radial-gradient(circle at 35% 12%,#ffffff45,transparent 55%),linear-gradient(155deg,#b6bfc542,#252b34a8)!important;border:1px solid #e9f2ffa0!important;box-shadow:inset 0 1px 1px #fff8,0 2px 7px #0005!important;
}
.stApp [data-testid="stTabs"] [role="tablist"]{
  background:var(--glass-card)!important;border:1px solid #edf3ff65!important;
  border-radius:25px!important;padding:4px!important;box-shadow:var(--glass-rim)!important;
}
.stApp [data-testid="stTabs"] [role="tab"]{border-radius:20px!important;}
.stApp [data-testid="stTabs"] [aria-selected="true"]{background:var(--glass-control)!important;}
.stApp [data-testid="stAlert"] p {color:#e3edf6!important;}
.stApp [data-testid="stCaptionContainer"] p{color:#d2d8e3!important;text-shadow:0 1px 3px #0009;}
.stApp [data-testid="stSlider"] [role="slider"]{box-shadow:0 0 0 1px #ffffff88,0 3px 9px #0008!important;}
.stApp .map-country-card{border-color:#eef4ffa8!important;box-shadow:var(--glass-rim)!important;}

/* Hide only the straight horizontal grid lines under side ornaments. */
.airscape .rail-grid {background:none!important;}

/* AIRSENSE_CONNECTED_DECOR: bridge only the empty decorative rows into the side rail.
   No full-page overlay and no new straight grid lines. */
.atmosphere-scenes .scene-edge{display:none;}
@media(min-width:1180px){
  .atmosphere-divider,.atmosphere-scenes{
    --edge-reach:clamp(64px,7.15vw,110px);
    width:calc(100% + 2 * var(--edge-reach));
    margin-left:calc(-1 * var(--edge-reach));
    overflow:hidden;
  }
  .atmosphere-scenes .scene-content{
    width:calc(100% - 2 * var(--edge-reach));margin:0 auto;position:relative;
  }
  .atmosphere-scenes .scene-edge{
    display:block;position:absolute;width:calc(var(--edge-reach) + 5%);height:100%;
    top:0;pointer-events:none;opacity:.8;
  }
  .atmosphere-scenes.compact .scene-edge{width:23%;}
  .atmosphere-scenes .scene-edge.left{left:0;}
  .atmosphere-scenes .scene-edge.right{right:0;}
  .atmosphere-scenes .scene-edge-dots{
    stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-dasharray:1 10;
    fill:none;animation:midfield-drift 14s linear infinite;vector-effect:non-scaling-stroke;
  }
  .airscape .rail-current path{animation-duration:14s;stroke-dasharray:2 13;}
  .atmosphere-divider .divider-dots{animation-duration:14s;}
}

/* AIRSENSE_FLOW_SYNC: curved short dotted bridges, same rhythm as the side airflow. */
.atmosphere-scenes .scene-bridge-flow{
  fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;
  stroke-dasharray:1 10;animation:midfield-drift 14s linear infinite;
}
@media(min-width:1180px){
  .airscape .rail-current{opacity:.5;}
  .airscape .rail-current path,.atmosphere-scenes .scene-edge-dots,.atmosphere-scenes .scene-bridge-flow,.atmosphere-divider .divider-dots {
    stroke-dasharray:1 10; animation:midfield-drift 14s linear infinite;
    stroke-linecap:round;
  }
  .atmosphere-divider .divider-dots{stroke-width:1.65;stroke-opacity:.75;}
}
[data-testid="stMainBlockContainer"]::before{transform-origin:center;will-change:transform,opacity;}
.stApp .nav-brand,.stApp .hero,.stApp [data-testid="stMetric"],.stApp [data-testid="stExpander"],.stApp [data-testid="stPlotlyChart"],.stApp [data-testid="stAlert"]{
  backdrop-filter:blur(12px) saturate(1.18)!important;
}
/* AIRSENSE_SCROLL_OPTIMIZATION: keep the original glass gradients and rim
   highlights, but avoid expensive live backdrop sampling on large repeated cards.
   The background still moves; animated illustrations remain unchanged. */
.stApp .nav-brand,.stApp .hero,.stApp [data-testid="stMetric"],.stApp [data-testid="stPlotlyChart"],.stApp [data-testid="stDataFrame"],.stApp [data-testid="stAlert"],.stApp [data-testid="stExpander"]{
  backdrop-filter:none!important;
}
.stApp [data-testid="stSelectbox"] [role="group"],.stApp [data-testid="stTextInputRootElement"],.stApp [data-testid="stNumberInput"] [role="group"],.stApp [data-testid="stMultiSelect"] [role="group"],.stApp [data-testid="stDateInput"] [role="group"],.stApp .stButton > button,.stApp [data-testid="stDownloadButton"] > button{
  backdrop-filter:blur(5px) saturate(1.12)!important;
}
@keyframes airsense-wallpaper-flow {
  from { transform:scaleX(.973); }
  to { transform:scaleX(1); }
}
[data-testid="stMainBlockContainer"]::before{opacity:.82;will-change:transform;}
/* Dashboard wallpaper is a single viewport-size composited layer, not a
   4300px-plus animated texture. The same image, tone, and motion are kept. */
.stApp:has(.nav-brand) [data-testid="stMainBlockContainer"]::before {
  position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;
  background-size:cover!important;background-position:center!important;background-repeat:no-repeat!important;
  transform-origin:center!important;animation:dashboard-wallpaper-drift 26s ease-in-out infinite alternate!important;
}
@keyframes dashboard-wallpaper-drift {
  from{transform:translate3d(0,var(--air-wallpaper-shift,0px),0) scale(1.075);}
  to{transform:translate3d(0,var(--air-wallpaper-shift,0px),0) scale(1.105);}
}
/* The existing gradient and highlights already deliver the glass appearance.
   Avoid live backdrop sampling of the moving wallpaper on dashboard controls. */
.stApp:has(.nav-brand) [data-testid="stSelectbox"] [role="group"],
.stApp:has(.nav-brand) [data-testid="stTextInputRootElement"],
.stApp:has(.nav-brand) [data-testid="stNumberInput"] [role="group"],
.stApp:has(.nav-brand) [data-testid="stMultiSelect"] [role="group"],
.stApp:has(.nav-brand) [data-testid="stDateInput"] [role="group"],
.stApp:has(.nav-brand) .stButton > button,
.stApp:has(.nav-brand) [data-testid="stDownloadButton"] > button {backdrop-filter:none!important;}
/* Keep the identical artwork and limit long SVG stroke repaints to 30 fps. */
.airscape .rail-current path,.atmosphere-divider .divider-dots,
.atmosphere-scenes .scene-dash,.atmosphere-scenes .scene-edge-dots,
.atmosphere-scenes .scene-bridge-flow {animation-timing-function:steps(420,end)!important;}
/* Existing plot geometry remains; skip painting already-built distant chart contents. */
[data-testid="stPlotlyChart"]:has(.js-plotly-plot) {content-visibility:auto;contain-intrinsic-block-size:auto 450px;}
[data-testid="stPlotlyChart"]:has(.indicatorlayer) {contain-intrinsic-block-size:auto 320px;}
html.air-tab-hidden .airscape *,html.air-tab-hidden .atmosphere-divider *,
html.air-tab-hidden .atmosphere-scenes *,html.air-tab-hidden [data-testid="stMainBlockContainer"]::before,
html.air-tab-hidden .map-flag {animation-play-state:paused!important;}
/* Smart motion budget: during a click or genuinely slow frames, keep every
   graphic visible but temporarily stop expensive repaint animations. */
html:has([data-testid="stStatusWidget"]) [data-testid="stMainBlockContainer"]::before,
html:has([data-testid="stStatusWidget"]) .airscape .rail-current path,
html:has([data-testid="stStatusWidget"]) .airscape .flow,
html:has([data-testid="stStatusWidget"]) .atmosphere-divider .divider-dots,
html:has([data-testid="stStatusWidget"]) .atmosphere-scenes .scene-dash,
html:has([data-testid="stStatusWidget"]) .atmosphere-scenes .scene-edge-dots,
html:has([data-testid="stStatusWidget"]) .atmosphere-scenes .scene-bridge-flow,
html.air-ui-busy [data-testid="stMainBlockContainer"]::before,
html.air-ui-busy .airscape .rail-current path,
html.air-ui-busy .airscape .flow,
html.air-ui-busy .atmosphere-divider .divider-dots,
html.air-ui-busy .atmosphere-scenes .scene-dash,
html.air-ui-busy .atmosphere-scenes .scene-edge-dots,
html.air-ui-busy .atmosphere-scenes .scene-bridge-flow,
html.air-low-fps [data-testid="stMainBlockContainer"]::before,
html.air-low-fps .airscape .rail-current path,
html.air-low-fps .airscape .flow,
html.air-low-fps .atmosphere-divider .divider-dots,
html.air-low-fps .atmosphere-scenes .scene-dash,
html.air-low-fps .atmosphere-scenes .scene-edge-dots,
html.air-low-fps .atmosphere-scenes .scene-bridge-flow {animation-play-state:paused!important;}
/* Isolate small decorative paints from content; retain exact row sizes. */
.atmosphere-divider,.atmosphere-scenes{contain:layout paint style;}
.airscape .rail-vista{filter:none;}
/* Pause only artwork outside the visible viewport; resume before it enters. */
.air-offscreen,.air-offscreen *,.air-offscreen::before,.air-offscreen::after,
.air-offscreen *::before,.air-offscreen *::after {animation-play-state:paused!important;}
[data-testid="stElementContainer"]:has(iframe[srcdoc*="AIRSENSE_VISIBILITY_CONTROLLER"]){display:none!important;}
/* Prioritize fast scrolling over repainting only the full-height background and
   the long side paths. Artwork stays visible and all local animations continue. */
.air-scroll-busy [data-testid="stMainBlockContainer"]::before,
 .air-scroll-busy .airscape .rail-current path,
.air-scroll-busy .atmosphere-divider .divider-dots,
.air-scroll-busy .atmosphere-scenes .scene-dash,
.air-scroll-busy .atmosphere-scenes .scene-edge-dots,
.air-scroll-busy .atmosphere-scenes .scene-bridge-flow {animation-play-state:paused!important;}
/* Preserve the rail's composition across dashboard map switches.
   The measured views were 4170 and 4475 px tall; anchor art to their midpoint
   while letting the actual rail clip to the content height. */
[data-testid="stElementContainer"]:has(.air-page-marker){display:none!important;}
@media(min-width:1180px){
  html[data-air-page] .airscape .rail-scene {top:387px;height:245px;}
  html[data-air-page] .airscape .rail-vista {height:190px;}
  html[data-air-page] .airscape .rail-vista.extra-a {top:989px;}
  html[data-air-page] .airscape .rail-vista.extra-b {top:1505px;}
  html[data-air-page] .airscape .rail-vista.mid {top:2021px;}
  html[data-air-page] .airscape .rail-vista.extra-c {top:2580px;}
  html[data-air-page] .airscape .rail-vista.end {top:3139px;}
  html[data-air-page] .airscape .rail-vista.extra-d {top:3698px;}
  html[data-air-page] .airscape .rail-current {height:4040px;}
  html[data-air-page] .airscape .rail-beacon,
  html[data-air-page] .airscape .rail-leaf,
  html[data-air-page] .airscape .bubble {top:calc(var(--rail-y) * 43px);}
}
.airscape,.atmosphere-divider,.atmosphere-scenes {transition:color .35s ease;}
.airscape .rail-label {transition:color .35s ease;}
.airscape .rail-leaf {transition:opacity .35s ease;}
/* An AQI color update must not change animation phase by resetting duration. */
.airscape .bubble {animation-duration:14s!important;}
/* AIRSENSE_NAV_GLASS: portal menus, analysis panels and result tables share
   the existing liquid glass treatment; do not style the map iframe. */
[data-testid="stSelectboxVirtualDropdown"]{
  background:linear-gradient(145deg,rgba(110,119,136,.91),rgba(32,39,50,.94) 57%,rgba(65,74,87,.91))!important;
  border:1px solid #edf4ffb3!important;border-radius:25px!important;
  box-shadow:inset 0 2px 1px #ffffffad,inset 0 -1px 1px #e2ecff5c,0 14px 35px #0009!important;
  backdrop-filter:blur(8px) saturate(1.18)!important;overflow:hidden!important;
  padding:7px!important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="listbox"]{background:transparent!important;border:none!important;border-radius:18px!important;padding:3px!important;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;scrollbar-width:thin;}
/* Show Navigate choices without shifting the dropdown on selection. */
[data-testid="stSelectboxVirtualDropdown"] [role="listbox"][aria-label="Navigate to"] [role="option"] {
  min-height:27px!important;height:27px!important;padding:3px 10px!important;margin:1px!important;line-height:20px!important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="option"]{
  border:1px solid transparent!important;border-radius:15px!important;
  margin:2px 0!important;color:#f4f7ff!important;
  background:linear-gradient(155deg,#fff1,#c8daf008)!important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover{
  background:linear-gradient(155deg,#e9f2ff48,#a0b0c530 40%,#52657950)!important;
  border-color:#e9f3ff7a!important;
  box-shadow:inset 0 1px 1px #ffffff77,inset 0 -1px 1px #c1d1ec2c!important;
}
.stApp [data-testid="stDataFrame"],.stApp [data-testid="stTable"],.stApp [data-testid="stJson"],
.stApp [data-testid="stCodeBlock"],.stApp [data-testid="stRadio"] [role="radiogroup"],
.stApp [data-testid="stDateInput"] [role="group"],.stApp [data-testid="stTextArea"] [data-baseweb="textarea"]{
  background:var(--glass-card)!important;border:1px solid #eef3ff86!important;
  box-shadow:var(--glass-rim)!important;border-radius:24px!important;overflow:hidden;
}
.stApp [data-testid="stDataFrame"]{padding:8px!important;}
.stApp [data-testid="stTable"]{padding:10px!important;}
.stApp [data-testid="stDataFrame"] button,.stApp [data-testid="stExpander"] summary{
  border-radius:14px!important;
}
.stApp [data-testid="stDataFrame"] button:hover{
  background:var(--glass-control)!important;
  box-shadow:inset 0 1px 1px #fff6!important;
}
.stApp [data-testid="stMetric"],.stApp [data-testid="stPlotlyChart"],.stApp [data-testid="stDataFrame"],.stApp [data-testid="stTable"]{
  backdrop-filter:none!important;
}
.airscape,.atmosphere-divider,.atmosphere-scenes {overflow-anchor:none;}
/* Location comparison cards: clear names and all seven pollutant readings. */
.compare-location-card{
  box-sizing:border-box;min-height:405px;display:flex;flex-direction:column;gap:12px;
  background:var(--glass-card);border:1px solid #eef3ff86;border-radius:28px;
  box-shadow:var(--glass-rim);padding:24px;overflow-wrap:anywhere;color:#e9edf5;
}
.compare-location-card .compare-eyebrow{font-size:11px;letter-spacing:.15em;font-weight:700;color:#cbd4e3;}
.compare-location-card h3{font-size:clamp(22px,2.2vw,31px)!important;line-height:1.2!important;margin:0!important;padding:0!important;}
.compare-location-card .compare-address{font-size:14px;line-height:1.5;min-height:42px;color:#e1e7f0;}
.compare-aqi{display:flex;justify-content:space-between;gap:12px;align-items:center;
  padding:14px;border:1px solid #ffffff30;border-radius:19px;background:#ffffff0c;}
.compare-aqi>div{display:flex;flex-direction:column;gap:3px;}
.compare-aqi>div>span{font-size:11px;letter-spacing:.09em;}
.compare-aqi>div>strong{font-size:34px;line-height:1.1;}
.compare-status{border:1px solid var(--status-color);color:var(--status-color);
  padding:8px 11px;border-radius:999px;font-weight:700;font-size:13px;text-align:center;max-width:65%;}
.compare-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}
.compare-pollutant{border:1px solid #ffffff24;border-radius:14px;background:#ffffff0a;padding:9px 12px;
  display:flex;align-items:baseline;flex-wrap:wrap;gap:5px;}
.compare-pollutant>span{font-size:12px;color:#cdd7e4;margin-right:auto;}
.compare-pollutant>strong{font-size:15px;color:#f6f7fa;}
.compare-pollutant>small{font-size:10px;color:#c4ccd8;}
.compare-meta{color:#cbd4e0;font-size:11px;display:flex;gap:5px;flex-wrap:wrap;justify-content:space-between;margin-top:auto;}
@media(max-width:640px){.compare-location-card{padding:17px;min-height:0}.compare-grid{grid-template-columns:1fr;}}

/* Align the comparison action precisely with the second-city input. */
.stApp [class*="st-key-india_comparison_go"] button,.stApp [class*="st-key-world_comparison_go"] button{
  height:clamp(45px,3.4vw,52px)!important;min-height:clamp(45px,3.4vw,52px)!important;
  width:100%!important;white-space:nowrap;font-weight:650!important;
}
.stApp [class*="st-key-india_comparison_city"] [data-testid="stTextInputRootElement"],
.stApp [class*="st-key-world_comparison_city"] [data-testid="stTextInputRootElement"]{
  min-height:clamp(45px,3.4vw,52px)!important;height:clamp(45px,3.4vw,52px)!important;
}
@media(min-width:1180px){
  html[data-air-page] .airscape .rail-current{
    mask-image:linear-gradient(to bottom,#000 0px,#000 0px,transparent 5px,transparent 75px,#000 85px,#000 157px,transparent 167px,transparent 412px,#000 422px,#000 759px,transparent 769px,transparent 959px,#000 969px,#000 1275px,transparent 1285px,transparent 1475px,#000 1485px,#000 1791px,transparent 1801px,transparent 1991px,#000 2001px,#000 2350px,transparent 2360px,transparent 2550px,#000 2560px,#000 2909px,transparent 2919px,transparent 3109px,#000 3119px,#000 3468px,transparent 3478px,transparent 3668px,#000 3678px,#000 100%)!important;
  }
  .air-edge-mask{
    mask-image:linear-gradient(to right,transparent 0px,transparent var(--air-left-cut,0px),
      #000 calc(var(--air-left-cut,0px) + 7px),
      #000 calc(100% - var(--air-right-cut,0px) - 7px),
      transparent calc(100% - var(--air-right-cut,0px)),transparent 100%);
  }
}
/* AIRSENSE_INTELLIGENCE - light, composited animations and no overlay. */
.air-insight{display:flex;align-items:center;gap:12px;min-width:0;border:1px solid #e2e8f060;
  border-radius:19px;padding:13px 15px;background:linear-gradient(142deg,#d7e0ea20,#19222d91 70%);
  box-shadow:inset 0 1px 1px #ffffff33,0 8px 20px #0002;margin:8px 0;overflow-wrap:anywhere;
  animation:air-insight-in .45s ease-out both;}
.air-insight strong{display:block;color:#f5f7fb;font-size:16px;}
.air-insight small{display:block;color:#c8d3e2;line-height:1.45;}
.air-mini-bot{width:44px;height:44px;border-radius:14px;flex:0 0 44px;display:grid;place-items:center;
  background:linear-gradient(145deg,#9faab8,#344152);border:1px solid #f2f6ff9e;box-shadow:inset 0 1px 2px #fff9;
  animation:air-mini-bob 3.4s ease-in-out infinite;will-change:transform;}
.air-mini-bot svg{width:32px;height:32px;}
.air-mini-bot .bot-eye{animation:air-bot-blink 6s ease-in-out infinite;}
.air-live-dot{width:10px;height:10px;flex:0 0 10px;border-radius:50%;background:#7bd6ab;
  box-shadow:0 0 0 4px #7bd6ab24;animation:air-dot-pulse 3s ease-in-out infinite;}
.air-risk-dot{background:#f6aa64;box-shadow:0 0 0 4px #f6aa6425;}
@keyframes air-insight-in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
@keyframes air-mini-bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes air-bot-blink{0%,45%,52%,100%{opacity:1}49%{opacity:.14}}
@keyframes air-dot-pulse{0%,100%{opacity:1}50%{opacity:.48}}
@media(prefers-reduced-motion:reduce){.air-insight,.air-mini-bot,.air-mini-bot *,.air-live-dot{animation:none!important;}}
@media(max-width:600px){.air-insight{padding:11px 12px;gap:10px;}.air-mini-bot{width:39px;height:39px;flex-basis:39px;}}
/* AIRSENSE_FLOATING_ASSISTANT: pinned launcher, scrollable panel, safe touch area. */
.stApp .st-key-air_mini_widget{
  position:fixed!important;right:max(20px,env(safe-area-inset-right))!important;
  bottom:max(76px,calc(env(safe-area-inset-bottom) + 56px))!important;
  left:auto!important;top:auto!important;width:64px!important;max-width:calc(100vw - 24px)!important;
  z-index:9900!important;gap:0!important;box-sizing:border-box!important;
}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button{
  width:64px!important;min-width:64px!important;height:64px!important;padding:0!important;border-radius:23px!important;
  border:2px solid #d7f5f3a8!important;background:linear-gradient(145deg,#7f9c9a,#253d45 70%,#162a32)!important;
  box-shadow:inset 0 2px 2px #fff6,0 8px 22px #0007!important;
  transition:filter .2s,box-shadow .2s!important;animation:air-float-bot 4s ease-in-out infinite!important;
}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button p{font-size:30px!important;line-height:1!important;}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button:hover{filter:brightness(1.16);}
.stApp .st-key-air_mini_widget:has(.st-key-air_mini_panel){
  width:min(390px,calc(100vw - 28px))!important;max-height:76vh!important;max-height:min(76dvh,610px)!important;
  background:linear-gradient(142deg,#31404b,#131b25 70%)!important;border:1px solid #e0eef4ad!important;
  border-radius:23px!important;box-shadow:0 14px 40px #000a,inset 0 1px 2px #fff5!important;
  padding:12px!important;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain;
  -webkit-overflow-scrolling:touch;
}
.stApp .st-key-air_mini_widget .st-key-air_mini_close{position:sticky!important;top:0!important;z-index:2!important;background:#25333f!important;border-radius:12px!important;}
.stApp .st-key-air_mini_widget .air-insight{margin:0!important;padding:9px!important;}
.stApp .st-key-air_mini_widget .stRadio [role="radiogroup"]{padding:8px!important;}
.stApp .st-key-air_mini_widget .stRadio label{min-height:34px;overflow-wrap:anywhere;}
.stApp .st-key-air_mini_widget .stAlert{padding:12px!important;overflow-wrap:anywhere;}
@keyframes air-float-bot{0%,100%{box-shadow:inset 0 2px 2px #fff6,0 8px 22px #0007}50%{box-shadow:inset 0 2px 2px #fff6,0 8px 24px #8be0cb66}}
@media(max-width:600px){
 .stApp .st-key-air_mini_widget{right:14px!important;bottom:max(72px,calc(env(safe-area-inset-bottom) + 50px))!important;width:56px!important;}
 .stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button{width:56px!important;min-width:56px!important;height:56px!important;border-radius:20px!important;}
 .stApp .st-key-air_mini_widget:has(.st-key-air_mini_panel){width:calc(100vw - 28px)!important;max-height:min(72dvh,560px)!important;}
}
@media(prefers-reduced-motion:reduce){.stApp .st-key-air_mini_widget button{animation:none!important;}}
/* Distinct atmospheric metric cards; quiet contours under high-contrast content. */
.stApp [data-testid="stMetric"]{
  --card-tint:rgba(159,194,188,.19);--card-edge:#b9ded3a0;
  position:relative!important;isolation:isolate;overflow:hidden!important;
  background:radial-gradient(ellipse at 96% 0%,var(--card-tint),transparent 70%),
             linear-gradient(152deg,#38444ccc,#18242cd9 61%,#26343edb)!important;
  border-color:var(--card-edge)!important;
  box-shadow:inset 0 1px 0 #fff6,0 8px 22px #0003!important;
  padding:18px!important;min-height:110px!important;
}
.stApp [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"]{--card-tint:rgba(225,180,111,.23);--card-edge:#ebc98e90;}
.stApp [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"]{--card-tint:rgba(177,174,224,.20);--card-edge:#c6c0e890;}
.stApp [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"]{--card-tint:rgba(216,137,136,.23);--card-edge:#eab2b290;}
.stApp [data-testid="stMetric"]::after{
  content:"";position:absolute;z-index:-1;pointer-events:none;right:-14px;top:-24px;width:128px;height:104px;
  border:1px solid var(--card-edge);border-radius:49%;transform:rotate(-32deg);
  box-shadow:0 0 0 13px #ffffff08,0 0 0 26px #ffffff06,0 0 0 39px #ffffff04;
}
.stApp [data-testid="stMetricLabel"]{color:#edf4f7!important;}
.stApp [data-testid="stMetricValue"]{color:#fff!important;text-shadow:0 1px 9px #0004;}
.stApp [data-testid="stPlotlyChart"]{
  background:radial-gradient(ellipse at 8% 0%,#657e8e40,transparent 48%),linear-gradient(148deg,#27323ebf,#18222aeb 70%)!important;
  border-color:#c5d6de91!important;
}
.stApp [data-testid="stColumn"]:nth-child(2) [data-testid="stPlotlyChart"]{
  background:radial-gradient(ellipse at 92% 0%,#6f8d8540,transparent 50%),linear-gradient(148deg,#263a3abb,#18222aeb 70%)!important;
}
/* AIRSENSE_STUDIO_MOTION: angular airflow traces replace oval ornaments. */
.stApp [data-testid="stMetric"]{
  --air-card-art:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNjAgMTAwIj48ZyBmaWxsPSJub25lIiBzdHJva2U9IiNhOGUyZDIiIHN0cm9rZS13aWR0aD0iMS41IiBvcGFjaXR5PSIuNzUiPjxwYXRoIGQ9Ik0yIDcwaDI0bDktMTQgMTQgMTggMTgtMzUgMTUgMjBoMjFsMTAtMTUgMTUgMTVoMzAiLz48cGF0aCBkPSJNMTggOTFoMTI2IiBvcGFjaXR5PSIuNDUiLz48cGF0aCBkPSJNMTAwIDIwaDQ0bS0xMi03IDEyIDctMTIgNyIgb3BhY2l0eT0iLjUiLz48L2c+PC9zdmc+");
  border-radius:23px!important;min-height:110px!important;
  background:linear-gradient(115deg,#394650cc,#18242de9 63%,#26343edb)!important;
}
.stApp [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"]{--air-card-art:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNjAgMTAwIj48ZyBmaWxsPSJub25lIiBzdHJva2U9IiNmOWQ1YTEiIHN0cm9rZS13aWR0aD0iMS4zIiBvcGFjaXR5PSIuNyI+PHBhdGggZD0iTTUgODRoMjRWNjdoMTlWNTJoMTlWMzNoMjBWMjNoMTkiLz48cGF0aCBkPSJNNSA5NGgxNDVNMTA4IDIzaDMwbS04LTggOCA4LTggOCIgb3BhY2l0eT0iLjUiLz48cGF0aCBkPSJNMTA2IDM5aDMyTTEwNiA0OGgyNE0xMDYgNTdoMTYiIG9wYWNpdHk9Ii40Ii8+PC9nPjwvc3ZnPg==");}
.stApp [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"]{--air-card-art:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNjAgMTAwIj48ZyBmaWxsPSIjY2FkM2ZjIiBvcGFjaXR5PSIuNTYiPjxwYXRoIGQ9Ik0xNSA2MGg1djVoLTV6TTM3IDQyaDd2N2gtN3pNNTggNzNoNHY0aC00ek03MiAyOWg1djVoLTV6TTEwMCA1Nmg2djZoLTZ6TTEyNCAzNWg0djRoLTR6TTEzOSA3NWg2djZoLTZ6TTg1IDg0aDN2M2gtM3oiLz48L2c+PGcgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjY2FkM2ZjIiBzdHJva2Utd2lkdGg9IjEuMiIgb3BhY2l0eT0iLjQ1Ij48cGF0aCBkPSJNNCA4OCA0OCA1M2wyNyAxNyAzOC0zMyA0MCAxNE0yMiAyNmw0MCAxMyAyOC0xOSAzNSA2Ii8+PC9nPjwvc3ZnPg==");}
.stApp [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"]{--air-card-art:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNjAgMTAwIj48ZyBmaWxsPSJub25lIiBzdHJva2U9IiNmM2I4YjgiIHN0cm9rZS13aWR0aD0iMS40IiBvcGFjaXR5PSIuNjMiPjxwYXRoIGQ9Ik0yIDc1aDIzbDI1LTIyaDM4bDIyLTIyaDQyTTUgODdoNDJsMjUtMjJoMzlsMTQtMTVoMjhNMTggNTBoMjNsMjAtMjBoMzNNMTM4IDIzbDE0IDgtMTQgOCIvPjwvZz48L3N2Zz4=");}
.stApp [data-testid="stMetric"]::after{
 content:"";position:absolute!important;z-index:-1;pointer-events:none;right:-5px;top:8px;width:min(43%,160px);height:90px;
 border:0!important;border-radius:0!important;box-shadow:none!important;
 background:var(--air-card-art) center/contain no-repeat!important;
 opacity:.46;transform:none;animation:air-card-flow 7s ease-in-out infinite alternate;
}
.stApp [data-testid="stMetric"]::before{
 content:"";position:absolute;pointer-events:none;z-index:0;top:0;left:0;width:44%;height:2px;
 background:linear-gradient(90deg,transparent,var(--card-edge),transparent);
 animation:air-card-scan 5s ease-in-out infinite;
}
.stApp [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"]::after{animation-delay:-1.4s;}
.stApp [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"]::after{animation-delay:-2.6s;}
.stApp [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"]::after{animation-delay:-3.8s;}
.stApp [data-testid="stPlotlyChart"]{
 border-radius:24px!important;position:relative!important;
 background:linear-gradient(147deg,#34434ed9,#14222ce9 65%,#263943db)!important;
}
.stApp [data-testid="stPlotlyChart"]::before{
 content:"";position:absolute;pointer-events:none;top:0;left:0;width:42%;height:2px;z-index:0;
 background:linear-gradient(90deg,transparent,#bde2dfb0,transparent);
 animation:air-card-scan 6s ease-in-out infinite;
}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button{
 position:relative!important;background:linear-gradient(150deg,#4d6572,#172c36 68%,#10232b)!important;
 border:1.5px solid #bbdfdfb0!important;border-radius:19px!important;overflow:hidden!important;
}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button p{font-size:1px!important;color:transparent!important;line-height:0!important;}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button::before{
 content:"";position:absolute;inset:7px;background:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgYXJpYS1oaWRkZW49InRydWUiPgo8ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9InNoZWxsIiB4MT0iMTEiIHkxPSI4IiB4Mj0iNTIiIHkyPSI1OCIgZ3JhZGllbnRVbml0cz0idXNlclNwYWNlT25Vc2UiPjxzdG9wIHN0b3AtY29sb3I9IiNmM2Y4ZmEiLz48c3RvcCBvZmZzZXQ9Ii4zOCIgc3RvcC1jb2xvcj0iI2E4YmZjYSIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzQwNWI2OCIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJ2aXNvciIgeDE9IjE4IiB5MT0iMjEiIHgyPSI0OCIgeTI9IjQzIj48c3RvcCBzdG9wLWNvbG9yPSIjMjMzYzQ4Ii8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjMDYxNDFmIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+CjxwYXRoIGQ9Ik0yMyAxMGgxOGwyIDUgNyAyIDcgMTJ2MTdMNDcgNTVIMTdMNyA0NlYyOWw3LTEyIDctMnoiIGZpbGw9InVybCgjc2hlbGwpIiBzdHJva2U9IiNlMWYwZjUiIHN0cm9rZS13aWR0aD0iMS4zIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+CjxwYXRoIGQ9Ik05IDI5aDV2MTVIOXpNNTAgMjloNXYxNWgtNXoiIGZpbGw9IiMyZjRlNWMiLz4KPHBhdGggZD0iTTE3IDIybDYtNGgxOGw2IDQgNSA5djExbC02IDZIMThsLTYtNlYzMXoiIGZpbGw9InVybCgjdmlzb3IpIiBzdHJva2U9IiM3MTkzYTEiIHN0cm9rZS13aWR0aD0iMS4yIi8+CjxwYXRoIGQ9Ik0xOCAyN2w1LTRoMThsNSA0IiBzdHJva2U9IiNmNGZjZmYiIG9wYWNpdHk9Ii4zMiIgc3Ryb2tlLXdpZHRoPSIxLjEiLz4KPHBhdGggY2xhc3M9ImJvdC1leWUiIGQ9Ik0yMCAzMmg4djVoLTh6TTM2IDMyaDh2NWgtOHoiIGZpbGw9IiNhMmZmZTUiLz4KPHBhdGggZD0iTTI3IDQzaDEwIiBzdHJva2U9IiM2ZDk5OWMiIHN0cm9rZS13aWR0aD0iMS40IiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIi8+CjxwYXRoIGQ9Ik0yNCA1MWgxNk0yOCA5VjVoOHY0IiBzdHJva2U9IiNjOGViZWIiIHN0cm9rZS13aWR0aD0iMS4zIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIi8+CjxwYXRoIGQ9Ik0xMiA0NWw1IDVNNTIgNDVsLTUgNSIgc3Ryb2tlPSIjOTRlNGQzIiBzdHJva2Utd2lkdGg9IjEuNCIvPgo8L3N2Zz4=") center/contain no-repeat;
 pointer-events:none;transform-origin:50% 66%;animation:air-robot-hover 3s ease-in-out infinite;
}
.stApp .st-key-air_mini_widget:not(:has(.st-key-air_mini_panel)) .stButton button::after{
 content:"";position:absolute;inset:auto 15px 3px;height:2px;border-radius:1px;background:#a2ffe5;opacity:.8;
 pointer-events:none;animation:air-dot-pulse 3s ease-in-out infinite;
}
.stApp .air-mini-bot{background:linear-gradient(145deg,#354d59,#132a34);border-radius:12px;}
.stApp .air-mini-bot svg{width:35px;height:35px;}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp .stButton button {transition:border-color .2s ease,box-shadow .2s ease,filter .2s ease!important;}
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover,
.stApp .stButton button:hover{border-color:#cde6edb0!important;box-shadow:inset 0 1px 1px #fff6,0 3px 13px #91c7c522!important;}
@keyframes air-card-flow{from{transform:translateX(-6px) translateY(1px);opacity:.32}to{transform:translateX(3px) translateY(-2px);opacity:.58}}
@keyframes air-card-scan{0%,100%{transform:translateX(-45%);opacity:.35}50%{transform:translateX(160%);opacity:.8}}
/* A three-second friendly head nod; the fixed hit target never moves. */
@keyframes air-robot-hover{
  0%,12%,100%{transform:perspective(90px) rotateX(0) rotateZ(0) translateY(0)}
  30%{transform:perspective(90px) rotateX(17deg) rotateZ(-7deg) translateY(1.5px)}
  47%{transform:perspective(90px) rotateX(-7deg) rotateZ(0) translateY(-1.5px)}
  65%{transform:perspective(90px) rotateX(13deg) rotateZ(7deg) translateY(1px)}
  82%{transform:perspective(90px) rotateX(0) rotateZ(0) translateY(0)}
}
.stApp .air-mini-bot{animation:none!important;}
.stApp .air-mini-bot svg{transform-origin:50% 66%;animation:air-robot-hover 3s ease-in-out infinite;}
.stApp .air-mini-bot .bot-eye{animation:air-bot-blink 3s ease-in-out infinite;}
html.air-tab-hidden .st-key-air_mini_widget button::before,html.air-tab-hidden .air-mini-bot svg,
html.air-tab-hidden .air-mini-bot .bot-eye{animation-play-state:paused!important;}
@media(prefers-reduced-motion:reduce){.stApp .air-mini-bot svg,.stApp .air-mini-bot .bot-eye{animation:none!important;}}

html.air-scroll-busy [data-testid="stMetric"]::before,html.air-scroll-busy [data-testid="stMetric"]::after,
html.air-scroll-busy [data-testid="stPlotlyChart"]::before,html.air-low-fps [data-testid="stMetric"]::after,
html.air-tab-hidden [data-testid="stMetric"]::before,html.air-tab-hidden [data-testid="stMetric"]::after,
html.air-tab-hidden [data-testid="stPlotlyChart"]::before{animation-play-state:paused!important;}
@media(prefers-reduced-motion:reduce){
 .stApp [data-testid="stMetric"]::before,.stApp [data-testid="stMetric"]::after,
 .stApp [data-testid="stPlotlyChart"]::before,.stApp .st-key-air_mini_widget button::before,
 .stApp .st-key-air_mini_widget button::after{animation:none!important;}
}
/* AIRSENSE_TOUCH_LAYOUT: keep tablet and phone controls in the viewport. */
@media (max-width: 850px), (max-width: 1366px) and (pointer: coarse) {
  .stApp [data-testid="stMainBlockContainer"] {padding-left:16px!important;padding-right:16px!important;}
  .stApp [data-testid="stColumn"], .stApp [data-testid="stHorizontalBlock"],
  .stApp [data-testid="stElementContainer"] {min-width:0!important;}
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stPlotlyChart"]) {flex-wrap:wrap!important;}
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stPlotlyChart"]) > [data-testid="stColumn"] {flex:1 1 100%!important;width:100%!important;}
  .stApp [data-testid="stPlotlyChart"] {
    box-sizing:border-box!important;max-width:100%!important;min-width:0!important;
    padding:8px!important;border-radius:22px!important;
    content-visibility:visible!important;contain-intrinsic-block-size:none!important;
  }
  .stApp [data-testid="stPlotlyChart"] .modebar {display:none!important;}
  .stApp [data-testid="stPlotlyChart"] .js-plotly-plot,
  .stApp [data-testid="stPlotlyChart"] .svg-container {max-width:100%!important;touch-action:pan-y!important;}
  .stApp [data-testid="stPlotlyChart"] .draglayer {pointer-events:none!important;}
  .stApp [data-testid="stPlotlyChart"] .draglayer * {pointer-events:none!important;}
  [data-testid="stMainBlockContainer"]::before {animation:none!important;transform:none!important;will-change:auto!important;}
  [data-testid="stSelectboxVirtualDropdown"] [role="listbox"] {
    max-height:min(36vh,320px)!important;max-height:min(36dvh,320px)!important;overflow-y:auto!important;
    -webkit-overflow-scrolling:touch;overscroll-behavior-y:contain;
  }
  [data-testid="stSelectboxVirtualDropdown"] [role="listbox"][aria-label="Navigate to"] [role="option"] {
    min-height:44px!important;height:auto!important;line-height:1.3!important;
    padding:10px!important;white-space:normal!important;
  }
  .stApp input,.stApp select,.stApp textarea {font-size:16px!important;}
  .stApp [data-testid="stMetricValue"] {overflow-wrap:anywhere;white-space:normal!important;}
  .stApp iframe {max-width:100%!important;}
}
@media (max-width: 600px) {
  .stApp [data-testid="stMainBlockContainer"] {padding-left:12px!important;padding-right:12px!important;}
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
    flex-wrap:wrap!important;
  }
  .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    flex:1 1 100%!important;width:100%!important;
  }
}
</style>
""", unsafe_allow_html=True)



def airscape_state(aqi=None, play=True):
    level = "neutral" if aqi is None or pd.isna(aqi) else ("good" if aqi <= 50 else "moderate" if aqi <= 100 else "poor")
    st.markdown(f'<span class="airscape-state" data-air="{level}" data-motion="{"on" if play else "off"}" aria-hidden="true"></span>', unsafe_allow_html=True)


def atmosphere_rails():
    # Original SVG landscape: a forest on the clean-air side; city and emissions on the other.
    forest = """
    <svg class="rail-scene" viewBox="0 0 150 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <defs><linearGradient id="forestGlow" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".24"/><stop offset="1" stop-color="#141417" stop-opacity=".06"/></linearGradient></defs>
      <circle cx="75" cy="92" r="37" fill="url(#forestGlow)" stroke="currentColor" stroke-opacity=".3"/>
      <g class="flow" fill="none" stroke="currentColor" stroke-opacity=".65" stroke-width="1.1">
        <path d="M-10 130Q34 96 79 125T160 110"/><path d="M-10 154Q38 124 83 148T161 139"/>
      </g>
      <path d="M-10 216L38 163 67 194 108 143 165 208V300H-10Z" fill="#303840" stroke="currentColor" stroke-opacity=".29"/>
      <path d="M-5 242Q45 213 76 234T155 223V300H-5Z" fill="#252a2b"/>
      <g fill="#222b2b" stroke="currentColor" stroke-width=".65" stroke-opacity=".65">
        <path d="M21 263V214L2 238H13L0 255H18V263Z"/><path d="M58 268V185L31 225H43L24 249H54V268Z"/>
        <path d="M106 267V200L85 227H94L78 248H102V267Z"/><path d="M142 270V178L114 223H126L106 247H138V270Z"/>
      </g>
      <path d="M0 276Q70 249 150 271V300H0Z" fill="#171c1f"/>
    </svg>"""
    city = """
    <svg class="rail-scene" viewBox="0 0 150 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <g class="haze" fill="currentColor"><ellipse cx="80" cy="98" rx="58" ry="23"/><ellipse cx="58" cy="133" rx="46" ry="18"/><ellipse cx="109" cy="70" rx="34" ry="15"/></g>
      <g class="flow" stroke="currentColor" stroke-width="1.2" stroke-opacity=".58" fill="none">
        <path d="M150 99Q97 80 78 115T-10 102"/><path d="M150 151Q90 121 61 155T-10 152"/>
      </g>
      <g fill="#313035" stroke="currentColor" stroke-opacity=".3">
        <path d="M0 260V199H26V260M29 260V165H54V260M58 260V211H84V260M86 260V142H110V260M113 260V190H150V260"/>
        <path d="M19 280V237L47 216V237L75 216V237H118V280Z" fill="#242428"/>
        <path d="M91 237V161H101V237Z M113 237V132H124V237Z" fill="#3b373b"/>
      </g>
      <g fill="currentColor" opacity=".48">
        <path d="M36 178h5v7h-5zM45 178h5v7h-5zM36 192h5v7h-5zM45 192h5v7h-5zM92 154h5v6h-5zM101 154h5v6h-5zM120 202h5v6h-5zM133 202h5v6h-5zM32 250h9v6h-9zM54 250h9v6h-9zM80 250h9v6h-9z"/>
      </g>
      <g class="haze" fill="currentColor"><circle cx="119" cy="119" r="10"/><circle cx="108" cy="102" r="15"/><circle cx="127" cy="91" r="20"/><circle cx="95" cy="137" r="8"/></g>
      <path d="M0 270H150V300H0Z" fill="#19191c"/>
    </svg>"""

    beacons = "".join(f'<span class="rail-beacon" style="--at:{x}%;--rail-y:{x};animation-delay:-{x/11:.2f}s"></span>' for x in [19,32,44,57,70,83,97])

    leaves = "".join(f'<span class="rail-leaf" style="--lx:{5+(i*23)%69}%;--ly:{12+i*6.1:.1f}%;--rail-y:{12+i*6.1:.1f};--lag:-{i*1.25:.2f}s"><svg viewBox="0 0 40 50" aria-hidden="true"><path d="M6 42Q-1 17 19 8Q31 1 38 3Q35 22 22 33Q14 40 6 42Z"/><path d="M4 48Q15 26 32 10M13 33L10 21M20 25L31 22M25 19L24 12"/></svg></span>' for i in range(14))

    # Matte dotted wind and leaf motifs across the page. No internal lighting or glow.
    ribbon_svg = """<svg class="midfield-ribbon" style="--where:POSITION" viewBox="0 0 1200 126" preserveAspectRatio="none" aria-hidden="true">
          <path class="wind-faint" d="M-10 85C160 14 285 116 447 65S724 7 889 60 1090 100 1210 38"/>
          <path class="wind-faint" d="M-10 99C190 36 285 131 465 80S723 20 895 75 1093 112 1210 53"/>
          <path class="wind-dots" d="M-10 85C160 14 285 116 447 65S724 7 889 60 1090 100 1210 38"/>
          <path class="wind-dots reverse" d="M-10 99C190 36 285 131 465 80S723 20 895 75 1093 112 1210 53"/>
          <g transform="translate(36 59)"><g class="leaf-fly"><path d="M0 20Q-4 3 13 -4Q24 -9 29 -7Q28 8 17 16Q9 21 0 20Z" fill="currentColor" fill-opacity=".22" stroke="currentColor" stroke-width="1"/><path d="M-2 24L23 -4" stroke="currentColor" stroke-width=".9"/></g></g>
          <g transform="translate(32 72)"><g class="leaf-fly delay"><circle cx="10" cy="0" r="5" fill="none" stroke="currentColor" stroke-width="1"/><circle cx="26" cy="-6" r="2" fill="currentColor" fill-opacity=".45"/></g></g>
        </svg>"""

    nature_bridge = """<g class="bridge-detail" transform="translate(183 46)">
          <g class="bridge-sway"><path class="bridge-fill" d="M0 35Q-3 9 18 1Q28 -4 38 -2Q37 17 23 29Q11 37 0 35Z"/>
          <path d="M-3 40L32 3M9 28L7 14M18 20L31 16"/>
          <path class="bridge-fill" d="M48 29Q44 12 59 6L72 3Q69 20 48 29Z"/><path d="M45 35L66 8"/></g>
          <path class="bridge-particles" d="M-26 43Q-5 30 5 35M57 37Q82 44 109 27"/>
        </g>"""
    city_bridge = """<g class="bridge-detail" transform="translate(1002 31)">
          <path class="bridge-fill" d="M-38 65V38H-25V65M-19 65V19H-2V65M4 65V34H22V65M28 65V9H42V65M48 65V44H67V65"/>
          <path d="M-45 65H75M-15 29H-8M-15 38H-8M9 43H17M9 52H17M32 19H38M32 29H38M32 39H38M52 53H62"/>
          <path class="bridge-particles" d="M-82 45Q-65 27 -44 48M72 56Q89 31 116 44"/>
          <g class="bridge-sway"><circle class="bridge-fill" cx="34" cy="-4" r="7"/><circle class="bridge-fill" cx="24" cy="-12" r="6"/><circle class="bridge-fill" cx="46" cy="-18" r="9"/></g>
        </g>"""
    core_motifs = [
      '<path d="M-35 0L0 -20 34 0 0 20Z"/><circle class="bridge-fill" cx="-35" r="6"/><circle class="bridge-fill" cy="-20" r="7"/><circle class="bridge-fill" cx="34" r="6"/><circle class="bridge-fill" cy="20" r="5"/>',
      '<path d="M-35 0Q-10 -28 5 0T35 0M-35 12Q-10 -7 5 12T35 12"/><path d="M-22 -19L-7 -15 -18 -7M16 -12L30 -8 20 2"/>',
      '<circle r="23"/><ellipse rx="11" ry="23"/><path d="M-23 0H23M0 -23V23M-16 -13Q0 -7 16 -13M-16 13Q0 7 16 13"/>',
      '<path d="M0 20V-25M0 -5Q-30 -17 -35 -32Q-5 -36 0 -5M0 8Q29 -1 36 -23Q7 -24 0 8"/><path d="M-32 24Q0 10 32 24"/>',
      '<rect x="-20" y="-25" width="40" height="50" rx="8"/><path d="M-13 6L-7 -6 0 10 7 -12 13 2M-10 18H10M0 -25V-35"/><path d="M-16 -36Q0 -46 16 -36"/>',
      '<g><circle class="bridge-fill" cx="-22" cy="-9" r="12"/><circle class="bridge-fill" cx="0" cy="0" r="17"/><circle class="bridge-fill" cx="22" cy="-9" r="10"/></g><path d="M-31 26Q0 13 31 26"/>',
      '<path d="M0 -21V0M0 -1L-12 10M0 -1L12 10M-15 -16Q-34 -9 -30 13T-9 18V-9M15 -16Q34 -9 30 13T9 18V-9" class="bridge-fill"/>'
    ]

    # Detailed matte icons travel along the very same curve as the moving dots.
    travel_path = "M-70 85C160 14 285 116 447 65S724 7 889 60 1090 100 1270 38"
    pollution_motifs = [
      '<g class="bridge-detail"><circle class="bridge-fill" cx="-19" cy="-6" r="10"/><circle class="bridge-fill" cx="0" cy="0" r="13"/><circle class="bridge-fill" cx="21" cy="-9" r="8"/><path d="M-29 18Q0 6 29 18"/><circle cx="-27" cy="-21" r="2"/><circle cx="13" cy="-24" r="2"/></g>',
      '<g class="bridge-detail"><path class="bridge-fill" d="M-34 13V0L-22 -13H15L28 0H35V13Z"/><circle class="bridge-fill" cx="-19" cy="15" r="7"/><circle class="bridge-fill" cx="21" cy="15" r="7"/><path d="M-18 -9H12L20 0H-24Z"/><circle cx="-42" cy="-5" r="3"/><circle cx="-50" cy="-10" r="2"/></g>',
      '<g class="bridge-detail"><circle r="23"/><path d="M-19 -10L1 -21 19 -9 17 12 -2 21 -20 9Z"/><circle class="bridge-fill" cx="-19" cy="-10" r="5"/><circle class="bridge-fill" cx="19" cy="-9" r="6"/><circle class="bridge-fill" cy="19" r="5"/><circle class="bridge-fill" cy="-20" r="4"/></g>',
      '<g class="bridge-detail"><path d="M0 -21V0M0 -1L-12 10M0 -1L12 10M-15 -16Q-34 -9 -30 13T-9 18V-9M15 -16Q34 -9 30 13T9 18V-9" class="bridge-fill"/></g>',
      '<g class="bridge-detail"><rect class="bridge-fill" x="-20" y="-25" width="40" height="50" rx="8"/><path d="M-13 6L-7 -6 0 10 7 -12 13 2M-10 18H10M0 -25V-35M-16 -36Q0 -46 16 -36"/></g>',
      '<g class="bridge-detail"><path class="bridge-fill" d="M-32 23V-10H-19V23M-13 23V0L0 -14V0L12 -14V0H31V23Z"/><path d="M-39 23H39M-25 -10V-23M-8 8H0M13 8H21"/><circle class="bridge-fill" cx="-25" cy="-29" r="6"/><circle class="bridge-fill" cx="-15" cy="-37" r="9"/></g>',
      '<g class="bridge-detail"><circle r="23"/><ellipse rx="11" ry="23"/><path d="M-23 0H23M0 -23V23M-16 -13Q0 -7 16 -13M-16 13Q0 7 16 13"/></g>',
      '<g class="bridge-detail"><path class="bridge-fill" d="M-14 20Q-32 1 -7 -15Q12 -31 28 -20Q24 2 8 13L-14 20Z"/><path d="M-20 27Q4 -5 22 -22M-10 11L-12 -7M3 0L19 -3"/></g>',
    ]
    # Keep the original winding paths but replace independent decorative groups with on-path motion.
    base_ribbon = ribbon_svg[:ribbon_svg.index('<g transform="translate(36 59)">')] + "</svg>"
    offsets = ["230px","8%","17%","26%","35%","44%","53%","62%","71%","80%","89%"]
    def moving_motif(shape, start, duration, size=1):
        return f'<g><animateMotion path="{travel_path}" dur="{duration}s" begin="-{start}s" repeatCount="indefinite" rotate="auto"/><g transform="scale({size})">{shape}</g></g>'
    ribbons = "".join(
        base_ribbon.replace("POSITION", offset).replace("</svg>", "".join(
          moving_motif(pollution_motifs[(i*2+k)%len(pollution_motifs)], k*4.7, 19, .92 if k%2==0 else .72)
          for k in range(4)
        ) + "</svg>") for i,offset in enumerate(offsets)
    )
    # The full-page overlay is intentionally not rendered; artwork belongs in separate gaps.
    # A ribbon of moving air links the top, middle and bottom illustrations.
    current = """<svg class="rail-current" viewBox="0 0 100 700" preserveAspectRatio="none" aria-hidden="true">
      <path d="M42 0C96 80 4 130 48 230S90 360 42 440 8 570 62 700" fill="none" stroke="currentColor" stroke-width="1.3" vector-effect="non-scaling-stroke"/>
      <path d="M59 0C5 90 85 145 37 235S20 375 70 462 82 565 35 700" opacity=".4" fill="none" stroke="currentColor" stroke-width="1" vector-effect="non-scaling-stroke"/>
    </svg>"""
    green_mid = """<svg class="rail-vista mid" viewBox="0 0 150 200" aria-hidden="true">
      <g fill="none" stroke="currentColor" stroke-width="1.4" opacity=".65">
        <circle cx="75" cy="81" r="45" stroke-opacity=".4"/>
        <path class="flow" d="M2 62Q43 34 82 59T150 48M0 109Q57 80 100 110T150 92"/>
        <path d="M75 128V53M75 73Q38 63 37 35 64 36 75 73M75 99Q108 90 112 58 82 59 75 99"/>
      </g><path d="M20 167Q70 139 130 167" fill="none" stroke="currentColor" stroke-opacity=".3" stroke-width="3"/>
      <text x="75" y="188" fill="currentColor" font-size="8" text-anchor="middle" letter-spacing="1.2">OXYGEN CYCLE</text>
    </svg>"""
    gray_mid = """<svg class="rail-vista mid" viewBox="0 0 150 200" aria-hidden="true">
      <circle cx="75" cy="81" r="52" fill="none" stroke="currentColor" opacity=".4"/>
      <g class="haze" fill="currentColor"><circle cx="45" cy="61" r="17"/><circle cx="70" cy="42" r="22"/><circle cx="97" cy="73" r="20"/></g>
      <g fill="#29292e" stroke="currentColor" stroke-opacity=".55"><path d="M25 127V106L40 91H102L122 112V127Z"/><circle cx="47" cy="130" r="11"/><circle cx="99" cy="130" r="11"/><path d="M56 98H94L103 111H46Z"/></g>
      <path class="flow" d="M9 147Q45 132 86 147T151 137" stroke="currentColor" fill="none"/>
      <text x="75" y="188" fill="currentColor" font-size="8" text-anchor="middle" letter-spacing="1.2">TRAFFIC EMISSIONS</text>
    </svg>"""
    green_end = """<svg class="rail-vista end" viewBox="0 0 150 200" aria-hidden="true">
      <g fill="none" stroke="currentColor" stroke-opacity=".7"><circle cx="75" cy="83" r="46"/><ellipse cx="75" cy="83" rx="24" ry="46"/><path d="M29 83H121M75 37V129M36 60Q75 71 114 60M36 106Q75 95 114 106"/></g>
      <path class="flow" d="M7 91Q37 138 82 119T144 65" fill="none" stroke="currentColor" stroke-width="2"/>
      <text x="75" y="183" fill="currentColor" font-size="8" text-anchor="middle" letter-spacing="1.2">ATMOSPHERE</text>
    </svg>"""
    gray_end = """<svg class="rail-vista end" viewBox="0 0 150 200" aria-hidden="true">
      <g fill="none" stroke="currentColor" stroke-opacity=".65"><circle cx="75" cy="80" r="49"/><circle cx="75" cy="80" r="39" stroke-dasharray="2 7" class="flow"/>
      <path d="M43 90L57 60 72 100 86 48 102 99 115 75" stroke-width="1.6"/></g>
      <g fill="currentColor" opacity=".55"><circle cx="52" cy="61" r="3"/><circle cx="87" cy="48" r="3"/><circle cx="104" cy="99" r="3"/></g>
      <text x="75" y="183" fill="currentColor" font-size="8" text-anchor="middle" letter-spacing="1.2">AIR QUALITY DATA</text>
    </svg>"""

    def atmospheric_symbol(slot, label, art):
        return f"""<svg class="rail-vista {slot}" viewBox="0 0 150 155" aria-hidden="true">
          <circle cx="75" cy="75" r="51" fill="currentColor" fill-opacity=".055" stroke="currentColor" stroke-opacity=".31"/>
          <g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{art}</g>
          <path class="flow" d="M9 135Q42 126 76 134T142 130" fill="none" stroke="currentColor" stroke-opacity=".54"/>
          <text x="75" y="148" fill="currentColor" font-size="8" text-anchor="middle" letter-spacing="1">{label}</text>
        </svg>"""
    green_extras = "".join([
      atmospheric_symbol("extra-a","WIND FLOW",'<path class="flow" d="M28 55H93Q111 55 108 42T88 39M20 74H119Q133 74 126 65M24 93H91Q105 93 101 105T80 106"/><path d="M52 47L65 55 52 63M60 66L73 74 60 82M43 85L56 93 43 101" opacity=".5"/>'),
      atmospheric_symbol("extra-b","CLEAN ENERGY",'<path d="M75 80V125M72 124H83"/><g class="soft-spin"><circle cx="75" cy="75" r="5"/><path d="M75 70L69 30Q83 41 80 64ZM80 77L118 88Q102 98 85 84ZM72 79L42 106Q42 89 65 76Z" fill="currentColor" fill-opacity=".17"/></g>'),
      atmospheric_symbol("extra-c","RESPIRATION",'<g class="float-art"><path d="M75 42V75M75 70L61 85M75 70L89 85M61 55Q38 61 31 95T58 114Q68 109 69 89V68M89 55Q112 61 119 95T92 114Q82 109 81 89V68" fill="currentColor" fill-opacity=".12"/><path d="M52 85L44 98M98 85L106 98"/></g>'),
      atmospheric_symbol("extra-d","HEALTHY EARTH",'<g class="float-art"><circle cx="75" cy="72" r="34" fill="currentColor" fill-opacity=".12"/><path d="M47 51L63 46 71 57 66 66 56 76 61 91 49 91M84 44L100 55 98 67 87 68 84 81 98 96 110 84M63 104L72 93 83 103"/></g><path d="M29 112Q75 134 121 112" stroke-opacity=".5"/>')
    ])
    gray_extras = "".join([
      atmospheric_symbol("extra-a","FINE PARTICLES",'<g class="soft-spin" fill="currentColor" fill-opacity=".20"><circle cx="75" cy="75" r="13"/><circle cx="48" cy="52" r="8"/><circle cx="101" cy="54" r="11"/><circle cx="54" cy="101" r="11"/><circle cx="102" cy="99" r="7"/><path d="M58 60L65 66M87 68L95 60M63 89L58 95M87 86L96 94"/></g>'),
      atmospheric_symbol("extra-b","DUST & HAZE",'<g class="haze" fill="currentColor" stroke="none"><ellipse cx="75" cy="62" rx="47" ry="13"/><ellipse cx="53" cy="81" rx="36" ry="11"/><ellipse cx="97" cy="93" rx="31" ry="12"/></g><path class="flow" d="M18 57H132M18 73H132M24 89H126M30 105H120"/>'),
      atmospheric_symbol("extra-c","AIR SENSORS",'<rect x="44" y="49" width="62" height="64" rx="8" fill="currentColor" fill-opacity=".12"/><path d="M54 84L64 75 74 91 85 64 96 79M58 102H91"/><g class="float-art" fill="currentColor"><circle cx="53" cy="59" r="2"/><circle cx="62" cy="59" r="2"/></g><path d="M75 37V49M58 37Q75 22 92 37M65 40Q75 31 85 40"/>'),
      atmospheric_symbol("extra-d","EMISSION CONTROL",'<path d="M35 107V59H49V107M60 107V78L76 62V78L93 62V78H115V107Z" fill="currentColor" fill-opacity=".13"/><path d="M28 107H122M43 59V45M72 89H79M91 89H98"/><g class="haze" fill="currentColor" stroke="none"><circle cx="43" cy="34" r="9"/><circle cx="52" cy="23" r="13"/></g>')
    ])
    bubbles = "".join(f'<i class="bubble" style="--top:{(i*17+9)%96}%;--rail-y:{(i*17+9)%96};--left:{(i*31+13)%80}%;--size:{4+(i*7)%18}px;--delay:-{i*1.67:.2f}s"></i>' for i in range(36))


    upper_nature = '<svg class="rail-top-ornament" viewBox="0 0 100 70" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><path class="top-wave" d="M2 48Q29 24 48 48T97 31"/><path d="M48 57V16M48 35Q23 33 17 12Q43 9 48 35M48 45Q73 42 83 19Q57 16 48 45"/></g></svg>'
    upper_pollution = '<svg class="rail-top-ornament" viewBox="0 0 100 70" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><path class="top-wave" d="M2 50Q29 30 48 53T97 38"/><circle cx="30" cy="23" r="11" fill="currentColor" fill-opacity=".18"/><circle cx="53" cy="36" r="15" fill="currentColor" fill-opacity=".13"/><circle cx="74" cy="16" r="8"/><path d="M41 28L47 31M62 24L69 20"/></g></svg>'
    for side, title, index, scene, orbit in [
        ("left", "CLEAN AIR", "O2 / AIRFLOW", forest, "O2"),
        ("right", "PARTICULATES", "PM2.5 / PM10", city, "PM")]:
        st.markdown(f'<div class="airscape {side}" aria-hidden="true"><div class="rail-grid"></div><div class="rail-label">{title}</div><div class="rail-orbit"><span>{orbit}</span></div>{current}{bubbles}{beacons}{upper_nature if side == "left" else upper_pollution}{leaves if side == "left" else ""}{scene}{green_mid + green_end + green_extras if side == "left" else gray_mid + gray_end + gray_extras}<div class="rail-index">{index}</div></div>', unsafe_allow_html=True)





def air_scene_strip(variant=0, compact=False):
    """A decorative scene in a separate gap; no overlay on live content."""
    scenes = {
      "forest": """<g stroke="currentColor" stroke-width="1.6"><circle cx="0" cy="-8" r="29" fill="currentColor" fill-opacity=".09"/>
        <path d="M-48 24L-15 -16 8 8 35 -23 57 24Z" fill="currentColor" fill-opacity=".16"/>
        <path d="M-38 35V2L-53 19H-44L-59 31H-38M8 35V-7L-10 14H0L-16 29H8M43 35V8L28 24H35L23 34H43" fill="currentColor" fill-opacity=".18"/>
        <path d="M-63 36H63" fill="none"/></g>""",
      "wind": """<g stroke="currentColor" fill="none" stroke-width="1.7">
        <circle r="32" stroke-opacity=".35"/><path class="scene-dash" d="M-73 -17H-16Q6 -17 0 -30T-20 -30M-59 -3H54Q73 -3 64 -17M-67 15H-2Q20 15 12 28T-10 28"/>
        <g class="scene-rotate"><circle r="4"/><path d="M0 -4L-6 -33Q7 -23 4 -4ZM4 1L34 14Q20 20 6 6ZM-3 3L-27 26Q-32 12 -6 0Z" fill="currentColor" fill-opacity=".16"/></g>
        <path d="M0 4V38M-8 38H8"/></g>""",
      "dust": """<g stroke="currentColor" stroke-width="1.6" fill="none">
        <circle r="34" stroke-dasharray="3 6" opacity=".7"/><g class="scene-float" fill="currentColor" fill-opacity=".14"><circle cx="-27" cy="-5" r="16"/><circle cx="-5" cy="-12" r="22"/><circle cx="19" cy="1" r="19"/><circle cx="36" cy="-17" r="11"/></g><path class="scene-dash" d="M-61 22Q-22 4 12 25T65 12"/>
        <g fill="currentColor" fill-opacity=".42"><circle cx="-51" cy="-20" r="3"/><circle cx="49" cy="18" r="4"/><circle cx="55" cy="-13" r="2"/><circle cx="-19" cy="34" r="2"/></g></g>""",
      "factory": """<g stroke="currentColor" stroke-width="1.6" fill="currentColor" fill-opacity=".12">
        <path d="M-62 33V3H-47V33M-41 33V-15H-29V33M-22 33V11L-3 -5V11L18 -5V11H56V33Z"/>
        <path d="M-64 34H64M-12 19H-3M12 19H21M34 19H43" fill="none"/>
        <g class="scene-float"><circle cx="-37" cy="-27" r="9"/><circle cx="-20" cy="-35" r="11"/><circle cx="-2" cy="-29" r="14"/></g></g>""",
      "traffic": """<g stroke="currentColor" stroke-width="1.6" fill="none"><path d="M-66 31H66" stroke-opacity=".5"/><path class="scene-dash" d="M-66 39H66"/><path d="M-39 12V0L-23 -15H15L33 0H42V12Z" fill="currentColor" fill-opacity=".16"/><circle cx="-23" cy="13" r="8" fill="currentColor" fill-opacity=".2"/><circle cx="24" cy="13" r="8" fill="currentColor" fill-opacity=".2"/><path d="M-18 -10H11L24 0H-29Z"/><g class="scene-float"><circle cx="-53" cy="-6" r="5"/><circle cx="-63" cy="-17" r="7"/></g></g>""",
      "sensor": """<g stroke="currentColor" stroke-width="1.7" fill="none"><circle r="34" stroke-opacity=".36"/><rect x="-25" y="-23" width="50" height="47" rx="8" fill="currentColor" fill-opacity=".13"/><path d="M-17 6L-9 -4 0 11 9 -13 18 3M-12 17H11M0 -23V-33M-21 -35Q0 -49 21 -35"/><circle cx="-17" cy="-14" r="2" fill="currentColor"/><circle cx="-11" cy="-14" r="2" fill="currentColor"/></g>""",
      "lungs": """<g stroke="currentColor" stroke-width="1.7" fill="none"><circle r="34" stroke-opacity=".4"/><g class="scene-float"><path d="M0 -24V2M0 0L-15 15M0 0L15 15M-15 -16Q-37 -7 -34 20T-9 26V-7M15 -16Q37 -7 34 20T9 26V-7" fill="currentColor" fill-opacity=".13"/></g><path class="scene-dash" d="M-70 6Q-53 -7 -41 5M41 5Q57 -8 73 6"/></g>""",
      "molecule": """<g stroke="currentColor" stroke-width="1.6" fill="none"><circle r="32" stroke-opacity=".3"/><g class="scene-rotate"><path d="M0 -25L25 -10 22 21 -14 24 -30 -3Z"/><circle cx="0" cy="-25" r="7" fill="currentColor" fill-opacity=".15"/><circle cx="25" cy="-10" r="9" fill="currentColor" fill-opacity=".15"/><circle cx="22" cy="21" r="6" fill="currentColor" fill-opacity=".15"/><circle cx="-14" cy="24" r="9" fill="currentColor" fill-opacity=".15"/><circle cx="-30" cy="-3" r="6" fill="currentColor" fill-opacity=".15"/></g></g>""",
      "globe": """<g stroke="currentColor" stroke-width="1.6" fill="none"><circle r="31" fill="currentColor" fill-opacity=".1"/><ellipse rx="14" ry="31"/><path d="M-31 0H31M0 -31V31M-25 -17Q0 -8 25 -17M-25 17Q0 8 25 17"/><ellipse class="scene-dash" rx="49" ry="14" transform="rotate(-20)" stroke-dasharray="7 8"/></g>""",
    }
    arrangements = {
      7: ["forest","wind","molecule","dust","traffic"],
      9: ["globe","sensor","dust","factory","wind"],
      4: ["wind","lungs","sensor","molecule","dust"],
      1: ["forest","globe","lungs","traffic","factory"],
      3: ["molecule","dust","sensor","traffic","factory"],
    }
    chosen=arrangements.get(variant, arrangements[3])
    groups = "".join(f'<g transform="translate({110+245*k} 52) scale({.84 if compact else 1.07})">{scenes[name]}</g>' for k,name in enumerate(chosen))
    # Dotted short bridges, a visual link to the side rails rather than another full-width flow line.
    bridge = "".join(f'<g transform="translate({230+245*k} 52)"><path class="scene-bridge-flow" d="M-56 0Q-28 -15 0 0T56 0"/><circle r="2.2" fill="currentColor"/></g>' for k in range(4))
    extra=" compact" if compact else ""
    # Dotted, softly curved connectors are contained within this decorative row.
    edge = '<svg class="scene-edge left" viewBox="0 0 220 85" preserveAspectRatio="none" aria-hidden="true"><path class="scene-edge-dots" d="M2 8Q39 6 52 35T117 44Q166 59 218 42"/><circle cx="2" cy="8" r="3" fill="currentColor"/><circle cx="218" cy="42" r="2.5" fill="currentColor"/></svg>'
    edge += '<svg class="scene-edge right" viewBox="0 0 220 85" preserveAspectRatio="none" aria-hidden="true"><path class="scene-edge-dots" d="M2 42Q56 26 103 44T169 51Q194 66 218 77"/><circle cx="2" cy="42" r="2.5" fill="currentColor"/><circle cx="218" cy="77" r="3" fill="currentColor"/></svg>'
    st.markdown(f'<div class="atmosphere-scenes{extra}" aria-hidden="true">{edge}<svg class="scene-content" viewBox="0 0 1200 105" preserveAspectRatio="xMidYMid meet"><g opacity=".65">{bridge}</g>{groups}</svg></div>', unsafe_allow_html=True)

def air_divider(variant=0, compact=False):
    if variant not in (0, 2, 5):
        air_scene_strip(variant, compact)
        return
    upper = "M-45 29C160 6 290 46 450 23S730 6 900 30 1100 50 1250 17"
    lower = "M-45 62C160 27 290 87 450 57S730 25 900 61 1100 83 1250 47"
    motifs = [
      '<circle cx="-9" cy="-6" r="7"/><circle cx="9" cy="5" r="8"/><path d="M-7 0L5 2"/><circle cx="18" cy="-10" r="3"/>',
      '<path d="M-18 8V0L-10 -8H8L15 0H20V8Z"/><circle cx="-10" cy="9" r="4"/><circle cx="12" cy="9" r="4"/><path d="M-7 -5H6L10 0H-11Z"/>',
      '<path d="M0 -13V1M0 0L-9 9M0 0L9 9M-10 -9Q-23 -4 -21 12T-5 12V-5M10 -9Q23 -4 21 12T5 12V-5"/>',
      '<rect x="-11" y="-14" width="22" height="28" rx="5"/><path d="M-7 3L-3 -4 1 5 5 -7 8 0M0 -14V-20"/>',
      '<path d="M-13 10Q-22 -5 -4 -14Q10 -22 20 -17Q18 -3 7 5L-13 10Z M-15 14L15 -15"/>',
      '<circle r="14"/><ellipse rx="7" ry="14"/><path d="M-14 0H14M0 -14V14"/>',
      '<path d="M-19 11V-7H-11V11M-5 11V0L2 -7V0L9 -7V0H21V11Z"/><circle cx="-15" cy="-13" r="5"/><circle cx="-9" cy="-19" r="4"/>',
      '<path d="M-19 0H8Q17 0 14 -8T3 -9M-22 9H14Q24 9 21 2M-15 -9H-2"/><circle cx="-22" cy="-17" r="3"/>',
      '<path d="M0 2V17M-5 17H5"/><circle r="3"/><path d="M0 -3L-4 -20Q7 -13 4 -4ZM3 1L21 8Q9 13 4 5ZM-2 2L-17 15Q-18 2 -4 0Z"/>',
      '<circle r="13"/><circle cx="-6" cy="-5" r="3"/><circle cx="6" cy="4" r="4"/><circle cx="-7" cy="7" r="2"/><circle cx="10" cy="-8" r="2"/>',
      '<path d="M-13 10L-1 -16 13 10Z"/><path d="M0 -7V2M0 6V7"/><circle r="21" stroke-dasharray="2 5"/>',
      '<path d="M-16 -9H16V9H-16Z M-26 -4H-16M16 4H26M-8 -9V9M7 -9V9"/><circle cx="29" cy="4" r="3"/>'
    ]
    # Two interlaced currents; every symbol is clipped to this separate decorative row.
    travelers = []
    for lane,path in enumerate((upper,lower)):
        for k in range(8):
            phase = k*3.0+lane*1.5
            size = 1.08 if (k+lane)%3==0 else .82
            travelers.append(f'<g class="divider-symbol"><animateMotion path="{path}" dur="24s" begin="-{phase:.1f}s" repeatCount="indefinite" rotate="auto"/><g transform="scale({size})">{motifs[(variant+k+lane*5)%len(motifs)]}</g></g>')
    extra = " compact" if compact else ""
    st.markdown(f"""<div class="atmosphere-divider{extra}" aria-hidden="true">
      <svg viewBox="0 0 1200 90" preserveAspectRatio="none">
        <path class="divider-line" d="{upper}"/><path class="divider-dots" d="{upper}"/>
        <path class="divider-line secondary" d="{lower}"/><path class="divider-dots" d="{lower}"/>
        <path class="divider-line thin" d="M-50 46C180 14 290 67 450 41S730 19 900 46 1100 65 1250 32"/>
        {"".join(travelers)}
      </svg></div>""", unsafe_allow_html=True)

@st.cache_data(ttl=600, show_spinner=False)
def fetch(url, params):
    response = requests.get(
        url,
        params=params,
        timeout=25
    )
    response.raise_for_status()
    return response.json()


def locate(city):
    data = fetch(GEO, {
        "name": city,
        "count": 10,
        "language": "en",
        "format": "json"
    })
    return data.get("results", [])


def label_location(location):
    return ", ".join(
        str(location[key])
        for key in ["name", "admin1", "country"]
        if location.get(key)
    )
@st.cache_data(ttl=600, show_spinner=False)
def load_air(lat, lon):
    fields = [
        "us_aqi",
        "european_aqi"
    ] + list(POLLUTANTS.keys())

    data = fetch(AIR, {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(fields),
        "current": ",".join(fields),
        "past_days": 30,
        "forecast_days": 7,
        "timezone": "Asia/Kolkata"
    })

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    current=dict(data.get("current", {}))
    current["_loaded_at_utc"]=pd.Timestamp.now(tz="UTC").isoformat()
    return df,current


@st.cache_resource(show_spinner=False)
def air_prefetch_pool():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock
    return ThreadPoolExecutor(max_workers=2), {}, Lock()


def prefetch_air(point, timezone_needed=False):
    """Warm the ordinary ten-minute data cache asynchronously, at most once per 5 min."""
    if not point:
        return
    from time import monotonic
    from concurrent.futures import ThreadPoolExecutor
    lat, lon = map(float, point)
    key = (lat, lon, bool(timezone_needed))
    pool, recent, lock = air_prefetch_pool()
    with lock:
        now = monotonic()
        for old,t in list(recent.items()):
            if now-t > 600:
                recent.pop(old, None)
        if key in recent and now-recent[key] < 300:
            return
        # A bounded set protects against a rapid series of clicks.
        if len(recent) >= 32:
            return
        recent[key] = now
    def warm():
        try:
            load_air(lat, lon)
            if timezone_needed:
                fetch(WEATHER, {"latitude":lat,"longitude":lon,
                    "current":"temperature_2m","timezone":"auto"})
        except Exception:
            with lock:
                recent.pop(key, None)
    pool.submit(warm)


@st.cache_data(ttl=600, show_spinner=False)
def load_weather(lat, lon):
    data = fetch(WEATHER, {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(WEATHER_FIELDS),
        "current": ",".join(WEATHER_FIELDS),
        "past_days": 30,
        "forecast_days": 7,
        "timezone": "Asia/Kolkata"
    })

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    return df, data.get("current", {})


def category(aqi):
    if pd.isna(aqi):
        return "Unavailable", "#94a3b8"
    if aqi <= 50:
        return "Good", "#22c55e"
    if aqi <= 100:
        return "Moderate", "#eab308"
    if aqi <= 150:
        return "Unhealthy for Sensitive Groups", "#f97316"
    if aqi <= 200:
        return "Unhealthy", "#ef4444"
    if aqi <= 300:
        return "Very Unhealthy", "#a855f7"

    return "Hazardous", "#881337"


def value_text(value, digits=1):
    if value is None or pd.isna(value):
        return "N/A"

    return f"{value:.{digits}f}"
@st.cache_data(ttl=600, max_entries=48, show_spinner=False)
def histogram_figure(df, **kwargs):
    return px.histogram(df, **kwargs)


@st.cache_data(ttl=600, max_entries=48, show_spinner=False)
def bar_figure(df, **kwargs):
    return px.bar(df, **kwargs)


@st.cache_data(ttl=600, max_entries=12, show_spinner=False)
def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")


CITY_SAMPLES={
    "india": (("Mannargudi",10.6663,79.4506),("Chennai",13.0827,80.2707),("Tiruchirappalli",10.7905,78.7047),
              ("Bengaluru",12.9716,77.5946),("Delhi",28.6139,77.2090),("Mumbai",19.0760,72.8777),
              ("Hyderabad",17.3850,78.4867),("Kolkata",22.5726,88.3639)),
    "world": (("London, UK",51.5072,-0.1276),("New York, USA",40.7128,-74.0060),("Tokyo, Japan",35.6762,139.6503),
              ("Singapore",1.3521,103.8198),("Paris, France",48.8566,2.3522),("Dubai, UAE",25.2048,55.2708),
              ("Sydney, Australia",-33.8688,151.2093),("Delhi, India",28.6139,77.2090))
}


def forecast_risk(df,now=None):
    now=pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None) if now is None else pd.Timestamp(now)
    if now.tzinfo is not None:
        now=now.tz_convert("Asia/Kolkata").tz_localize(None)
    future=df.loc[(df["time"]>=now)&(df["time"]<=now+pd.Timedelta(days=7)),["time","us_aqi"]].copy()
    future["us_aqi"]=pd.to_numeric(future["us_aqi"],errors="coerce")
    future=future.dropna(subset=["us_aqi"]).sort_values("time")
    if future.empty:
        return None
    peak=future.loc[future["us_aqi"].idxmax()]
    high=future[future["us_aqi"]>100]
    return {"peak_aqi":float(peak["us_aqi"]),"peak_time":peak["time"],
            "first_risk":None if high.empty else high.iloc[0]["time"],"risk_hours":len(high)}


def format_ist(value):
    if value is None or pd.isna(value):
        return "Unavailable"
    try:
        stamp=pd.Timestamp(value)
        if stamp.tzinfo is not None:
            stamp=stamp.tz_convert("Asia/Kolkata")
        return stamp.strftime("%d %b, %I:%M %p")+" IST"
    except (ValueError,TypeError):
        return "Unavailable"


def insight(title,lines,risk=False,robot=False):
    icon='<span class="air-live-dot'+(' air-risk-dot' if risk else '')+'" aria-hidden="true"></span>'
    if robot:
        icon='<span class="air-mini-bot" aria-hidden="true">'+ '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" aria-hidden="true">\n<defs><linearGradient id="shell" x1="11" y1="8" x2="52" y2="58" gradientUnits="userSpaceOnUse"><stop stop-color="#f3f8fa"/><stop offset=".38" stop-color="#a8bfca"/><stop offset="1" stop-color="#405b68"/></linearGradient><linearGradient id="visor" x1="18" y1="21" x2="48" y2="43"><stop stop-color="#233c48"/><stop offset="1" stop-color="#06141f"/></linearGradient></defs>\n<path d="M23 10h18l2 5 7 2 7 12v17L47 55H17L7 46V29l7-12 7-2z" fill="url(#shell)" stroke="#e1f0f5" stroke-width="1.3" stroke-linejoin="round"/>\n<path d="M9 29h5v15H9zM50 29h5v15h-5z" fill="#2f4e5c"/>\n<path d="M17 22l6-4h18l6 4 5 9v11l-6 6H18l-6-6V31z" fill="url(#visor)" stroke="#7193a1" stroke-width="1.2"/>\n<path d="M18 27l5-4h18l5 4" stroke="#f4fcff" opacity=".32" stroke-width="1.1"/>\n<path class="bot-eye" d="M20 32h8v5h-8zM36 32h8v5h-8z" fill="#a2ffe5"/>\n<path d="M27 43h10" stroke="#6d999c" stroke-width="1.4" stroke-linecap="square"/>\n<path d="M24 51h16M28 9V5h8v4" stroke="#c8ebeb" stroke-width="1.3" stroke-linecap="square"/>\n<path d="M12 45l5 5M52 45l-5 5" stroke="#94e4d3" stroke-width="1.4"/>\n</svg>' +'</span>'
    st.markdown('<div class="air-insight">'+icon+'<div><strong>'+html.escape(title)+'</strong><small>'+
                '<br>'.join(html.escape(line) for line in lines)+'</small></div></div>',unsafe_allow_html=True)


def freshness_panel(current):
    insight("Data freshness",["Modeled reading: "+format_ist(current.get("time")),
             "Loaded into app cache: "+format_ist(current.get("_loaded_at_utc"))])
    st.caption("Open-Meteo / CAMS modeled data; cache refreshes on access after 10 minutes. Not a local sensor reading.")


def risk_panel(df):
    risk=forecast_risk(df)
    if risk is None:
        st.info("Forecast risk unavailable: no valid future AQI readings.")
        return
    first=risk["first_risk"]
    summary=("No modeled hourly US AQI above 100." if first is None else
             f'{risk["risk_hours"]} forecast hours above US AQI 100. First: {format_ist(first)}.')
    insight("Forecast risk outlook",[summary,f'Peak: {risk["peak_aqi"]:.0f} at {format_ist(risk["peak_time"])}'],risk=first is not None)
    st.caption("Modeled hourly forecast, not a guarantee; all forecast timestamps are IST.")


def assistant_answer(question,current,df,location):
    q=question.strip().lower()
    value=current.get("us_aqi")
    if any(x in q for x in ("forecast","tomorrow","peak","risk")):
        risk=forecast_risk(df)
        if risk is None:
            return "Forecast data is unavailable for this location."
        first=risk["first_risk"]
        later=(" No modeled hourly reading exceeds 100." if first is None else
               f" First modeled hour above 100: {format_ist(first)}.")
        return f'Peak modeled US AQI: {risk["peak_aqi"]:.0f} at {format_ist(risk["peak_time"])}.'+later
    if any(x in q for x in ("pm2","pm10","pollutant")):
        return ("PM2.5 and PM10 are airborne particles up to 2.5 and 10 micrometers in diameter. "+
                f"Modeled PM2.5: {value_text(current.get('pm2_5'))} µg/m³; PM10: {value_text(current.get('pm10'))} µg/m³.")
    if any(x in q for x in ("source","data","updated","time")):
        return f"Open-Meteo / CAMS modeled data for {location}; reading: {format_ist(current.get('time'))}. App cache: {format_ist(current.get('_loaded_at_utc'))}."
    if any(x in q for x in ("aqi","air","quality")) or not q:
        if value is None or pd.isna(value):
            return "AQI summarizes air pollution. Current modeled US AQI is unavailable."
        return f"Modeled US AQI in {location}: {value:.0f} ({category(value)[0]}). Higher AQI generally means worse air quality."
    return "I am a built-in rule-based guide. Ask about AQI, pollutants, forecast risk or data timestamps."


def mini_assistant(current,df,location):
    # This container is viewport-fixed; the panel owns its own scroll region.
    with st.container(key="air_mini_widget"):
        if not st.session_state.get("air_mini_open",False):
            st.button("Open AirSense assistant",key="air_mini_launcher",help="Open AirSense Mini Assistant",
                      on_click=lambda: st.session_state.__setitem__("air_mini_open",True))
            return
        with st.container(key="air_mini_panel"):
            st.button("Close assistant ×",key="air_mini_close",use_container_width=True,
                      on_click=lambda: st.session_state.__setitem__("air_mini_open",False))
            insight("AirSense Mini Assistant",[location or "Select a location on the dashboard."],robot=True)
            prompts=["What does the current AQI mean?","Explain PM2.5 and PM10","What is the forecast risk?","Where does the data come from?"]
            question=st.radio("Quick question",prompts,key="air_mini_prompt",on_change=lambda: st.session_state.__setitem__("air_mini_custom",""))
            custom=st.text_input("Or ask an AQI question",max_chars=180,key="air_mini_custom")
            st.info(assistant_answer(custom or question,current,df,location or "the selected location"))
            st.caption("Rule-based guide using modeled data; not a general-purpose AI or medical advisor.")


@st.cache_data(ttl=600,max_entries=4,show_spinner=False)
def city_ranking(region):
    cities=CITY_SAMPLES[region]
    rows=fetch(AIR,{"latitude":",".join(str(c[1]) for c in cities),"longitude":",".join(str(c[2]) for c in cities),
                    "current":"us_aqi","timezone":"Asia/Kolkata"})
    if not isinstance(rows,list) or len(rows)!=len(cities):
        raise ValueError("Incomplete city sample")
    result=[]
    for (name,_,_),row in zip(cities,rows):
        current=row.get("current",{})
        aqi=current.get("us_aqi")
        if aqi is None or pd.isna(aqi):
            continue
        result.append({"City":name,"US AQI":float(aqi),"Category":category(aqi)[0],
                       "Reading time (IST)":format_ist(current.get("time"))})
    table=pd.DataFrame(result,columns=["City","US AQI","Category","Reading time (IST)"])
    if not table.empty:
        table=table.sort_values(["US AQI","City"]).reset_index(drop=True)
        table.insert(0,"Rank",table["US AQI"].rank(method="min").astype(int))
    return table


def city_rankings_page(region):
    st.header("City Air Quality Rankings")
    st.caption(("India" if region=="india" else "World")+" · 8 selected cities · lower modeled US AQI ranks first. Sample only, not an official or exhaustive ranking.")
    try:
        ranking=city_ranking(region)
    except Exception:
        st.warning("City ranking temporarily unavailable. Other AirSense tools remain available.")
        return
    if ranking.empty:
        st.warning("No current modeled AQI readings available for the sample.")
        return
    first,last=ranking.iloc[0],ranking.iloc[-1]
    insight("Lowest in this sample",[f'{first["City"]} · US AQI {first["US AQI"]:.0f}'])
    insight("Highest in this sample",[f'{last["City"]} · US AQI {last["US AQI"]:.0f}'],risk=True)
    fig=px.bar(ranking.sort_values("US AQI",ascending=False),x="US AQI",y="City",orientation="h",
               title="Selected city US AQI",color="US AQI",color_continuous_scale=["#4ab68b","#ebc75d","#ef7b71"])
    fig.update_coloraxes(showscale=False)
    fig.update_layout(height=420)
    chart(fig,margin=dict(l=10,r=15,t=48,b=35))
    st.dataframe(ranking,hide_index=True,use_container_width=True)
    st.caption(f"{len(ranking)} of {len(CITY_SAMPLES[region])} modeled readings available. Source: Open-Meteo / CAMS; cached 10 minutes.")


def chart(fig, margin=None):
    # One responsive figure for all analysis pages. No right-side legend clipping.
    fig = go.Figure(fig)
    has_cartesian = any(trace.type not in ("indicator", "pie", "sunburst", "treemap") for trace in fig.data)
    if has_cartesian:
        labels = {"us_aqi": "US AQI", "european_aqi": "European AQI"}
        for trace in fig.data:
            if trace.name in labels:
                trace.name = labels[trace.name]
        fig.update_xaxes(automargin=True)
        fig.update_yaxes(automargin=True)
        # Horizontal legends wrap within the chart width, unlike a fixed right legend.
        if fig.layout.legend.orientation != "h":
            fig.update_layout(legend=dict(orientation="h", x=0, xanchor="left",
                y=-0.24, yanchor="top", title_text="", font=dict(size=12)))
        if fig.layout.title.text:
            fig.update_layout(title=dict(font=dict(size=15), x=0.01, xanchor="left", automargin=True))
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e9e9eb", family="Segoe UI, Arial, sans-serif", size=13),
        margin=margin or dict(l=20, r=20, t=52, b=42 if has_cartesian else 20),
        hovermode="x unified",
        autosize=True
    )
    st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "scrollZoom": False})


@st.cache_data(ttl=600, max_entries=40, show_spinner=False)
def trend_figure(df, columns, title):
    fig = px.line(
        df,
        x="time",
        y=columns,
        title=title
    )

    fig.update_traces(
        line=dict(width=2)
    )

    return fig


def trend(df, columns, title):
    chart(trend_figure(df, columns, title))


@st.cache_data(ttl=600, max_entries=96, show_spinner=False)
def gauge_figure(aqi):
    status, color = category(aqi)

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=float(aqi),
        title={"text": status},
        gauge={
            "axis": {"range": [0, max(500, float(aqi))]},
            "bar": {"color": color},
            "steps": [
                {"range": [0, 50], "color": "#14532d"},
                {"range": [50, 100], "color": "#854d0e"},
                {"range": [100, 150], "color": "#9a3412"},
                {"range": [150, 200], "color": "#991b1b"},
                {"range": [200, 300], "color": "#581c87"},
                {"range": [300, 500], "color": "#4c0519"}
            ]
        }
    ))

    fig.update_layout(height=320)
    return fig


def gauge(aqi):
    if aqi is None or pd.isna(aqi):
        st.warning("AQI data unavailable")
        return
    chart(gauge_figure(aqi))


def time_features(df):
    features = pd.DataFrame(index=df.index)

    features["hour"] = df["time"].dt.hour
    features["day"] = df["time"].dt.day
    features["month"] = df["time"].dt.month
    features["weekday"] = df["time"].dt.dayofweek
    features["dayofyear"] = df["time"].dt.dayofyear

    features["hour_sin"] = np.sin(
        2 * np.pi * features["hour"] / 24
    )

    features["hour_cos"] = np.cos(
        2 * np.pi * features["hour"] / 24
    )

    return features


@st.cache_data(ttl=600, max_entries=16, show_spinner=False)
def evaluate_models(history):
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    data = history.dropna(
        subset=["us_aqi"]
    ).sort_values("time").copy()

    if len(data) < 100:
        return pd.DataFrame(), pd.DataFrame()

    X = time_features(data)
    y = data["us_aqi"]

    split = int(len(data) * 0.8)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    models = {
        "Random Forest": RandomForestRegressor(
            n_estimators=150,
            max_depth=12,
            random_state=42,
            n_jobs=2
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=3,
            random_state=42
        )
    }

    results = []

    predictions = pd.DataFrame({
        "time": data["time"].iloc[split:].values,
        "Actual AQI": y_test.values
    })

    baseline = np.full(
        len(y_test),
        y_train.mean()
    )

    results.append({
        "Model": "Baseline",
        "MAE": mean_absolute_error(y_test, baseline),
        "RMSE": np.sqrt(
            mean_squared_error(y_test, baseline)
        ),
        "R2": r2_score(y_test, baseline)
    })

    predictions["Baseline"] = baseline

    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)

        predictions[name] = pred

        results.append({
            "Model": name,
            "MAE": mean_absolute_error(y_test, pred),
            "RMSE": np.sqrt(
                mean_squared_error(y_test, pred)
            ),
            "R2": r2_score(y_test, pred)
        })

    return pd.DataFrame(results), predictions
@st.cache_resource(show_spinner=False)
def analysis_warm_pool():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock
    return ThreadPoolExecutor(max_workers=1), {"last":{}, "future":None}, Lock()


def warm_analysis_pages(point, df):
    """Precompute only one selected location at a time; no fabricated results."""
    from time import monotonic
    pool, state, lock = analysis_warm_pool()
    key = tuple(map(float, point))
    with lock:
        now = monotonic()
        for old,t in list(state["last"].items()):
            if now-t > 600:
                state["last"].pop(old, None)
        if state["future"] is not None and not state["future"].done():
            return
        if key in state["last"] and now-state["last"][key] < 300:
            return
        state["last"][key] = now
        def warm():
            weather_df = None
            try:
                weather_df, _ = load_weather(*key)
            except Exception:
                pass
            # Wait until the first dashboard render settles before generating charts.
            from time import sleep
            sleep(5)
            if weather_df is not None:
                try:
                    for field, title in [
                        ("temperature_2m","Temperature Timeline"),
                        ("relative_humidity_2m","Humidity Timeline"),
                        ("wind_speed_10m","Wind Speed Analysis"),
                        ("precipitation","Precipitation Analysis")]:
                        trend_figure(weather_df,[field],title)
                        sleep(.12)
                except Exception:
                    pass
            # Reuse identical default history/forecast figures. These are prepared
            # only after the first dashboard frame rather than on the click path.
            try:
                now = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)
                history = df[(df["time"] <= now) & (df["time"] >= now - pd.Timedelta(days=7))].copy()
                future = df[(df["time"] >= now) & (df["time"] <= now + pd.Timedelta(days=7))].copy()
                trend_figure(history,["us_aqi","european_aqi"],"Historical AQI Timeline")
                daily = history.set_index("time").resample("D").mean(numeric_only=True).reset_index()
                bar_figure(daily,x="time",y="us_aqi",color="us_aqi",title="Daily Average AQI",color_continuous_scale="Turbo")
                if not future.empty:
                    trend_figure(future,["us_aqi","european_aqi"],"Upcoming Air Quality Forecast")
                    trend_figure(future,["pm2_5","pm10"],"Particulate Matter Forecast")
            except Exception:
                pass
            # Reuse exactly the same chronological model results from cache.
            try:
                now = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)
                evaluate_models(df[df["time"] <= now].copy())
            except Exception:
                pass
        state["future"] = pool.submit(warm)


def animated_aqi_card(current):
    try:
        aqi = float(current.get("us_aqi"))
        if not np.isfinite(aqi) or aqi < 0:
            raise ValueError()
        aqi = int(aqi + 0.5)
    except (TypeError, ValueError):
        st.info("AQI data is unavailable.")
        return

    if aqi <= 50:
        status = "Good"
        color = "#22c55e"
        advice = "Enjoy normal outdoor activities."
    elif aqi <= 100:
        status = "Moderate"
        color = "#eab308"
        advice = "Unusually sensitive people should reduce prolonged outdoor exertion if needed."
    elif aqi <= 150:
        status = "Unhealthy for Sensitive Groups"
        color = "#f97316"
        advice = "Sensitive groups should reduce prolonged or heavy outdoor exertion."
    elif aqi <= 200:
        status = "Unhealthy"
        color = "#ef4444"
        advice = "Reduce prolonged outdoor exertion. Sensitive groups should avoid it."
    elif aqi <= 300:
        status = "Very Unhealthy"
        color = "#a855f7"
        advice = "Avoid strenuous outdoor activities. Sensitive groups should avoid outdoor physical activity."
    else:
        status = "Hazardous"
        color = "#be123c"
        advice = "Avoid outdoor physical activity and stay in cleaner indoor air."

    # The same illustrative character responds to three AQI bands.
    if aqi <= 50:
        mood, mood_label, mood_note = "good", "Easy breathing", "Good air quality"
        face = '<path d="M83 65 Q100 83 117 65" fill="none" stroke="#32272b" stroke-width="3.6" stroke-linecap="round"/>'
        arms = '<path d="M70 112 Q47 115 33 137 M130 112 Q153 115 167 137" />'
    elif aqi <= 100:
        mood, mood_label, mood_note = "moderate", "Take it easy", "Moderate air quality"
        face = '<path d="M84 69 Q100 67 116 69" fill="none" stroke="#32272b" stroke-width="3.6" stroke-linecap="round"/>'
        arms = '<path d="M70 112 Q53 130 68 153 M130 112 Q147 126 139 146" />'
    else:
        mood, mood_label, mood_note = "poor", "Air quality caution", "Sensitive people may be affected"
        face = '<path d="M85 73 Q100 58 115 73" fill="none" stroke="#32272b" stroke-width="3.6" stroke-linecap="round"/>'
        arms = '<path d="M70 112 Q45 126 67 143 M130 112 Q148 95 118 76" />'
    character = f"""
    <div class="character {mood}" aria-label="Illustration: {mood_label}">
      <div class="character-scene">
        <svg class="person-art" viewBox="0 0 200 220" role="img" aria-hidden="true">
          <defs>
            <linearGradient id="skinShade" x1="0" x2="1" y1="0" y2=".8">
              <stop stop-color="#ffe0c4"/><stop offset="1" stop-color="#d79776"/>
            </linearGradient>
            <linearGradient id="jacketShade" x1="0" x2="1" y1="0" y2="1">
              <stop stop-color="#777780"/><stop offset=".48" stop-color="#444750"/><stop offset="1" stop-color="#262831"/>
            </linearGradient>
            <radialGradient id="characterHalo">
              <stop stop-color="{color}" stop-opacity=".19"/><stop offset="1" stop-color="{color}" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle cx="100" cy="104" r="87" fill="url(#characterHalo)"/>
          <g class="character-orbit" fill="none" stroke="{color}" stroke-opacity=".52" stroke-width="1.2">
            <circle cx="100" cy="104" r="78" stroke-dasharray="3 10" />
            <ellipse cx="100" cy="104" rx="86" ry="37" transform="rotate(-25 100 104)" stroke-dasharray="20 12" />
            <circle cx="22" cy="104" r="3.4" fill="{color}" stroke="none"/>
            <circle cx="178" cy="104" r="2.6" fill="{color}" stroke="none"/>
          </g>

          <ellipse class="ground" cx="100" cy="198" rx="57" ry="8" fill="#0003"/>
          <g class="person-body">
            <path d="M83 151 L78 194 M117 151 L122 194" stroke="#b8bac1" stroke-width="13" stroke-linecap="round"/>
            <path d="M78 194 H65 M122 194 H135" stroke="#54555d" stroke-width="12" stroke-linecap="round"/>
            <rect class="torso" x="67" y="88" width="66" height="70" rx="25" fill="url(#jacketShade)" stroke="{color}" stroke-width="1.8"/>
            <path d="M100 91V154 M73 136Q83 143 94 143 M106 143Q117 143 127 136" fill="none" stroke="#d9d9e0" stroke-opacity=".27" stroke-width="1.5"/><path class="chest" d="M83 112 Q100 100 117 112" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>
            <g class="arms" fill="none" stroke="#e2a988" stroke-width="11" stroke-linecap="round">{arms}</g>
            <g class="person-head">
              <circle cx="100" cy="55" r="38" fill="url(#skinShade)" stroke="#c69076" stroke-width="1.5"/>
              <path d="M65 49 Q60 19 86 15 Q104 5 123 21 Q142 26 136 48 Q119 36 108 31 Q89 51 65 49" fill="#40393a"/>
              <g class="eyes" fill="#32272b"><ellipse cx="86" cy="53" rx="3.5" ry="4.4"/><ellipse cx="114" cy="53" rx="3.5" ry="4.4"/></g>
              {face}
              <circle cx="76" cy="64" r="4.5" fill="#e99a95" opacity=".65"/>
              <circle cx="124" cy="64" r="4.5" fill="#e99a95" opacity=".65"/>
            </g>
          </g>
          <g class="breath" fill="none" stroke="{color}" stroke-width="2.8" stroke-linecap="round">
            <path d="M144 63 Q159 55 170 64 T192 64"/>
            <path d="M150 75 Q165 67 174 75 T194 75" opacity=".65"/>
          </g>
        </svg>
      </div>
      <div class="character-label">{mood_label}</div>
      <div class="character-note">{mood_note}</div>
      <div class="character-caption">Illustrative response</div>
    </div>"""

    motion_rule = "* { animation: none !important; }" if not st.session_state.get("play_motion", True) else ""
    progress = min(aqi / 500 * 440, 440)
    warning = "AIR QUALITY WARNING" if aqi > 150 else "ATMOSPHERIC INTELLIGENCE"
    pulse = "pulse 3s infinite" if aqi > 150 else "none"

    particles = "".join(
        f'<span class="particle" style="left:{i * 7}%;animation-delay:{i * 0.5}s;"></span>'
        for i in range(14)
    )

    components.html(f"""
    <style>
        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            padding: 10px;
            font-family: "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
            font-variant-numeric: tabular-nums;
            color: white;
        }}

        .card {{
            position: relative;
            overflow: hidden;
            background: radial-gradient(
                ellipse at top,
                {color}22,
                #242429 60%
            );
            border: 1px solid {color};
            border-radius: 26px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 0 20px {color}44;
            animation: appear 0.9s ease;
        }}

        .tag {{
            font-size: 11px;
            letter-spacing: 3px;
            color: {color};
            animation: {pulse};
        }}

        h2 {{
            font-size: 26px;
            margin: 15px 0;
        }}

        .gauge {{
            position: relative;
            width: 180px;
            height: 180px;
            margin: 20px auto;
            border-radius: 50%;
            box-shadow: 0 0 35px {color}33;
        }}

        .gauge svg {{
            width: 100%;
            height: 100%;
            transform: rotate(-90deg);
        }}

        .health-visual {{
            display:flex;
            align-items:center;
            justify-content:center;
            gap:clamp(14px,5vw,48px);
            margin:12px auto 3px;
            max-width:580px;
        }}
        .health-visual .gauge {{
            flex:none;
            width:clamp(132px,30vw,187px);
            height:clamp(132px,30vw,187px);
            margin:0;
        }}
        .character {{
            max-width:240px; flex:1; min-width:112px;
            color:#e9e9ed; text-align:center;
        }}
        .character-scene {{
            background:radial-gradient(ellipse at 50% 75%, {color}22, transparent 68%);
        }}
        .person-art {{
            width:100%; max-height:210px; display:block;
            overflow:visible;
        }}
        .person-body, .person-head, .eyes, .torso, .chest {{
            transform-box:fill-box;
            transform-origin:center;
        }}
        .person-body {{transform-origin:50% 95%;}}
        .eyes {{animation: blink 5.7s infinite;}}
        .good .person-body {{animation: calm-breathing 4s ease-in-out infinite;}}
        .good .chest {{animation: chest-rise 4s ease-in-out infinite;}}
        .good .breath {{animation: breath-out 4s ease-in-out infinite;}}
        .moderate .person-body {{animation: uncertain-breathing 3.3s ease-in-out infinite;}}
        .moderate .person-head {{animation: look-around 5.9s ease-in-out infinite;}}
        .moderate .breath {{animation: breath-out 3.3s ease-in-out infinite; opacity:.55;}}
        .poor .person-body {{animation: cough-lean 4.5s ease-in-out infinite;}}
        .poor .person-head {{animation: worried-nod 4.5s ease-in-out infinite;}}
        .poor .breath {{animation: cough-puff 4.5s ease-in-out infinite;}}
        .character-label {{color:{color}; font-weight:700; font-size:17px; margin-top:2px;}}
        .character-note {{font-size:12px; color:#e1e1e4; margin-top:3px;}}
        .character-caption {{font-size:10px; letter-spacing:.06em; color:#b3b3bc; margin-top:5px;}}
        @keyframes blink {{
            0%, 45%, 49%, 100% {{transform:scaleY(1);}}
            47% {{transform:scaleY(.08);}}
        }}
        @keyframes calm-breathing {{
            0%,100% {{transform:scaleY(1) translateY(0);}}
            50% {{transform:scaleY(1.025) translateY(-2px);}}
        }}
        @keyframes chest-rise {{0%,100% {{transform:scale(1);}} 50% {{transform:scale(1.1);}}}}
        @keyframes breath-out {{
            0%,35% {{transform:translateX(-4px); opacity:0;}}
            55% {{opacity:.8;}}
            100% {{transform:translateX(12px); opacity:0;}}
        }}
        @keyframes uncertain-breathing {{
            0%,100% {{transform:rotate(0deg) scaleY(1);}}
            50% {{transform:rotate(2.3deg) scaleY(1.018);}}
        }}
        @keyframes look-around {{0%,100% {{transform:rotate(0deg);}} 50% {{transform:rotate(-4deg);}}}}
        @keyframes cough-lean {{
            0%,24%,70%,100% {{transform:rotate(7deg);}}
            35%,53% {{transform:rotate(15deg) translateY(2px);}}
            44%,61% {{transform:rotate(9deg);}}
        }}
        @keyframes worried-nod {{
            0%,24%,70%,100% {{transform:rotate(0deg);}}
            35%,53% {{transform:rotate(9deg);}}
            44%,61% {{transform:rotate(2deg);}}
        }}
        @keyframes cough-puff {{
            0%,24%,70%,100% {{transform:translateX(0);opacity:0;}}
            35%,53% {{transform:translateX(7px);opacity:1;}}
            44%,61% {{transform:translateX(20px);opacity:0;}}
        }}
        @media (max-width:460px) {{
            .health-visual {{gap:10px;}}
            .character-label {{font-size:14px;}}
            .character-note {{font-size:11px;}}
            .character-caption {{font-size:9px;}}
            .number {{font-size:40px !important;}}
        }}

        .track {{
            fill: none;
            stroke: #484850;
            stroke-width: 10;
        }}

        .progress {{
            fill: none;
            stroke: {color};
            stroke-width: 10;
            stroke-linecap: round;
            stroke-dasharray: 440;
            stroke-dashoffset: {440 - progress};
            filter: drop-shadow(0 0 6px {color});
            animation: fillGauge 1.8s ease;
        }}

        .gauge-text {{
            position: absolute;
            inset: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }}

        .number {{
            font-size: 52px;
            font-weight: bold;
            color: {color};
            text-shadow: 0 0 18px {color}66;
        }}

        .unit {{
            font-size: 13px;
            letter-spacing: 3px;
            color: #b6b6bf;
        }}

        .status {{
            font-size: 22px;
            font-weight: bold;
            color: {color};
            margin: 15px 0;
        }}

        .advice {{
            position: relative;
            background: #ffffff0b;
            border: 1px solid #ffffff18;
            border-radius: 18px;
            padding: 18px;
            margin-top: 20px;
            line-height: 1.6;
        }}

        .advice strong {{
            color: {color};
        }}

        .footer {{
            margin-top: 18px;
            font-size: 11px;
            letter-spacing: 2px;
            color: #b6b6bf;
        }}

        .particle {{
            position: absolute;
            bottom: -10px;
            width: 5px;
            height: 5px;
            border-radius: 50%;
            background: {color};
            box-shadow: 0 0 8px {color};
            animation: floatUp 7s linear infinite;
            pointer-events: none;
        }}

        @keyframes fillGauge {{
            from {{
                stroke-dashoffset: 440;
            }}
            to {{
                stroke-dashoffset: {440 - progress};
            }}
        }}

        @keyframes floatUp {{
            from {{
                transform: translateY(0);
                opacity: 0;
            }}
            50% {{
                opacity: 0.5;
            }}
            to {{
                transform: translateY(-600px);
                opacity: 0;
            }}
        }}

        @keyframes appear {{
            from {{
                opacity: 0;
                transform: translateY(15px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        @keyframes pulse {{
            50% {{
                opacity: 0.5;
                text-shadow: 0 0 15px {color};
            }}
        }}


        .card {{
            border-color:{color}88;
            background: radial-gradient(ellipse at 23% 28%,{color}19,transparent 52%),
                linear-gradient(140deg,#232329,#18191e 62%,#25252a);
            box-shadow: 0 12px 32px #0005,inset 0 1px 0 #ffffff15;
        }}
        .health-visual {{max-width:690px; gap:clamp(18px,6vw,70px); margin:14px auto 5px;}}
        .health-visual .gauge {{
            width:clamp(140px,30vw,220px);height:clamp(140px,30vw,220px);
            background:radial-gradient(circle,#27282e 0%,#1e1f24 52%,transparent 54%);
            box-shadow:inset 0 0 24px {color}14,0 0 28px {color}23;
        }}
        .gauge::before {{
            content:""; position:absolute; inset:2px; border-radius:50%; border:1px dashed {color}99;
            animation: dial-orbit 35s linear infinite; pointer-events:none;
        }}
        .gauge::after {{
            content:""; position:absolute; inset:24%; border:1px solid #ffffff12;border-radius:50%;pointer-events:none;
        }}
        .gauge svg {{position:absolute;inset:0;}}
        .gauge .track {{stroke:#55565e80;stroke-width:9;}}
        .gauge .progress {{stroke-width:9;}}
        .gauge-text {{z-index:2;}}
        .number {{font-size:clamp(39px,7vw,62px);font-weight:800;line-height:1.0;}}
        .unit {{font-size:11px;letter-spacing:.18em;margin-top:5px;}}
        .gauge-scale {{font-size:9px;color:#b9bac3;letter-spacing:.08em;margin-top:8px;}}
        .character {{max-width:255px;}}
        .character-scene {{position:relative; background:radial-gradient(ellipse at 50% 60%,{color}18,transparent 70%);}}
        .person-art {{max-height:224px;}}
        .character-orbit {{transform-origin:100px 104px;animation:dial-orbit 17s linear infinite;}}
        .character-label {{font-size:18px;letter-spacing:.01em;}}
        .status {{display:table;margin:12px auto;padding:7px 18px;border-radius:99px;background:{color}15;border:1px solid {color}65;font-size:19px;}}
        .advice {{margin-top:13px;padding:12px 18px;background:linear-gradient(100deg,{color}12,#ffffff08);}}
        .advice p {{margin:5px 0;}}
        @keyframes dial-orbit {{to {{transform:rotate(360deg);}}}}
        @media(max-width:460px) {{
          .health-visual {{gap:12px;}}
          .character-label {{font-size:14px;}}
          .character {{min-width:95px;}}
          .health-visual .gauge {{width:132px;height:132px;}}
        }}


        .card {{
          background:radial-gradient(ellipse at 20% 20%,{color}24,transparent 52%),
            linear-gradient(145deg,#3b3b4480,#1e1f24d9 52%,#303139b3);
          backdrop-filter:blur(18px) saturate(1.25);
          border:1px solid {color}77;
          border-radius:32px;
          box-shadow:inset 0 2px 1px #ffffff1d,inset 0 -1px 0 #ffffff10,0 14px 36px #0005;
        }}
        .card::before {{content:""; position:absolute;inset:0;pointer-events:none;border-radius:inherit;
           background:linear-gradient(115deg,#ffffff0f,transparent 35%,transparent 68%,#ffffff08);}}
        .health-visual,.tag,h2,.status,.footer {{position:relative;}}
        .advice {{border:1px solid #ffffff20;border-radius:22px;box-shadow:inset 0 1px 0 #ffffff17;backdrop-filter:blur(10px);}}

        .card {{
          background:radial-gradient(ellipse at 0% 0%,#ffffff2c,transparent 38%),
            radial-gradient(ellipse at 26% 34%,{color}33,transparent 53%),
            radial-gradient(ellipse at 98% 88%,#ffffff14,transparent 40%),
            linear-gradient(150deg,#6e697880,#2a2b34df 55%,#484852af);
          border:1px solid #ffffff65;border-radius:42px;
          box-shadow:inset 0 2px 2px #ffffff58,inset 0 -2px 1px #ffffff20,0 15px 35px #0006;
        }}
        .card::before {{inset:-50% -10%;border-radius:48% 52% 46% 54%;
          background:linear-gradient(112deg,transparent 35%,#ffffff06 48%,#ffffff13 50%,transparent 65%);
          border-top:1px solid #ffffff25;transform:rotate(-18deg);animation:fluid-light 12s ease-in-out infinite alternate;}}
        @keyframes fluid-light {{to {{transform:rotate(-4deg) translateX(7%);}}}}
        .advice {{background:radial-gradient(ellipse at 15% 0%,#ffffff25,transparent 65%),linear-gradient(135deg,#ffffff15,#ffffff04);
            border:1px solid #ffffff3d;border-radius:28px;box-shadow:inset 0 2px 1px #ffffff2f,0 8px 18px #0003;}}
        .status {{box-shadow:inset 0 1px 1px #ffffff4a,0 7px 16px #0003; border:1px solid {color}99;}}

        h2 {{font-family:"Segoe UI Variable Display","Segoe UI",Arial,sans-serif;font-size:28px;font-weight:700;letter-spacing:-.025em;}}
        .number {{font-weight:750;letter-spacing:-.035em;}}
        .character-note,.character-caption,.footer {{color:#d3d4dc;}}
        {motion_rule}
    </style>

    <div class="card">
        {particles}

        <div class="tag">{warning}</div>

        <h2>Atmospheric Health Monitor</h2>

        <div class="health-visual">
        <div class="gauge">
            <svg viewBox="0 0 160 160">
                <circle cx="80" cy="80" r="58" fill="none" stroke="{color}55" stroke-width="1.5" stroke-dasharray="1 5" />
                <circle cx="80" cy="80" r="52" fill="none" stroke="#ffffff20" stroke-width=".7" />
                <circle
                    class="track"
                    cx="80"
                    cy="80"
                    r="70"
                />
                <circle
                    class="progress"
                    cx="80"
                    cy="80"
                    r="70"
                />
            </svg>

            <div class="gauge-text">
                <div class="number">{aqi}</div>
                <div class="unit">US AQI</div><div class="gauge-scale">0–500 INDEX</div>
            </div>
        </div>

        {character}
        </div>

        <div class="status">{status}</div>

        <div class="advice">
            <strong>HEALTH RECOMMENDATION</strong>
            <p>{advice}</p>
        </div>

        <div class="footer">
            AIRSENSE AI | MODELED AIR QUALITY DATA
        </div>
    </div>
    """, height=650)
def dashboard(df, current, location):
    aqi = current.get("us_aqi")
    status, color = category(aqi)
    air_divider(4)
    animated_aqi_card(current)
    air_divider(1)
    st.markdown(
        '<div class="hero">'
        '<h1>AirSense AI | Atmosphere Lab</h1>'
        '<p>Intelligent Environmental Monitoring System</p>'
        '</div>',
        unsafe_allow_html=True
    )

    st.subheader(location)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("US AQI", value_text(aqi, 0))
    c2.metric("Air Quality", status)
    c3.metric(
        "PM2.5",
        value_text(current.get("pm2_5")) + " µg/m³"
    )
    c4.metric(
        "PM10",
        value_text(current.get("pm10")) + " µg/m³"
    )

    left, right = st.columns([1, 2])

    with left:
        gauge(aqi)

    with right:
        now = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)

        recent = df[
            (df["time"] >= now - pd.Timedelta(days=2)) &
            (df["time"] <= now)
        ]

        trend(
            recent,
            ["us_aqi", "european_aqi"],
            "Recent Air Quality Trends"
        )

    air_divider(3)
    st.subheader("Atmospheric Pollutants")

    columns = st.columns(4)

    for i, (key, details) in enumerate(POLLUTANTS.items()):
        columns[i % 4].metric(
            details[0],
            value_text(current.get(key)) + " µg/m³"
        )

    st.caption(
        "Source: Open-Meteo atmospheric model data."
    )


def pollutant_page(df, current):
    st.header("Pollutant Intelligence")

    selected = st.selectbox(
        "Select atmospheric pollutant",
        list(POLLUTANTS.keys()),
        format_func=lambda key: POLLUTANTS[key][0]
    )

    name, description = POLLUTANTS[selected]

    st.info(description)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Current Concentration",
        value_text(current.get(selected)) + " µg/m³"
    )

    now = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)
    history = df[df["time"] <= now]

    c2.metric(
        "Historical Average",
        value_text(history[selected].mean())
    )

    c3.metric(
        "Historical Maximum",
        value_text(history[selected].max())
    )

    trend(
        history,
        [selected],
        name + " Concentration History"
    )

    fig = histogram_figure(
        history,
        x=selected,
        nbins=35,
        title=name + " Distribution"
    )

    chart(fig)   
def history_page(df):
    st.header("Historical Air Quality Analysis")

    now = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).tz_localize(None)

    days = st.slider(
        "Select historical period",
        min_value=1,
        max_value=30,
        value=7
    )

    history = df[
        (df["time"] <= now) &
        (df["time"] >= now - pd.Timedelta(days=days))
    ].copy()

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average AQI",
        value_text(history["us_aqi"].mean())
    )

    c2.metric(
        "Maximum AQI",
        value_text(history["us_aqi"].max())
    )

    c3.metric(
        "Minimum AQI",
        value_text(history["us_aqi"].min())
    )

    trend(
        history,
        ["us_aqi", "european_aqi"],
        "Historical AQI Timeline"
    )

    daily = history.set_index("time").resample(
        "D"
    ).mean(numeric_only=True).reset_index()

    fig = bar_figure(
        daily,
        x="time",
        y="us_aqi",
        color="us_aqi",
        title="Daily Average AQI",
        color_continuous_scale="Turbo"
    )

    chart(fig)

    st.dataframe(
        daily,
        use_container_width=True
    )


def forecast_page(df):
    st.header("7-Day Air Quality Forecast")

    now = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).tz_localize(None)

    future = df[
        (df["time"] >= now) &
        (df["time"] <= now + pd.Timedelta(days=7))
    ].copy()

    if future.empty:
        st.warning("Forecast data unavailable.")
        return

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Expected Average AQI",
        value_text(future["us_aqi"].mean())
    )

    c2.metric(
        "Expected Peak AQI",
        value_text(future["us_aqi"].max())
    )

    c3.metric(
        "Expected Minimum AQI",
        value_text(future["us_aqi"].min())
    )

    risk_panel(future)
    outlook=trend_figure(future,["us_aqi","european_aqi"],"Upcoming Air Quality Forecast")
    elevated=future[future["us_aqi"]>100]
    if not elevated.empty:
        outlook.add_scatter(x=elevated["time"],y=elevated["us_aqi"],mode="markers",
                            name="US AQI >100",marker=dict(size=5,color="#f6aa64"))
    outlook.add_hline(y=100,line_dash="dot",line_color="#f6aa64",opacity=.7)
    chart(outlook)

    trend(
        future,
        ["pm2_5", "pm10"],
        "Particulate Matter Forecast"
    )

    future["Risk Level"] = future["us_aqi"].apply(
        lambda value: category(value)[0]
    )

    st.dataframe(
        future,
        use_container_width=True
    )

    st.caption(
        "Forecast supplied by Open-Meteo atmospheric models."
    )
def ml_page(df):
    st.header("AI & Machine Learning Lab")

    now = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).tz_localize(None)

    history = df[df["time"] <= now].copy()

    st.info(
        "Compare machine learning models using historical AQI data."
    )

    results, predictions = evaluate_models(history)

    if results.empty:
        st.warning("Insufficient data for model training.")
        return

    best = results.sort_values("RMSE").iloc[0]

    c1, c2, c3 = st.columns(3)

    c1.metric("Best Model", best["Model"])
    c2.metric("RMSE", value_text(best["RMSE"], 2))
    c3.metric("R² Score", value_text(best["R2"], 3))

    st.subheader("Model Performance Comparison")

    st.dataframe(
        results,
        use_container_width=True
    )

    fig = bar_figure(
        results,
        x="Model",
        y=["MAE", "RMSE"],
        barmode="group",
        title="Machine Learning Error Comparison"
    )

    chart(fig)

    trend(
        predictions,
        [
            "Actual AQI",
            "Baseline",
            "Random Forest",
            "Gradient Boosting"
        ],
        "Actual vs Predicted AQI"
    )

    st.caption(
        "Models use chronological 80/20 training and testing."
    )


def weather_page(lat, lon):
    st.header("Atmospheric Weather Intelligence")

    df, current = load_weather(lat, lon)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Temperature",
        value_text(current.get("temperature_2m")) + " °C"
    )

    c2.metric(
        "Humidity",
        value_text(current.get("relative_humidity_2m")) + "%"
    )

    c3.metric(
        "Wind Speed",
        value_text(current.get("wind_speed_10m")) + " km/h"
    )

    c4.metric(
        "Pressure",
        value_text(current.get("surface_pressure")) + " hPa"
    )

    trend(
        df,
        ["temperature_2m"],
        "Temperature Timeline"
    )

    trend(
        df,
        ["relative_humidity_2m"],
        "Humidity Timeline"
    )

    trend(
        df,
        ["wind_speed_10m"],
        "Wind Speed Analysis"
    )

    trend(
        df,
        ["precipitation"],
        "Precipitation Analysis"
    )
def comparison_key(region, suffix):
    return f"{region}_comparison_{suffix}"


def search_comparison_city(region):
    k=lambda suffix: comparison_key(region,suffix)
    query=st.session_state.get(k("city"),"").strip()
    st.session_state.pop(k("error"),None)
    if not query:
        return
    old=st.session_state.get(k("selected"),{})
    if old.get("query")==query and old.get("source")=="search":
        return
    try:
        results=search_india_geocode(query) if region=="india" else [
            item for item in locate(query) if map_region_matches(item.get("country_code"),region)]
        if not results:
            st.session_state[k("error")]="No matching city found in India." if region=="india" else "No matching city found. Try a city or town name."
            return
        found=results[0]
        point=(float(found["latitude"]),float(found["longitude"]))
        st.session_state[k("selected")]={"point":point,
            "location":found.get("display_name") or label_location(found),
            "country_code":found.get("country_code",""),"country":found.get("country",""),
            "place_name":found.get("name",""),"state":found.get("admin1",""),
            "source":"search","query":query}
        st.session_state[k("center")]=point
        st.session_state[k("zoom")]=12
        st.session_state[k("version")]=st.session_state.get(k("version"),0)+1
        prefetch_air(point)
    except Exception:
        st.session_state[k("error")]="City search is unavailable right now. Try again or select on the map."


def comparison_place_title(name, meta):
    place=str((meta or {}).get("place_name") or "").strip()
    if place:
        return place
    parts=[part.strip() for part in str(name).split(",") if part.strip()]
    # Older selections may begin with an OSM street reference rather than town name.
    if len(parts)>1 and re.fullmatch(r"[A-Za-z]{0,3}\d+[A-Za-z0-9/-]*",parts[0]):
        return parts[1]
    return parts[0] if parts else "Selected location"


def comparison_location_card(letter, name, point, meta, reading):
    title=comparison_place_title(name,meta)
    aqi=reading.get("us_aqi")
    status,color=category(aqi)
    country=(meta or {}).get("country") or str(name).split(",")[-1].strip()
    point_text=f"{point[0]:.4f}, {point[1]:.4f}" if point else "Unavailable"
    esc=lambda v:html.escape(str(v))
    rows="".join(f'<div class="compare-pollutant"><span>{esc(details[0])}</span><strong>{esc(value_text(reading.get(key)))}</strong><small>&#181;g/m&#179;</small></div>'
                 for key,details in POLLUTANTS.items())
    st.markdown(f"""<section class="compare-location-card" aria-label="Location {letter} details">
      <div class="compare-eyebrow">LOCATION {letter} &nbsp;·&nbsp; {esc(country)}</div>
      <h3>{esc(title)}</h3>
      <div class="compare-address">{esc(name)}</div>
      <div class="compare-aqi"><div><span>US AQI</span><strong>{esc(value_text(aqi,0))}</strong></div>
        <span class="compare-status" style="--status-color:{esc(color)}">{esc(status)}</span></div>
      <div class="compare-grid">{rows}</div>
      <div class="compare-meta"><span>European AQI: {esc(value_text(reading.get("european_aqi"),0))}</span><span>Coordinates: {esc(point_text)}</span><span>Data time: {esc(reading.get("time","Unavailable"))} (IST)</span></div>
    </section>""",unsafe_allow_html=True)


def comparison_full_data(region, locations):
    """Show complete existing datasets without requiring every chart to render at once."""
    st.divider()
    st.header("Complete Location Data")
    st.caption("View the full available data for each selected location. Choose a dataset without changing either map.")
    view=st.selectbox("Data to display",[
        "Air quality - all hourly data","Historical data","7-day forecast",
        "Weather data","Machine learning results","Environmental alerts"
    ],key=comparison_key(region,"full_data"))
    now=pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)
    threshold=None
    if view=="Environmental alerts":
        threshold=st.slider("AQI alert threshold",50,300,100,key=comparison_key(region,"alert_threshold"))
    weather_results={}
    if view=="Weather data":
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures={letter:pool.submit(load_weather,*point) for letter,_,point,_,_ in locations}
            for letter,future in futures.items():
                try:
                    weather_results[letter]=future.result()
                except Exception:
                    weather_results[letter]=None
    friendly={"time":"Time (IST)","us_aqi":"US AQI","european_aqi":"European AQI",
        **{key:details[0]+" (µg/m³)" for key,details in POLLUTANTS.items()},
        "temperature_2m":"Temperature (°C)","relative_humidity_2m":"Humidity (%)",
        "wind_speed_10m":"Wind speed (km/h)","surface_pressure":"Pressure (hPa)","precipitation":"Precipitation (mm)"}
    for letter,name,point,air_df,air_current in locations:
        st.subheader(f"{letter} · {name}")
        if view=="Weather data":
            weather=weather_results.get(letter)
            if weather is None:
                st.warning("Weather data unavailable for this location. Try again.")
                continue
            table,weather_current=weather
            current_table=pd.DataFrame([weather_current]).rename(columns=friendly)
            st.markdown("**Current weather readings**")
            st.dataframe(current_table,use_container_width=True,hide_index=True)
            st.markdown("**All hourly weather readings**")
            export_name="weather"
        elif view=="Machine learning results":
            history=air_df[air_df["time"]<=now].copy()
            results,predictions=evaluate_models(history)
            if results.empty:
                st.warning("Insufficient historical readings for the model evaluation.")
                continue
            st.markdown("**Model performance (chronological 80/20 train/test)**")
            st.dataframe(results,use_container_width=True,hide_index=True)
            st.markdown("**Actual and predicted AQI values**")
            table=predictions
            export_name="predictions"
        elif view=="Environmental alerts":
            table=air_df[(air_df["time"]>=now)&(air_df["us_aqi"]>=threshold)].copy()
            aqi=air_current.get("us_aqi")
            if aqi is not None and not pd.isna(aqi):
                st.info(f"Current US AQI: {value_text(aqi,0)}. Threshold: {threshold}.")
            st.caption(f"{len(table)} forecast hours exceed or meet the selected threshold.")
            export_name="alerts"
        elif view=="Historical data":
            table=air_df[air_df["time"]<=now].copy()
            export_name="historical"
        elif view=="7-day forecast":
            table=air_df[air_df["time"]>now].copy()
            export_name="forecast"
        else:
            table=air_df
            export_name="air_quality"
        st.caption(f"{len(table):,} rows from the selected dataset.")
        st.dataframe(table.rename(columns=friendly),use_container_width=True,hide_index=True,height=270)
        st.download_button(f"Download {letter} data (CSV)",data=csv_bytes(table),
            file_name=f"airsense_{letter.lower()}_{export_name}.csv",mime="text/csv",
            key=comparison_key(region,f"download_{letter}_{export_name}"))


def comparison_page(df, current, location, region="world"):
    st.header("City Air Quality Comparison")
    k=lambda suffix: comparison_key(region,suffix)
    india=region=="india"
    base_point=st.session_state.get(region_map_key(region,"location"))
    st.markdown("**Location A:** "+location)
    st.subheader("Location B - Select comparison city")
    st.caption("Type a city name or click directly on the second map. The first map remains unchanged.")
    left,right=st.columns([3,1],vertical_alignment="bottom")
    left.text_input("Search second city",placeholder="Search a city, town or address...",
        key=k("city"),on_change=search_comparison_city,args=(region,))
    right.button("Compare Cities",key=k("go"),on_click=search_comparison_city,
        args=(region,),use_container_width=True)
    if st.session_state.get(k("error")):
        st.warning(st.session_state[k("error")])

    # Independent second map. A city click only changes Location B, never Location A.
    selected=st.session_state.get(k("selected")) or {}
    m=folium.Map(location=st.session_state.get(k("center"),[22.5,80.3] if india else [20,0]),
        zoom_start=st.session_state.get(k("zoom"),4 if india else 2),
        min_zoom=3 if india else 2,max_zoom=19,tiles="OpenStreetMap",
        control_scale=True,scrollWheelZoom=True)
    marks=folium.FeatureGroup(name="Comparison locations")
    if base_point:
        folium.CircleMarker(base_point,radius=7,color="#2779bc",weight=2,fill=True,
            fill_color="#589bd0",fill_opacity=.9,tooltip=html.escape("A: "+location),interactive=False).add_to(marks)
    if selected.get("point"):
        folium.CircleMarker(selected["point"],radius=7,color="#d94b55",weight=2,fill=True,
            fill_color="#e17d82",fill_opacity=.9,tooltip=html.escape("B: "+str(selected.get("location","Selected location"))),interactive=False).add_to(marks)
    m.add_child(folium.LatLngPopup())
    result=st_folium(m,use_container_width=True,height=420,
        key=f"{region}_comparison_map_{st.session_state.get(k('version'),0)}",
        feature_group_to_add=marks,returned_objects=["last_clicked"])
    if result and result.get("last_clicked"):
        point=(float(result["last_clicked"]["lat"]),float(result["last_clicked"]["lng"]))
        last_rejected=st.session_state.get(k("rejected"))
        if selected.get("point")!=point and last_rejected!=point:
            prefetch_air(point)
            meta=reverse_location(*point)
            if map_region_matches(meta.get("country_code"),region):
                selected={**meta,"point":point,"source":"map"}
                st.session_state[k("selected")]=selected
                st.session_state.pop(k("error"),None)
                st.session_state.pop(k("rejected"),None)
            else:
                st.session_state[k("rejected")]=point
                st.warning("Select a location within India." if india else "Select a land location with a recognized country.")
    if not selected.get("point"):
        st.info("Select Location B on the map or search for another city to compare.")
        return
    other_name=selected["location"]
    st.caption("Location B: "+other_name)
    if base_point and tuple(base_point)==tuple(selected["point"]):
        st.info("Both locations are the same point. Select a different Location B for comparison.")
        return
    other_df,other_current=load_air(*selected["point"])
    # When nearby points share their reverse-geocoded name, use unambiguous labels.
    left_name=location if location!=other_name else "Location A: "+location
    right_name=other_name if location!=other_name else "Location B: "+other_name
    comparison=pd.DataFrame({"Pollutant":[details[0] for details in POLLUTANTS.values()],
        left_name:[current.get(key) for key in POLLUTANTS],
        right_name:[other_current.get(key) for key in POLLUTANTS]})
    base_meta=st.session_state.get(region_map_key(region,"search_meta")) or {}
    c1,c2=st.columns(2)
    with c1:
        comparison_location_card("A",location,base_point,base_meta,current)
    with c2:
        comparison_location_card("B",other_name,selected["point"],selected,other_current)
    def compact(title):
        return title if len(title)<=28 else title[:27]+"…"
    legend_a="A · "+compact(comparison_place_title(location,base_meta))
    legend_b="B · "+compact(comparison_place_title(other_name,selected))
    plot_data=comparison.rename(columns={left_name:legend_a,right_name:legend_b})
    fig=bar_figure(plot_data,x="Pollutant",y=[legend_a,legend_b],
        barmode="group",title="Pollutant Comparison")
    fig.update_layout(legend=dict(orientation="h",x=0,xanchor="left",y=1.04,yanchor="bottom",title_text=""),
        title=dict(y=.97),yaxis_title="Concentration (µg/m³)")
    chart(fig,margin=dict(l=30,r=24,t=100,b=35))
    st.dataframe(comparison,use_container_width=True)
    comparison_full_data(region,[("A",location,base_point,df,current),
        ("B",other_name,selected["point"],other_df,other_current)])

def alerts_page(df, current):
    st.header("Environmental Alert Centre")
    aqi = current.get("us_aqi")
    status, color = category(aqi)
    threshold = st.slider(
        "AQI Alert Threshold",
        min_value=50,
        max_value=300,
        value=100
    )
    if aqi is None or pd.isna(aqi):
        st.warning("Current AQI unavailable.")
    elif aqi >= threshold:
        st.error(
            f"Air Quality Alert: AQI {aqi} - {status}"
        )
    else:
        st.success(
            f"Current AQI {aqi} is below your alert threshold."
        )
    now = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).tz_localize(None)
    future = df[df["time"] >= now].copy()
    alerts = future[
        future["us_aqi"] >= threshold
    ]
    st.subheader("Upcoming Pollution Alerts")
    if alerts.empty:
        st.success("No forecast threshold violations.")
    else:
        st.warning(
            f"{len(alerts)} forecast hours exceed the threshold."
        )
        st.dataframe(
            alerts[["time", "us_aqi", "pm2_5", "pm10"]],
            use_container_width=True
        )
    st.caption(
        "Alerts are displayed inside the application."
    )
def download_page(df):
    st.header("Environmental Data Export")
    st.info(
        "Download air quality data for research and analysis."
    )
    st.dataframe(
        df,
        use_container_width=True
    )
    csv = csv_bytes(df)
    st.download_button(
        label="Download Air Quality CSV",
        data=csv,
        file_name="airsense_air_quality.csv",
        mime="text/csv"
    )

def about_page():
    st.header("About AirSense AI")
    st.markdown("""
    ### AirSense AI | Atmosphere Lab

    An intelligent environmental monitoring
    and air quality analysis system.

    ### Key Features

    - Current air quality monitoring
    - Historical pollution analysis
    - Air quality forecasts
    - Machine learning model comparison
    - Weather intelligence
    - City comparison
    - Environmental alerts
    - CSV data export

    ### Technologies Used

    - Python
    - Streamlit
    - Pandas
    - NumPy
    - Plotly
    - Scikit-learn
    - Open-Meteo API

    ### Machine Learning Models

    - Random Forest Regression
    - Gradient Boosting Regression

    ### Data Source

    Open-Meteo atmospheric model data.
    """)
    st.caption(
        "AirSense AI - Environmental Data Analytics Project"
    )
def welcome_page():
    st.markdown("""
    <style>
    [data-testid="stSidebar"] { display: none; }
    .welcome { position:relative; isolation:isolate; overflow:hidden; text-align:center;
      max-width:1060px; margin:0 auto 12px; padding:20px 24px 16px;
      border:0; border-radius:0;
      background:radial-gradient(ellipse at 50% 36%,#24252bc9 0%,#1e1f2359 42%,transparent 74%);
      box-shadow:none; }
    .welcome:before {content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;
       background:radial-gradient(ellipse at 50% 40%,#df707613,transparent 60%); }
    .welcome .welcome-features {display:flex;justify-content:center;flex-wrap:wrap;gap:10px;margin:13px auto 0;}
    .welcome .welcome-feature {display:inline-flex;gap:9px;align-items:center;padding:10px 16px;
       border:1px solid #63636d;border-radius:999px;color:#efeff4;font-size:12px;
       background:linear-gradient(140deg,#ffffff14,#ffffff03);box-shadow:inset 0 1px 0 #ffffff1c;}
    .welcome-feature i {width:7px;height:7px;border-radius:50%;background:#df7076;box-shadow:0 0 12px #df707655;}
    .welcome .welcome-divider {height:1px;width:74%;margin:13px auto 0;background:linear-gradient(90deg,transparent,#bfbfc34d,transparent);}
    .welcome .welcome-footer {font-size:10px;letter-spacing:.19em;text-transform:uppercase;color:#aaaab3;margin:8px auto 0;}
     .stApp:has(.welcome) [data-testid="stMainBlockContainer"] {padding-top:26px;padding-bottom:20px;min-height:calc(100vh - 60px);box-sizing:border-box;}
    /* Full-bleed entry wallpaper only: no black side or bottom bands. */
    .stApp:has(.welcome) [data-testid="stMainBlockContainer"]::before {
      position:fixed!important; inset:0!important; width:100vw!important; height:100vh!important;
      background-size:cover!important; background-position:center!important; background-repeat:no-repeat!important;
      transform-origin:center!important; animation:entry-wallpaper-cover 26s ease-in-out infinite alternate!important;
    }
    @keyframes entry-wallpaper-cover {from{transform:scale(1.015);}to{transform:scale(1.055);}}
    .stApp:has(.welcome) [data-testid="stHeader"] {background:rgba(17,17,20,.40)!important;}
    .welcome-bottom-art {position:fixed;bottom:8px;left:50%;transform:translateX(-50%);width:min(84vw,1150px);height:35px;pointer-events:none;opacity:.65;z-index:2;}
    .welcome-bottom-art svg {width:100%;height:100%;display:block;}
    @media(max-height:740px){.welcome-bottom-art{display:none;}}
    .stApp:has(.welcome) div.stButton button[kind="primary"] {min-height:54px;border-radius:18px;
       background:linear-gradient(115deg,#b44c59,#843740);border:1px solid #e49098;
       box-shadow:inset 0 1px 0 #ffffff35,0 10px 30px #0004;letter-spacing:.13em;font-weight:750;}
    .welcome-eyebrow { color:#d8d8dd; font-size:12px; letter-spacing:.25em; text-transform:uppercase;
        display:inline-block; border:1px solid #55555e; border-radius:99px; padding:8px 15px; }
    .atmosphere { position:relative; max-width:350px; margin:0 auto; }
    .atmosphere svg { width:100%; max-height:210px; overflow:visible; }
    .air-globe { transform-origin:50% 50%; animation:globe-breathe 5.8s ease-in-out infinite; }
    .wind-arc { stroke-dasharray:7 12; animation:wind-flow 15s linear infinite; }
    .wind-arc.fast { animation-duration:10s; animation-direction:reverse; }
    .orbit-speck { transform-origin:240px 151px; animation:orbit-flow 13s linear infinite; }
    .orbit-speck.slow { animation-duration:20s; animation-direction:reverse; }
    .welcome-copy { animation:welcome-reveal .9s ease-out both; }
    .welcome h1 { font-size:clamp(38px,5.3vw,64px); font-weight:800; margin:0;
        letter-spacing:.075em; line-height:1.08; color:#f3f3f5 !important; }
    .welcome h1 span { color:#df7076; }
    .welcome .tagline { color:#e3e3e7; font-size:clamp(14px,2vw,19px); letter-spacing:.20em;
        margin:7px 0 5px; }
    .welcome .subtitle { color:#b6b6be; font-size:14px; line-height:1.6; margin:0 auto; max-width:500px; }
    @keyframes globe-breathe {0%,100% {transform:scale(1);} 50% {transform:scale(1.035);}}
    @keyframes wind-flow {to {stroke-dashoffset:-190;}}
    @keyframes orbit-flow {to {transform:rotate(360deg);}}
    @keyframes welcome-reveal {from {opacity:0;transform:translateY(13px);} to {opacity:1;transform:translateY(0);}}
    @media (max-width:600px) {.welcome{padding:15px 8px;} .atmosphere svg{max-height:180px;}}
    </style>
    <div class="welcome">
      <span class="welcome-eyebrow">Atmosphere Intelligence Lab</span>
      <div class="atmosphere" aria-hidden="true">
        <svg viewBox="0 0 480 302" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="airHalo">
              <stop offset="0%" stop-color="#df7076" stop-opacity=".21"/>
              <stop offset="64%" stop-color="#c07c82" stop-opacity=".08"/>
              <stop offset="100%" stop-color="#1a1a1e" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="earthSphere" cx=".35" cy=".25" r=".85">
              <stop offset="0%" stop-color="#63636c"/>
              <stop offset="45%" stop-color="#34343b"/>
              <stop offset="100%" stop-color="#1d1d21"/>
            </radialGradient>
            <clipPath id="globeClip"><circle cx="240" cy="151" r="92"/></clipPath>
          </defs>
          <circle cx="240" cy="151" r="140" fill="url(#airHalo)"/>
          <ellipse cx="240" cy="151" rx="188" ry="55" transform="rotate(-17 240 151)"
                   fill="none" stroke="#a6a7af" stroke-opacity=".22" stroke-width="1.4"/>
          <ellipse class="wind-arc" cx="240" cy="151" rx="188" ry="55"
                   transform="rotate(-17 240 151)" fill="none" stroke="#df7076" stroke-opacity=".73" stroke-width="2"/>
          <g class="air-globe">
            <circle cx="240" cy="151" r="92" fill="url(#earthSphere)" stroke="#a3a3ac" stroke-width="1.4"/>
            <g clip-path="url(#globeClip)" fill="none" stroke="#b6b6c0" stroke-opacity=".42" stroke-width="1.35">
              <ellipse cx="240" cy="151" rx="44" ry="92"/><ellipse cx="240" cy="151" rx="71" ry="92"/>
              <path d="M240 59V243 M148 151H332 M164 104Q240 127 316 104 M164 198Q240 175 316 198"/>
              <path d="M162 133Q240 115 318 133 M162 169Q240 187 318 169" stroke="#df7076" stroke-opacity=".42"/>
            </g>
            <circle cx="240" cy="151" r="100" fill="none" stroke="#df7076" stroke-opacity=".66" stroke-width="1.5"/>
            <circle cx="240" cy="151" r="108" fill="none" stroke="#d5d5de" stroke-opacity=".15" stroke-width="1"/>
          </g>
          <path class="wind-arc fast" d="M31 192Q134 274 247 245T449 125"
                fill="none" stroke="#c4c4cd" stroke-width="1.6" stroke-opacity=".5"/>
          <path class="wind-arc" d="M36 96Q136 37 230 69T444 90"
                fill="none" stroke="#df7076" stroke-width="1.5" stroke-opacity=".52"/>
          <g class="orbit-speck"><circle cx="240" cy="36" r="4.2" fill="#df7076"/><circle cx="240" cy="36" r="8" fill="#df7076" opacity=".20"/></g>
          <g class="orbit-speck slow"><circle cx="353" cy="151" r="3.1" fill="#e1e1e6"/></g>
          <circle cx="71" cy="99" r="2.4" fill="#a7a7b0"/><circle cx="420" cy="192" r="2" fill="#df7076"/>
        </svg>
      </div>
      <div class="welcome-copy">
        <h1>AIR<span>SENSE</span> AI</h1>
        <p class="tagline">THE PLANET. THE AIR. THE FUTURE.</p>
        <p class="subtitle">Explore Earth's atmosphere through live modeled air quality, forecasts and intelligent environmental insights.</p>
        <div class="welcome-features" aria-label="Project features">
          <span class="welcome-feature"><i></i>India &amp; World Maps</span>
          <span class="welcome-feature"><i></i>7 Pollutants</span>
          <span class="welcome-feature"><i></i>AQI Forecasts</span>
          <span class="welcome-feature"><i></i>Machine Learning</span>
        </div>
        <div class="welcome-divider"></div>
        <p class="welcome-footer">Observe &nbsp; / &nbsp; Understand &nbsp; / &nbsp; Predict</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])
    with center:
        def enter_dashboard():
            st.session_state.entered = True
        st.button("ENTER AIRSENSE AI", type="primary", use_container_width=True,
                  on_click=enter_dashboard)
    st.markdown("""<div class="welcome-bottom-art" aria-hidden="true"><svg viewBox="0 0 1000 35" preserveAspectRatio="none">
      <defs><linearGradient id="entryFoot"><stop stop-color="#96969e" stop-opacity="0"/><stop offset=".30" stop-color="#b1b1b9" stop-opacity=".55"/><stop offset=".5" stop-color="#df7076"/><stop offset=".70" stop-color="#b1b1b9" stop-opacity=".55"/><stop offset="1" stop-color="#96969e" stop-opacity="0"/></linearGradient></defs>
      <path d="M0 22 C165 2 335 36 490 18 S800 3 1000 22" fill="none" stroke="url(#entryFoot)" stroke-width="1.4"/>
      <path d="M0 15 C150 35 335 1 500 19 S820 36 1000 15" fill="none" stroke="url(#entryFoot)" stroke-width="1" stroke-dasharray="2 10"/>
      <circle cx="500" cy="19" r="4" fill="#df7076"/><circle cx="500" cy="19" r="8" fill="none" stroke="#df7076" stroke-opacity=".45"/>
    </svg></div>""", unsafe_allow_html=True)
@st.cache_data(ttl=3600, show_spinner=False)
def reverse_location(lat, lon):
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={
                "lat": lat,
                "lon": lon,
                "format": "jsonv2",
                "accept-language": "en"
            },
            headers={
                "User-Agent": "AirSenseAI-StudentProject/1.0"
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        address = data.get("address", {})
        return {
            "location": data.get("display_name", f"{lat:.4f}, {lon:.4f}"),
            "country": address.get("country", ""),
            "country_code": address.get("country_code", ""),
            "state": address.get("state", ""),
            "place_name": next((address.get(field) for field in
                ("city","town","village","municipality","hamlet","county","district")
                if address.get(field)), "")
        }

    except Exception:
        return {"location": f"{lat:.4f}, {lon:.4f}", "country": "", "country_code": ""}

def map_region_matches(code, region):
    code = str(code or "").strip().upper()
    return code == "IN" if region == "india" else bool(re.fullmatch(r"[A-Z]{2}", code))



INDIA_STATE_CITIES = {
    "Andaman & Nicobar":"Port Blair", "Andhra Pradesh":"Vijayawada", "Arunachal Pradesh":"Itanagar",
    "Assam":"Dispur", "Bihar":"Patna", "Chandigarh":"Chandigarh", "Chhattisgarh":"Raipur",
    "Dadra and Nagar Haveli and Daman and Diu":"Daman", "Delhi":"Delhi", "Goa":"Panaji",
    "Gujarat":"Gandhinagar", "Haryana":"Faridabad", "Himachal Pradesh":"Shimla", "Jammu & Kashmir":"Srinagar",
    "Jharkhand":"Ranchi", "Karnataka":"Bengaluru", "Kerala":"Thiruvananthapuram", "Ladakh":"Leh",
    "Lakshadweep":"Kavaratti", "Madhya Pradesh":"Bhopal", "Maharashtra":"Mumbai", "Manipur":"Imphal",
    "Meghalaya":"Shillong", "Mizoram":"Aizawl", "Nagaland":"Kohima", "Odisha":"Bhubaneswar",
    "Punjab":"Ludhiana", "Puducherry":"Puducherry", "Rajasthan":"Jaipur", "Sikkim":"Gangtok",
    "Tamil Nadu":"Chennai", "Telangana":"Hyderabad", "Tripura":"Agartala", "Uttar Pradesh":"Lucknow",
    "Uttarakhand":"Dehradun", "West Bengal":"Kolkata",
}


@st.cache_data(show_spinner=False)
def india_boundary_data():
    import json
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parent / "india_states_display.geojson").read_text(encoding="utf-8"))


def state_name_matches(value, wanted):
    import unicodedata
    def normalize(text):
        text=unicodedata.normalize("NFKD", str(text or "")).encode("ascii","ignore").decode().lower()
        return re.sub(r"[^a-z0-9]", "", text.replace("&"," and "))
    actual, expected=normalize(value), normalize(wanted)
    aliases={
        "delhi":{"delhi","nationalcapitalterritoryofdelhi","nctofdelhi"},
        "andamanandnicobar":{"andamanandnicobar","andamanandnicobarislands"},
        "jammuandkashmir":{"jammuandkashmir","jammuandkashmirunionterritory"},
        "dadraandnagarhavelianddamananddiu":{"dadraandnagarhavelianddamananddiu","damananddiu","dadraandnagarhaveli"},
        "puducherry":{"puducherry","pondicherry"},
    }
    return actual == expected or actual in aliases.get(expected,set())


def select_indian_state():
    state = st.session_state.get("india_map_state_select", "All India")
    if state == "All India":
        return
    city = INDIA_STATE_CITIES.get(state)
    if not city:
        return
    try:
        matches = [r for r in locate(city) if map_region_matches(r.get("country_code"),"india")]
        matching_state = [r for r in matches if state_name_matches(r.get("admin1"),state)]
        if not matching_state:
            st.session_state["india_map_state_error"] = f"No representative city found for {state}. Search another city in that state."
            st.session_state.pop("india_map_location",None)
            st.session_state.pop("india_map_search_meta",None)
            return
        item=matching_state[0]
        point=(item["latitude"],item["longitude"])
        st.session_state["india_map_location"]=point
        st.session_state["india_map_search_meta"]={"point":point,"location":label_location(item),
            "country":"India","country_code":"IN","state":state}
        st.session_state["india_map_search"]=""
        st.session_state["india_map_version"]=st.session_state.get("india_map_version",0)+1
        st.session_state.pop("india_map_state_error",None)
    except Exception:
        st.session_state["india_map_state_error"]="State selection could not load. Search for a city in the chosen state."


def add_india_only_geometry(m, selected_state, point, meta):
    data=india_boundary_data()
    m.get_root().header.add_child(folium.Element("<style>.leaflet-container {background:#20242a!important;} .leaflet-tooltip{background:#f3f3f4;color:#26262b;font-weight:600;}</style>"))
    layer=folium.GeoJson(
      data, name="India states and union territories",
      style_function=lambda f: {
          "fillColor":"#b87b78" if f["properties"]["shapeName"] == selected_state else "#556572",
          "color":"#aebac6","weight":1.1,"fillOpacity":.83 if f["properties"]["shapeName"] == selected_state else .66,
      },
      highlight_function=lambda f:{"weight":2.3,"color":"#f1d8d4","fillOpacity":.92},
      tooltip=folium.GeoJsonTooltip(fields=["shapeName"],aliases=["State / UT:"],sticky=False),
      smooth_factor=1.3
    ).add_to(m)
    m.fit_bounds(layer.get_bounds(),padding=(16,16))
    if point:
        folium.CircleMarker(point,radius=6,color="#ffffff",weight=1.4,fill=True,fill_color="#e17d82",
            fill_opacity=.95,tooltip=html.escape(str((meta or {}).get("location","Selected city")))).add_to(m)

def region_map_key(region, suffix):
    return ("india_map_" if region == "india" else "map_") + suffix


def choose_map_region(region):
    st.session_state["active_map_region"] = region
    st.session_state["page_navigation"] = "Dashboard"


@st.cache_data(ttl=3600, show_spinner=False)
def search_india_geocode(query):
    # Explicit searches only, not per-keystroke requests.
    try:
        cities = [r for r in locate(query) if map_region_matches(r.get("country_code"), "india")]
        if cities:
            return cities
    except Exception:
        pass
    try:
        response = requests.get("https://nominatim.openstreetmap.org/search",
            params={"q": query, "countrycodes": "in", "format": "jsonv2",
                    "addressdetails": 1, "limit": 5, "accept-language": "en"},
            headers={"User-Agent": "AirSenseAI-StudentProject/1.0"}, timeout=10)
        response.raise_for_status()
        return [{"name": item["display_name"], "latitude": float(item["lat"]),
                 "longitude": float(item["lon"]), "country_code": "IN",
                 "display_name": item["display_name"], "country": "India",
                 "admin1": item.get("address", {}).get("state","")}
                for item in response.json()]
    except Exception:
        return []


def search_india_place():
    k = lambda suffix: region_map_key("india", suffix)
    q = st.session_state.get(k("search"), "").strip()
    st.session_state.pop(k("search_error"), None)
    if not q:
        return
    results = search_india_geocode(q)
    if not results:
        st.session_state[k("search_error")] = "No matching place found in India. Try a city or a more specific address."
        return
    chosen = results[0]
    point = (chosen["latitude"], chosen["longitude"])
    label = chosen.get("display_name") or label_location(chosen)
    st.session_state[k("location")] = point
    st.session_state[k("search_meta")] = {"point": point, "location": label,
        "country": "India", "country_code": "IN", "state": chosen.get("admin1", "")}
    st.session_state[k("center")] = point
    st.session_state[k("zoom")] = 13
    st.session_state[k("version")] = st.session_state.get(k("version"), 0) + 1
    add_search_history(label)


def world_map(region="world"):
    india = region == "india"
    k = lambda suffix: region_map_key(region, suffix)
    st.subheader("Explore India" if india else "Explore the World")
    st.caption("Select an Indian city or click a location within India." if india else "Search or click any land location worldwide, including India.")

    # Each map has independent selection, search and zoom. India initially centers on the country.
    if india and not st.session_state.get(k("street_map_v2")):
        st.session_state[k("street_map_v2")] = True
        st.session_state[k("search")] = ""
        st.session_state[k("center")] = [22.5, 80.3]
        st.session_state[k("zoom")] = 4
        st.session_state[k("version")] = st.session_state.get(k("version"), 0) + 1
    if not st.session_state.get(k("initialized"), False):
        st.session_state[k("initialized")] = True
        try:
            if st.session_state.get(k("location")):
                previous = st.session_state.get(k("search_meta")) or {}
                if not map_region_matches(previous.get("country_code"), region):
                    st.session_state.pop(k("location"), None)
                    st.session_state.pop(k("search_meta"), None)
            default_city = {"name":"Mannargudi","admin1":"Tamil Nadu","country":"India","country_code":"IN","latitude":10.66626,"longitude":79.45064,"timezone":"Asia/Kolkata"} if india else {"name":"London","admin1":"England","country":"United Kingdom","country_code":"GB","latitude":51.50853,"longitude":-0.12574,"timezone":"Europe/London"}
            locations = [] if st.session_state.get(k("location")) else [default_city]
            if locations:
                item = locations[0]
                point = (item["latitude"], item["longitude"])
                st.session_state[k("location")] = point
                st.session_state[k("search_meta")] = {"point": point, "location": label_location(item),
                    "country": item.get("country", ""), "country_code": item.get("country_code", ""), "timezone": item.get("timezone")}
        except Exception:
            pass

    if india:
        # One empty search field. Press Enter to search; no state restriction.
        st.text_input("Search places in India", placeholder="Search city, town or address...",
            key=k("search"), on_change=search_india_place)
        if st.session_state.get(k("search_error")):
            st.warning(st.session_state[k("search_error")])
    else:
        search_place = st.text_input("Search any city or town",
            placeholder="Enter a location...", key=k("search"))
        if search_place.strip():
            results = [item for item in locate(search_place) if map_region_matches(item.get("country_code"), region)]
            if results:
                air_divider(7, compact=True)
                chosen = st.selectbox("Select Location", results, format_func=label_location, key=k("choice"))
                if st.button("Go to Location", key=k("go")):
                    point = (chosen["latitude"], chosen["longitude"])
                    st.session_state[k("location")] = point
                    st.session_state[k("search_meta")] = {"point": point, "location": label_location(chosen),
                        "country": chosen.get("country", ""), "country_code": chosen.get("country_code", ""), "state": chosen.get("admin1", ""), "timezone": chosen.get("timezone")}
                    st.session_state[k("center")] = point
                    st.session_state[k("zoom")] = 12
                    st.session_state[k("version")] = st.session_state.get(k("version"), 0) + 1
                    add_search_history(label_location(chosen))
            else:
                st.warning("No matching location found. Try a city or town name.")

    # Both map choices retain city search. Region histories never control the other region's map.
    past = st.session_state.get(k("last_searches"), [])
    selected_meta = st.session_state.get(k("search_meta")) or {}
    chosen_name = selected_meta.get("location")
    if chosen_name and chosen_name not in past:
        st.session_state[k("last_searches")] = [chosen_name] + past[:5]
    if not india:
        with st.expander("Recent locations", expanded=False):
            st.caption(" • ".join(st.session_state.get(k("last_searches"), [])[:6]) or "No recent locations.")

    air_divider(9, compact=True)
    m = folium.Map(
        location=st.session_state.get(k("center"), [22.5, 80.3] if india else [20, 0]),
        zoom_start=st.session_state.get(k("zoom"), 4 if india else 2),
        min_zoom=3 if india else 2,
        tiles="OpenStreetMap",
        control_scale=True,
        scrollWheelZoom=True,
        max_zoom=19
    )
    marker_layer = None
    if india:
        marker_layer = folium.FeatureGroup(name="Selected location")
        point=st.session_state.get(k("location"))
        meta=st.session_state.get(k("search_meta")) or {}
        if point:
            folium.CircleMarker(point, radius=6, color="#d94b55", weight=2, fill=True,
                fill_color="#e17d82", fill_opacity=.9,
                tooltip=html.escape(str(meta.get("location","Selected location"))),
                interactive=False).add_to(marker_layer)
    m.add_child(folium.LatLngPopup())
    result = st_folium(
        m,
        use_container_width=True,
        height=560 if india else 500,
        key=f"{region}_air_map_{st.session_state.get(k('version'), 0)}",
        feature_group_to_add=marker_layer,
        returned_objects=["last_clicked"]
    )

    if result and result.get("last_clicked"):
        point = (result["last_clicked"]["lat"], result["last_clicked"]["lng"])
        if st.session_state.get(k("location")) != point:
            if st.session_state.get("page_navigation") != "Weather Intelligence":
                prefetch_air(point)
            meta = reverse_location(*point)
            if not map_region_matches(meta.get("country_code"), region):
                st.warning("Choose a location within India." if india else "Choose a location on land with a recognized country.")
                return st.session_state.get(k("location"))
            st.session_state[k("search_meta")] = {**meta, "point": point}
            st.session_state[k("location")] = point
    return st.session_state.get(k("location"))

def map_country_card(location_info, current, region="world"):
    name = html.escape(str(location_info.get("country") or "Selected location"))
    label = html.escape(str(location_info.get("location", "")))
    code = str(location_info.get("country_code") or "").lower()
    # Only a validated two-letter country code is used in the public flag URL.
    flag = (
        f'<img class="map-flag" src="https://flagcdn.com/w640/{code}.png" alt="" aria-hidden="true">'
        if re.fullmatch(r"[a-z]{2}", code) else ""
    )
    aqi = current.get("us_aqi")
    status, _ = category(aqi)
    reading = html.escape(f"US AQI {value_text(aqi, 0)} | {status}")
    motion_class = "" if st.session_state.get("play_motion", True) else " motion-paused"
    st.markdown(
        f'<section class="map-country-card{motion_class}">{flag}'
        f'<div class="eyebrow">{"INDIA MAP" if region == "india" else "WORLD MAP"} / LOCATION DETAILS</div>'
        f'<h2>{name}</h2><p>{label}</p><span class="reading">{reading}</span></section>',
        unsafe_allow_html=True
    )
def add_search_history(location):
    history = st.session_state.get("search_history", [])

    if location in history:
        history.remove(location)

    history.insert(0, location)
    st.session_state["search_history"] = history


def choose_history_city(city):
    st.session_state["city_search"] = city

def remove_history_city(city):
    st.session_state["search_history"] = [
        item for item in st.session_state.get("search_history", []) if item != city
    ]

def clear_search_history():
    st.session_state["search_history"] = []

def show_search_history():
    with st.expander("Recent search history", expanded=False):
        history = st.session_state.get("search_history", [])
        if not history:
            st.caption("No recent searches.")
            return
        for index, city in enumerate(history):
            col1, col2 = st.columns([8, 1])
            col1.button(city, key=f"history_city_{index}", on_click=choose_history_city, args=(city,))
            col2.button("x", key=f"remove_city_{index}", on_click=remove_history_city, args=(city,))
        st.button("Clear All History", on_click=clear_search_history)

def observe_artwork_visibility():
    # This app-owned, invisible component observes the local page only.
    # No network, interaction interception, layout changes or data collection.
    components.html("""
<script>
/* AIRSENSE_VISIBILITY_CONTROLLER */
(() => {
  try {
    const doc = window.parent.document;
    if (typeof doc.__airVisibilityCleanup === "function") doc.__airVisibilityCleanup();
    const selector = '.atmosphere-divider,.atmosphere-scenes,.airscape .rail-vista,.airscape .rail-scene,.airscape .rail-top-ornament,.airscape .rail-orbit,.airscape .rail-beacon,.airscape .bubble,.airscape .rail-leaf,iframe[srcdoc*="Atmospheric Health Monitor"]';
    const targets = new Set();
    const setVisible = (node, visible) => {
      visible = visible && !doc.hidden;
      node.classList.toggle("air-offscreen", !visible);
      if(node.tagName.toLowerCase() === "iframe"){
        try {
          const inner=node.contentDocument;
          if(inner && inner.documentElement){
            let style=inner.getElementById("airSenseFramePause");
            if(!style){style=inner.createElement("style");style.id="airSenseFramePause";style.textContent="html.airFramePaused *,html.airFramePaused *::before,html.airFramePaused *::after {animation-play-state:paused!important;}";inner.head.appendChild(style);}
            inner.documentElement.classList.toggle("airFramePaused",!visible);
            for(const svg of inner.querySelectorAll("svg")){
              if(visible && svg.unpauseAnimations) svg.unpauseAnimations();
              else if(!visible && svg.pauseAnimations) svg.pauseAnimations();
            }
          }
        } catch(e){}
      }
      const svgNodes = node.tagName.toLowerCase() === "svg" ? [node] : [...node.querySelectorAll("svg")];
      for (const svg of svgNodes) {
        if (visible && typeof svg.unpauseAnimations === "function") svg.unpauseAnimations();
        else if (!visible && typeof svg.pauseAnimations === "function") svg.pauseAnimations();
      }
    };
    const io = new window.parent.IntersectionObserver(entries => {
      for (const entry of entries) setVisible(entry.target, entry.isIntersecting);
    }, {root:null, rootMargin:"160px 0px 160px 0px",threshold:0});
    const maskEdges = () => {
      const artSelector = ".rail-scene,.rail-vista,.rail-top-ornament,.rail-orbit";
      const left = [...doc.querySelectorAll(".airscape.left "+artSelector.replaceAll(",",",.airscape.left "))].map(e=>e.getBoundingClientRect());
      const right = [...doc.querySelectorAll(".airscape.right "+artSelector.replaceAll(",",",.airscape.right "))].map(e=>e.getBoundingClientRect());
      const rows = [...doc.querySelectorAll(".atmosphere-divider,.atmosphere-scenes")].map(row=>[row,row.getBoundingClientRect()]);
      for (const [row,r] of rows) {
        const overlaps = a => a.width>0 && a.height>0 && a.top<r.bottom && a.bottom>r.top;
        const l = Math.max(0,...left.filter(overlaps).map(a=>a.right-r.left+2));
        const q = Math.max(0,...right.filter(overlaps).map(a=>r.right-a.left+2));
        row.classList.toggle("air-edge-mask",Boolean(l||q));
        row.style.setProperty("--air-left-cut", Math.max(0,l)+"px");
        row.style.setProperty("--air-right-cut", Math.max(0,q)+"px");
      }
    };
    const sync = () => {
      const pageMarker = doc.querySelector(".air-page-marker");
      if (pageMarker) doc.documentElement.dataset.airPage = pageMarker.dataset.page;
      for (const node of targets) {
        if (!node.isConnected) { io.unobserve(node); targets.delete(node); }
      }
      for (const node of doc.querySelectorAll(selector)) {
        if (!targets.has(node)) { targets.add(node); io.observe(node); }
      }
      maskEdges();
    };
    let timer;
    const mutation = new window.parent.MutationObserver(records => {
      if (timer) return;
      const touched = records.some(r => [...r.addedNodes,...r.removedNodes].some(n =>
        n.nodeType === 1 && (n.matches(selector+",.air-page-marker") || n.querySelector(selector+",.air-page-marker"))));
      if (touched) timer = setTimeout(() => { timer = null; sync(); }, 80);
    });
    mutation.observe(doc.body, {childList:true,subtree:true});
    const resize = new window.parent.ResizeObserver(() => {
      if (timer) return;
      timer = setTimeout(() => { timer = null; sync(); }, 100);
    });
    const mainBlock = doc.querySelector('[data-testid="stMainBlockContainer"]');
    if (mainBlock) resize.observe(mainBlock);
    sync();
    let scrollTimer = null;
    let scrollFrame = 0;
    let previous = 0;
    let previousAt = 0;
    const onScroll = event => {
      const main = doc.querySelector('[data-testid="stMain"]');
      if (!main || event.target !== main) return;
      const next = main.scrollTop;
      if (!scrollFrame) scrollFrame = window.parent.requestAnimationFrame(() => {
        // Small parallax movement, GPU transform only; never repaint a full page wallpaper.
        doc.documentElement.style.setProperty("--air-wallpaper-shift", (Math.sin(main.scrollTop / 950) * 18).toFixed(1) + "px");
        scrollFrame = 0;
      });
      const now = performance.now();
      const distance = Math.abs(next - previous);
      const elapsed = Math.max(1, now - previousAt);
      if ((previousAt && elapsed < 180 && distance / elapsed > 0.75) || distance > 100) {
        doc.documentElement.classList.add("air-scroll-busy");
      }
      previous = next; previousAt = now;
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(() => { doc.documentElement.classList.remove("air-scroll-busy"); }, 110);
    };
    doc.addEventListener("scroll", onScroll, {capture:true,passive:true});
    const visibility = () => {
      doc.documentElement.classList.toggle("air-tab-hidden",doc.hidden);
      for(const node of targets) {
        const r=node.getBoundingClientRect();
        setVisible(node,!doc.hidden && r.bottom>=-160 && r.top<=window.parent.innerHeight+160);
      }
    };
    doc.addEventListener("visibilitychange",visibility);
    let clickTimer=0, sampleTimer=0, sampleFrame=0, lowCount=0, highCount=0;
    const prioritizeInput = () => {
      doc.documentElement.classList.add("air-ui-busy");
      clearTimeout(clickTimer);
      clickTimer=setTimeout(()=>doc.documentElement.classList.remove("air-ui-busy"),350);
    };
    doc.addEventListener("pointerdown",prioritizeInput,{capture:true,passive:true});
    // Sample real delivered frames briefly, then rest. Never block interaction.
    const sampleMotion = () => {
      if(doc.hidden){sampleTimer=setTimeout(sampleMotion,2500);return;}
      let began=0,frames=0;
      const sample=now=>{
        if(!began)began=now;
        frames++;
        if(now-began<850){sampleFrame=window.parent.requestAnimationFrame(sample);return;}
        const fps=(frames-1)*1000/(now-began);
        if(fps<32){lowCount++;highCount=0;}
        else if(fps>48){highCount++;lowCount=0;}
        else {lowCount=0;highCount=0;}
        if(lowCount>=2)doc.documentElement.classList.add("air-low-fps");
        if(highCount>=3)doc.documentElement.classList.remove("air-low-fps");
        sampleFrame=0;
        sampleTimer=setTimeout(sampleMotion,2500);
      };
      sampleFrame=window.parent.requestAnimationFrame(sample);
    };
    sampleTimer=setTimeout(sampleMotion,1200);
    const cleanup = () => {
      mutation.disconnect(); io.disconnect(); resize.disconnect(); clearTimeout(timer);
      doc.removeEventListener("scroll", onScroll, true);
      doc.removeEventListener("visibilitychange",visibility);
      doc.removeEventListener("pointerdown",prioritizeInput,true);
      clearTimeout(clickTimer);clearTimeout(sampleTimer);
      if(sampleFrame)window.parent.cancelAnimationFrame(sampleFrame);
      doc.documentElement.classList.remove("air-tab-hidden","air-ui-busy","air-low-fps");
      clearTimeout(scrollTimer); if(scrollFrame) window.parent.cancelAnimationFrame(scrollFrame);
      doc.documentElement.classList.remove("air-scroll-busy");
      doc.documentElement.style.removeProperty("--air-wallpaper-shift");
      for (const node of targets) { if (node.isConnected) setVisible(node, true); }
      if(doc.__airVisibilityCleanup === cleanup) delete doc.__airVisibilityCleanup;
    };
    doc.__airVisibilityCleanup = cleanup;
    window.addEventListener("pagehide", cleanup, {once:true});
  } catch(e) { /* Normal animations remain on if browser restrictions prevent observing. */ }
})();
</script>
""", height=0, scrolling=False)


@st.cache_resource(show_spinner=False)
def preload_ml_library():
    # Only load the library once. Actual model training still uses the selected city's data.
    from concurrent.futures import ThreadPoolExecutor
    def warm_import():
        try:
            import sklearn.ensemble
            import sklearn.metrics
        except Exception:
            pass
    pool=ThreadPoolExecutor(max_workers=1)
    future=pool.submit(warm_import)
    return pool,future


def main():
    if not st.session_state.get("entered", False):
        welcome_page()
        # Warm the initial data during the welcome screen; no dashboard artwork
        # or expensive model training runs until it is needed.
        prefetch_air((10.66626,79.45064))
        preload_ml_library()
        return
    atmosphere_rails()
    observe_artwork_visibility()

    st.session_state["play_motion"] = True
    st.markdown('<div class="nav-brand"><strong>AIR<i>SENSE</i> AI</strong>'
                '<span>Atmosphere Intelligence Lab</span></div>', unsafe_allow_html=True)
    airscape_state(play=True)
    region_navigation()


@st.fragment
def region_navigation():
    # Both mode switches and location changes update only this section.
    st.session_state.setdefault("active_map_region", "world" if st.session_state.get("location_mode") == "World Map" else "india")
    region = st.session_state["active_map_region"]
    india = region == "india"
    other = "world" if india else "india"
    other_point = st.session_state.get(region_map_key(other,"location"))
    other_meta = st.session_state.get(region_map_key(other,"search_meta")) or {}
    if not other_point:
        other_point = (51.50853,-0.12574) if india else (10.66626,79.45064)
        other_meta = {"country_code":"GB","timezone":"Europe/London"} if india else {"country_code":"IN","timezone":"Asia/Kolkata"}
    prefetch_air(other_point, other_meta.get("country_code","").upper() != "IN" and not other_meta.get("timezone"))
    left_region, right_region = st.columns(2)
    left_region.button("India Map", key="select_india_region", type="primary" if india else "secondary",
        use_container_width=True, on_click=choose_map_region, args=("india",))
    right_region.button("World Map", key="select_world_region", type="secondary" if india else "primary",
        use_container_width=True, on_click=choose_map_region, args=("world",))
    st.caption("India map and Indian-city data" if india else "World map and selected city data worldwide")

    c1,c2=st.columns([1.4,1.8])
    page = c1.selectbox("Navigate to", [
        "Dashboard", "Pollutant Analysis", "Historical Analysis", "7-Day Forecast",
        "Machine Learning Lab", "Weather Intelligence", "City Comparison",
        "City Rankings", "Environmental Alerts", "Download Data", "About Project"
    ], key="page_navigation")
    c2.markdown("**India dashboard**" if india else "**World dashboard**")
    c2.caption("All readings correspond to the selected location, not a country-wide average.")
    st.markdown(f'<span class="air-page-marker" data-page="{html.escape(page, quote=True)}" aria-hidden="true"></span>', unsafe_allow_html=True)

    air_divider(0)

    location_dashboard(region, page)
    ctx=st.session_state.get("air_mini_context_"+region)
    point=st.session_state.get(region_map_key(region,"location"))
    if ctx and ctx["point"]==point:
        mini_assistant(ctx["current"],ctx["df"],ctx["location"])
    else:
        mini_assistant({},pd.DataFrame({"time":pd.Series(dtype="datetime64[ns]"),"us_aqi":pd.Series(dtype=float)}),"")


def location_dashboard(region, page):
    """Refresh location content without rerendering the page navigation or background."""
    india = region == "india"
    try:

        if page=="City Rankings":
            city_rankings_page(region)
            return
        point = world_map(region)
        if point is None:
            st.info("Select an Indian city to view its dashboard." if india else "Select a location on the world map.")
            return
        lat, lon = point
        search_meta = st.session_state.get(region_map_key(region, "search_meta"))
        if search_meta and search_meta.get("point") == point:
            map_info = {key: search_meta.get(key, "") for key in ("location", "country", "country_code")}
        else:
            map_info = reverse_location(lat, lon)
        if not map_region_matches(map_info.get("country_code"), region):
            st.warning("Choose an Indian city before viewing the India dashboard." if india else "Choose a location with a recognized country before viewing the World dashboard.")
            return
        location = map_info["location"]
        air_divider(2)
        st.caption("Selected location: " + location)
        if page == "About Project":
            about_page()
            return
        from datetime import datetime
        from zoneinfo import ZoneInfo

        # India uses one time zone; avoid a redundant network call on each place.
        # For world locations, use known geocoding timezone when available.
        cached_zone = "Asia/Kolkata" if str(map_info.get("country_code","")).upper() == "IN" else (search_meta or {}).get("timezone")
        def get_location_timezone():
            if cached_zone:
                return cached_zone
            return fetch(WEATHER, {"latitude": lat, "longitude": lon,
                "current": "temperature_2m", "timezone": "auto"})["timezone"]

        if page == "Weather Intelligence":
            if not cached_zone:
                # Warm the weather cache in parallel with the time-zone request.
                weather_pool, _, _ = air_prefetch_pool()
                weather_pool.submit(load_weather, lat, lon)
            try:
                st.info(datetime.now(ZoneInfo(get_location_timezone())).strftime(
                    "Local Time: %d-%m-%Y | %I:%M:%S %p"))
            except Exception:
                st.caption("Local time unavailable")
            weather_page(lat, lon)
            return

        if cached_zone:
            df, current = load_air(lat, lon)
            local_zone = cached_zone
        else:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=2) as executor:
                air_future = executor.submit(load_air, lat, lon)
                zone_future = executor.submit(get_location_timezone)
                df, current = air_future.result()
                try:
                    local_zone = zone_future.result()
                except Exception:
                    local_zone = None
        if local_zone:
            st.info(datetime.now(ZoneInfo(local_zone)).strftime(
                "Local Time: %d-%m-%Y | %I:%M:%S %p"))
        else:
            st.caption("Local time unavailable")
        st.session_state["air_mini_context_"+region]={"point":point,"current":current,"df":df,"location":location}
        freshness_panel(current)
        airscape_state(current.get("us_aqi"), st.session_state.get("play_motion", True))
        if page == "Dashboard":
            map_country_card(map_info, current, region)
            dashboard(df, current, location)

        elif page == "Pollutant Analysis":
            pollutant_page(df, current)

        elif page == "Historical Analysis":
            history_page(df)

        elif page == "7-Day Forecast":
            forecast_page(df)

        elif page == "Machine Learning Lab":
            ml_page(df)

        elif page == "City Comparison":
            comparison_page(df, current, location, region)

        elif page == "Environmental Alerts":
            alerts_page(df, current)

        elif page == "Download Data":
            download_page(df)

        if page != "Machine Learning Lab":
            warm_analysis_pages(point, df)

    except Exception as error:
        st.error(f"Application Error: {error}")

    air_divider(5)
    st.divider()
    st.caption("Powered by Open-Meteo & Machine Learning")

if __name__ == "__main__":
    main()
