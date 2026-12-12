"""Deterministic, explainable demo risk rules. Not a fraud verdict or bank decision."""
from dataclasses import dataclass
from typing import Any

RISK_BANDS = ((30, "LOW"), (60, "MEDIUM"), (80, "HIGH"), (100, "VERY_HIGH"))

@dataclass
class RiskResult:
    score: int
    band: str
    confidence: str
    reasons: list[dict[str, Any]]
    missing_context: list[str]
    interpretation: str = "Risk signal only. It is not proof of fraud, guilt, or an instruction to block a transaction."

def evaluate(payload: dict[str, Any]) -> RiskResult:
    score = 0
    reasons: list[dict[str, Any]] = []
    missing: list[str] = []
    def add(key: str, label: str, points: int, detail: str) -> None:
        nonlocal score
        if points:
            score += points
            reasons.append({"key": key, "label": label, "points": points, "detail": detail})
    amount, baseline = payload.get("amount"), payload.get("customer_baseline_amount")
    if isinstance(amount, (int, float)) and isinstance(baseline, (int, float)) and baseline > 0:
        ratio = amount / baseline
        add("amount_deviation", "Odatdagi summadan farq", 25 if ratio >= 8 else 15 if ratio >= 4 else 7 if ratio >= 2 else 0, f"Tranzaksiya summasi odatiy ko‘rsatkichning {ratio:.1f} baravari.")
    else: missing.append("customer_baseline_amount")
    if payload.get("is_new_device") is True: add("new_device", "Yangi qurilma", 12, "Qurilma mijoz profili uchun yangi deb belgilangan.")
    elif payload.get("is_new_device") is None: missing.append("is_new_device")
    distance = payload.get("geo_distance_km")
    if isinstance(distance, (int, float)): add("geo_anomaly", "Geografik nomuvofiqlik", 18 if distance >= 1000 else 10 if distance >= 300 else 0, f"Oxirgi ma’lum nuqtadan taxminiy masofa: {distance:.0f} km.")
    else: missing.append("geo_distance_km")
    velocity = payload.get("transactions_10m")
    if isinstance(velocity, int): add("velocity", "Qisqa vaqtdagi operatsiyalar soni", 18 if velocity >= 8 else 10 if velocity >= 5 else 0, f"10 daqiqada {velocity} ta operatsiya qayd etilgan.")
    else: missing.append("transactions_10m")
    failed = payload.get("failed_auth_24h")
    if isinstance(failed, int): add("failed_auth", "Muvaffaqiyatsiz autentifikatsiya urinishlari", 12 if failed >= 6 else 6 if failed >= 3 else 0, f"24 soatda {failed} ta muvaffaqiyatsiz urinish.")
    else: missing.append("failed_auth_24h")
    if payload.get("new_beneficiary") is True: add("new_beneficiary", "Yangi oluvchi", 8, "Oluvchi mijozning odatiy oluvchilar ro‘yxatida yo‘q.")
    elif payload.get("new_beneficiary") is None: missing.append("new_beneficiary")
    if payload.get("unusual_hour") is True: add("unusual_hour", "Odatdan tashqari vaqt", 5, "Operatsiya mijozning odatiy faollik vaqtiga mos kelmasligi mumkin.")
    if payload.get("data_quality") == "poor": add("data_quality", "Ma’lumot sifati past", 10, "Manba ma’lumotida sifat muammosi ko‘rsatilgan; baho ehtiyotkor talqin qilinadi.")
    elif payload.get("data_quality") not in ("good", "fair", "poor"): missing.append("data_quality")
    score = min(100, score)
    band = next(name for ceiling, name in RISK_BANDS if score <= ceiling)
    known = 9 - len(missing)
    confidence = "LOW" if known < 4 or payload.get("data_quality") == "poor" else "MEDIUM" if known < 7 else "HIGH"
    return RiskResult(score, band, confidence, reasons, missing)
