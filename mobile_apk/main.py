"""
Mainteno Mobile - application mobile companion (APK)

Cette app Android permet:
- ouverture rapide du dashboard web Streamlit
- affichage d'un mini resume KPI local via le CSV de features
"""

from __future__ import annotations

import csv
import os
import socket
import webbrowser
from pathlib import Path
import sys

from kivy.app import App
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty
from kivy.utils import platform as kivy_platform
from kivy.uix.boxlayout import BoxLayout

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import MOBILE_APP_CONFIG

APP_NAME = MOBILE_APP_CONFIG.get("app_name", "Maintenance Mobile")


def _detect_local_ip() -> str:
    """Detecte l'IP LAN de la machine hote pour acces mobile sur le meme reseau."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return "127.0.0.1"


def _compute_default_streamlit_url() -> str:
    """Calcule une URL par defaut compatible avec l'environnement d'execution."""
    env_url = os.getenv("STREAMLIT_URL", "").strip()
    if env_url:
        return env_url

    cfg_url = MOBILE_APP_CONFIG.get("default_streamlit_url", "").strip()
    if cfg_url and cfg_url != "http://10.0.2.2:8501":
        return cfg_url

    # 10.0.2.2 est reserve a l'emulateur Android.
    if kivy_platform == "android":
        return "http://10.0.2.2:8501"

    return f"http://{_detect_local_ip()}:8501"


DEFAULT_STREAMLIT_URL = _compute_default_streamlit_url()

KV = """
#:import dp kivy.metrics.dp

<MainScreen>:
    orientation: "vertical"
    padding: dp(14)
    spacing: dp(10)

    Label:
        text: app.app_name
        font_size: "24sp"
        bold: True
        size_hint_y: None
        height: dp(42)

    Label:
        text: "URL dashboard Streamlit"
        size_hint_y: None
        height: dp(22)

    TextInput:
        id: url_input
        text: root.streamlit_url
        multiline: False
        size_hint_y: None
        height: dp(42)
        on_text_validate: root.open_dashboard()

    BoxLayout:
        size_hint_y: None
        height: dp(46)
        spacing: dp(8)

        Button:
            text: "Ouvrir dashboard"
            on_press:
                root.streamlit_url = url_input.text.strip()
                root.open_dashboard()

        Button:
            text: "Actualiser KPI local"
            on_press: root.refresh_local_kpi()

    Label:
        text: root.status_text
        text_size: self.width, None
        halign: "left"
        valign: "middle"
        size_hint_y: None
        height: dp(44)

    Label:
        text: "Resume KPI"
        bold: True
        size_hint_y: None
        height: dp(26)

    GridLayout:
        cols: 2
        spacing: dp(6)
        size_hint_y: None
        height: self.minimum_height
        row_default_height: dp(28)

        Label:
            text: "Machines suivies"
            halign: "left"
            text_size: self.size
        Label:
            text: root.kpi_machines
            halign: "right"
            text_size: self.size

        Label:
            text: "DVR moyenne"
            halign: "left"
            text_size: self.size
        Label:
            text: root.kpi_dvr
            halign: "right"
            text_size: self.size

        Label:
            text: "DVR minimum"
            halign: "left"
            text_size: self.size
        Label:
            text: root.kpi_dvr_min
            halign: "right"
            text_size: self.size

        Label:
            text: "Machines critiques"
            halign: "left"
            text_size: self.size
        Label:
            text: root.kpi_critical
            halign: "right"
            text_size: self.size
"""


class MainScreen(BoxLayout):
    streamlit_url = StringProperty(DEFAULT_STREAMLIT_URL)
    status_text = StringProperty(
        "Pret. Pour telephone reel, utilisez http://IP_PC:8501 et lancez Streamlit en 0.0.0.0."
    )

    kpi_machines = StringProperty("-")
    kpi_dvr = StringProperty("-")
    kpi_dvr_min = StringProperty("-")
    kpi_critical = StringProperty("-")

    def open_dashboard(self) -> None:
        url = self.streamlit_url.strip() or DEFAULT_STREAMLIT_URL
        webbrowser.open(url)
        if "10.0.2.2" in url and kivy_platform != "android":
            self.status_text = (
                "10.0.2.2 est pour emulateur Android. Sur PC/telephone reel, utilisez http://IP_PC:8501"
            )
        else:
            self.status_text = f"Dashboard ouvert: {url}"

    def _get_features_path(self) -> Path:
        here = Path(__file__).resolve().parent
        candidate = (here.parent / "data" / "features_data.csv").resolve()
        return candidate

    def refresh_local_kpi(self) -> None:
        csv_path = self._get_features_path()
        if not csv_path.exists():
            self.status_text = f"Fichier non trouve: {csv_path.name}"
            self.kpi_machines = "0"
            self.kpi_dvr = "-"
            self.kpi_dvr_min = "-"
            self.kpi_critical = "-"
            return

        latest_by_machine = {}
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                machine_id = int(float(row.get("machine_id", 0)))
                cycle = int(float(row.get("cycle", 0)))
                rul = float(row.get("RUL", 0.0))
                prev = latest_by_machine.get(machine_id)
                if prev is None or cycle > prev["cycle"]:
                    latest_by_machine[machine_id] = {
                        "cycle": cycle,
                        "rul": rul,
                    }

        if not latest_by_machine:
            self.status_text = "Aucune donnee exploitable dans le CSV."
            return

        rul_values = [item["rul"] for item in latest_by_machine.values()]
        machines_count = len(rul_values)
        dvr_mean = sum(rul_values) / machines_count
        dvr_min = min(rul_values)
        critical_count = sum(1 for value in rul_values if value <= 30)

        self.kpi_machines = str(machines_count)
        self.kpi_dvr = f"{dvr_mean:.1f} cycles"
        self.kpi_dvr_min = f"{dvr_min:.0f} cycles"
        self.kpi_critical = str(critical_count)
        self.status_text = "KPI locaux mis a jour avec succes."


class MaintenoMobileApp(App):
    app_name = APP_NAME

    def build(self):
        self.title = self.app_name
        Builder.load_string(KV)
        return MainScreen()


if __name__ == "__main__":
    MaintenoMobileApp().run()
