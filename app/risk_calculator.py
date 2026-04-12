"""
risk_calculator.py
==================
RPN (Risk Priority Number) calculation and risk classification.

Formula (ISO 14971 FMEA methodology):
    RPN = Severity × Occurrence × Detection

    - Severity   : How serious is the harm if the failure occurs?     (1=negligible → 10=catastrophic)
    - Occurrence : How likely is the failure to happen?               (1=remote → 10=almost certain)
    - Detection  : How likely are we to catch it before it causes harm? (1=always detected → 10=undetectable)

    Range: 1 × 1 × 1 = 1  (minimum)
           10 × 10 × 10 = 1000 (maximum)

Risk classification thresholds (aligned with ISO 14971 risk acceptability):
    Low      : RPN  1 – 99    → Acceptable, routine monitoring
    Medium   : RPN 100 – 299  → Tolerable, corrective action recommended
    High     : RPN 300 – 599  → Unacceptable, corrective action required
    Critical : RPN 600 – 1000 → Intolerable, immediate action required

Standards alignment:
    - ISO 14971:2019  Risk management for medical devices
    - ISO 13485:2016  §8.5  Improvement (CAPA)
    - IEC 62304:2006  §7.1  Software risk management

Author : Costanza Pistone
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import Tuple


# ── Risk thresholds ───────────────────────────────────────────────────────────
RISK_THRESHOLDS = {
    "Low":      (1,   99),
    "Medium":   (100, 299),
    "High":     (300, 599),
    "Critical": (600, 1000),
}

# Colour codes for UI rendering (CSS / Plotly compatible)
RISK_COLOURS = {
    "Low":      "#22C55E",   # green
    "Medium":   "#F59E0B",   # amber
    "High":     "#EF4444",   # red
    "Critical": "#7C3AED",   # purple
}

# Emoji indicators for dashboard display
RISK_ICONS = {
    "Low":      "🟢",
    "Medium":   "🟡",
    "High":     "🔴",
    "Critical": "🟣",
}


# ── Core calculation ──────────────────────────────────────────────────────────
def calculate_rpn(severity: int, occurrence: int, detection: int) -> int:
    """
    Calculate the Risk Priority Number.

    Args:
        severity   : Integer 1–10
        occurrence : Integer 1–10
        detection  : Integer 1–10

    Returns:
        RPN as an integer (1–1000)

    Raises:
        ValueError: If any input is outside the 1–10 range.

    Examples:
        >>> calculate_rpn(8, 3, 4)
        96
        >>> calculate_rpn(10, 10, 10)
        1000
        >>> calculate_rpn(1, 1, 1)
        1
    """
    for name, val in [("severity", severity),
                      ("occurrence", occurrence),
                      ("detection", detection)]:
        if not isinstance(val, int) or not (1 <= val <= 10):
            raise ValueError(
                f"'{name}' must be an integer between 1 and 10 (got {val!r})."
            )
    return severity * occurrence * detection


def get_risk_level(rpn: int) -> str:
    """
    Classify an RPN value into a risk level.

    Args:
        rpn: Integer result from calculate_rpn()

    Returns:
        One of: 'Low', 'Medium', 'High', 'Critical'

    Raises:
        ValueError: If RPN is outside the valid range 1–1000.
    """
    if not (1 <= rpn <= 1000):
        raise ValueError(f"RPN must be between 1 and 1000 (got {rpn}).")
    for level, (low, high) in RISK_THRESHOLDS.items():
        if low <= rpn <= high:
            return level
    return "Critical"  # fallback (should never reach here)


def get_risk_colour(risk_level: str) -> str:
    """Return the hex colour string for a given risk level."""
    return RISK_COLOURS.get(risk_level, "#94A3B8")  # grey as fallback


def get_risk_icon(risk_level: str) -> str:
    """Return the emoji icon for a given risk level."""
    return RISK_ICONS.get(risk_level, "⚪")


# ── Full analysis in one call ─────────────────────────────────────────────────
@dataclass
class RiskAssessment:
    """
    Complete result of an RPN risk assessment.

    Attributes:
        severity    : Input severity score (1–10)
        occurrence  : Input occurrence score (1–10)
        detection   : Input detection score (1–10)
        rpn         : Calculated RPN (1–1000)
        risk_level  : Classification string ('Low'/'Medium'/'High'/'Critical')
        colour      : Hex colour for UI display
        icon        : Emoji for dashboard display
        description : Human-readable summary
    """
    severity: int
    occurrence: int
    detection: int
    rpn: int
    risk_level: str
    colour: str
    icon: str
    description: str


def assess_risk(severity: int, occurrence: int, detection: int) -> RiskAssessment:
    """
    Run a complete risk assessment and return a structured result.

    Args:
        severity   : 1–10
        occurrence : 1–10
        detection  : 1–10

    Returns:
        RiskAssessment dataclass with all computed fields.

    Example:
        >>> r = assess_risk(8, 3, 4)
        >>> r.rpn
        96
        >>> r.risk_level
        'Low'
    """
    rpn = calculate_rpn(severity, occurrence, detection)
    level = get_risk_level(rpn)
    descriptions = {
        "Low":      "Risk is acceptable. Monitor and review at next scheduled review.",
        "Medium":   "Risk is tolerable. Corrective action is recommended.",
        "High":     "Risk is unacceptable. Corrective action is required promptly.",
        "Critical": "Risk is intolerable. Immediate action required. Escalate to QM.",
    }
    return RiskAssessment(
        severity=severity,
        occurrence=occurrence,
        detection=detection,
        rpn=rpn,
        risk_level=level,
        colour=get_risk_colour(level),
        icon=get_risk_icon(level),
        description=descriptions[level],
    )


# ── Score guidance (for UI tooltips) ─────────────────────────────────────────
SEVERITY_GUIDE = {
    1:  "Negligible — no harm, no impact on product function",
    2:  "Very minor — cosmetic defect, easily corrected",
    3:  "Minor — slight performance degradation, no safety risk",
    4:  "Low — minor injury possible but unlikely",
    5:  "Moderate — moderate injury, product performance reduced",
    6:  "Significant — serious injury possible, product non-conforming",
    7:  "High — serious injury likely, regulatory reportable",
    8:  "Very High — life-threatening injury possible",
    9:  "Critical — life-threatening injury probable",
    10: "Catastrophic — patient death or permanent disability",
}

OCCURRENCE_GUIDE = {
    1:  "Remote — failure is almost impossible (< 1 in 1,000,000)",
    2:  "Very Low — rare occurrence (1 in 100,000)",
    3:  "Low — occasional failure (1 in 10,000)",
    4:  "Moderately Low — infrequent (1 in 2,000)",
    5:  "Moderate — occasional (1 in 500)",
    6:  "Moderately High — fairly frequent (1 in 100)",
    7:  "High — repeated failures (1 in 20)",
    8:  "Very High — frequent (1 in 8)",
    9:  "Extremely High — almost inevitable (1 in 3)",
    10: "Almost Certain — failure occurs every time",
}

DETECTION_GUIDE = {
    1:  "Almost Certain — current controls will always detect the failure",
    2:  "Very High — very high chance of detection before reaching user",
    3:  "High — high chance of detection",
    4:  "Moderately High — likely to be detected",
    5:  "Moderate — may or may not be detected",
    6:  "Low — weak detection likelihood",
    7:  "Very Low — unlikely to be detected",
    8:  "Remote — very unlikely to detect before use",
    9:  "Almost Impossible — detection is extremely unlikely",
    10: "Absolute Uncertainty — no known control to detect failure",
}


# ── Quick demo ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== RPN Risk Calculator ===\n")
    test_cases = [
        (2, 2, 2),   # Low
        (5, 5, 4),   # Medium
        (7, 6, 8),   # High
        (9, 9, 8),   # Critical
    ]
    for s, o, d in test_cases:
        result = assess_risk(s, o, d)
        print(
            f"S={s} O={o} D={d}  →  "
            f"RPN={result.rpn:4d}  {result.icon} {result.risk_level:8s}  "
            f"| {result.description[:50]}..."
        )
