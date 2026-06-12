"""
Script de test pour vérifier le bon fonctionnement du système
"""

import sys
from pathlib import Path

def test_imports():
    """Vérifie que tous les imports fonctionnent"""
    print(" Test 1: Vérification des imports...")
    try:
        import streamlit
        import pandas
        import numpy
        import sklearn
        import xgboost
        import plotly
        print("    Tous les imports réussissent\n")
        return True
    except ImportError as e:
        print(f"    Erreur d'import: {e}\n")
        return False

def test_data_generation():
    """Teste la génération de données"""
    print(" Test 2: Génération de données...")
    try:
        sys.path.append(str(Path(__file__).parent))
        from src.data_generator import DataGenerator
        
        gen = DataGenerator(num_machines=2, cycles_per_machine=100)
        raw, features = gen.generate_full_dataset()
        
        assert len(raw) > 0, "Raw data vide"
        assert len(features) > 0, "Features vide"
        assert raw.shape[1] == 9, "Mauvais nombre de colonnes raw"
        assert features.shape[1] == 13, "Mauvais nombre de colonnes features"
        
        print(f"    Raw data: {len(raw)} enregistrements")
        print(f"    Features: {len(features)} enregistrements\n")
        return raw, features
    except Exception as e:
        print(f"    Erreur: {e}\n")
        return None, None

def test_models(features):
    """Teste l'entraînement des modèles"""
    print(" Test 3: Entraînement des modèles...")
    try:
        from src.ml_models import RULPredictor, DiagnosticClassifier
        
        predictor = RULPredictor()
        results = predictor.train_all_models(features)
        
        assert len(predictor.models) == 5, f"Manquent modèles: {len(predictor.models)}"
        assert len(results) == 5, f"Manquent résultats: {len(results)}"
        
        # Vérifier les métriques
        for model_name, metrics in results.items():
            assert 'MAE_test' in metrics, f"MAE manquant pour {model_name}"
            assert 0 < metrics['MAE_test'] < 100, f"MAE anormal: {metrics['MAE_test']}"
        
        print(f"    {len(predictor.models)} modèles entraînés")
        print(f"    Résultats:\n")
        print(predictor.get_results_df())
        
        best_model, _ = predictor.get_best_model()
        print(f"\n    Meilleur modèle: {best_model}\n")
        return predictor
        
    except Exception as e:
        print(f"    Erreur: {e}\n")
        import traceback
        traceback.print_exc()
        return None

def test_alerts_and_logs():
    """Teste le système d'alertes et logs"""
    print(" Test 4: Système d'alertes et logs...")
    try:
        from src.alerts_manager import AlertManager, MaintenanceLogger, PrescriptionEngine
        
        alert_mgr = AlertManager()
        log_mgr = MaintenanceLogger()
        
        # Créer une alerte
        alert_mgr.create_alert(1, 'TEST', 'INFO', 'Test alerte')
        assert len(alert_mgr.alert_history) > 0, "Alerte non créée"
        
        # Créer un log
        log_mgr.log_maintenance_action(1, 'INSPECTION', 'Test inspection')
        assert len(log_mgr.log_history) > 0, "Log non créé"
        
        # Tester prescription
        rec = PrescriptionEngine.get_maintenance_recommendation(50, 45, 55)
        assert 'recommendation' in rec, "Recommendation manquante"
        
        print(f"    Alerte system OK")
        print(f"    Log system OK")  
        print(f"    Prescription engine OK\n")
        return True
        
    except Exception as e:
        print(f"    Erreur: {e}\n")
        return False

def test_visualizations():
    """Teste les visualisations"""
    print(" Test 5: Visualisations...")
    try:
        import pandas as pd
        from src.visualization import Visualization
        
        # Test Health Index gauge
        fig = Visualization.plot_health_index_gauge(75, machine_id=1)
        assert fig is not None, "Gauge None"
        
        # Test RUL countdown
        fig = Visualization.plot_rul_countdown(120, machine_id=1)
        assert fig is not None, "Countdown None"
        
        # Test model comparison
        results_df = pd.DataFrame({
            'Model': ['huber', 'tree', 'mlp', 'forest', 'xgboost'],
            'MAE_test': [45, 35, 28, 25, 20],
            'RMSE_test': [60, 48, 42, 38, 35],
            'R2_test': [0.71, 0.82, 0.87, 0.89, 0.92]
        })
        fig = Visualization.plot_model_comparison(results_df)
        assert fig is not None, "Comparison None"
        
        print(f"    Gauge visualization OK")
        print(f"    Countdown visualization OK")
        print(f"    Model comparison visualization OK\n")
        return True
        
    except Exception as e:
        print(f"    Erreur: {e}\n")
        return False

def run_all_tests():
    """Exécute tous les tests"""
    print("=" * 70)
    print(" SUITE DE TESTS - PLATEFORME MAINTENANCE PRÉDICTIVE")
    print("=" * 70)
    print()
    
    results = []
    
    # Test 1: Imports
    results.append(("Imports", test_imports()))
    
    # Test 2: Data Generation
    raw, features = test_data_generation()
    results.append(("Data Generation", raw is not None))
    
    # Test 3: Models
    if features is not None:
        predictor = test_models(features)
        results.append(("ML Models", predictor is not None))
    else:
        results.append(("ML Models", False))
    
    # Test 4: Alerts & Logs
    results.append(("Alerts & Logs", test_alerts_and_logs()))
    
    # Test 5: Visualizations
    results.append(("Visualizations", test_visualizations()))
    
    # Résumé
    print("=" * 70)
    print(" RÉSUMÉ DES TESTS")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = " PASS" if result else " FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("=" * 70)
    print(f"Score: {passed}/{total} ({100*passed//total}%)")
    print("=" * 70)
    
    if passed == total:
        print("\n TOUS LES TESTS RÉUSSISSENT!")
        print(" L'application est prête au déploiement.\n")
        return True
    else:
        print(f"\n {total - passed} test(s) échoué(s)")
        print(" Veuillez corriger les erreurs avant le déploiement.\n")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
