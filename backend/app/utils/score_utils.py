def clamp_score(score: float, min_val: float = 0.0, max_val: float = 100.0) -> float:
    """Clamp score between min_val and max_val."""
    return max(min_val, min(max_val, score))


def round_score(score: float) -> int:
    """Round score to nearest integer clamped between 0 and 100."""
    return int(round(clamp_score(score, 0.0, 100.0)))


def get_ats_rating(score: int) -> str:
    """Return ATS rating label based on final 0-100 overall score."""
    if score >= 90:
        return "Excellent Match"
    elif score >= 75:
        return "Strong Match"
    elif score >= 60:
        return "Moderate Match"
    elif score >= 40:
        return "Weak Match"
    else:
        return "Poor Match"
