#!/usr/bin/env python3
"""
GUIDE DE DÉMARRAGE RAPIDE
Plateforme de Maintenance Prédictive par l'IA
"""

QUICK_START = """
╔════════════════════════════════════════════════════════════════════════╗
║                                                                        ║
║      PLATEFORME DE MAINTENANCE PRÉDICTIVE PAR L'IA                  ║
║                                                                        ║
║     ENSAM Meknes - 4ème Année IA                                      ║
║     Projet: Diagnostic, Pronostic & Prescription Intelligente         ║
║                                                                        ║
║     Équipe:                                                            ║
║     - MA Bilal                                                         ║
║     - Faten Saif Eddine                                               ║
║     - Naoufal ElKhamkhoumi                                            ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 ÉTAPE 1: CRÉER L'ENVIRONNEMENT + INSTALLER LES DÉPENDANCES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ouvrez un terminal et exécutez:

    python -m venv .venv

Windows (PowerShell):
    .\\.venv\\Scripts\\Activate.ps1

macOS/Linux:
    source .venv/bin/activate

    pip install -r requirements.txt

Les principales dépendances:
     Streamlit (interface web)
     Scikit-learn (ML)
     XGBoost (boosting)
     Plotly (visualisations interactives)
     Pandas & NumPy (data science)

Durée estimée: 3-5 minutes (première installation)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 ÉTAPE 2: INITIALISATION (Recommandé - Automatique)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTION A: Script automatique (Recommandé)

    python init.py

    → Génère les données simulées
    → Entraîne les 5 modèles
    → Lance l'application

Durée estimée: 30 secondes


OPTION B: Manuel (Détaillé)

    # 1. Générer les données
    python -c "from src.data_generator import generate_and_save_data; generate_and_save_data()"
    
    # 2. Entraîner les modèles
    python -c "from src.ml_models import RULPredictor; from src.data_generator import generate_and_save_data; _, features = generate_and_save_data(); p = RULPredictor(); p.train_all_models(features); p.save_models()"
    
    # 3. Lancer l'app
    streamlit run app.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ ÉTAPE 3: LANCER L'APPLICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Une fois l'initialisation complète:

    streamlit run app.py

 L'application s'ouvrira automatiquement sur:
    → http://localhost:8501

 Accès depuis autre machine (même réseau):
    → http://<IP_MACHINE>:8501

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 NAVIGATION DANS L'APPLICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

À gauche (SIDEBAR):
    → Menu pour naviguer entre les 5 pages
    → Informations de l'équipe
    → Statut du système

5 Pages du Dashboard:

PAGE 1 -  ACCUEIL (Vue Globale)
    ├─ État de santé de toutes les machines
    ├─ Affichage couleur:  Sain |  Dégradé |  Critique
    ├─ Alertes actives récentes
    └─ Tableau synthétique avec Health Index & RUL

PAGE 2 -  MONITORING SIGNAL
    ├─ Sélection de machine
    ├─ Données brutes capteurs (température, vibrations, pression)
    ├─ Indicateurs statistiques (RMS, Kurtosis, Peak-to-Peak)
    ├─ Spectre FFT (analyse fréquentielle)
    └─ Détection d'anomalies

PAGE 3 -  IA LAB (Benchmark)
    ├─ Comparaison visuelle de 5 modèles
    │   1. Huber Regressor (Baseline)
    │   2. Decision Tree (Segmentation)
    │   3. MLP (Réseau neurones)
    │   4. Random Forest (Ensemble)
    │   5. XGBoost  (Meilleur)
    ├─ Graphiques: MAE, RMSE, R²
    ├─ Onglets détaillés par modèle
    └─ Description avantages/inconvénients

PAGE 4 -  PRONOSTIC & RUL
    ├─ Health Index gauge (0-100%)
    ├─ Prédictions RUL de tous les 5 modèles
    ├─ Estimation date d'intervention
    ├─ Score d'urgence
    ├─ Évolution historique RUL
    └─ Recommandations de maintenance

PAGE 5 -  LOGS & MAINTENANCE
    ├─ Onglet Alertes
    │   ├─ Historique de toutes les alertes
    │   ├─ Filtres par sévérité, machine, date
    │   └─ Statistiques
    │
    ├─ Onglet Actions Maintenance
    │   ├─ Log des actions effectuées
    │   ├─ Formulaire d'ajout d'action
    │   └─ Filtres par type
    │
    └─ Onglet Timeline
        └─ Vue chronologique des événements

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 INTERPRÉTATION DES COULEURS & SYMBOLES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Health Index:
     100-70%   → SAIN (fonctionnement normal)
      70-40%   → DÉGRADÉ (planifier maintenance)
      < 40%    → CRITIQUE (intervention immédiate)

RUL (Remaining Useful Life):
    > 150 cycles  → Fonctionnement normal
    100-150 cycles → Programmer maintenance
    50-100 cycles → Intervention urgemment
    < 50 cycles   → Risque défaillance IMMÉDIAT

Sévérité Alerts:
    ℹ  INFO      → Information générale
      WARNING   → Machine dégradée
     CRITICAL  → Risque imminent, action requise

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 STRUCTURE DES FICHIERS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

predictive_maintenance/
├── app.py                    ← Application principale
├── config.py                 ← Configuration (thresholds, chemins)
├── requirements.txt          ← Dépendances
├── init.py                   ← Script d'initialisation
├── test_system.py            ← Tests automatisés
│
├── src/
│   ├── data_generator.py     ← Simulation capteurs
│   ├── ml_models.py          ← 5 modèles RUL
│   ├── alerts_manager.py     ← Système d'alertes
│   └── visualization.py      ← Graphiques Plotly
│
├── data/
│   ├── raw_sensor_data.csv   ← Données brutes (1500+ enregistrements)
│   └── features_data.csv     ← Features extraites
│
├── models/
│   ├── huber_regressor.pkl   ← Modèles entraînés
│   ├── decision_tree.pkl
│   ├── mlp.pkl
│   ├── random_forest.pkl
│   ├── xgboost.pkl
│   └── scaler.pkl            ← StandardScaler (normalisation)
│
└── logs/
    ├── alerts.json           ← Historique alertes
    └── maintenance.json      ← Actions maintenance

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 PARAMÉTRISATION (config.py)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Seuils de Santé:
    ALERT_THRESHOLDS['health_index_warning'] = 70    # Avertissement
    ALERT_THRESHOLDS['health_index_critical'] = 40   # Critique

Seuils Capteurs:
    ALERT_THRESHOLDS['vibration_threshold'] = 5.0    # mm/s
    ALERT_THRESHOLDS['temperature_max'] = 80         # °C
    ALERT_THRESHOLDS['pressure_max'] = 10            # Bar

Données Simulées:
    SIMULATION_CONFIG['num_machines'] = 5            # Machines
    SIMULATION_CONFIG['cycles_per_machine'] = 300    # Cycles/machine
    SIMULATION_CONFIG['sensors_sampling_rate'] = 50  # Hz

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 TESTER LE SYSTÈME (Avant de lancer l'app)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Lancer les tests automatisés:

    python test_system.py

Résultat attendu:
     Test 1: Imports OK
     Test 2: Data Generation OK
     Test 3: ML Models OK
     Test 4: Alerts & Logs OK
     Test 5: Visualizations OK

    Score: 5/5 (100%)
     TOUS LES TESTS RÉUSSISSENT!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 DÉPANNAGE RAPIDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problème: "ModuleNotFoundError: No module named..."
Solution:
    pip install --upgrade -r requirements.txt

Problème: L'app démarre mais crash rapidement
Solution:
    python test_system.py  # Pour identifier l'erreur
    python init.py         # Régénérer données & modèles

Problème: Port 8501 déjà utilisé
Solution:
    streamlit run app.py --server.port 8502

Problème: Mémoire insuffisante
Solution:
    # Réduire les données dans config.py
    SIMULATION_CONFIG['num_machines'] = 2
    SIMULATION_CONFIG['cycles_per_machine'] = 100

Problème: Affichage lent
Solution:
    # Forcer GPU pour XGBoost
    # Ou réduire refresh rate Streamlit

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 DOCUMENTATION COMPLÈTE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Pour documentation approfondie:
    → README.md                   (Vue d'ensemble complet)
    → RAPPORT_TECHNIQUE.py        (Rapport scientifique détaillé)
    → Docstrings du code          (Documentation in-code)

Pour publier le rapport:
    python RAPPORT_TECHNIQUE.py > RAPPORT_FINAL.txt

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 WORKFLOW TYPIQUE D'UN UTILISATEUR
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Matin - Vérification Rapide (< 2 min)
   → Page Accueil
   → Vérifier alertes rouges
   → Vérifier Health Index

2. Alerte Détectée (5 min d'investigation)
   → Page Monitoring: Analyser capteurs
   → Page IA Lab: Comprendre fiabilité modèles
   → Page Pronostic: Vérifier RUL estimation

3. Décision (< 1 min)
   → Lire recommandation
   → Évaluer urgence
   → Planifier intervention

4. Exécution (Variable)
   → Effectuer maintenance
   → Documenter dans Logs

5. Follow-up
   → Vérifier nouvelles alertes
   → Valider amélioration Health Index
   → Analyser tendances RUL

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 FONCTIONNALITÉS AVANCÉES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Éditer les thresholds à runtime:
    → Non (à faire directement dans config.py)

Exporter les données:
    → Bouton "Download" sur les tableaux Streamlit

Ajouter des machines:
    → Modifier SIMULATION_CONFIG['num_machines'] dans config.py

Re-entraîner les modèles:
    python init.py  # Puis valider avec test_system.py

Intégrer données réelles:
    → Remplacer data/features_data.csv
    → Les modèles se chargeront automatiquement

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 PROCHAINES ÉTAPES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Pour une utilisation en Production:

1. Base de données
   → PostgreSQL pour persistence permanente

2. API Backend
   → FastAPI pour intégration systèmes externes

3. Streaming temps réel
   → Kafka/MQTT pour connexion capteurs matériel

4. Déploiement
    → VM/serveur Python classique
    → Cloud (AWS, Azure, GCP)

5. Améliorations ML
   → LSTM/GRU pour patterns temporels
   → Transformers pour long-range dependencies
   → Ensemble voting des 5 modèles

6. Mobile
   → Dashboard React Native
   → Alertes push

7. Explainability
   → SHAP values
   → Feature importance

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 CHECKLIST FINAL AVANT UTILISATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

 Python 3.9+ installé
 pip install -r requirements.txt (complété)
 python init.py (exécuté avec succès)
 python test_system.py (5/5 tests )
 Dossiers créés: data/, models/, logs/
 Fichiers modèles présents dans models/
 streamlit run app.py (0 errors)
 Dashboard accessible sur http://localhost:8501
 Page Accueil → Aucune erreur
 Tester chaque page (5 pages)

→ Prêt pour utilisation! 

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
 RESSOURCES PÉDAGOGIQUES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Comprendre les Modèles:
    • Huber: Regression robuste (wikipedia)
    • XGBoost: arXiv:1603.02754
    • Random Forest: Breiman 2001
    • LSTM: Understanding LSTM Networks (colah.github.io)

Maintenance Prédictive:
    • NASA CMAPSS Dataset
    • RUL Prediction survey papers
    • Condition-Based Maintenance (CBM)

Streamlit & Visualization:
    • streamlit.io/docs
    • plotly.com/python
    • Design patterns (Antipatterns to avoid)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

 Besoin d'aide? Consultez le code source (docstrings très détaillées)
 Contact: Voir informations équipe dans l'application

Bonne utilisation! 

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

if __name__ == "__main__":
    print(QUICK_START)
