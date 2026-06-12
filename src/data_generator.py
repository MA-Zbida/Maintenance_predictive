"""
Générateur de données simulées pour les capteurs de machines
Simule le comportement d'un dataset type NASA CMAPSS
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sys
sys.path.append('..')
from config import DATA_DIR, SENSOR_COLUMNS, FEATURE_COLUMNS, TARGET_COLUMN

class DataGenerator:
    """Génère des données réalistes de maintenance prédictive"""
    
    def __init__(self, num_machines=5, cycles_per_machine=300, seed=42):
        self.num_machines = num_machines
        self.cycles_per_machine = cycles_per_machine
        self.seed = seed
        np.random.seed(seed)
        
    def generate_sensor_data(self):
        """
        Génère les données brutes des capteurs
        Simule une dégradation progressive des machines
        """
        data = []
        timestamps = []
        machine_ids = []
        
        for machine_id in range(1, self.num_machines + 1):
            for cycle in range(self.cycles_per_machine):
                # Progression de dégradation (0 à 1)
                degradation_factor = cycle / self.cycles_per_machine
                
                # Température: augmente avec la dégradation
                temp = 25 + degradation_factor * 40 + np.random.normal(0, 2)
                
                # Vibrations: augmentent exponentiellement en fin de vie
                vib_magnitude = 1 + degradation_factor ** 2 * 4
                vib_x = np.random.normal(0, vib_magnitude)
                vib_y = np.random.normal(0, vib_magnitude)
                vib_z = np.random.normal(0, vib_magnitude)
                
                # Pression: fluctuations aléatoires
                pressure = 6 + degradation_factor * 2 + np.random.normal(0, 0.5)
                
                # Courant: augmente légèrement
                current = 10 + degradation_factor * 3 + np.random.normal(0, 0.3)
                
                data.append([temp, vib_x, vib_y, vib_z, pressure, current])
                machine_ids.append(machine_id)
                
                # Générer un timestamp
                base_time = datetime(2024, 1, 1)
                ts = base_time + timedelta(days=cycle // 10, hours=cycle % 10)
                timestamps.append(ts)
        
        df = pd.DataFrame(data, columns=SENSOR_COLUMNS)
        df['machine_id'] = machine_ids
        df['cycle'] = [i % self.cycles_per_machine for i in range(len(df))]
        df['timestamp'] = timestamps
        
        return df
    
    def extract_features(self, df_raw):
        """
        Extrait les features statistiques et fréquentiels
        """
        features_list = []
        
        for machine_id in range(1, self.num_machines + 1):
            machine_data = df_raw[df_raw['machine_id'] == machine_id]
            
            for cycle in range(0, self.cycles_per_machine, 5):  # Windows de 5 cycles
                if cycle + 5 > self.cycles_per_machine:
                    break
                    
                window = machine_data[
                    (machine_data['cycle'] >= cycle) & 
                    (machine_data['cycle'] < cycle + 5)
                ]
                
                if len(window) == 0:
                    continue
                
                # Combiner les vibrations
                vibrations = np.concatenate([
                    window['vibration_x'].values,
                    window['vibration_y'].values,
                    window['vibration_z'].values
                ])
                
                # Calculer les features
                rms = np.sqrt(np.mean(vibrations ** 2))
                kurt = self._kurtosis(vibrations)
                pk_pk = np.ptp(vibrations)
                skew = self._skewness(vibrations)
                energy = np.sum(vibrations ** 2)
                mean = np.mean(vibrations)
                std = np.std(vibrations)
                
                # RUL = cycles restants
                rul = max(self.cycles_per_machine - cycle, 1)
                
                features_list.append({
                    'machine_id': machine_id,
                    'cycle': cycle,
                    'RMS': rms,
                    'Kurtosis': kurt,
                    'Peak_to_Peak': pk_pk,
                    'Skewness': skew,
                    'Energy': energy,
                    'Mean': mean,
                    'Std': std,
                    'RUL': rul,
                    'temperature': window['température'].mean(),
                    'pressure': window['pression'].mean(),
                    'current': window['courant'].mean()
                })
        
        return pd.DataFrame(features_list)
    
    @staticmethod
    def _kurtosis(data):
        """Kurtosis (excès)"""
        mean = np.mean(data)
        m4 = np.mean((data - mean) ** 4)
        m2 = np.mean((data - mean) ** 2)
        return (m4 / (m2 ** 2)) - 3
    
    @staticmethod
    def _skewness(data):
        """Skewness"""
        mean = np.mean(data)
        m3 = np.mean((data - mean) ** 3)
        m2 = np.mean((data - mean) ** 2)
        return m3 / (m2 ** 1.5)
    
    def generate_full_dataset(self):
        """Génère le dataset complet"""
        print(" Génération des données brutes des capteurs...")
        raw_data = self.generate_sensor_data()
        
        print(" Extraction des features...")
        features_data = self.extract_features(raw_data)
        
        # Normalisation des RUL (décroissants)
        features_data = features_data.sort_values(['machine_id', 'cycle']).reset_index(drop=True)
        
        return raw_data, features_data


def generate_and_save_data(num_machines=5, cycles_per_machine=300):
    """Génère et sauvegarde les données"""
    generator = DataGenerator(num_machines, cycles_per_machine)
    raw_data, features_data = generator.generate_full_dataset()
    
    # Sauvegarder
    raw_data.to_csv(DATA_DIR / 'raw_sensor_data.csv', index=False)
    features_data.to_csv(DATA_DIR / 'features_data.csv', index=False)
    
    print(f" Données générées et sauvegardées")
    print(f"   - Raw data: {len(raw_data)} enregistrements")
    print(f"   - Features: {len(features_data)} enregistrements")
    
    return raw_data, features_data


if __name__ == "__main__":
    generate_and_save_data()
