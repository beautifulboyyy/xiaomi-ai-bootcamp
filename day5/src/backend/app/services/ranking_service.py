from app.services.tag_service import generate_tags

DIMENSION_COLUMNS = {
    "education": "education_score",
    "project": "project_score",
    "internship": "internship_score",
    "skill": "skill_score",
}


def calculate_overall(score: dict, weights: dict[str, int]) -> float:
    total = (
        score["education_score"] * weights["education"]
        + score["project_score"] * weights["project"]
        + score["internship_score"] * weights["internship"]
        + score["skill_score"] * weights["skill"]
    )
    return round(total / 100, 2)


def rank_scores(scores: list[dict], weights: dict[str, int], sort_by: str = "overall") -> list[dict]:
    ranked = []
    for score in scores:
        item = dict(score)
        item["overall_score"] = calculate_overall(score, weights)
        item["tags"] = generate_tags(item)
        ranked.append(item)
    if sort_by == "overall":
        key = lambda item: (-item["overall_score"], item["candidate_name"])
    else:
        column = DIMENSION_COLUMNS[sort_by]
        key = lambda item: (-item[column], -item["overall_score"], item["candidate_name"])
    ranked.sort(key=key)
    for index, item in enumerate(ranked, start=1):
        item["rank"] = index
    return ranked


def validate_weight_keys(weights: dict[str, int]) -> None:
    expected = {"education", "project", "internship", "skill"}
    if set(weights) != expected:
        raise ValueError("Invalid weight keys")


def validate_weights(weights: dict[str, int]) -> None:
    validate_weight_keys(weights)
    if sum(weights.values()) != 100:
        raise ValueError("Weights must sum to 100")


def normalize_weights(current: dict[str, int], changed_key: str, changed_value: int) -> dict[str, int]:
    validate_weight_keys(current)
    if changed_key not in current:
        raise ValueError("Invalid weight key")
    next_weights = dict(current)
    next_weights[changed_key] = max(0, min(100, int(changed_value)))
    total = sum(next_weights.values())
    others = [key for key in next_weights if key != changed_key]

    if total > 100:
        overflow = total - 100
        for key in sorted(others, key=lambda item: next_weights[item], reverse=True):
            reduction = min(next_weights[key], overflow)
            next_weights[key] -= reduction
            overflow -= reduction
            if overflow == 0:
                break
    elif total < 100:
        deficit = 100 - total
        target = max(others, key=lambda item: next_weights[item])
        next_weights[target] += deficit

    return next_weights
