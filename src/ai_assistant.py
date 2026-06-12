"""
Assistant IA local (sans API externe)
"""

from __future__ import annotations

import re
from typing import Dict

import pandas as pd


class MaintenanceAIAssistant:
    """Assistant conversationnel local base sur des regles metier."""

    def _extract_machine_id(self, question: str, max_machine_id: int) -> int | None:
        match = re.search(r"machine\s*(\d+)", question.lower())
        if not match:
            return None
        machine_id = int(match.group(1))
        if 1 <= machine_id <= max_machine_id:
            return machine_id
        return None

    def _machine_snapshot(self, machine_id: int, context: Dict[str, object]) -> str:
        status_df = context.get("status_df", pd.DataFrame())
        defects_df = context.get("defects_df", pd.DataFrame())

        machine_row = status_df[status_df["Machine_ID"] == machine_id]
        if machine_row.empty:
            return f"Je ne trouve pas de donnees pour la machine {machine_id}."

        row = machine_row.iloc[0]

        defect_row = defects_df[defects_df["machine_id"] == machine_id]
        defect_txt = "Non disponible"
        if not defect_row.empty:
            dr = defect_row.iloc[0]
            defect_txt = f"{dr['defaut_dominant']} (score {dr['score']}, niveau {dr['niveau']})"

        return (
            f"Machine {machine_id}:\n"
            f"- Health Index: {row['Health Index']:.1f}%\n"
            f"- DVR: {row['DVR (cycles)']:.0f} cycles\n"
            f"- Temperature moyenne: {row['Temperature']:.1f} C\n"
            f"- Defaut dominant: {defect_txt}"
        )

    def generate_response(self, question: str, context: Dict[str, object]) -> str:
        q = question.lower().strip()

        status_df = context.get("status_df", pd.DataFrame())
        kpis = context.get("kpis", {})
        alerts_df = context.get("alerts_df", pd.DataFrame())
        defects_df = context.get("defects_df", pd.DataFrame())

        max_machine_id = int(status_df["Machine_ID"].max()) if not status_df.empty else 0
        machine_id = self._extract_machine_id(q, max_machine_id) if max_machine_id else None

        if any(word in q for word in ["bonjour", "salut", "hello"]):
            return (
                "Bonjour. Je peux vous aider sur les KPI, la DVR, les alertes, "
                "les defauts (roulements, desalignement, desequilibre) et les actions de maintenance."
            )

        if machine_id is not None:
            return self._machine_snapshot(machine_id, context)

        if "kpi" in q or "presentation" in q or "présentation" in q:
            return (
                "KPI principaux pour la presentation:\n"
                f"- Disponibilite estimee: {kpis.get('availability_pct', 0):.1f}%\n"
                f"- Taux machines critiques: {kpis.get('critical_rate_pct', 0):.1f}%\n"
                f"- DVR moyenne flotte: {kpis.get('avg_dvr_cycles', 0):.1f} cycles\n"
                f"- MAE meilleur modele: {kpis.get('best_model_mae', 0):.2f}"
            )

        if "dvr" in q or "rul" in q or "duree de vie" in q:
            if status_df.empty:
                return "Aucune information DVR disponible actuellement."
            urgent = status_df.sort_values("DVR (cycles)").iloc[0]
            return (
                "Point DVR global:\n"
                f"- Machine prioritaire: {urgent['Machine']}\n"
                f"- DVR minimale: {urgent['DVR (cycles)']:.0f} cycles\n"
                f"- DVR moyenne flotte: {status_df['DVR (cycles)'].mean():.1f} cycles"
            )

        if "defaut" in q or "roulement" in q or "desequilibre" in q or "desalign" in q:
            if defects_df.empty:
                return "Aucun diagnostic defaut disponible."
            top = defects_df.sort_values("score", ascending=False).iloc[0]
            return (
                "Analyse defauts:\n"
                f"- Defaut dominant flotte: {top['defaut_dominant']}\n"
                f"- Machine la plus exposee: {int(top['machine_id'])}\n"
                f"- Score de severite: {top['score']} ({top['niveau']})"
            )

        if "alerte" in q:
            if alerts_df.empty:
                return "Il n'y a pas d'alertes enregistrees pour le moment."
            critical = len(alerts_df[alerts_df["severity"] == "CRITICAL"])
            warning = len(alerts_df[alerts_df["severity"] == "WARNING"])
            return (
                "Synthese alertes:\n"
                f"- Critiques: {critical}\n"
                f"- Warnings: {warning}\n"
                f"- Total historique: {len(alerts_df)}"
            )

        if "action" in q or "maintenance" in q or "plan" in q:
            return (
                "Plan recommande:\n"
                "1. Prioriser les machines CRITIQUES (DVR faible ou Health Index faible).\n"
                "2. Traiter les defauts roulements et desequilibre en premier.\n"
                "3. Planifier des inspections preventives pour les niveaux A_SURVEILLER."
            )

        return (
            "Je peux repondre sur: KPI presentation, DVR/RUL, defauts (roulements, etc.), "
            "alertes, et plan de maintenance. Exemple: 'Donne-moi les KPI' ou 'Etat machine 3'."
        )
