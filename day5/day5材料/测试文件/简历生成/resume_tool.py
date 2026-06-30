"""
简历 PDF 生成工具
用法: python resume_tool.py

交互式输入字段，自动生成简历 PDF
"""

from fpdf import FPDF
from pathlib import Path
import json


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

    def _section_title(self, text):
        self.ln(3)
        self.set_font("hei", "", 13)
        self.set_text_color(42, 92, 170)
        self.cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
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


def input_list(prompt: str, min_items: int = 1) -> list[str]:
    """输入多行列表，空行结束"""
    print(f"{prompt}（每行一条，空行结束）:")
    items = []
    while True:
        line = input("> ").strip()
        if not line:
            if len(items) >= min_items:
                break
            print(f"至少需要 {min_items} 条，请继续输入")
            continue
        items.append(line)
    return items


def input_projects() -> list[dict]:
    """输入项目经历"""
    projects = []
    print("\n=== 输入项目经历（输入 'done' 结束）===")

    while True:
        print(f"\n--- 项目 {len(projects) + 1} ---")
        name = input("项目名称（输入 done 结束）: ").strip()
        if name.lower() == 'done':
            if not projects:
                print("至少需要一个项目")
                continue
            break

        description = input("项目描述: ").strip()
        highlights = input_list("项目亮点", min_items=1)

        projects.append({
            "name": name,
            "description": description,
            "highlights": highlights
        })

    return projects


def input_experience() -> list[dict]:
    """输入工作/实习经历"""
    experience = []
    print("\n=== 输入工作/实习经历（输入 'done' 结束）===")

    while True:
        print(f"\n--- 经历 {len(experience) + 1} ---")
        company = input("公司名称（输入 done 结束）: ").strip()
        if company.lower() == 'done':
            break

        role = input("职位: ").strip()
        duration = input("时间（如 2023.06-至今）: ").strip()
        details = input_list("工作内容/成果", min_items=1)

        experience.append({
            "company": company,
            "role": role,
            "duration": duration,
            "details": details
        })

    return experience


def input_education() -> list[dict]:
    """输入教育背景"""
    education = []
    print("\n=== 输入教育背景 ===")

    while True:
        print(f"\n--- 学历 {len(education) + 1} ---")
        school = input("学校名称（输入 done 结束）: ").strip()
        if school.lower() == 'done':
            if not education:
                print("至少需要一条教育背景")
                continue
            break

        major = input("专业: ").strip()
        degree = input("学历（本科/硕士/博士/大专）: ").strip()
        year = input("年份（如 2020-2024）: ").strip()
        extra = input("其他信息（GPA/奖学金等，可选）: ").strip()

        edu = {
            "school": school,
            "major": major,
            "degree": degree,
            "year": year,
        }
        if extra:
            edu["extra"] = extra

        education.append(edu)

    return education


def collect_resume_data() -> dict:
    """收集简历数据"""
    print("\n" + "="*50)
    print("简历生成工具")
    print("="*50)

    # 基本信息
    print("\n=== 基本信息 ===")
    name = input("姓名: ").strip()
    position = input("应聘岗位: ").strip()
    phone = input("手机号: ").strip()
    email = input("邮箱: ").strip()

    # 教育背景
    education = input_education()

    # 专业技能
    print("\n=== 专业技能 ===")
    skills = input_list("技能", min_items=1)

    # 项目经历
    projects = input_projects()

    # 工作经历
    experience = input_experience()

    # 自我评价
    print("\n=== 自我评价 ===")
    self_intro = input("自我评价（可选，直接回车跳过）: ").strip()

    return {
        "name": name,
        "position": position,
        "phone": phone,
        "email": email,
        "education": education,
        "skills": skills,
        "projects": projects,
        "experience": experience,
        "self_intro": self_intro if self_intro else None
    }


def generate_pdf(data: dict, output_dir: str = None) -> str:
    """生成 PDF 文件"""
    if output_dir is None:
        output_dir = str(Path(__file__).parent / "generated")

    Path(output_dir).mkdir(exist_ok=True)

    filename = f'{data["name"]}-简历.pdf'
    pdf_path = str(Path(output_dir) / filename)

    pdf = ResumePDF()
    pdf.render(data)
    pdf.output(pdf_path)

    return pdf_path


def save_template(data: dict, template_name: str):
    """保存为模板（JSON）"""
    template_dir = Path(__file__).parent / "templates"
    template_dir.mkdir(exist_ok=True)

    template_path = template_dir / f"{template_name}.json"
    with open(template_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return str(template_path)


def load_template(template_name: str) -> dict:
    """加载模板"""
    template_path = Path(__file__).parent / "templates" / f"{template_name}.json"
    with open(template_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    print("\n简历 PDF 生成工具")
    print("-" * 30)
    print("1. 交互式创建新简历")
    print("2. 从模板加载并修改")
    print("3. 批量生成（从 JSON 文件）")
    print("-" * 30)

    choice = input("请选择模式 (1/2/3): ").strip()

    if choice == "1":
        # 交互式创建
        data = collect_resume_data()

        # 询问是否保存为模板
        save = input("\n是否保存为模板？(y/n): ").strip().lower()
        if save == 'y':
            template_name = input("模板名称: ").strip()
            template_path = save_template(data, template_name)
            print(f"模板已保存: {template_path}")

        # 生成 PDF
        pdf_path = generate_pdf(data)
        print(f"\n✅ 简历已生成: {pdf_path}")

    elif choice == "2":
        # 从模板加载
        template_dir = Path(__file__).parent / "templates"
        if not template_dir.exists():
            print("暂无模板，请先创建简历并保存为模板")
            return

        templates = list(template_dir.glob("*.json"))
        if not templates:
            print("暂无模板，请先创建简历并保存为模板")
            return

        print("\n可用模板:")
        for i, t in enumerate(templates, 1):
            print(f"{i}. {t.stem}")

        idx = int(input("\n选择模板编号: ").strip()) - 1
        if 0 <= idx < len(templates):
            data = load_template(templates[idx].stem)

            print(f"\n已加载模板: {data['name']} - {data['position']}")
            modify = input("是否修改？(y/n): ").strip().lower()

            if modify == 'y':
                print("\n直接回车保留原值，输入新值修改")
                data['name'] = input(f"姓名 [{data['name']}]: ").strip() or data['name']
                data['position'] = input(f"岗位 [{data['position']}]: ").strip() or data['position']
                # 可以继续添加更多字段的修改...

            pdf_path = generate_pdf(data)
            print(f"\n✅ 简历已生成: {pdf_path}")
        else:
            print("无效的选择")

    elif choice == "3":
        # 批量生成
        json_path = input("JSON 文件路径: ").strip()
        if not Path(json_path).exists():
            print(f"文件不存在: {json_path}")
            return

        with open(json_path, 'r', encoding='utf-8') as f:
            resumes = json.load(f)

        print(f"\n开始生成 {len(resumes)} 份简历...")
        for data in resumes:
            pdf_path = generate_pdf(data)
            print(f"  ✓ {data['name']}")

        print(f"\n✅ 完成！共生成 {len(resumes)} 份简历")

    else:
        print("无效的选择")


if __name__ == "__main__":
    main()
