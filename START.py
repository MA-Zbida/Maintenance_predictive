#!/usr/bin/env python3
"""
DÉMARRAGE - Start.py
Lance l'application de maintenance prédictive en une ligne!
"""

import subprocess
import sys
from pathlib import Path

def main():
    print("=" * 80)
    print(" PLATEFORME DE MAINTENANCE PRÉDICTIVE PAR L'IA")
    print("=" * 80)
    print()
    print(" Équipe:")
    print("   • MA Bilal")
    print("   • Faten Saif Eddine")
    print("   • Naoufal ElKhamkhoumi")
    print()
    print(" ENSAM Meknes - 4ème Année IA")
    print("=" * 80)
    print()
    
    # Vérifier si streamlit est installé
    try:
        import streamlit
        print(" Streamlit détecté")
    except ImportError:
        print(" Streamlit non trouvé!")
        print("\n  Installation des dépendances requise:")
        print("    pip install -r requirements.txt")
        return False
    
    # Vérifier si les données existent déjà
    data_path = Path(__file__).parent / "data" / "features_data.csv"
    models_path = Path(__file__).parent / "models" / "xgboost.pkl"
    
    if not data_path.exists() or not models_path.exists():
        print(" Initialisation du système (première utilisation)...")
        print()
        
        # Lancer init.py
        try:
            subprocess.run([sys.executable, "init.py"], check=True)
        except subprocess.CalledProcessError:
            print(" Initialisation échouée!")
            return False
    else:
        print(" Données et modèles détectés")
        print(" Configuration trouvée")
    
    print()
    print("=" * 80)
    print(" Lancement de Streamlit...")
    print("=" * 80)
    print()
    print("L'application s'ouvrira sur: http://localhost:8501")
    print()
    
    # Lancer Streamlit
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n\n Application arrêtée par l'utilisateur")
        return True
    except Exception as e:
        print(f"\n Erreur lors du lancement: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
