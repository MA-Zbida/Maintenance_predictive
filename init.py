"""
Script d'initialisation de la plateforme
Génère les données, entraîne les modèles et lance l'application
"""

import sys
import subprocess
from pathlib import Path

def init_project():
    """Initialise le projet complet"""
    print("=" * 70)
    print(" Initialisation de la Plateforme de Maintenance Prédictive")
    print("=" * 70)
    
    # Vérifier les répertoires
    print("\n Vérification des répertoires...")
    dirs = ['data', 'models', 'logs', 'src']
    for dir_name in dirs:
        dir_path = Path(dir_name)
        dir_path.mkdir(exist_ok=True)
        print(f"    {dir_name}/")
    
    # Vérifier les dépendances
    print("\n Vérification des dépendances...")
    try:
        import streamlit
        import pandas
        import sklearn
        import xgboost
        import plotly
        print("    Toutes les dépendances sont installées")
    except ImportError as e:
        print(f"    Erreur: {e}")
        print("   → Installez avec: pip install -r requirements.txt")
        return False
    
    # Générer les données
    print("\n Génération des données simulées...")
    try:
        sys.path.append(str(Path(__file__).parent))
        from src.data_generator import generate_and_save_data
        
        raw_data, features_data = generate_and_save_data(num_machines=5, cycles_per_machine=300)
        print("    Données générées avec succès")
        print(f"     - Raw: {len(raw_data)} enregistrements")
        print(f"     - Features: {len(features_data)} enregistrements")
    except Exception as e:
        print(f"    Erreur: {e}")
        return False
    
    # Entraîner les modèles
    print("\n Entraînement des 5 modèles ML/DL...")
    try:
        from src.ml_models import RULPredictor, DiagnosticClassifier
        
        predictor = RULPredictor()
        predictor.train_all_models(features_data)
        predictor.save_models()
        
        print("\n RÉSULTATS DE PERFORMANCE:")
        print(predictor.get_results_df())
        
        best_model, _ = predictor.get_best_model()
        print(f"\n Meilleur modèle: {best_model}")
        
        # Entraîner le classifieur
        print("\n Entraînement du classifieur de diagnostic...")
        diag = DiagnosticClassifier()
        diag.train_health_classifier(features_data)
        
    except Exception as e:
        print(f"    Erreur: {e}")
        return False
    
    print("\n" + "=" * 70)
    print(" INITIALISATION COMPLÊTE!")
    print("=" * 70)
    print("\n Prochaines étapes:")
    print("   1. Lancez l'application: streamlit run app.py")
    print("   2. Ouvrez http://localhost:8501 dans votre navigateur")
    print("   3. Explorez les 5 pages du dashboard!")
    print("\n" + "=" * 70)
    
    return True


if __name__ == "__main__":
    success = init_project()
    
    if success:
        # Optionnel: Lancer l'app automatiquement
        launch_app = input("\n Lancer l'application maintenant? (y/n): ").lower()
        if launch_app == 'y':
            print("\n Lancement de Streamlit...\n")
            subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    else:
        sys.exit(1)
