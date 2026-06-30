from app.services.ranking_service import normalize_weights, rank_scores
from app.services.tag_service import generate_tags


def test_normalize_weights_reduces_highest_other_dimension():
    current = {"education": 15, "project": 35, "internship": 20, "skill": 30}
    normalized = normalize_weights(current, "education", 60)
    assert normalized == {"education": 60, "project": 0, "internship": 20, "skill": 20}
    assert sum(normalized.values()) == 100


def test_normalize_weights_increases_highest_other_dimension_when_lowered():
    current = {"education": 15, "project": 35, "internship": 20, "skill": 30}
    normalized = normalize_weights(current, "project", 20)
    assert normalized == {"education": 15, "project": 20, "internship": 20, "skill": 45}
    assert sum(normalized.values()) == 100


def test_generate_tags_from_score_data():
    score = {
        "overall_score": 8.6,
        "overall_summary": "985 高校硕士，项目和 JD 高度匹配。",
        "education_score": 9,
        "education_summary": "985 高校计算机硕士。",
        "education_confidence": "high",
        "project_score": 9,
        "project_summary": "推荐系统项目与岗位匹配。",
        "project_confidence": "high",
        "internship_score": 8,
        "internship_summary": "两段互联网实习。",
        "internship_confidence": "high",
        "skill_score": 9,
        "skill_summary": "Python、机器学习、推荐算法技能扎实。",
        "skill_confidence": "high",
    }
    assert generate_tags(score) == ["名校", "项目强", "技能强", "实习多", "JD匹配"]


def test_rank_scores_includes_tags():
    ranked = rank_scores(
        [
            {
                "candidate_name": "李芳",
                "education_score": 9,
                "education_summary": "985 高校硕士。",
                "education_confidence": "high",
                "project_score": 9,
                "project_summary": "项目和 JD 匹配。",
                "project_confidence": "high",
                "internship_score": 8,
                "internship_summary": "两段互联网实习。",
                "internship_confidence": "high",
                "skill_score": 9,
                "skill_summary": "Python 和推荐算法扎实。",
                "skill_confidence": "high",
                "overall_summary": "高度匹配。",
            }
        ],
        {"education": 15, "project": 35, "internship": 20, "skill": 30},
    )
    assert "JD匹配" in ranked[0]["tags"]
