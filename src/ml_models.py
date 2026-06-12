"""
Modèles ML/DL pour l'estimation de la RUL (Remaining Useful Life)
Implémente les 5 modèles requis avec comparaison de performance
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.linear_model import HuberRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
import xgboost as xgb
import joblib
import sys
sys.path.append('..')
from config import FEATURE_COLUMNS, TARGET_COLUMN, MODELS_DIR

class RULPredictor:
    """Classe pour entraîner et évaluer les modèles RUL"""
    
    def __init__(self, test_size=0.2, random_state=42):
        self.test_size = test_size
        self.random_state = random_state
        self.models = {}
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.results = {}
        
    def prepare_data(self, features_df):
        """Prépare les données pour l'entraînement"""
        X = features_df[FEATURE_COLUMNS].values
        y = features_df[TARGET_COLUMN].values
        
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )
        
        # Normaliser les données
        self.scaler = StandardScaler()
        self.X_train = self.scaler.fit_transform(self.X_train)
        self.X_test = self.scaler.transform(self.X_test)
        
        print(f" Données préparées: Train={len(self.X_train)}, Test={len(self.X_test)}")
        
    def train_huber_regressor(self):
        """1. Huber Regressor - Baseline robuste"""
        print(" Entraînement: Huber Regressor...")
        model = HuberRegressor(epsilon=1.35, max_iter=1000, alpha=0.0001)
        model.fit(self.X_train, self.y_train)
        self.models['huber_regressor'] = model
        self._evaluate_model('huber_regressor', model)
        
    def train_decision_tree(self):
        """2. Decision Tree Regressor - Segmentation logique"""
        print(" Entraînement: Decision Tree...")
        model = DecisionTreeRegressor(max_depth=15, min_samples_split=5, 
                                     min_samples_leaf=2, random_state=self.random_state)
        model.fit(self.X_train, self.y_train)
        self.models['decision_tree'] = model
        self._evaluate_model('decision_tree', model)
        
    def train_mlp(self):
        """3. MLP Regression - Réseau de neurones"""
        print(" Entraînement: MLP Regression...")
        model = MLPRegressor(hidden_layer_sizes=(128, 64, 32), max_iter=500,
                            activation='relu', solver='adam', early_stopping=True,
                            validation_fraction=0.1, random_state=self.random_state)
        model.fit(self.X_train, self.y_train)
        self.models['mlp'] = model
        self._evaluate_model('mlp', model)
        
    def train_random_forest(self):
        """4. Random Forest Regression - Ensemble robuste"""
        print(" Entraînement: Random Forest...")
        model = RandomForestRegressor(n_estimators=200, max_depth=20,
                                     min_samples_split=5, min_samples_leaf=2,
                                     random_state=self.random_state, n_jobs=-1)
        model.fit(self.X_train, self.y_train)
        self.models['random_forest'] = model
        self._evaluate_model('random_forest', model)
        
    def train_xgboost(self):
        """5. XGBoost - Boosting extrême (meilleure performance)"""
        print(" Entraînement: XGBoost...")
        model = xgb.XGBRegressor(n_estimators=300, max_depth=8,
                               learning_rate=0.05, subsample=0.8,
                               colsample_bytree=0.8, random_state=self.random_state)
        model.fit(self.X_train, self.y_train, verbose=False)
        self.models['xgboost'] = model
        self._evaluate_model('xgboost', model)
        
    def _evaluate_model(self, model_name, model):
        """Évalue un modèle et stocke les résultats"""
        y_pred_train = model.predict(self.X_train)
        y_pred_test = model.predict(self.X_test)
        
        metrics = {
            'MAE_train': mean_absolute_error(self.y_train, y_pred_train),
            'MAE_test': mean_absolute_error(self.y_test, y_pred_test),
            'RMSE_train': np.sqrt(mean_squared_error(self.y_train, y_pred_train)),
            'RMSE_test': np.sqrt(mean_squared_error(self.y_test, y_pred_test)),
            'R2_train': r2_score(self.y_train, y_pred_train),
            'R2_test': r2_score(self.y_test, y_pred_test),
        }
        
        self.results[model_name] = metrics
        print(f"   MAE: {metrics['MAE_test']:.2f} | RMSE: {metrics['RMSE_test']:.2f} | R²: {metrics['R2_test']:.4f}")
        
    def train_all_models(self, features_df):
        """Entraîne tous les 5 modèles"""
        print("\n ========== ENTRAÎNEMENT DES 5 MODÈLES ==========")
        self.prepare_data(features_df)
        
        self.train_huber_regressor()
        self.train_decision_tree()
        self.train_mlp()
        self.train_random_forest()
        self.train_xgboost()
        
        print(" Tous les modèles ont été entraînés!\n")
        
        return self.results
    
    def save_models(self):
        """Sauvegarde tous les modèles entraînés"""
        for name, model in self.models.items():
            joblib.dump(model, MODELS_DIR / f'{name}.pkl')
        joblib.dump(self.scaler, MODELS_DIR / 'scaler.pkl')
        print(f" {len(self.models)} modèles sauvegardés dans {MODELS_DIR}")
    
    def get_best_model(self):
        """Retourne le meilleur modèle basé sur MAE_test"""
        if not self.results:
            return None
        
        best_model_name = min(self.results.keys(), 
                             key=lambda x: self.results[x]['MAE_test'])
        return best_model_name, self.models[best_model_name]
    
    def get_results_df(self):
        """Retourne les résultats sous forme de DataFrame"""
        results_list = []
        for model_name, metrics in self.results.items():
            row = {'Model': model_name}
            row.update(metrics)
            results_list.append(row)
        
        return pd.DataFrame(results_list).round(3)


class DiagnosticClassifier:
    """Classifie l'état de santé des machines"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        
    def train_health_classifier(self, features_df):
        """Entraîne un classifieur pour identifier les machines défaillantes"""
        # Créer les labels: sain (RUL > 100) vs défaillant (RUL <= 100)
        y = (features_df[TARGET_COLUMN] > 100).astype(int)
        X = features_df[FEATURE_COLUMNS].values
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        self.scaler = StandardScaler()
        X_train = self.scaler.fit_transform(X_train)
        X_test = self.scaler.transform(X_test)
        
        # Utiliser Random Forest pour la classification
        self.model = RandomForestRegressor(n_estimators=100, max_depth=15,
                                          random_state=42, n_jobs=-1)
        self.model.fit(X_train, y_train)
        
        accuracy = self.model.score(X_test, y_test)
        print(f" Classifieur de diagnostic entraîné (Accuracy: {accuracy:.4f})")
        
        return accuracy
    
    def predict_health(self, sensor_features):
        """
        Prédit l'état de santé (Health Index 0-100%)
        """
        if self.model is None:
            raise ValueError("Modèle non entraîné")
        
        features_scaled = self.scaler.transform([sensor_features])
        health_score = self.model.predict(features_scaled)[0] * 100
        
        return max(0, min(100, health_score))


if __name__ == "__main__":
    # Test
    from data_generator import generate_and_save_data
    
    _, features_df = generate_and_save_data(num_machines=5, cycles_per_machine=300)
    
    # Entraîner les modèles RUL
    predictor = RULPredictor()
    results = predictor.train_all_models(features_df)
    predictor.save_models()
    
    # Résultats
    print("\n RÉSUMÉ DES PERFORMANCES:")
    print(predictor.get_results_df())
    
    best_model, best_model_obj = predictor.get_best_model()
    print(f"\n Meilleur modèle: {best_model}")
    
    # Diagnostic
    diag = DiagnosticClassifier()
    diag.train_health_classifier(features_df)
