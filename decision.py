def decide(score, history, learned):

    if score < 2:
        return {"state": "LOW", "confidence": "LOW", "trend": "STABLE", "action": "Normal"}

    if score < 5:
        return {"state": "MODERATE", "confidence": "MEDIUM", "trend": "STABLE", "action": "Observe"}

    delta = history[-1] - history[-2] if len(history) >= 2 else 0
    trend = "INCREASING" if delta > 1 else "STABLE"

    if learned:
        if score >= learned["high"]:
            return {"state": "CRITICAL", "confidence": "HIGH", "trend": trend, "action": "Restrict entry"}

        if score >= learned["moderate"]:
            return {"state": "HIGH", "confidence": "HIGH", "trend": trend, "action": "Control crowd"}

    return {"state": "HIGH", "confidence": "MEDIUM", "trend": trend, "action": "Monitor"}