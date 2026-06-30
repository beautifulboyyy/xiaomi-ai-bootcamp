import json
import sqlite3


PRESET_JDS = [
    {
        "title": "AI 应用开发工程师",
        "education_requirement": "本科",
        "experience_requirement": "应届",
        "required_skills": ["Python", "LLM", "RAG", "FastAPI"],
        "bonus_skills": ["LangChain", "向量数据库", "Docker"],
        "responsibilities": "负责 RAG、LLM 应用、知识库问答系统开发。",
        "requirements": "熟悉 Python 和 AI 应用开发，有完整项目经验优先。",
    },
    {
        "title": "后端工程师",
        "education_requirement": "本科",
        "experience_requirement": "1-3年",
        "required_skills": ["Python", "FastAPI", "SQLite", "REST API"],
        "bonus_skills": ["Docker", "异步编程"],
        "responsibilities": "负责服务端接口、数据库和业务系统稳定性。",
        "requirements": "熟悉 Web 后端开发，能独立设计和实现 API。",
    },
    {
        "title": "数据分析师",
        "education_requirement": "本科",
        "experience_requirement": "不限",
        "required_skills": ["SQL", "Python", "数据分析"],
        "bonus_skills": ["BI", "机器学习"],
        "responsibilities": "负责指标体系、报表分析和业务洞察。",
        "requirements": "有数据处理经验，能把业务问题转化为分析任务。",
    },
    {
        "title": "算法实习生",
        "education_requirement": "硕士",
        "experience_requirement": "应届",
        "required_skills": ["Python", "PyTorch", "机器学习"],
        "bonus_skills": ["论文", "大模型评测"],
        "responsibilities": "参与模型实验、评估和应用落地。",
        "requirements": "机器学习基础扎实，有实验复现或项目经验。",
    },
    {
        "title": "AI 产品经理",
        "education_requirement": "本科",
        "experience_requirement": "1-3年",
        "required_skills": ["需求分析", "原型设计", "AI 产品"],
        "bonus_skills": ["Prompt Engineering", "数据分析"],
        "responsibilities": "负责 AI 产品需求分析、原型设计和项目推进。",
        "requirements": "理解 AI 应用边界，能与技术团队高效协作。",
    },
]


def seed_preset_jds(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM job_descriptions WHERE is_preset = 1").fetchone()[0]
    if count:
        return
    for jd in PRESET_JDS:
        conn.execute(
            """
            INSERT INTO job_descriptions (
              title, education_requirement, experience_requirement,
              required_skills_json, bonus_skills_json, responsibilities,
              requirements, is_preset
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                jd["title"],
                jd["education_requirement"],
                jd["experience_requirement"],
                json.dumps(jd["required_skills"], ensure_ascii=False),
                json.dumps(jd["bonus_skills"], ensure_ascii=False),
                jd["responsibilities"],
                jd["requirements"],
            ),
        )
