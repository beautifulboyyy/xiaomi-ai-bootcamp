import pytest

from app.services.ranking_service import calculate_overall, rank_scores, validate_weights


SCORES = [
    {"candidate_name": "李芳", "education_score": 7, "project_score": 9, "internship_score": 8, "skill_score": 9},
    {"candidate_name": "王浩然", "education_score": 9, "project_score": 3, "internship_score": 4, "skill_score": 4},
]
WEIGHTS = {"education": 15, "project": 35, "internship": 20, "skill": 30}


def test_calculate_overall():
    assert calculate_overall(SCORES[0], WEIGHTS) == 8.5


def test_rank_overall():
    ranked = rank_scores(SCORES, WEIGHTS, "overall")
    assert ranked[0]["candidate_name"] == "李芳"
    assert ranked[0]["rank"] == 1


def test_rank_by_education():
    ranked = rank_scores(SCORES, WEIGHTS, "education")
    assert ranked[0]["candidate_name"] == "王浩然"


def test_validate_weights_rejects_bad_sum():
    with pytest.raises(ValueError):
        validate_weights({"education": 10, "project": 35, "internship": 20, "skill": 30})
