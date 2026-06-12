"""
AXIOM — Adaptive eXpert Intelligence for Operations & Maintenance
ENSAM Meknes — 4ème Année IA
Équipe: Zbida Mohamed Amine, Essahraoui Amine
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import joblib
import warnings
import plotly.graph_objects as go
import plotly.express as px

warnings.filterwarnings('ignore')

# Importations des modules
sys.path.append(str(Path(__file__).parent.parent))
from config import (
    TEAM_INFO,
    MODELS_DIR,
    DATA_DIR,
    ALERT_THRESHOLDS,
    PROJECT_BRANDS,
    DEFAULT_PROJECT_NAME,
)

DEFAULT_BRAND_NAME = PROJECT_BRANDS.get(DEFAULT_PROJECT_NAME, {}).get('commercial_name', 'AXIOM')

# Configuration Streamlit
st.set_page_config(
    page_title=DEFAULT_BRAND_NAME,
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded"
)
from src.data_generator import DataGenerator
from src.ml_models import RULPredictor, DiagnosticClassifier
from src.alerts_manager import AlertManager, MaintenanceLogger, PrescriptionEngine
from src.visualization import Visualization
from src.defect_analyzer import DefectAnalyzer
from src.ai_assistant import MaintenanceAIAssistant

# ============================================================================
# THEME & STYLING — Dark Industrial HUD
# ============================================================================
def custom_css():
    """Injecte le thème sombre industriel AXIOM"""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Exo+2:wght@300;400;600;700&display=swap');

    /* === RESET & BASE === */
    html, body, [class*="css"] {
        font-family: 'Exo 2', sans-serif;
    }

    /* Fond global sombre */
    .stApp {
        background-color: #080C14;
        color: #C9D1D9;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0D1117 !important;
        border-right: 1px solid #21262D;
    }
    section[data-testid="stSidebar"] * {
        color: #C9D1D9 !important;
    }

    /* Bloc principal */
    .main .block-container {
        padding: 1.5rem 2rem;
        max-width: 100%;
        background-color: #080C14;
    }

    /* === TOP BANNER === */
    .axiom-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 14px 24px;
        background: linear-gradient(90deg, #0D1117 0%, #161B22 60%, #0D1117 100%);
        border: 1px solid #30363D;
        border-radius: 6px;
        margin-bottom: 18px;
        box-shadow: 0 0 20px rgba(249, 115, 22, 0.08);
    }
    .axiom-banner-left {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .axiom-logo-hex {
        width: 42px; height: 42px;
        background: #F97316;
        clip-path: polygon(50% 0%,93% 25%,93% 75%,50% 100%,7% 75%,7% 25%);
        display: flex; align-items: center; justify-content: center;
        font-family: 'Share Tech Mono', monospace;
        font-size: 18px; font-weight: bold; color: #080C14;
    }
    .axiom-title {
        font-family: 'Share Tech Mono', monospace;
        font-size: 1.55em;
        font-weight: 700;
        letter-spacing: 4px;
        color: #F97316;
        text-shadow: 0 0 12px rgba(249,115,22,0.4);
    }
    .axiom-subtitle {
        font-size: 0.75em;
        color: #8B949E;
        letter-spacing: 1px;
        margin-top: 2px;
    }
    .axiom-status-pill {
        display: inline-flex; align-items: center; gap: 6px;
        background: rgba(16,185,129,0.12);
        border: 1px solid #10B981;
        border-radius: 20px;
        padding: 4px 14px;
        font-size: 0.78em;
        color: #10B981;
        font-family: 'Share Tech Mono', monospace;
        letter-spacing: 1px;
    }
    .axiom-status-dot {
        width: 7px; height: 7px;
        background: #10B981;
        border-radius: 50%;
        animation: pulse-green 2s infinite;
    }
    @keyframes pulse-green {
        0%,100% { box-shadow: 0 0 0 0 rgba(16,185,129,0.6); }
        50% { box-shadow: 0 0 0 6px rgba(16,185,129,0); }
    }

    /* === SECTION HEADERS === */
    .section-header {
        display: flex; align-items: center; gap: 10px;
        padding: 8px 16px;
        background: #0D1117;
        border-left: 3px solid #F97316;
        border-radius: 0 4px 4px 0;
        margin: 18px 0 14px 0;
    }
    .section-header-text {
        font-family: 'Share Tech Mono', monospace;
        font-size: 1.05em;
        letter-spacing: 2px;
        color: #F97316;
        text-transform: uppercase;
    }
    .section-badge {
        background: rgba(249,115,22,0.15);
        border: 1px solid rgba(249,115,22,0.4);
        border-radius: 4px;
        padding: 2px 8px;
        font-size: 0.72em;
        color: #FB923C;
        font-family: 'Share Tech Mono', monospace;
    }

    /* === MACHINE TILES === */
    .machine-tile {
        background: #0D1117;
        border: 1px solid #21262D;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
        transition: border-color 0.25s, box-shadow 0.25s;
        position: relative;
        overflow: hidden;
    }
    .machine-tile::before {
        content: '';
        position: absolute; top: 0; left: 0; right: 0;
        height: 3px;
    }
    .machine-tile.healthy::before { background: #10B981; }
    .machine-tile.warning::before { background: #FBBF24; }
    .machine-tile.critical::before { background: #EF4444; }
    .machine-tile-id {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.72em;
        color: #8B949E;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    .machine-tile-health {
        font-size: 2em;
        font-weight: 700;
        line-height: 1;
        margin: 4px 0;
    }
    .machine-tile.healthy .machine-tile-health { color: #10B981; }
    .machine-tile.warning .machine-tile-health { color: #FBBF24; }
    .machine-tile.critical .machine-tile-health { color: #EF4444; }
    .machine-tile-dvr {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.82em;
        color: #8B949E;
        margin-top: 4px;
    }
    .machine-tile-status {
        display: inline-block;
        border-radius: 3px;
        padding: 2px 10px;
        font-size: 0.7em;
        font-weight: 600;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-top: 8px;
    }
    .machine-tile.healthy .machine-tile-status { background: rgba(16,185,129,0.15); color: #10B981; }
    .machine-tile.warning .machine-tile-status { background: rgba(251,191,36,0.15); color: #FBBF24; }
    .machine-tile.critical .machine-tile-status { background: rgba(239,68,68,0.15); color: #EF4444; }

    /* === ALERT CARDS === */
    .alert-critical {
        background: rgba(239,68,68,0.08);
        border-left: 3px solid #EF4444;
        border: 1px solid rgba(239,68,68,0.25);
        border-left: 3px solid #EF4444;
        padding: 12px 16px;
        border-radius: 5px;
        margin: 5px 0;
    }
    
    .alert-warning {
        background: rgba(251,191,36,0.08);
        border: 1px solid rgba(251,191,36,0.25);
        border-left: 3px solid #FBBF24;
        padding: 12px 16px;
        border-radius: 5px;
        margin: 5px 0;
        color: #C9D1D9;
    }

    .alert-info {
        background: rgba(59,130,246,0.08);
        border: 1px solid rgba(59,130,246,0.25);
        border-left: 3px solid #3B82F6;
        padding: 12px 16px;
        border-radius: 5px;
        margin: 5px 0;
        color: #C9D1D9;
    }

    /* === KPI TILES === */
    .kpi-tile {
        background: #0D1117;
        border: 1px solid #21262D;
        border-radius: 8px;
        padding: 18px 16px;
        text-align: center;
    }
    .kpi-tile-label {
        font-size: 0.72em;
        color: #8B949E;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 6px;
        font-family: 'Share Tech Mono', monospace;
    }
    .kpi-tile-value {
        font-size: 1.9em;
        font-weight: 700;
        color: #F97316;
        line-height: 1;
        font-family: 'Share Tech Mono', monospace;
    }
    .kpi-tile-unit {
        font-size: 0.78em;
        color: #6E7681;
        margin-top: 4px;
    }

    /* === BUTTONS === */
    .stButton > button {
        background: transparent;
        color: #F97316;
        border: 1px solid #F97316;
        border-radius: 4px;
        padding: 8px 18px;
        font-weight: 600;
        font-family: 'Share Tech Mono', monospace;
        letter-spacing: 1px;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: rgba(249,115,22,0.12);
        box-shadow: 0 0 10px rgba(249,115,22,0.3);
        color: #FB923C;
    }

    /* === TABS === */
    .stTabs [data-baseweb="tab-list"] {
        background: #0D1117;
        border-bottom: 1px solid #21262D;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #8B949E;
        border: none;
        border-radius: 4px 4px 0 0;
        font-family: 'Share Tech Mono', monospace;
        letter-spacing: 1px;
        font-size: 0.85em;
        padding: 8px 18px;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(249,115,22,0.12) !important;
        color: #F97316 !important;
        border-bottom: 2px solid #F97316 !important;
    }

    /* === DATAFRAME === */
    .stDataFrame {
        border: 1px solid #21262D !important;
        border-radius: 6px;
    }
    .stDataFrame thead tr th {
        background: #161B22 !important;
        color: #8B949E !important;
        font-family: 'Share Tech Mono', monospace !important;
        font-size: 0.8em !important;
        letter-spacing: 1px;
    }
    .stDataFrame tbody tr td {
        background: #0D1117 !important;
        color: #C9D1D9 !important;
        font-size: 0.88em !important;
    }
    .stDataFrame tbody tr:hover td {
        background: #161B22 !important;
    }

    /* === SELECTBOX === */
    .stSelectbox > div > div {
        background: #0D1117 !important;
        border: 1px solid #30363D !important;
        color: #C9D1D9 !important;
    }

    /* === TEXT INPUT === */
    .stTextArea textarea {
        background: #0D1117 !important;
        border: 1px solid #30363D !important;
        color: #C9D1D9 !important;
    }

    /* === METRICS === */
    [data-testid="stMetric"] {
        background: #0D1117;
        border: 1px solid #21262D;
        border-radius: 8px;
        padding: 12px 16px;
    }
    [data-testid="stMetricLabel"] {
        color: #8B949E !important;
        font-family: 'Share Tech Mono', monospace !important;
        font-size: 0.78em !important;
        letter-spacing: 1px;
        text-transform: uppercase;
    }
    [data-testid="stMetricValue"] {
        color: #C9D1D9 !important;
        font-size: 1.5em !important;
        font-weight: 700 !important;
    }

    /* === SIDEBAR NAV ITEMS === */
    .nav-item {
        display: flex; align-items: center; gap: 10px;
        padding: 10px 14px;
        border-radius: 6px;
        cursor: pointer;
        margin-bottom: 4px;
        border: 1px solid transparent;
        transition: all 0.15s ease;
        color: #8B949E;
        font-size: 0.88em;
        font-family: 'Share Tech Mono', monospace;
        letter-spacing: 0.5px;
    }
    .nav-item.active {
        background: rgba(249,115,22,0.12);
        border-color: rgba(249,115,22,0.3);
        color: #F97316;
    }
    .nav-item:hover { background: #161B22; color: #C9D1D9; }
    .nav-icon { font-size: 1em; min-width: 18px; }

    /* === SIDEBAR FLEET SUMMARY === */
    .fleet-bar-wrap {
        display: flex; align-items: center; gap: 8px;
        margin: 6px 0;
        font-size: 0.8em;
        font-family: 'Share Tech Mono', monospace;
        color: #8B949E;
    }
    .fleet-bar-bg {
        flex: 1; height: 5px;
        background: #21262D; border-radius: 3px; overflow: hidden;
    }
    .fleet-bar-fill {
        height: 100%; border-radius: 3px;
        transition: width 0.4s ease;
    }

    /* === DIVIDER === */
    hr {
        border-color: #21262D !important;
        margin: 14px 0 !important;
    }

    /* === INFO / SUCCESS / WARNING / ERROR boxes === */
    .stAlert {
        background: #0D1117 !important;
        border-radius: 6px !important;
    }
    div[data-testid="stNotification"] {
        background: #0D1117 !important;
        border: 1px solid #21262D !important;
    }

    /* chat */
    [data-testid="chat-message-container"] {
        background: #0D1117 !important;
        border: 1px solid #21262D !important;
        border-radius: 8px !important;
    }
    </style>
    """, unsafe_allow_html=True)

custom_css()

# ============================================================================
# ÉTAT DE L'APPLICATION (Session State)
# ============================================================================
@st.cache_resource
def load_all_data():
    """Charge les données et modèles (cache).
    Si des CSV existent dans data/, les utilise directement (support grand dataset).
    Sinon génère un dataset par défaut.
    """
    raw_path  = DATA_DIR / 'raw_sensor_data.csv'
    feat_path = DATA_DIR / 'features_data.csv'

    if raw_path.exists() and feat_path.exists():
        raw_data      = pd.read_csv(raw_path,  encoding='utf-8', parse_dates=['timestamp'])
        features_data = pd.read_csv(feat_path, encoding='utf-8')
    else:
        generator = DataGenerator(num_machines=5, cycles_per_machine=300)
        raw_data, features_data = generator.generate_full_dataset()
        raw_data.to_csv(raw_path,  index=False, encoding='utf-8')
        features_data.to_csv(feat_path, index=False, encoding='utf-8')

    # Entraîner les modèles
    predictor = RULPredictor()
    predictor.train_all_models(features_data)
    predictor.save_models()

    # Entraîner le classifieur de diagnostic
    diag = DiagnosticClassifier()
    diag.train_health_classifier(features_data)

    return raw_data, features_data, predictor, diag


def _append_and_retrain(new_raw: pd.DataFrame, new_feat: pd.DataFrame):
    """Fusionne les nouvelles données avec l'existant et ré-entraîne les modèles."""
    raw_path  = DATA_DIR / 'raw_sensor_data.csv'
    feat_path = DATA_DIR / 'features_data.csv'

    # Charger les données existantes (ou utiliser celles en session)
    existing_raw  = st.session_state.raw_data
    existing_feat = st.session_state.features_data

    # Fusionner
    merged_raw  = pd.concat([existing_raw,  new_raw],  ignore_index=True)
    merged_feat = pd.concat([existing_feat, new_feat], ignore_index=True)

    # Persister sur disque
    merged_raw.to_csv(raw_path,  index=False, encoding='utf-8')
    merged_feat.to_csv(feat_path, index=False, encoding='utf-8')

    # Ré-entraîner
    predictor = RULPredictor()
    predictor.train_all_models(merged_feat)
    predictor.save_models()

    diag = DiagnosticClassifier()
    diag.train_health_classifier(merged_feat)

    # Mettre à jour le session state (invalider le cache)
    st.session_state.raw_data      = merged_raw
    st.session_state.features_data = merged_feat
    st.session_state.predictor     = predictor
    st.session_state.diag          = diag
    load_all_data.clear()  # vider le cache st.cache_resource

def initialize_app_state():
    """Initialise l'état de l'application"""
    if 'raw_data' not in st.session_state:
        st.session_state.raw_data, st.session_state.features_data, \
        st.session_state.predictor, st.session_state.diag = load_all_data()
    
    if 'alert_manager' not in st.session_state:
        st.session_state.alert_manager = AlertManager()
    
    if 'log_manager' not in st.session_state:
        st.session_state.log_manager = MaintenanceLogger()

    if 'defect_analyzer' not in st.session_state:
        st.session_state.defect_analyzer = DefectAnalyzer()

    if 'ai_assistant' not in st.session_state:
        st.session_state.ai_assistant = MaintenanceAIAssistant()

    if 'assistant_history' not in st.session_state:
        st.session_state.assistant_history = []

    if 'selected_project' not in st.session_state:
        st.session_state.selected_project = DEFAULT_PROJECT_NAME


def get_machine_ids():
    """Liste des machines disponibles."""
    features_data = st.session_state.features_data
    return sorted(features_data['machine_id'].unique())


def get_active_brand():
    """Retourne le profil commercial actif."""
    selected_project = st.session_state.get('selected_project', DEFAULT_PROJECT_NAME)
    return PROJECT_BRANDS.get(selected_project, PROJECT_BRANDS[DEFAULT_PROJECT_NAME])


def compute_fleet_status():
    """Calcule l'etat global de toutes les machines avec DVR et defaut dominant."""
    features_data = st.session_state.features_data
    predictor = st.session_state.predictor
    diag = st.session_state.diag
    defect_analyzer = st.session_state.defect_analyzer

    best_model_name, best_model = predictor.get_best_model()

    machines_status = []
    for machine_id in get_machine_ids():
        machine_data = features_data[features_data['machine_id'] == machine_id].iloc[-1]

        features_array = machine_data[['RMS', 'Kurtosis', 'Peak_to_Peak',
                                       'Skewness', 'Energy', 'Mean', 'Std']].values.reshape(1, -1)

        dvr_pred = max(1, best_model.predict(predictor.scaler.transform(features_array))[0])
        health = diag.predict_health(features_array[0])
        top_defect = defect_analyzer.analyze_machine(machine_data)[0]

        machines_status.append({
            'Machine_ID': int(machine_id),
            'Machine': f'Machine {machine_id}',
            'Health Index': health,
            'DVR (cycles)': dvr_pred,
            'Cycle': machine_data['cycle'],
            'Temperature': machine_data['temperature'],
            'Defaut dominant': top_defect['defaut'],
            'Score defaut': top_defect['score'],
        })

    return pd.DataFrame(machines_status)


def compute_presentation_kpis(status_df):
    """Calcule les KPI principaux pour la presentation."""
    predictor = st.session_state.predictor
    alert_manager = st.session_state.alert_manager
    log_manager = st.session_state.log_manager

    results_df = predictor.get_results_df()
    alerts_df = alert_manager.get_alerts_dataframe()
    logs_df = log_manager.get_logs_dataframe()

    availability_pct = float((status_df['Health Index'] > 70).mean() * 100.0)
    critical_rate_pct = float((status_df['Health Index'] <= 40).mean() * 100.0)
    avg_dvr_cycles = float(status_df['DVR (cycles)'].mean())
    min_dvr_cycles = float(status_df['DVR (cycles)'].min())
    avg_health = float(status_df['Health Index'].mean())
    mean_defect_score = float(status_df['Score defaut'].mean())
    mtbf_days_est = float(avg_dvr_cycles / 100.0)
    best_model_mae = float(results_df['MAE_test'].min()) if not results_df.empty else 0.0

    critical_alerts = 0
    warning_alerts = 0
    if not alerts_df.empty:
        critical_alerts = int((alerts_df['severity'] == 'CRITICAL').sum())
        warning_alerts = int((alerts_df['severity'] == 'WARNING').sum())

    maintenance_actions = 0
    if not logs_df.empty:
        maintenance_actions = len(logs_df)

    avoided_breakdowns = int((status_df['DVR (cycles)'] > 30).sum())

    return {
        'availability_pct': availability_pct,
        'critical_rate_pct': critical_rate_pct,
        'avg_dvr_cycles': avg_dvr_cycles,
        'min_dvr_cycles': min_dvr_cycles,
        'avg_health': avg_health,
        'mean_defect_score': mean_defect_score,
        'mtbf_days_est': mtbf_days_est,
        'best_model_mae': best_model_mae,
        'critical_alerts': critical_alerts,
        'warning_alerts': warning_alerts,
        'maintenance_actions': maintenance_actions,
        'avoided_breakdowns': avoided_breakdowns,
    }

initialize_app_state()

# ============================================================================
# PAGE: ACCUEIL - VUE GLOBALE
# ============================================================================
def page_home():
    """Dashboard principal — vue opérationnelle de la flotte"""
    brand = get_active_brand()
    commercial_name = brand.get('commercial_name', 'AXIOM')

    # Top banner
    st.markdown(f"""
    <div class="axiom-banner">
        <div class="axiom-banner-left">
            <div class="axiom-logo-hex">⬡</div>
            <div>
                <div class="axiom-title">{commercial_name}</div>
                <div class="axiom-subtitle">PREDICTIVE MAINTENANCE INTELLIGENCE PLATFORM</div>
            </div>
        </div>
        <div>
            <span class="axiom-status-pill">
                <span class="axiom-status-dot"></span>
                SYSTÈME OPÉRATIONNEL
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Context row
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"<span style='font-family:Share Tech Mono,monospace;color:#8B949E;font-size:0.82em;'>◈ CLIENT</span><br><span style='color:#C9D1D9;font-size:0.92em;'>{brand['client']}</span>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<span style='font-family:Share Tech Mono,monospace;color:#8B949E;font-size:0.82em;'>◈ SECTEUR</span><br><span style='color:#C9D1D9;font-size:0.92em;'>{brand['sector']}</span>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<span style='font-family:Share Tech Mono,monospace;color:#8B949E;font-size:0.82em;'>◈ ÉTABLISSEMENT</span><br><span style='color:#C9D1D9;font-size:0.92em;'>{TEAM_INFO['university']} — {TEAM_INFO['date']}</span>", unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Fleet health tiles
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">ÉTAT FLOTTE</span>
        <span class="section-badge">TEMPS RÉEL</span>
    </div>
    """, unsafe_allow_html=True)

    df_status = compute_fleet_status()
    machines = df_status.to_dict('records')
    COLS_PER_ROW = 5
    for row_start in range(0, len(machines), COLS_PER_ROW):
        row_machines = machines[row_start:row_start + COLS_PER_ROW]
        cols = st.columns(COLS_PER_ROW)
        for col, machine in zip(cols, row_machines):
            with col:
                health = machine['Health Index']
                dvr   = machine['DVR (cycles)']
                if health <= 40 or dvr <= 30:
                    cls, label = "critical", "CRITIQUE"
                elif health <= 70 or dvr <= 100:
                    cls, label = "warning", "DÉGRADÉ"
                else:
                    cls, label = "healthy", "NOMINAL"
                st.markdown(f"""
                <div class="machine-tile {cls}">
                    <div class="machine-tile-id">MACHINE &mdash; {machine['Machine_ID']:02d}</div>
                    <div class="machine-tile-health">{health:.0f}%</div>
                    <div class="machine-tile-dvr">DVR &middot; {dvr:.0f} cyc</div>
                    <div class="machine-tile-status">{label}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Active alerts
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">ALERTES ACTIVES</span>
    </div>
    """, unsafe_allow_html=True)

    active_alerts = st.session_state.alert_manager.get_active_alerts()
    if active_alerts:
        for alert in active_alerts[-5:]:
            if alert['severity'] == 'CRITICAL':
                st.markdown(f"""
                <div class="alert-critical">
                    <strong style="color:#EF4444;font-family:'Share Tech Mono',monospace;letter-spacing:1px;">
                    ▲ CRITIQUE</strong>
                    &nbsp;|&nbsp; M-{alert['machine_id']:02d} &nbsp;|&nbsp; {alert['message']}
                </div>
                """, unsafe_allow_html=True)
            elif alert['severity'] == 'WARNING':
                st.markdown(f"""
                <div class="alert-warning">
                    <strong style="color:#FBBF24;font-family:'Share Tech Mono',monospace;letter-spacing:1px;">
                    ▲ ATTENTION</strong>
                    &nbsp;|&nbsp; M-{alert['machine_id']:02d} &nbsp;|&nbsp; {alert['message']}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="alert-info">
                    <strong style="color:#3B82F6;font-family:'Share Tech Mono',monospace;letter-spacing:1px;">
                    ● INFO</strong>
                    &nbsp;|&nbsp; M-{alert['machine_id']:02d} &nbsp;|&nbsp; {alert['message']}
                </div>
                """, unsafe_allow_html=True)
    else:
        st.success("▣ Aucune alerte active — Flotte nominale")

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Synthesis table
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">SYNTHÈSE FLOTTE</span>
    </div>
    """, unsafe_allow_html=True)

    st.dataframe(df_status.style.format({
        'Health Index': '{:.1f}%',
        'DVR (cycles)': '{:.0f}',
        'Temperature': '{:.1f}°C',
        'Score defaut': '{:.1f}'
    }).background_gradient(subset=['Health Index'], cmap='RdYlGn'), use_container_width=True)


# ============================================================================
# PAGE: MONITORING SIGNAL
# ============================================================================
def page_monitoring():
    """Signal Lab — analyse vibratoire et flux capteurs"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">SIGNAL LAB</span>
        <span class="section-badge">ANALYSE VIBRATOIRE</span>
    </div>
    """, unsafe_allow_html=True)

    raw_data = st.session_state.raw_data
    features_data = st.session_state.features_data

    col1, col2 = st.columns([3, 1])
    with col1:
        machine_id = st.selectbox("Sélectionner une machine",
                                  options=get_machine_ids(),
                                 key='monitoring_machine')
    with col2:
        st.button("↺ Rafraîchir")

    machine_raw = raw_data[raw_data['machine_id'] == machine_id].tail(500)
    machine_features = features_data[features_data['machine_id'] == machine_id]

    if machine_raw.empty:
        st.warning("Aucune donnée disponible pour cette machine")
        return

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Raw data summary
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">FLUX CAPTEURS</span>
        <span class="section-badge">500 DERNIERS POINTS</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Température Moy", f"{machine_raw['température'].mean():.1f}°C")
    with col2:
        st.metric("Vibration X Moy", f"{machine_raw['vibration_x'].mean():.2f} mm/s")
    with col3:
        st.metric("Pression Moy", f"{machine_raw['pression'].mean():.1f} Bar")

    fig = Visualization.plot_sensor_data(machine_raw)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Statistical indicators
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">INDICATEURS STATISTIQUES</span>
    </div>
    """, unsafe_allow_html=True)

    if not machine_features.empty:
        latest_features = machine_features.iloc[-1]

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("RMS", f"{latest_features['RMS']:.3f}")
        with col2:
            st.metric("Kurtosis", f"{latest_features['Kurtosis']:.2f}")
        with col3:
            st.metric("Peak-to-Peak", f"{latest_features['Peak_to_Peak']:.3f}")
        with col4:
            st.metric("Énergie", f"{latest_features['Energy']:.0f}")

        stats_df = machine_features[[
            'cycle', 'RMS', 'Kurtosis', 'Peak_to_Peak',
            'Skewness', 'Energy', 'Mean', 'Std'
        ]].tail(20)
        st.caption("Historique — 20 derniers cycles")
        st.dataframe(stats_df.style.format({
            'RMS': '{:.4f}', 'Kurtosis': '{:.2f}', 'Peak_to_Peak': '{:.4f}',
            'Skewness': '{:.2f}', 'Energy': '{:.0f}', 'Mean': '{:.4f}', 'Std': '{:.4f}'
        }), use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # FFT spectrum
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">ANALYSE FRÉQUENTIELLE — FFT</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        fig_fft_x = Visualization.plot_fft_spectrum(
            machine_raw['vibration_x'].values, title='FFT — Vibration X')
        st.plotly_chart(fig_fft_x, use_container_width=True)
    with col2:
        fig_fft_y = Visualization.plot_fft_spectrum(
            machine_raw['vibration_y'].values, title='FFT — Vibration Y')
        st.plotly_chart(fig_fft_y, use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Anomaly detection
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">DÉTECTION D'ANOMALIES</span>
    </div>
    """, unsafe_allow_html=True)

    vibration_threshold = ALERT_THRESHOLDS.get('vibration_threshold', 5.0)
    temp_max = ALERT_THRESHOLDS.get('temperature_max', 80)
    pressure_max = ALERT_THRESHOLDS.get('pressure_max', 10)

    anomalies = []
    if machine_raw['vibration_x'].mean() > vibration_threshold:
        anomalies.append(f"Vibration X élevée: {machine_raw['vibration_x'].mean():.2f} > {vibration_threshold}")
    if machine_raw['température'].max() > temp_max:
        anomalies.append(f"Température max: {machine_raw['température'].max():.1f}°C > {temp_max}°C")
    if machine_raw['pression'].max() > pressure_max:
        anomalies.append(f"Pression max: {machine_raw['pression'].max():.1f} Bar > {pressure_max} Bar")

    if anomalies:
        for anomaly in anomalies:
            st.warning(f"▲ {anomaly}")
    else:
        st.success("▣ Aucune anomalie détectée — Paramètres nominaux")


# ============================================================================
# PAGE: MODEL ARENA — BENCHMARK DES 5 MODÈLES
# ============================================================================
def page_ia_lab():
    """Model Arena — benchmark et comparaison des algorithmes"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">MODEL ARENA</span>
        <span class="section-badge">BENCHMARK 5 ALGORITHMES</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#0D1117;border:1px solid #21262D;border-radius:8px;padding:16px 20px;margin-bottom:16px;">
    <span style="font-family:'Share Tech Mono',monospace;color:#8B949E;font-size:0.85em;letter-spacing:1px;">
    ALGORITHMES ÉVALUÉS
    </span><br/><br/>
    <span style="color:#C9D1D9;font-size:0.9em;">
    <b style="color:#F97316;">Huber Regressor</b> — Baseline linéaire robuste aux outliers &nbsp;|&nbsp;
    <b style="color:#F97316;">Decision Tree</b> — Segmentation logique &nbsp;|&nbsp;
    <b style="color:#F97316;">MLP</b> — Réseau de neurones &nbsp;|&nbsp;
    <b style="color:#F97316;">Random Forest</b> — Ensemble 200 arbres &nbsp;|&nbsp;
    <b style="color:#F97316;">XGBoost</b> — Boosting extrême (champion)
    </span>
    </div>
    """, unsafe_allow_html=True)

    predictor = st.session_state.predictor
    results_df = predictor.get_results_df()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="section-header">
            <span class="section-header-text">COMPARAISON MÉTRIQUES</span>
        </div>
        """, unsafe_allow_html=True)
        fig_comparison = Visualization.plot_model_comparison(results_df)
        st.plotly_chart(fig_comparison, use_container_width=True)
    with col2:
        st.markdown("""
        <div class="section-header">
            <span class="section-header-text">TABLEAU DE PERFORMANCE</span>
        </div>
        """, unsafe_allow_html=True)
        st.dataframe(results_df.style.format({
            'MAE_train': '{:.2f}', 'MAE_test': '{:.2f}',
            'RMSE_train': '{:.2f}', 'RMSE_test': '{:.2f}',
            'R2_train': '{:.4f}', 'R2_test': '{:.4f}'
        }), use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">FICHES ALGORITHMES</span>
    </div>
    """, unsafe_allow_html=True)

    model_info = {
        'huber_regressor': {
            'name': 'Huber Regressor', 'type': 'Baseline Linéaire',
            'description': 'Régression linéaire robuste aux outliers. Référence simple.',
            'avantages': ['Interprétable', 'Rapide', 'Robuste aux outliers'],
            'inconvenients': ['Moins flexible', 'Performance limitée'],
        },
        'decision_tree': {
            'name': 'Decision Tree', 'type': 'Modèle Arborescent',
            'description': 'Segmentation par règles logiques.',
            'avantages': ['Très interprétable', 'Capture segmentations', 'Pas de normalisation'],
            'inconvenients': ['Overfitting', 'Instabilité'],
        },
        'mlp': {
            'name': 'MLP Regression', 'type': 'Réseau de Neurones',
            'description': 'Perceptron multicouche — fondation vers le Deep Learning.',
            'avantages': ['Flexibilité', 'Relations complexes', 'Fondation LSTM'],
            'inconvenients': ["Moins performant que XGBoost", "Entraînement plus long"],
        },
        'random_forest': {
            'name': 'Random Forest', 'type': "Ensemble d'Arbres",
            'description': "200 arbres en parallèle — réduit l'overfitting.",
            'avantages': ['Très robuste', 'Haute performance', 'Pas de normalisation'],
            'inconvenients': ["Moins interprétable", "Temps d'inférence"],
        },
        'xgboost': {
            'name': 'XGBoost', 'type': 'Boosting Extrême',
            'description': 'Champion — boosting itératif, 300 estimateurs.',
            'avantages': ['Meilleure performance', 'Excellent données tabulaires', 'Robuste aux échelles'],
            'inconvenients': ['Config complexe', 'Moins interprétable'],
        }
    }

    tabs = st.tabs([v['name'] for v in model_info.values()])
    for tab, (model_key, model_details) in zip(tabs, model_info.items()):
        with tab:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"<span style='color:#8B949E;font-size:0.82em;font-family:Share Tech Mono,monospace;letter-spacing:1px;'>TYPE — {model_details['type']}</span>", unsafe_allow_html=True)
                st.write(model_details['description'])
                col_a, col_b = st.columns(2)
                with col_a:
                    st.success("**Points forts**")
                    for a in model_details['avantages']:
                        st.write(f"+ {a}")
                with col_b:
                    st.error("**Limitations**")
                    for i in model_details['inconvenients']:
                        st.write(f"− {i}")
            with col2:
                if not results_df[results_df['Model'] == model_key].empty:
                    metrics = results_df[results_df['Model'] == model_key].iloc[0]
                    st.metric("MAE Test", f"{metrics['MAE_test']:.2f}")
                    st.metric("RMSE Test", f"{metrics['RMSE_test']:.2f}")
                    st.metric("R² Test", f"{metrics['R2_test']:.4f}")

    best_model_name = results_df.loc[results_df['MAE_test'].idxmin(), 'Model']
    st.markdown(f"""
    <div style="background:rgba(249,115,22,0.08);border:1px solid rgba(249,115,22,0.3);
    border-left:3px solid #F97316;border-radius:6px;padding:16px 20px;margin-top:16px;">
    <span style="font-family:'Share Tech Mono',monospace;color:#F97316;font-size:0.9em;letter-spacing:2px;">
    ▶ ALGORITHME RECOMMANDÉ : {best_model_name.upper().replace('_',' ')}
    </span><br/>
    <span style="color:#8B949E;font-size:0.85em;">
    Meilleur compromis performance / robustesse pour cette application.
    </span>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# PAGE: PROGNOSIS ENGINE — PRONOSTIC DVR
# ============================================================================
def page_rul_prognosis():
    """Prognosis Engine — pronostic DVR et Health Index"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">PROGNOSIS ENGINE</span>
        <span class="section-badge">DVR — DURÉE DE VIE RESTANTE</span>
    </div>
    """, unsafe_allow_html=True)

    features_data = st.session_state.features_data
    predictor = st.session_state.predictor
    diag = st.session_state.diag

    machine_id = st.selectbox("Sélectionner une machine",
                              options=get_machine_ids(), key='rul_machine')

    machine_data = features_data[features_data['machine_id'] == machine_id]
    if machine_data.empty:
        st.error("Aucune donnée pour cette machine")
        return

    latest_data = machine_data.iloc[-1]
    features_array = latest_data[['RMS', 'Kurtosis', 'Peak_to_Peak',
                                  'Skewness', 'Energy', 'Mean', 'Std']].values.reshape(1, -1)

    best_model_name, best_model = predictor.get_best_model()
    predictions = {}
    for model_name, model in predictor.models.items():
        rul_pred = max(1, model.predict(predictor.scaler.transform(features_array))[0])
        predictions[model_name] = rul_pred

    health_index = diag.predict_health(features_array[0])

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Health index gauge
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">HEALTH INDEX</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])
    with col1:
        fig_health = Visualization.plot_health_index_gauge(health_index, machine_id)
        st.plotly_chart(fig_health, use_container_width=True)
    with col2:
        st.markdown("""
        <div style="background:#0D1117;border:1px solid #21262D;border-radius:8px;padding:14px;margin-top:10px;">
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.72em;color:#8B949E;letter-spacing:1px;margin-bottom:8px;">SEUILS</div>
        <div style="color:#10B981;font-size:0.85em;margin-bottom:4px;">● NOMINAL &gt; 70%</div>
        <div style="color:#FBBF24;font-size:0.85em;margin-bottom:4px;">● DÉGRADÉ 40–70%</div>
        <div style="color:#EF4444;font-size:0.85em;">● CRITIQUE &lt; 40%</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # DVR predictions
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">DVR PAR ALGORITHME</span>
    </div>
    """, unsafe_allow_html=True)

    col_models = st.columns(5)
    for col, (model_name, rul) in zip(col_models, predictions.items()):
        with col:
            label = model_name.replace('_', ' ').title()
            tag = "★ " if model_name == best_model_name else ""
            st.metric(f"{tag}{label}", f"{rul:.0f}", "cycles")

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Detailed analysis
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">ANALYSE DÉTAILLÉE</span>
    </div>
    """, unsafe_allow_html=True)

    selected_model = st.selectbox("Algorithme de référence",
                                  options=list(predictions.keys()),
                                  format_func=lambda x: x.replace('_', ' ').title())
    rul_value = predictions[selected_model]

    col1, col2 = st.columns([3, 1])
    with col1:
        fig_rul = Visualization.plot_rul_countdown(rul_value, machine_id)
        st.plotly_chart(fig_rul, use_container_width=True)
    with col2:
        intervention_date, days_remaining = PrescriptionEngine.estimate_intervention_date(rul_value)
        st.markdown(f"""
        <div style="background:#0D1117;border:1px solid #21262D;border-radius:8px;padding:14px;">
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.72em;color:#8B949E;letter-spacing:1px;margin-bottom:10px;">PRÉVISION INTERVENTION</div>
        <div style="color:#F97316;font-size:1.4em;font-weight:700;font-family:'Share Tech Mono',monospace;">{rul_value:.0f}</div>
        <div style="color:#8B949E;font-size:0.78em;margin-bottom:8px;">cycles restants</div>
        <div style="color:#C9D1D9;font-size:0.88em;">~{days_remaining:.1f} jours</div>
        <div style="color:#8B949E;font-size:0.8em;margin-top:4px;">{intervention_date.strftime('%d/%m/%Y')}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Historical DVR evolution
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">ÉVOLUTION HISTORIQUE DVR</span>
    </div>
    """, unsafe_allow_html=True)

    rul_history = []
    for idx, row in machine_data.iterrows():
        feat_array = row[['RMS', 'Kurtosis', 'Peak_to_Peak',
                          'Skewness', 'Energy', 'Mean', 'Std']].values.reshape(1, -1)
        rul_hist = max(1, best_model.predict(predictor.scaler.transform(feat_array))[0])
        rul_history.append({'Cycle': row['cycle'], 'RUL': rul_hist, 'Actual_RUL': row['RUL']})

    df_history = pd.DataFrame(rul_history)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_history['Cycle'], y=df_history['RUL'],
                             mode='lines', name='DVR Prédite',
                             line=dict(color='#F97316', width=2)))
    fig.add_trace(go.Scatter(x=df_history['Cycle'], y=df_history['Actual_RUL'],
                             mode='lines', name='DVR Réelle',
                             line=dict(color='#10B981', width=2, dash='dash')))
    fig.update_layout(
        title=None, xaxis_title='Cycle', yaxis_title='DVR (cycles)',
        height=380, template='plotly_dark',
        paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
        font=dict(color='#8B949E'),
        xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D')
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    # Prescription
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">PRESCRIPTION MAINTENANCE</span>
        <span class="section-badge">AIDE À LA DÉCISION</span>
    </div>
    """, unsafe_allow_html=True)

    failure_risk = 100 - health_index
    prescription = PrescriptionEngine.get_maintenance_recommendation(rul_value, health_index, failure_risk)

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**{prescription['recommendation']}**")
        for action in prescription['actions']:
            st.write(action)
    with col2:
        st.metric("Score d'urgence", f"{prescription['urgency_score']:.0f}%")
        st.metric("Priorité", prescription['priority'])


# ============================================================================
# PAGE: COMMAND CENTER — KPI
# ============================================================================
def page_kpi_presentation():
    """Command Center — tableau de bord KPI management"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">COMMAND CENTER</span>
        <span class="section-badge">KPI PILOTAGE</span>
    </div>
    """, unsafe_allow_html=True)

    status_df = compute_fleet_status()
    kpis = compute_presentation_kpis(status_df)

    # KPI row 1
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">DISPONIBILITÉ</div>
            <div class="kpi-tile-value">{kpis['availability_pct']:.1f}</div>
            <div class="kpi-tile-unit">%</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">TAUX CRITIQUE</div>
            <div class="kpi-tile-value">{kpis['critical_rate_pct']:.1f}</div>
            <div class="kpi-tile-unit">%</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">DVR MOYENNE</div>
            <div class="kpi-tile-value">{kpis['avg_dvr_cycles']:.0f}</div>
            <div class="kpi-tile-unit">cycles</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">MAE MODÈLE</div>
            <div class="kpi-tile-value">{kpis['best_model_mae']:.2f}</div>
            <div class="kpi-tile-unit">cycles</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    # KPI row 2
    col5, col6, col7, col8 = st.columns(4)
    with col5:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">DVR MIN</div>
            <div class="kpi-tile-value">{kpis['min_dvr_cycles']:.0f}</div>
            <div class="kpi-tile-unit">cycles</div>
        </div>
        """, unsafe_allow_html=True)
    with col6:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">MTBF EST.</div>
            <div class="kpi-tile-value">{kpis['mtbf_days_est']:.2f}</div>
            <div class="kpi-tile-unit">jours</div>
        </div>
        """, unsafe_allow_html=True)
    with col7:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">SCORE DÉFAUT</div>
            <div class="kpi-tile-value">{kpis['mean_defect_score']:.1f}</div>
            <div class="kpi-tile-unit">moyen</div>
        </div>
        """, unsafe_allow_html=True)
    with col8:
        st.markdown(f"""
        <div class="kpi-tile">
            <div class="kpi-tile-label">PANNES ÉVITÉES</div>
            <div class="kpi-tile-value">{kpis['avoided_breakdowns']}</div>
            <div class="kpi-tile-unit">machines</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    left, right = st.columns([3, 2])
    with left:
        fig = px.bar(
            status_df, x='Machine', y='DVR (cycles)',
            color='Health Index', color_continuous_scale='RdYlGn',
            title='DVR par machine — couleur = Health Index',
            template='plotly_dark'
        )
        fig.update_layout(
            height=380, paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
            xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D')
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        defects_fig = px.bar(
            status_df.sort_values('Score defaut', ascending=False),
            x='Machine', y='Score defaut', color='Defaut dominant',
            title='Exposition défauts par machine', template='plotly_dark'
        )
        defects_fig.update_layout(
            height=380, legend_title='Défaut',
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
            xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D')
        )
        st.plotly_chart(defects_fig, use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">TABLEAU KPI COMPLET</span>
    </div>
    """, unsafe_allow_html=True)
    st.dataframe(status_df[[
        'Machine', 'Health Index', 'DVR (cycles)', 'Defaut dominant', 'Score defaut', 'Temperature'
    ]].style.format({
        'Health Index': '{:.1f}%', 'DVR (cycles)': '{:.0f}',
        'Score defaut': '{:.1f}', 'Temperature': '{:.1f} °C',
    }), use_container_width=True)


# ============================================================================
# PAGE: FAULT DIAGNOSTICS — DÉFAUTS MÉCANIQUES
# ============================================================================
def page_defects():
    """Fault Diagnostics — roulements, désalignement, déséquilibre"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">FAULT DIAGNOSTICS</span>
        <span class="section-badge">SIGNATURES VIBRATOIRES</span>
    </div>
    """, unsafe_allow_html=True)

    features_data = st.session_state.features_data
    analyzer = st.session_state.defect_analyzer

    machine_id = st.selectbox("Machine à analyser", options=get_machine_ids(), key='defect_machine')

    machine_data = features_data[features_data['machine_id'] == machine_id]
    if machine_data.empty:
        st.warning("Aucune donnée disponible pour cette machine")
        return

    latest = machine_data.iloc[-1]
    defect_details = analyzer.analyze_machine(latest)
    defects_df = pd.DataFrame(defect_details)

    col1, col2 = st.columns([3, 2])
    with col1:
        score_fig = px.bar(
            defects_df, x='defaut', y='score', color='niveau',
            title=f"Sévérité des défauts — M-{machine_id:02d}",
            color_discrete_map={
                'CRITIQUE': '#EF4444',
                'A_SURVEILLER': '#FBBF24',
                'NORMAL': '#10B981',
            },
            template='plotly_dark'
        )
        score_fig.update_layout(
            height=380, xaxis_title='Défaut', yaxis_title='Score',
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
            xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D')
        )
        st.plotly_chart(score_fig, use_container_width=True)
    with col2:
        top = defects_df.iloc[0]
        st.markdown(f"""
        <div style="background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.25);
        border-left:3px solid #EF4444;border-radius:6px;padding:14px;margin-bottom:10px;">
        <span style="font-family:'Share Tech Mono',monospace;color:#EF4444;font-size:0.8em;letter-spacing:1px;">DÉFAUT PRIORITAIRE</span><br/>
        <span style="color:#C9D1D9;font-weight:700;">{top['defaut']}</span>
        &nbsp;&nbsp;<span style="color:#8B949E;font-size:0.85em;">score: {top['score']}</span>
        </div>
        <div style="background:#0D1117;border:1px solid #21262D;border-radius:6px;padding:12px;margin-bottom:10px;">
        <span style="font-family:'Share Tech Mono',monospace;color:#8B949E;font-size:0.78em;letter-spacing:1px;">CAUSE PROBABLE</span><br/>
        <span style="color:#C9D1D9;font-size:0.88em;">{top['cause_probable']}</span>
        </div>
        <div style="background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.25);
        border-left:3px solid #10B981;border-radius:6px;padding:12px;">
        <span style="font-family:'Share Tech Mono',monospace;color:#10B981;font-size:0.78em;letter-spacing:1px;">ACTION RECOMMANDÉE</span><br/>
        <span style="color:#C9D1D9;font-size:0.88em;">{top['action']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">DÉTAIL PAR TYPE</span>
    </div>
    """, unsafe_allow_html=True)
    st.dataframe(defects_df, use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">VUE FLOTTE</span>
    </div>
    """, unsafe_allow_html=True)
    fleet_defects = analyzer.fleet_top_defects(features_data)
    if not fleet_defects.empty:
        st.dataframe(fleet_defects, use_container_width=True)


# ============================================================================
# PAGE: AI ORACLE — ASSISTANT IA
# ============================================================================
def page_ai_assistant():
    """AI Oracle — assistant conversationnel local"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">AI ORACLE</span>
        <span class="section-badge">ASSISTANT LOCAL</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#0D1117;border:1px solid #21262D;border-radius:8px;padding:14px 18px;margin-bottom:16px;">
    <span style="color:#8B949E;font-size:0.85em;font-family:'Share Tech Mono',monospace;">
    Interrogez le système : état des machines, KPIs, DVR, défauts, alertes, recommandations.
    </span>
    </div>
    """, unsafe_allow_html=True)

    status_df = compute_fleet_status()
    kpis = compute_presentation_kpis(status_df)
    alerts_df = st.session_state.alert_manager.get_alerts_dataframe()
    defects_df = st.session_state.defect_analyzer.fleet_top_defects(st.session_state.features_data)

    context = {
        'status_df': status_df, 'kpis': kpis,
        'alerts_df': alerts_df, 'defects_df': defects_df,
    }

    if st.button("↺ Effacer la conversation"):
        st.session_state.assistant_history = []

    for message in st.session_state.assistant_history:
        with st.chat_message(message['role']):
            st.write(message['content'])

    user_prompt = st.chat_input("Ex: Donne-moi les KPI · État machine 2 · DVR flotte")
    if user_prompt:
        st.session_state.assistant_history.append({'role': 'user', 'content': user_prompt})
        response = st.session_state.ai_assistant.generate_response(user_prompt, context)
        st.session_state.assistant_history.append({'role': 'assistant', 'content': response})
        st.rerun()


# ============================================================================
# PAGE: EVENT LOG — LOGS & MAINTENANCE
# ============================================================================
def page_logs_maintenance():
    """Event Log — historique des alertes et actions de maintenance"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">EVENT LOG</span>
        <span class="section-badge">HISTORIQUE COMPLET</span>
    </div>
    """, unsafe_allow_html=True)

    alert_manager = st.session_state.alert_manager
    log_manager = st.session_state.log_manager

    tab_alerts, tab_maintenance, tab_history, tab_import = st.tabs([
        "▲  Alertes",
        "⚙  Actions Maintenance",
        "◷  Timeline",
        "⊕  Import Données"
    ])

    with tab_alerts:
        st.markdown("""
        <div class="section-header" style="margin-top:12px;">
            <span class="section-header-text">HISTORIQUE ALERTES</span>
        </div>
        """, unsafe_allow_html=True)

        alerts_df = alert_manager.get_alerts_dataframe()

        if not alerts_df.empty:
            col1, col2 = st.columns([2, 2])
            with col1:
                severity_filter = st.multiselect(
                    "Sévérité", options=['INFO', 'WARNING', 'CRITICAL'],
                    default=['INFO', 'WARNING', 'CRITICAL'])
            with col2:
                machine_filter = st.multiselect(
                    "Machine", options=sorted(alerts_df['machine_id'].unique()),
                    default=sorted(alerts_df['machine_id'].unique()))

            filtered_alerts = alerts_df[
                (alerts_df['severity'].isin(severity_filter)) &
                (alerts_df['machine_id'].isin(machine_filter))
            ]
            st.dataframe(filtered_alerts[[
                'timestamp', 'machine_id', 'severity', 'type', 'message'
            ]].sort_values('timestamp', ascending=False), use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Alertes Critiques",
                          len(filtered_alerts[filtered_alerts['severity'] == 'CRITICAL']))
            with col2:
                st.metric("Avertissements",
                          len(filtered_alerts[filtered_alerts['severity'] == 'WARNING']))
            with col3:
                st.metric("Alertes Actives", len(alert_manager.get_active_alerts()))
        else:
            st.info("Aucune alerte enregistrée")

    with tab_maintenance:
        st.markdown("""
        <div class="section-header" style="margin-top:12px;">
            <span class="section-header-text">ACTIONS DE MAINTENANCE</span>
        </div>
        """, unsafe_allow_html=True)

        logs_df = log_manager.get_logs_dataframe()

        if not logs_df.empty:
            col1, col2 = st.columns([2, 2])
            with col1:
                action_filter = st.multiselect(
                    "Type d'action", options=sorted(logs_df['action_type'].unique()),
                    default=sorted(logs_df['action_type'].unique()))
            with col2:
                machine_filter = st.multiselect(
                    "Machine", options=sorted(logs_df['machine_id'].unique()),
                    default=sorted(logs_df['machine_id'].unique()),
                    key='action_machine_filter')

            filtered_logs = logs_df[
                (logs_df['action_type'].isin(action_filter)) &
                (logs_df['machine_id'].isin(machine_filter))
            ]
            st.dataframe(filtered_logs[[
                'timestamp', 'machine_id', 'action_type', 'status', 'priority', 'description'
            ]].sort_values('timestamp', ascending=False), use_container_width=True)

        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("""
        <div class="section-header">
            <span class="section-header-text">ENREGISTRER UNE ACTION</span>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            machine_id = st.selectbox("Machine", options=get_machine_ids(), key='action_machine')
        with col2:
            action_type = st.selectbox("Type d'action",
                options=['INSPECTION', 'REPAIR', 'REPLACEMENT', 'PREVENTIVE'])
        with col3:
            priority = st.selectbox("Priorité", options=['normal', 'high', 'critical'])

        description = st.text_area("Description de l'intervention")
        if st.button("▶ Enregistrer"):
            log_manager.log_maintenance_action(
                machine_id, action_type, description,
                status='completed', priority=priority)
            st.success("Action enregistrée.")
            st.rerun()

        if not logs_df.empty:
            pass
        else:
            st.info("Aucune action enregistrée")

    with tab_history:
        st.markdown("""
        <div class="section-header" style="margin-top:12px;">
            <span class="section-header-text">TIMELINE DES ÉVÉNEMENTS</span>
        </div>
        """, unsafe_allow_html=True)

        alerts_df = alert_manager.get_alerts_dataframe()
        if not alerts_df.empty:
            fig = Visualization.plot_alerts_timeline(alerts_df)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucune alerte pour afficher la timeline")

    with tab_import:
        st.markdown("""
        <div class="section-header" style="margin-top:12px;">
            <span class="section-header-text">IMPORT DE NOUVELLES DONNÉES</span>
            <span class="section-badge">INGESTION</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="background:#161B22;border:1px solid #21262D;border-radius:8px;
             padding:16px 20px;margin-bottom:18px;font-size:0.88em;color:#8B949E;">
        Importez un fichier <b style="color:#C9D1D9;">raw_sensor_data.csv</b>
        ou <b style="color:#C9D1D9;">features_data.csv</b> pour enrichir le dataset
        existant. Les modèles seront automatiquement ré-entraînés après fusion.
        <br/><br/>
        <b style="color:#F97316;">Format requis (raw_sensor_data)</b> :
        machine_id, cycle, timestamp, température, vibration_x, vibration_y, vibration_z, pression, courant<br/>
        <b style="color:#F97316;">Format requis (features_data)</b> :
        machine_id, cycle, RMS, Kurtosis, Peak_to_Peak, Skewness, Energy, Mean, Std, RUL, temperature, pressure, current
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b = st.columns(2)
        with col_a:
            raw_file = st.file_uploader(
                "📂 raw_sensor_data.csv",
                type=['csv'],
                key='import_raw',
                help="Données brutes capteurs — colonnes: machine_id, cycle, timestamp, température, vibration_x/y/z, pression, courant"
            )
        with col_b:
            feat_file = st.file_uploader(
                "📂 features_data.csv",
                type=['csv'],
                key='import_feat',
                help="Features extraites — colonnes: machine_id, cycle, RMS, Kurtosis, Peak_to_Peak, Skewness, Energy, Mean, Std, RUL, temperature, pressure, current"
            )

        RAW_REQUIRED  = {'machine_id', 'cycle', 'température', 'vibration_x', 'vibration_y', 'vibration_z', 'pression', 'courant'}
        FEAT_REQUIRED = {'machine_id', 'cycle', 'RMS', 'Kurtosis', 'Peak_to_Peak', 'Skewness', 'Energy', 'Mean', 'Std', 'RUL'}

        raw_ok  = feat_ok  = False
        new_raw = new_feat = None

        if raw_file is not None:
            try:
                new_raw = pd.read_csv(raw_file, encoding='utf-8')
                missing = RAW_REQUIRED - set(new_raw.columns)
                if missing:
                    st.error(f"Colonnes manquantes dans raw_sensor_data : {missing}")
                else:
                    if 'timestamp' in new_raw.columns:
                        new_raw['timestamp'] = pd.to_datetime(new_raw['timestamp'], errors='coerce')
                    raw_ok = True
                    st.success(f"raw_sensor_data.csv chargé — {len(new_raw):,} lignes · {new_raw['machine_id'].nunique()} machines")
            except Exception as e:
                st.error(f"Erreur lecture raw : {e}")

        if feat_file is not None:
            try:
                new_feat = pd.read_csv(feat_file, encoding='utf-8')
                missing = FEAT_REQUIRED - set(new_feat.columns)
                if missing:
                    st.error(f"Colonnes manquantes dans features_data : {missing}")
                else:
                    feat_ok = True
                    st.success(f"features_data.csv chargé — {len(new_feat):,} lignes")
            except Exception as e:
                st.error(f"Erreur lecture features : {e}")

        st.markdown("<hr/>", unsafe_allow_html=True)

        # Quick stats of current dataset
        col1, col2, col3 = st.columns(3)
        cur_raw  = st.session_state.raw_data
        cur_feat = st.session_state.features_data
        with col1:
            st.metric("Machines (actuel)",  cur_raw['machine_id'].nunique())
        with col2:
            st.metric("Cycles bruts (actuel)", f"{len(cur_raw):,}")
        with col3:
            st.metric("Features (actuel)",  f"{len(cur_feat):,}")

        if raw_ok and feat_ok:
            if st.button("⚡ Fusionner & Ré-entraîner", type="primary"):
                with st.spinner("Fusion des données et ré-entraînement des modèles…"):
                    try:
                        _append_and_retrain(new_raw, new_feat)
                        st.success("✅ Données intégrées et modèles ré-entraînés avec succès !")
                        st.balloons()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erreur lors de l'ingestion : {e}")
        elif raw_ok or feat_ok:
            st.warning("Veuillez charger **les deux** fichiers (raw + features) pour lancer la fusion.")
        else:
            st.info("Importez vos fichiers CSV ci-dessus pour enrichir le dataset de l'AXIOM.")


# ============================================================================
# PAGE: TRAINING LAB — SÉLECTION ET ENTRAÎNEMENT DES MODÈLES
# ============================================================================
def page_training_lab():
    """Training Lab — sélection interactive et entraînement des modèles IA"""
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">TRAINING LAB</span>
        <span class="section-badge">SÉLECTION & ENTRAÎNEMENT</span>
    </div>
    """, unsafe_allow_html=True)

    # Info box
    st.markdown("""
    <div style="background:#0D1117;border:1px solid #21262D;border-radius:8px;
         padding:16px 20px;margin-bottom:18px;font-size:0.88em;color:#8B949E;">
    Sélectionnez un ou plusieurs algorithmes, configurez les hyperparamètres,
    puis lancez l'entraînement individuel ou global. Les résultats sont disponibles
    immédiatement dans <b style="color:#C9D1D9;">Model Arena</b>.
    </div>
    """, unsafe_allow_html=True)

    features_data = st.session_state.features_data
    predictor     = st.session_state.predictor

    # ── Modèle catalog ─────────────────────────────────────────────────────
    MODEL_CATALOG = {
        'huber_regressor': {
            'label': 'Huber Regressor',
            'icon': '◈',
            'desc': 'Baseline linéaire robuste aux outliers — rapide, interprétable.',
            'train_fn': 'train_huber_regressor',
        },
        'decision_tree': {
            'label': 'Decision Tree',
            'icon': '◈',
            'desc': 'Segmentation par règles logiques — très lisible.',
            'train_fn': 'train_decision_tree',
        },
        'mlp': {
            'label': 'MLP Regression',
            'icon': '◈',
            'desc': 'Réseau de neurones multicouche (128-64-32) — flexible.',
            'train_fn': 'train_mlp',
        },
        'random_forest': {
            'label': 'Random Forest',
            'icon': '◈',
            'desc': 'Ensemble 200 arbres — robuste, haute performance.',
            'train_fn': 'train_random_forest',
        },
        'xgboost': {
            'label': 'XGBoost',
            'icon': '◈',
            'desc': 'Boosting extrême 300 estimateurs — champion RUL.',
            'train_fn': 'train_xgboost',
        },
    }

    # ── Dataset info ────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Machines", features_data['machine_id'].nunique())
    with col2:
        st.metric("Échantillons features", f"{len(features_data):,}")
    with col3:
        trained_count = len(predictor.models)
        st.metric("Modèles entraînés", f"{trained_count} / {len(MODEL_CATALOG)}")

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ── Selection grid ──────────────────────────────────────────────────────
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">SÉLECTION DES ALGORITHMES</span>
    </div>
    """, unsafe_allow_html=True)

    # "Select All" toggle
    select_all = st.checkbox("⚡ Sélectionner tous les algorithmes", value=False,
                             key='train_select_all')

    selected_models = []
    cols = st.columns(len(MODEL_CATALOG))
    for col, (key, info) in zip(cols, MODEL_CATALOG.items()):
        with col:
            already_trained = key in predictor.models
            label_suffix = " ✓" if already_trained else ""
            checked = st.checkbox(
                f"**{info['label']}**{label_suffix}",
                value=select_all or already_trained,
                key=f"train_chk_{key}",
                help=info['desc']
            )
            if checked:
                selected_models.append(key)
            status_color = "#10B981" if already_trained else "#6E7681"
            status_text  = "Entraîné" if already_trained else "Non entraîné"
            st.markdown(
                f"<div style='font-size:0.75em;color:{status_color};"
                f"font-family:Share Tech Mono,monospace;margin-top:4px;'>"
                f"● {status_text}</div>",
                unsafe_allow_html=True
            )
            if already_trained and key in predictor.results:
                r = predictor.results[key]
                st.markdown(
                    f"<div style='font-size:0.73em;color:#8B949E;margin-top:2px;'>"
                    f"MAE {r['MAE_test']:.1f} · R² {r['R2_test']:.3f}</div>",
                    unsafe_allow_html=True
                )

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ── Training options ────────────────────────────────────────────────────
    st.markdown("""
    <div class="section-header">
        <span class="section-header-text">OPTIONS D'ENTRAÎNEMENT</span>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        test_size = st.slider("Split validation (%)", min_value=10, max_value=40,
                              value=20, step=5, key='train_split') / 100
    with c2:
        random_state = st.number_input("Random seed", min_value=0, max_value=9999,
                                       value=42, step=1, key='train_seed')

    st.markdown("<hr/>", unsafe_allow_html=True)

    # ── Launch buttons ──────────────────────────────────────────────────────
    btn_col1, btn_col2, btn_col3 = st.columns([2, 2, 1])
    with btn_col1:
        launch_selected = st.button(
            f"▶ Entraîner sélection ({len(selected_models)} modèle{'s' if len(selected_models)!=1 else ''})",
            type="primary",
            use_container_width=True,
            disabled=len(selected_models) == 0,
            key='btn_train_selected'
        )
    with btn_col2:
        launch_all = st.button(
            "⚡ Entraîner TOUS (5 modèles)",
            use_container_width=True,
            key='btn_train_all'
        )
    with btn_col3:
        reset_btn = st.button("↺ Réinitialiser", use_container_width=True, key='btn_reset_models')

    if reset_btn:
        predictor.models  = {}
        predictor.results = {}
        st.session_state.predictor = predictor
        st.success("Modèles réinitialisés.")
        st.rerun()

    def _run_training(model_keys):
        """Entraîne les modèles indiqués et met à jour la session."""
        new_predictor = RULPredictor(test_size=test_size, random_state=int(random_state))
        # Preserve already-trained models not being re-trained
        new_predictor.models  = dict(predictor.models)
        new_predictor.results = dict(predictor.results)
        # Prepare data
        new_predictor.prepare_data(features_data)

        progress = st.progress(0)
        log_area = st.empty()
        log_lines = []
        n = len(model_keys)

        for idx, key in enumerate(model_keys):
            info = MODEL_CATALOG[key]
            log_lines.append(f"⚙ Entraînement: **{info['label']}** …")
            log_area.markdown("\n\n".join(log_lines))
            getattr(new_predictor, info['train_fn'])()
            r = new_predictor.results[key]
            log_lines[-1] = (
                f"✅ **{info['label']}** — "
                f"MAE {r['MAE_test']:.2f} · RMSE {r['RMSE_test']:.2f} · R² {r['R2_test']:.4f}"
            )
            log_area.markdown("\n\n".join(log_lines))
            progress.progress((idx + 1) / n)

        new_predictor.save_models()
        st.session_state.predictor = new_predictor
        load_all_data.clear()
        return new_predictor

    if launch_selected and selected_models:
        with st.spinner("Entraînement en cours…"):
            _run_training(selected_models)
        st.success(f"✅ {len(selected_models)} modèle(s) entraîné(s) avec succès !")
        st.balloons()
        st.rerun()

    if launch_all:
        with st.spinner("Entraînement de tous les modèles…"):
            _run_training(list(MODEL_CATALOG.keys()))
        st.success("✅ Tous les modèles ont été entraînés !")
        st.balloons()
        st.rerun()

    # ── Results preview ─────────────────────────────────────────────────────
    if predictor.results:
        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("""
        <div class="section-header">
            <span class="section-header-text">RÉSULTATS ACTUELS</span>
        </div>
        """, unsafe_allow_html=True)
        results_df = predictor.get_results_df()
        st.dataframe(
            results_df.style.format({
                'MAE_train': '{:.2f}', 'MAE_test': '{:.2f}',
                'RMSE_train': '{:.2f}', 'RMSE_test': '{:.2f}',
                'R2_train': '{:.4f}', 'R2_test': '{:.4f}'
            }).highlight_min(subset=['MAE_test'], color='rgba(16,185,129,0.25)')
              .highlight_max(subset=['R2_test'],  color='rgba(249,115,22,0.18)'),
            use_container_width=True
        )
        best = results_df.loc[results_df['MAE_test'].idxmin(), 'Model']
        st.markdown(f"""
        <div style="background:rgba(249,115,22,0.08);border:1px solid rgba(249,115,22,0.3);
        border-left:3px solid #F97316;border-radius:6px;padding:14px 18px;margin-top:12px;">
        <span style="font-family:'Share Tech Mono',monospace;color:#F97316;
        font-size:0.88em;letter-spacing:2px;">▶ MEILLEUR MODÈLE ACTUEL : {best.upper().replace('_',' ')}</span>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# NAVIGATION PRINCIPALE
# ============================================================================
def main():
    """Point d'entrée — navigation AXIOM"""

    with st.sidebar:
        brand = get_active_brand()

        # Logo + brand
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:12px;padding:8px 0 16px 0;">
            <div style="width:36px;height:36px;background:#F97316;
            clip-path:polygon(50% 0%,93% 25%,93% 75%,50% 100%,7% 75%,7% 25%);
            display:flex;align-items:center;justify-content:center;
            font-family:'Share Tech Mono',monospace;font-size:14px;font-weight:700;color:#080C14;">
            ⬡</div>
            <div>
                <div style="font-family:'Share Tech Mono',monospace;font-size:1.1em;
                font-weight:700;color:#F97316;letter-spacing:3px;">{brand['commercial_name']}</div>
                <div style="font-size:0.7em;color:#6E7681;letter-spacing:1px;">
                {brand['client']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<hr/>", unsafe_allow_html=True)

        # Project selector
        selected_project = st.selectbox(
            "Profil actif",
            options=list(PROJECT_BRANDS.keys()),
            index=list(PROJECT_BRANDS.keys()).index(st.session_state.selected_project),
        )
        if selected_project != st.session_state.selected_project:
            st.session_state.selected_project = selected_project
            st.rerun()

        st.markdown("<hr/>", unsafe_allow_html=True)

        # Navigation
        NAV_ITEMS = [
            ("⬡", "Dashboard",        "Vue opérationnelle"),
            ("~", "Signal Lab",       "Capteurs & FFT"),
            ("◈", "Model Arena",      "Benchmark IA"),
            ("⚙", "Training Lab",    "Sélection & Entraînement"),
            ("▶", "Prognosis Engine", "DVR & Health"),
            ("◉", "Command Center",   "KPI Management"),
            ("▲", "Fault Diagnostics","Défauts méc."),
            ("◎", "AI Oracle",        "Assistant IA"),
            ("≡", "Event Log",        "Logs & Actions"),
        ]

        if 'page' not in st.session_state:
            st.session_state.page = "Dashboard"

        for icon, name, desc in NAV_ITEMS:
            active = st.session_state.page == name
            bg = "rgba(249,115,22,0.12)" if active else "transparent"
            border = "rgba(249,115,22,0.3)" if active else "transparent"
            color = "#F97316" if active else "#8B949E"
            if st.button(
                f"{icon}  {name}",
                key=f"nav_{name}",
                use_container_width=True,
                help=desc
            ):
                st.session_state.page = name
                st.rerun()

        st.markdown("<hr/>", unsafe_allow_html=True)

        # Fleet quick summary
        st.markdown("""
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.72em;
        color:#8B949E;letter-spacing:1.5px;margin-bottom:8px;">STATUT FLOTTE</div>
        """, unsafe_allow_html=True)
        try:
            df_s = compute_fleet_status()
            for _, row in df_s.iterrows():
                h = row['Health Index']
                bar_color = "#10B981" if h > 70 else ("#FBBF24" if h > 40 else "#EF4444")
                st.markdown(f"""
                <div class="fleet-bar-wrap">
                    <span style="min-width:60px;">M-{int(row['Machine_ID']):02d}</span>
                    <div class="fleet-bar-bg">
                        <div class="fleet-bar-fill" style="width:{h:.0f}%;background:{bar_color};"></div>
                    </div>
                    <span style="min-width:36px;text-align:right;">{h:.0f}%</span>
                </div>
                """, unsafe_allow_html=True)
        except Exception:
            st.caption("Données en cours de chargement…")

        st.markdown("<hr/>", unsafe_allow_html=True)

        # About
        with st.expander("ℹ À propos"):
            members_html = "".join(f"{m}<br/>" for m in TEAM_INFO['members'])
            st.markdown(f"""
            <div style="font-size:0.82em;color:#8B949E;line-height:1.8;">
            <b style="color:#C9D1D9;">{TEAM_INFO['university']}</b><br/>
            {TEAM_INFO['year']}<br/>
            Pr. {TEAM_INFO['professor']}<br/>
            <hr style="margin:8px 0;"/>
            {members_html}
            <hr style="margin:8px 0;"/>
            {TEAM_INFO['date']}
            </div>
            """, unsafe_allow_html=True)

    # Page routing
    page = st.session_state.get('page', 'Dashboard')

    if page == "Dashboard":
        page_home()
    elif page == "Signal Lab":
        page_monitoring()
    elif page == "Model Arena":
        page_ia_lab()
    elif page == "Training Lab":
        page_training_lab()
    elif page == "Prognosis Engine":
        page_rul_prognosis()
    elif page == "Command Center":
        page_kpi_presentation()
    elif page == "Fault Diagnostics":
        page_defects()
    elif page == "AI Oracle":
        page_ai_assistant()
    elif page == "Event Log":
        page_logs_maintenance()


if __name__ == "__main__":
    main()
