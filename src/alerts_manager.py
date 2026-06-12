"""
Système de gestion des alertes et logs
"""
import json
import pandas as pd
from datetime import datetime
from pathlib import Path
import sys
sys.path.append('..')
from config import LOGS_DIR, ALERT_THRESHOLDS

class AlertManager:
    """Gère les alertes et notifications"""
    
    def __init__(self):
        self.alert_history = []
        self.alerts_file = LOGS_DIR / 'alerts.json'
        self.load_alerts()
        
    def load_alerts(self):
        """Charge l'historique des alertes"""
        if self.alerts_file.exists():
            with open(self.alerts_file, 'r') as f:
                self.alert_history = json.load(f)
    
    def save_alerts(self):
        """Sauvegarde l'historique des alertes"""
        with open(self.alerts_file, 'w') as f:
            json.dump(self.alert_history, f, indent=2, default=str)
    
    def create_alert(self, machine_id, alert_type, severity, message, value=None):
        """
        Crée une alerte
        severity: 'INFO', 'WARNING', 'CRITICAL'
        """
        alert = {
            'timestamp': datetime.now().isoformat(),
            'machine_id': machine_id,
            'type': alert_type,
            'severity': severity,
            'message': message,
            'value': value,
            'resolved': False
        }
        
        self.alert_history.append(alert)
        self.save_alerts()
        
        return alert
    
    def check_health_index(self, machine_id, health_index):
        """Vérifie et crée des alertes basées sur le Health Index"""
        threshold_critical = ALERT_THRESHOLDS['health_index_critical']
        threshold_warning = ALERT_THRESHOLDS['health_index_warning']
        
        if health_index <= threshold_critical:
            self.create_alert(
                machine_id, 'HEALTH_CRITICAL', 'CRITICAL',
                f'Machine {machine_id}: État critique détecté!',
                health_index
            )
        elif health_index <= threshold_warning:
            self.create_alert(
                machine_id, 'HEALTH_WARNING', 'WARNING',
                f'Machine {machine_id}: État dégradé détecté',
                health_index
            )
    
    def check_sensor_thresholds(self, machine_id, sensor_name, value):
        """Vérifie les seuils des capteurs"""
        thresholds = {
            'vibration_x': ALERT_THRESHOLDS.get('vibration_threshold', 5.0),
            'vibration_y': ALERT_THRESHOLDS.get('vibration_threshold', 5.0),
            'vibration_z': ALERT_THRESHOLDS.get('vibration_threshold', 5.0),
            'temperature': ALERT_THRESHOLDS.get('temperature_max', 80),
            'pression': ALERT_THRESHOLDS.get('pressure_max', 10),
        }
        
        if sensor_name in thresholds and abs(value) > thresholds[sensor_name]:
            self.create_alert(
                machine_id, 'SENSOR_ANOMALY', 'WARNING',
                f'Anomalie détectée: {sensor_name} = {value:.2f}',
                value
            )
    
    def get_active_alerts(self):
        """Retourne les alertes non résolues"""
        return [a for a in self.alert_history if not a['resolved']]
    
    def get_alerts_dataframe(self):
        """Retourne les alertes sous forme de DataFrame"""
        if not self.alert_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.alert_history)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df.sort_values('timestamp', ascending=False)
    
    def resolve_alert(self, alert_id):
        """Marque une alerte comme résolue"""
        if 0 <= alert_id < len(self.alert_history):
            self.alert_history[alert_id]['resolved'] = True
            self.save_alerts()


class MaintenanceLogger:
    """Enregistre les actions de maintenance"""
    
    def __init__(self):
        self.log_history = []
        self.log_file = LOGS_DIR / 'maintenance.json'
        self.load_logs()
    
    def load_logs(self):
        """Charge l'historique de maintenance"""
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                self.log_history = json.load(f)
    
    def save_logs(self):
        """Sauvegarde l'historique de maintenance"""
        with open(self.log_file, 'w') as f:
            json.dump(self.log_history, f, indent=2, default=str)
    
    def log_maintenance_action(self, machine_id, action_type, description, 
                              status='completed', priority='normal'):
        """
        Enregistre une action de maintenance
        action_type: 'INSPECTION', 'REPAIR', 'REPLACEMENT', 'PREVENTIVE'
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'machine_id': machine_id,
            'action_type': action_type,
            'description': description,
            'status': status,
            'priority': priority,
        }
        
        self.log_history.append(log_entry)
        self.save_logs()
        
        return log_entry
    
    def log_failure_detected(self, machine_id, failure_type, predicted_rul):
        """Enregistre une défaillance détectée"""
        return self.log_maintenance_action(
            machine_id, 'FAILURE_DETECTED',
            f'Défaillance détectée: {failure_type} (RUL pred: {predicted_rul:.0f} cycles)',
            status='alert', priority='critical'
        )
    
    def log_preventive_maintenance_recommended(self, machine_id, reason, rul):
        """Enregistre une recommandation de maintenance préventive"""
        return self.log_maintenance_action(
            machine_id, 'PREVENTIVE',
            f'{reason} (RUL estimé: {rul:.0f} cycles)',
            status='recommended', priority='high'
        )
    
    def get_logs_dataframe(self):
        """Retourne les logs sous forme de DataFrame"""
        if not self.log_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.log_history)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df.sort_values('timestamp', ascending=False)
    
    def get_machine_logs(self, machine_id):
        """Retourne les logs d'une machine spécifique"""
        logs = [l for l in self.log_history if l['machine_id'] == machine_id]
        return pd.DataFrame(logs).sort_values('timestamp', ascending=False) if logs else pd.DataFrame()


class PrescriptionEngine:
    """Moteur de prescription pour aider à la décision de maintenance"""
    
    @staticmethod
    def get_maintenance_recommendation(rul, health_index, failure_risk):
        """
        Generates maintenance recommendations based on RUL and Health Index
        """
        actions = []
        priority = 'LOW'
        
        if health_index <= 40 or rul <= 30:
            actions.append(' INTERVENTION IMMÉDIATE REQUISE')
            priority = 'CRITICAL'
            recommendation = 'Arrêter la machine et effectuer une réparation complète'
        elif health_index <= 70 or rul <= 100:
            actions.append(' PLANIFIER MAINTENANCE')
            priority = 'HIGH'
            recommendation = 'Programmer une maintenance préventive dans les prochains jours'
        else:
            actions.append(' CONTINUES MONITORING')
            priority = 'NORMAL'
            recommendation = 'Continuer la surveillance normale'
        
        return {
            'recommendation': recommendation,
            'actions': actions,
            'priority': priority,
            'urgency_score': max(0, min(100, 100 - health_index))
        }
    
    @staticmethod
    def estimate_intervention_date(rul, cycles_per_day=100):
        """Estime la date d'intervention"""
        days_remaining = max(0, rul / cycles_per_day)
        from datetime import timedelta, datetime
        intervention_date = datetime.now() + timedelta(days=days_remaining)
        return intervention_date, days_remaining
