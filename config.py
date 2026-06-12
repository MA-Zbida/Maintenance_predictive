"""
Configuration centrale pour la plateforme de maintenance prédictive
"""
import os
from pathlib import Path

# Répertoires
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"

# Créer les répertoires s'ils n'existent pas
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Configuration des données
SENSOR_COLUMNS = ['température', 'vibration_x', 'vibration_y', 'vibration_z', 'pression', 'courant']
FEATURE_COLUMNS = ['RMS', 'Kurtosis', 'Peak_to_Peak', 'Skewness', 'Energy', 'Mean', 'Std']
TARGET_COLUMN = 'RUL'

# Configuration des modèles
MODELS_CONFIG = {
    'huber_regressor': {
        'name': 'Huber Regressor',
        'type': 'baseline',
        'description': 'Modèle linéaire robuste aux outliers'
    },
    'decision_tree': {
        'name': 'Decision Tree Regressor',
        'type': 'tree',
        'description': 'Arbre de décision pour segmentation logique'
    },
    'mlp': {
        'name': 'MLP Regression',
        'type': 'neural',
        'description': 'Réseau de neurones multicouche'
    },
    'random_forest': {
        'name': 'Random Forest Regression',
        'type': 'ensemble',
        'description': 'Ensemble d\'arbres pour performance robuste'
    },
    'xgboost': {
        'name': 'XGBoost',
        'type': 'ensemble',
        'description': 'Boosting extrême - modèle le plus performant'
    }
}

# Configuration du dashboard
STREAMLIT_CONFIG = {
    'page_icon': '',
    'layout': 'wide',
    'theme': {
        'primaryColor': '#00A3FF',
        'backgroundColor': '#F5F7FA',
        'secondaryBackgroundColor': '#FFFFFF',
        'textColor': '#1F2937'
    }
}

# Seuils d'alerte
ALERT_THRESHOLDS = {
    'health_index_warning': 70,  # % - Avertissement
    'health_index_critical': 40,  # % - Critique
    'vibration_threshold': 5.0,  # mm/s
    'temperature_max': 80,  # °C
    'pressure_max': 10,  # Bar
}

# Configuration de l'équipe
TEAM_INFO = {
    'university': 'ENSAM Meknes',
    'year': '4ème Année IA',
    'professor': 'ZAKI Smail',
    'date': '14-04-2026',
    'members': [
        'Zbida Mohamed Amine'
    ]
}

# Nom commercial personnalisé par projet/client
PROJECT_BRANDS = {
    'Projet ENSAM Demo': {
        'commercial_name': 'AXIOM',
        'client': 'ENSAM Meknès',
        'sector': 'Industrie 4.0 — Maintenance Intelligente'
    },
    'Projet Roulements': {
        'commercial_name': 'ROTEX·AI',
        'client': 'Atelier Mécanique',
        'sector': 'Machines tournantes'
    },
    'Projet Compresseurs': {
        'commercial_name': 'PRESIX·PREDICT',
        'client': 'Site Utilités',
        'sector': 'Compresseurs et pompes'
    }
}

DEFAULT_PROJECT_NAME = 'Projet ENSAM Demo'

# Parametres pour le format mobile APK (companion app)
MOBILE_APP_CONFIG = {
    'app_name': f"{PROJECT_BRANDS[DEFAULT_PROJECT_NAME]['commercial_name']} Mobile",
    'package_id': 'com.ensam.maintenomobile',
    'default_streamlit_url': 'http://10.0.2.2:8501'
}

# Paramètres de simulation
SIMULATION_CONFIG = {
    'num_machines': 5,
    'cycles_per_machine': 300,
    'sensors_sampling_rate': 50,  # Hz
    'recording_interval': 60,  # secondes
}

# Performance targets
PERFORMANCE_TARGETS = {
    'accuracy': 0.90,
    'rmse': 50,  # cycles
    'mae': 30,  # cycles
}
