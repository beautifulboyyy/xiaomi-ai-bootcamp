"""
批量生成简历 PDF（固定模板版）
用法: python generate_resumes.py

模板固定，只需修改 RESUMES 数据即可
"""

from fpdf import FPDF
from pathlib import Path


# ============================================================
# 固定模板 PDF 类
# ============================================================

class ResumePDF(FPDF):
    FONT_PATH = "C:/Windows/Fonts/simhei.ttf"

    def __init__(self):
        super().__init__()
        self.add_font("hei", "", self.FONT_PATH)
        self.set_auto_page_break(auto=True, margin=20)

    def render(self, data: dict):
        self.add_page()
        self.set_margins(25, 25, 25)

        # ── 姓名 ──
        self.set_font("hei", "", 20)
        self.cell(0, 12, data["name"], new_x="LMARGIN", new_y="NEXT")

        # ── 岗位 + 联系方式 ──
        self.set_font("hei", "", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, f'应聘岗位：{data["position"]}', new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 6, f'手机：{data["phone"]}  |  邮箱：{data["email"]}', new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(4)

        # ── 教育背景 ──
        self._section_title("教育背景")
        for e in data.get("education", []):
            self._item_title(f'{e["school"]}  |  {e["major"]}  |  {e["degree"]}  |  {e["year"]}')
            if e.get("extra"):
                self._item_meta(e["extra"])

        # ── 专业技能 ──
        self._section_title("专业技能")
        for s in data.get("skills", []):
            self._bullet(s)

        # ── 项目经历 ──
        self._section_title("项目经历")
        for p in data.get("projects", []):
            self._item_title(p["name"])
            self._item_desc(p["description"])
            for h in p.get("highlights", []):
                self._bullet(h, indent=5)
            self.ln(2)

        # ── 工作经历 ──
        if data.get("experience"):
            self._section_title("工作/实习经历")
            for ex in data["experience"]:
                self._item_title(f'{ex["company"]}  |  {ex["role"]}  |  {ex["duration"]}')
                for d in ex.get("details", []):
                    self._bullet(d, indent=5)
                self.ln(2)

        # ── 自我评价 ──
        if data.get("self_intro"):
            self._section_title("自我评价")
            self._item_desc(data["self_intro"])

    # ── 排版组件 ──

    def _section_title(self, text):
        self.ln(3)
        self.set_font("hei", "", 13)
        self.set_text_color(42, 92, 170)
        self.cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
        # 下划线
        y = self.get_y()
        self.set_draw_color(42, 92, 170)
        self.line(25, y, 185, y)
        self.set_text_color(0, 0, 0)
        self.ln(3)

    def _item_title(self, text):
        self.set_font("hei", "", 11)
        self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")

    def _item_meta(self, text):
        self.set_font("hei", "", 9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)

    def _item_desc(self, text):
        self.set_font("hei", "", 10)
        self.multi_cell(0, 6, text)
        self.ln(1)

    def _bullet(self, text, indent=0):
        self.set_font("hei", "", 9)
        self.set_x(25 + indent)
        self.cell(4, 5, "-")
        self.set_x(29 + indent)
        self.multi_cell(160 - indent, 5, text)
        self.ln(1)


# ============================================================
# 简历数据（改这里就行，格式固定）
# ============================================================

RESUMES = [
    {
        "name": "张伟",
        "position": "AI 应用开发工程师",
        "phone": "138-0000-1111",
        "email": "zhangwei@example.com",
        "education": [
            {"school": "XX 职业技术学院", "major": "软件技术", "degree": "大专", "year": "2021-2024", "extra": "GPA: 2.8/4.0"}
        ],
        "skills": [
            "熟悉 Python、Java、JavaScript、TypeScript、Go、Rust、C++",
            "精通 TensorFlow、PyTorch、PaddlePaddle、Hugging Face Transformers",
            "掌握 LangChain、LlamaIndex、AutoGen、CrewAI 等大模型框架",
            "熟悉 RAG、Fine-tuning、Prompt Engineering、Agent 开发",
            "了解 Docker、K8s、AWS、Azure、GCP 云原生部署",
        ],
        "projects": [
            {"name": "智能客服系统（课程设计）", "description": "使用 Python + Flask 搭建简单问答系统", "highlights": [
                "调用百度 AI API 实现意图识别", "项目周期 2 周，团队 4 人"
            ]},
            {"name": "个人博客搭建", "description": "使用 Hexo 框架搭建个人技术博客", "highlights": [
                "部署在 GitHub Pages，基于开源主题修改样式"
            ]},
        ],
        "experience": [],
        "self_intro": "对 AI 技术充满热情，自学能力强，关注前沿技术动态。",
    },
    {
        "name": "李芳",
        "position": "AI 应用开发工程师",
        "phone": "139-0000-2222",
        "email": "lifang@example.com",
        "education": [
            {"school": "XX 学院", "major": "计算机科学与技术", "degree": "本科", "year": "2020-2024", "extra": "GPA: 3.5/4.0 | 校级奖学金（大三、大四）"}
        ],
        "skills": [
            "Python（3 年日常使用）",
            "PyTorch（独立训练过分类、生成模型）",
            "LangChain + 向量数据库（Chroma / Milvus）构建过 RAG 系统",
            "熟悉 Prompt Engineering，能写结构化 Prompt 做复杂任务拆解",
            "SQL 基础扎实，能写复杂查询和窗口函数",
        ],
        "projects": [
            {"name": "法律文书智能检索与问答系统（独立开发，4 个月）", "description": "为某小型律所内部使用，解决律师查找案例效率低的问题", "highlights": [
                "用 Sentence-BERT 对 2 万份判决书做 embedding，存入 Milvus",
                "用 LangChain 搭建 RAG 链路，接入 ChatGLM-6B 做生成",
                "做了分段策略对比，语义切分效果好 23%（200 条 QA 评测）",
                "律所 3 名律师试用 1 个月，日均查询 15 次，准确率约 78%"
            ]},
            {"name": "电商评论情感分析与摘要（毕业设计，5 个月）", "description": "爬取京东 3C 品类 10 万条评论数据", "highlights": [
                "BERT-base 情感分类 F1=0.89，T5 摘要 ROUGE-L=0.41",
                "对比不同 Prompt 策略对 GPT-3.5 摘要效果的影响",
                "2.8 万字论文，查重率 12%"
            ]},
        ],
        "experience": [
            {"company": "某 AI 创业公司", "role": "算法实习生", "duration": "2023.06-2023.12（6 个月）", "details": [
                "参与公司内部知识库问答系统的迭代",
                "优化 chunk 策略和 rerank 模块，Top-5 召回率从 71% 提升到 83%",
                "独立写评估脚本，自动化跑 500 条测试 QA"
            ]},
        ],
        "self_intro": "动手能力强，习惯用实验数据说话。不追求技术栈广度，把 PyTorch + LangChain 这条线吃透。",
    },
    {
        "name": "王浩然",
        "position": "AI 应用开发工程师",
        "phone": "136-0000-3333",
        "email": "wanghaoran@example.com",
        "education": [
            {"school": "985 某高校", "major": "人工智能", "degree": "本科", "year": "2020-2024", "extra": "GPA: 3.2/4.0 | CET-6: 520"}
        ],
        "skills": [
            "Python、C++",
            "了解 PyTorch，上过深度学习课程",
            "学过机器学习、数据结构、操作系统等课程",
        ],
        "projects": [
            {"name": "基于 ResNet 的图像分类（课程大作业）", "description": "使用 PyTorch 复现 ResNet-18 在 CIFAR-10 上的训练", "highlights": [
                "参考 GitHub 开源代码完成，准确率 93%", "团队 3 人，负责数据预处理部分"
            ]},
            {"name": "校园二手交易平台（软件工程课程设计）", "description": "使用 Spring Boot + MySQL 搭建后端", "highlights": [
                "实现用户注册、商品发布、搜索等基础功能", "项目中未涉及 AI 相关功能"
            ]},
        ],
        "experience": [
            {"company": "某大厂", "role": "后端开发实习生", "duration": "2023.07-2023.09（3 个月）", "details": [
                "参与内部管理系统的后端开发", "使用 Java + Spring Boot 编写 CRUD 接口"
            ]},
        ],
        "self_intro": "学习能力强，基础扎实，希望在 AI 方向深入发展。",
    },
    {
        "name": "陈思雨",
        "position": "AI 应用开发工程师",
        "phone": "137-0000-4444",
        "email": "chensiyu@example.com",
        "education": [
            {"school": "某大学", "major": "计算机相关专业", "degree": "本科", "year": "毕业年份未注明", "extra": ""}
        ],
        "skills": ["会用 Python", "用过一些 AI 相关的工具和平台", "有项目经验"],
        "projects": [
            {"name": "某智能问答项目", "description": "参与了公司内部的一个 AI 问答项目", "highlights": [
                "负责了部分模块的开发工作", "取得了一定的效果提升"
            ]},
            {"name": "数据分析相关工作", "description": "做过一些数据处理和分析的工作", "highlights": [
                "使用过常见的数据分析工具"
            ]},
        ],
        "experience": [
            {"company": "某公司", "role": "技术岗位", "duration": "具体时间不详", "details": [
                "参与 AI 相关项目", "详情可面试沟通"
            ]},
        ],
        "self_intro": "有相关经验，细节面试详聊。",
    },
    {
        "name": "刘洋",
        "position": "AI 应用开发工程师",
        "phone": "135-0000-5555",
        "email": "liuyang@example.com",
        "education": [
            {"school": "XX 理工大学", "major": "机械工程", "degree": "本科", "year": "2018-2022", "extra": "辅修计算机科学与技术 | GPA: 3.6/4.0（本专业）"}
        ],
        "skills": [
            "Python（自学 2 年，有 GitHub 项目）",
            "JavaScript / Node.js",
            "了解 PyTorch，跟过李宏毅深度学习课程",
            "熟悉 Git、Linux 基本操作",
            "有工程思维，做过机械设计的有限元分析",
        ],
        "projects": [
            {"name": "工业缺陷检测系统（自学项目，3 个月）", "description": "用 YOLOv8 对工厂零件图片做缺陷检测", "highlights": [
                "自己标注 500 张图片，训练 mAP 达到 0.76",
                "技术博客阅读量 2000+，GitHub 35 stars"
            ]},
            {"name": "个人 AI 助手（进行中）", "description": "用 LangChain + OpenAI API 搭建本地 PDF 问答工具", "highlights": [
                "实现基本 RAG 流程，正在优化 chunk 策略",
                "README 记录遇到的问题和下一步计划"
            ]},
        ],
        "experience": [
            {"company": "某制造企业", "role": "机械工程师", "duration": "2022.07-2024.02（1.5 年）", "details": [
                "负责产品结构设计和工艺优化",
                "工作期间自学 Python 和 AI，决定转行",
                "离职后全职学习 AI 开发 4 个月"
            ]},
        ],
        "self_intro": "从机械转 AI，不是因为追风口，而是发现 AI 能解决我在制造业看到的真实问题。知道自己基础不如科班，但工程思维和动手能力是优势。",
    },
    {
        "name": "赵明远",
        "position": "Java 后端开发工程师",
        "phone": "188-0000-6666",
        "email": "zhaomingyuan@example.com",
        "education": [
            {"school": "武汉理工大学", "major": "软件工程", "degree": "本科", "year": "2019-2023", "extra": "GPA: 3.4/4.0 | CET-6: 545 | 优秀毕业生"}
        ],
        "skills": [
            "Java（4 年，熟悉 JUC、JVM 调优、GC 策略）",
            "Spring Boot / Spring Cloud（微服务架构实战经验）",
            "MySQL（索引优化、慢查询分析、分库分表方案设计）",
            "Redis（缓存穿透/击穿/雪崩处理、分布式锁实现）",
            "RabbitMQ / Kafka（消息队列使用与可靠性保障）",
            "Docker + K8s（CI/CD 流水线搭建，线上服务部署运维）",
            "Python（能写脚本和简单数据处理）",
        ],
        "projects": [
            {"name": "电商平台订单系统重构（核心项目，6 个月）", "description": "将单体 Spring MVC 应用拆分为 Spring Cloud 微服务架构，订单模块日均处理 50 万笔交易", "highlights": [
                "设计订单状态机，解决分布式事务一致性问题（最终一致性方案）",
                "引入 Redis 缓存热点商品数据，接口 P99 从 800ms 降至 120ms",
                "用 Kafka 做订单削峰，应对大促流量洪峰，系统零故障",
                "编写 200+ 单元测试，覆盖率 85%，上线后零 P0 故障"
            ]},
            {"name": "智能推荐服务（AI 结合项目，3 个月）", "description": "为电商首页接入推荐算法，负责工程侧实现", "highlights": [
                "对接算法团队的 TensorFlow Serving 模型，设计 A/B Test 框架",
                "用 Redis Sorted Set 实现实时用户画像存储，支持千万级用户",
                "推荐接口 QPS 从 500 优化到 3000，P99 < 50ms",
                "搭建推荐效果看板，用 ClickHouse 做实时数据分析"
            ]},
            {"name": "开源贡献", "description": "", "highlights": [
                "给 Spring Boot Starter 提过 1 个 PR（已合并），修复配置加载顺序问题",
                "GitHub 上维护一个 Java 面试知识库仓库，1200+ stars"
            ]},
        ],
        "experience": [
            {"company": "某电商公司", "role": "Java 后端开发", "duration": "2023.07-至今（2 年）", "details": [
                "负责订单、支付两个核心模块的开发与维护",
                "主导订单系统微服务化重构，服务可用性从 99.5% 提升到 99.95%",
                "参与技术选型评审，推动团队从 Dubbo 迁移到 Spring Cloud",
                "带 2 名初级工程师，负责 Code Review 和技术方案评审"
            ]},
        ],
        "self_intro": "工程驱动型开发者，信奉'能用数据说话就不用嘴说'。对高并发、分布式系统有实战经验，最近在补 AI 工程化的能力，想把推荐/搜索这类 AI 场景的工程落地做扎实。",
    },
]


def main():
    out_dir = Path(__file__).parent / "generated"
    out_dir.mkdir(exist_ok=True)

    for data in RESUMES:
        filename = f'{data["name"]}-简历.pdf'
        pdf_path = str(out_dir / filename)
        print(f"生成: {filename}")

        pdf = ResumePDF()
        pdf.render(data)
        pdf.output(pdf_path)

    print(f"\n完成！共 {len(RESUMES)} 份，输出到: {out_dir}")


if __name__ == "__main__":
    main()
