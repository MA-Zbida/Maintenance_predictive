"""
Detection heuristique des defauts mecaniques
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd


@dataclass
class DefectResult:
    name: str
    score: float
    level: str
    probable_cause: str
    recommendation: str


class DefectAnalyzer:
    """Analyse des defauts probables a partir des features vibratoires."""

    @staticmethod
    def _normalize(value: float, low: float, high: float) -> float:
        if high <= low:
            return 0.0
        ratio = (float(value) - low) / (high - low)
        return float(np.clip(ratio * 100.0, 0.0, 100.0))

    @staticmethod
    def _level(score: float) -> str:
        if score >= 75:
            return "CRITIQUE"
        if score >= 50:
            return "A_SURVEILLER"
        return "NORMAL"

    def analyze_machine(self, latest_row: pd.Series) -> List[Dict[str, object]]:
        """Retourne une liste triee de defauts probables pour une machine."""
        rms = float(latest_row.get("RMS", 0.0))
        kurt = float(latest_row.get("Kurtosis", 0.0))
        peak_to_peak = float(latest_row.get("Peak_to_Peak", 0.0))
        skew = abs(float(latest_row.get("Skewness", 0.0)))
        std = float(latest_row.get("Std", 0.0))
        mean = abs(float(latest_row.get("Mean", 0.0)))
        temperature = float(latest_row.get("temperature", 25.0))
        current = float(latest_row.get("current", 10.0))

        bearing_score = (
            0.45 * self._normalize(rms, 1.2, 5.5)
            + 0.35 * self._normalize(kurt, 1.0, 7.0)
            + 0.20 * self._normalize(peak_to_peak, 2.0, 10.0)
        )

        misalignment_score = (
            0.45 * self._normalize(skew, 0.2, 2.2)
            + 0.35 * self._normalize(std, 0.6, 3.0)
            + 0.20 * self._normalize(mean, 0.05, 0.8)
        )

        imbalance_score = (
            0.60 * self._normalize(std, 0.6, 3.2)
            + 0.40 * self._normalize(rms, 1.0, 5.0)
        )

        thermal_score = (
            0.65 * self._normalize(temperature, 45.0, 85.0)
            + 0.35 * self._normalize(current, 10.5, 14.0)
        )

        results = [
            DefectResult(
                name="Usure des roulements",
                score=bearing_score,
                level=self._level(bearing_score),
                probable_cause="Fatigue roulement / lubrification insuffisante",
                recommendation="Verifier jeu radial, lubrifier et planifier remplacement.",
            ),
            DefectResult(
                name="Desalignement arbre-coupleur",
                score=misalignment_score,
                level=self._level(misalignment_score),
                probable_cause="Mauvais alignement mecanique ou support deformable",
                recommendation="Realigner l'arbre et controler la fixation des supports.",
            ),
            DefectResult(
                name="Desequilibre rotor",
                score=imbalance_score,
                level=self._level(imbalance_score),
                probable_cause="Masse non uniforme / encrassement rotor",
                recommendation="Effectuer un equilibrage dynamique du rotor.",
            ),
            DefectResult(
                name="Echauffement anormal",
                score=thermal_score,
                level=self._level(thermal_score),
                probable_cause="Surcharge, frottement excessif ou ventilation reduite",
                recommendation="Verifier charge, refroidissement et courant moteur.",
            ),
        ]

        results = sorted(results, key=lambda item: item.score, reverse=True)
        return [
            {
                "defaut": r.name,
                "score": round(r.score, 1),
                "niveau": r.level,
                "cause_probable": r.probable_cause,
                "action": r.recommendation,
            }
            for r in results
        ]

    def fleet_top_defects(self, features_df: pd.DataFrame) -> pd.DataFrame:
        """Retourne le defaut dominant par machine."""
        if features_df.empty:
            return pd.DataFrame()

        rows = []
        for machine_id in sorted(features_df["machine_id"].unique()):
            machine_data = features_df[features_df["machine_id"] == machine_id]
            if machine_data.empty:
                continue
            top_defect = self.analyze_machine(machine_data.iloc[-1])[0]
            rows.append(
                {
                    "machine_id": int(machine_id),
                    "defaut_dominant": top_defect["defaut"],
                    "score": top_defect["score"],
                    "niveau": top_defect["niveau"],
                }
            )

        return pd.DataFrame(rows)
