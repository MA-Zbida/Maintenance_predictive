#!/usr/bin/env python3
"""
CHECKLIST DE VÉRIFICATION - Plateforme Maintenance Prédictive
Vérifiez que tout est prêt avant de lancer!
"""

import os
import sys
from pathlib import Path

def check_project():
    """Vérification complète du projet"""
    
    print("=" * 80)
    print(" CHECKLIST DE VÉRIFICATION - PLATEFORME MAINTENANCE PRÉDICTIVE")
    print("=" * 80)
    print()
    
    base_path = Path(__file__).parent
    checks_passed = 0
    checks_failed = 0
    
    # ============ FICHIERS ESSENTIELS ============
    print(" 1. FICHIERS ESSENTIELS")
    print("─" * 80)
    
    essential_files = [
        "app.py",
        "config.py",
        "requirements.txt",
        "README.md",
        "init.py",
        "test_system.py",
        ".gitignore",
        "QUICK_START.py",
        "RAPPORT_TECHNIQUE.py",
        "SYNTHESE_FINALE.py",
    ]
    
    for file in essential_files:
        filepath = base_path / file
        if filepath.exists():
            size_kb = filepath.stat().st_size / 1024
            print(f"   {file:<30} ({size_kb:.1f} KB)")
            checks_passed += 1
        else:
            print(f"   {file:<30} (MANQUANT)")
            checks_failed += 1
    
    # ============ MODULES SOURCE ============
    print("\n 2. MODULES SOURCE (src/)")
    print("─" * 80)
    
    src_files = [
        "src/__init__.py",
        "src/data_generator.py",
        "src/ml_models.py",
        "src/alerts_manager.py",
        "src/visualization.py",
    ]
    
    for file in src_files:
        filepath = base_path / file
        if filepath.exists():
            size_kb = filepath.stat().st_size / 1024
            print(f"   {file:<30} ({size_kb:.1f} KB)")
            checks_passed += 1
        else:
            print(f"   {file:<30} (MANQUANT)")
            checks_failed += 1
    
    # ============ RÉPERTOIRES ============
    print("\n 3. RÉPERTOIRES (Créés au runtime)")
    print("─" * 80)
    
    dirs = ["data", "models", "logs", ".streamlit"]
    
    for dir_name in dirs:
        dirpath = base_path / dir_name
        if dirpath.exists():
            print(f"   {dir_name:<30} (Prêt)")
            checks_passed += 1
        else:
            print(f"   {dir_name:<30} (Créé au démarrage)")
            checks_passed += 1  # On ne compte pas ça comme erreur
    
    # ============ CONFIGURATION ============
    print("\n  4. CONFIGURATION")
    print("─" * 80)
    
    config_file = base_path / ".streamlit" / "config.toml"
    if config_file.exists():
        print(f"   .streamlit/config.toml       (Configuré)")
        checks_passed += 1
    else:
        print(f"   .streamlit/config.toml       (À créer au démarrage)")
        checks_passed += 1
    
    # ============ DÉPENDANCES ============
    print("\n 5. DÉPENDANCES PYTHON")
    print("─" * 80)
    
    dependencies = [
        ("streamlit", "Web app framework"),
        ("pandas", "Data analysis"),
        ("numpy", "Numerical computing"),
        ("sklearn", "Machine learning"),
        ("xgboost", "Gradient boosting"),
        ("plotly", "Interactive plots"),
        ("scipy", "Scientific computing"),
        ("joblib", "Model serialization"),
    ]
    
    missing_deps = []
    
    for dep, desc in dependencies:
        try:
            __import__(dep.replace("-", "_"))
            print(f"   {dep:<20} ({desc})")
            checks_passed += 1
        except ImportError:
            print(f"   {dep:<20} (MANQUANT - À installer)")
            missing_deps.append(dep)
            checks_failed += 1
    
    # ============ RÉSUMÉ ============
    print("\n" + "=" * 80)
    print(" RÉSUMÉ")
    print("=" * 80)
    
    total_checks = checks_passed + checks_failed
    
    print(f"\n   Vérifications réussies: {checks_passed}/{total_checks}")
    print(f"   Vérifications échouées: {checks_failed}/{total_checks}")
    print(f"     Taux de complétude: {100*checks_passed//total_checks}%")
    
    # ============ RECOMMANDATIONS ============
    print("\n" + "=" * 80)
    print(" PROCHAINES ÉTAPES")
    print("=" * 80)
    
    if missing_deps:
        print(f"\n  Dépendances manquantes: {', '.join(missing_deps)}")
        print("    Exécutez: pip install -r requirements.txt")
    
    print("\n1⃣  INITIALISATION")
    print("    $ python init.py")
    
    print("\n2⃣  TESTS (optionnel)")
    print("    $ python test_system.py")
    
    print("\n3⃣  LANCEMENT")
    print("    $ streamlit run app.py")
    
    print("\n4⃣  ACCÈS")
    print("    → http://localhost:8501")
    
    print("\n" + "=" * 80)
    
    if checks_failed == 0 and len(missing_deps) == 0:
        print(" SYSTÈME PRÊT - Vous pouvez commencer!")
        print("=" * 80)
        return True
    elif missing_deps:
        print("  INSTALLATION REQUISE")
        print("=" * 80)
        print("\nExécutez:")
        print(f"    pip install -r requirements.txt")
        return False
    else:
        print("  ATTENTION - Certains éléments manquent")
        print("=" * 80)
        return False


if __name__ == "__main__":
    success = check_project()
    sys.exit(0 if success else 1)
