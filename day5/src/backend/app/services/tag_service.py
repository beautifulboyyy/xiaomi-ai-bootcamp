FAMOUS_SCHOOL_KEYWORDS = ("985", "211", "双一流", "清华", "北大", "复旦", "交大", "浙大", "中科大")
INTERNSHIP_KEYWORDS = ("两段", "多段", "多次", "实习", "大厂", "互联网")
MATCH_KEYWORDS = ("匹配", "高度相关", "相关度高", "符合 JD", "契合")


def _joined_text(score: dict) -> str:
    return " ".join(
        str(score.get(key) or "")
        for key in (
            "overall_summary",
            "education_summary",
            "project_summary",
            "internship_summary",
            "skill_summary",
        )
    )


def generate_tags(score: dict) -> list[str]:
    text = _joined_text(score)
    tags: list[str] = []
    if score.get("education_score", 0) >= 8 and any(keyword in text for keyword in FAMOUS_SCHOOL_KEYWORDS):
        tags.append("名校")
    if score.get("project_score", 0) >= 8:
        tags.append("项目强")
    if score.get("skill_score", 0) >= 8:
        tags.append("技能强")
    if score.get("internship_score", 0) >= 8 and any(keyword in text for keyword in INTERNSHIP_KEYWORDS):
        tags.append("实习多")
    if score.get("overall_score", 0) >= 8 and any(keyword in text for keyword in MATCH_KEYWORDS):
        tags.append("JD匹配")
    if any(score.get(key) == "low" for key in ("education_confidence", "project_confidence", "internship_confidence", "skill_confidence")):
        tags.append("风险待查")
    return tags[:5]
