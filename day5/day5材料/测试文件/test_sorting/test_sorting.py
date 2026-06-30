"""
粗筛排序性能测试
测试内容：20 份简历 + 1 份 JD → 并发 AI 打分 → 排名 → 输出耗时
"""

import asyncio
import json
import time
import sys
import os
from pathlib import Path

# 加载 .env（项目根目录）
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from openai import AsyncOpenAI
from test_data import JD_TEXT, RESUMES, JD

# ============================================================
# 配置
# ============================================================

CONCURRENCY = 10  # 最大并发数

SCORING_PROMPT = """你是一位资深 HR 的 AI 助手，负责对简历进行初筛打分。

## 岗位描述（JD）
{jd_text}

## 候选人简历
{resume_text}

## 打分要求

请根据 JD 对该候选人进行 3 个维度的打分（1-10 分），并输出 JSON 格式。

### 打分维度

1. **硬性匹配**：学历是否达标、经验年限是否满足、必备技能掌握几个
2. **岗位适配**：项目经历与岗位的相关度、深度、工作/实习经历的匹配程度
3. **信息质量**：简历描述是否清晰、具体、可信，有没有模糊、夸大或堆砌

### 输出格式（严格 JSON）

{{
  "candidate_name": "候选人姓名",
  "硬性匹配": {{
    "score": 7,
    "reason": "具体理由",
    "confidence": "high/medium/low"
  }},
  "岗位适配": {{
    "score": 8,
    "reason": "具体理由",
    "confidence": "high/medium/low"
  }},
  "信息质量": {{
    "score": 6,
    "reason": "具体理由",
    "confidence": "high/medium/low"
  }}
}}

注意事项：
- score 为 1-10 的整数
- reason 要具体，引用简历中的实际内容
- confidence 表示你对这个评分的确定程度
- 只输出 JSON，不要有其他文字"""

# 默认权重
DEFAULT_WEIGHTS = {
    "硬性匹配": 0.3,
    "岗位适配": 0.5,
    "信息质量": 0.2,
}


# ============================================================
# AI 调用
# ============================================================

async def score_resume(client: AsyncOpenAI, resume_text: str, idx: int) -> dict:
    """对单份简历调用 AI 打分"""
    prompt = SCORING_PROMPT.format(jd_text=JD_TEXT, resume_text=resume_text)

    start = time.time()
    try:
        response = await client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "MiMo"),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        elapsed = time.time() - start
        content = response.choices[0].message.content
        result = json.loads(content)
        result["_elapsed"] = round(elapsed, 2)
        result["_success"] = True
        result["_index"] = idx
        return result
    except Exception as e:
        elapsed = time.time() - start
        return {
            "_index": idx,
            "_elapsed": round(elapsed, 2),
            "_success": False,
            "_error": str(e),
            "candidate_name": f"简历#{idx+1}",
        }


async def run_scoring() -> list:
    """并发打分所有简历"""
    client = AsyncOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )

    semaphore = asyncio.Semaphore(CONCURRENCY)

    async def limited_score(idx, resume):
        async with semaphore:
            return await score_resume(client, resume, idx)

    print(f"\n{'='*60}")
    print(f"开始打分：{len(RESUMES)} 份简历，最大并发 {CONCURRENCY}")
    print(f"{'='*60}\n")

    total_start = time.time()
    tasks = [limited_score(i, r) for i, r in enumerate(RESUMES)]
    results = await asyncio.gather(*tasks)
    total_elapsed = time.time() - total_start

    print(f"\n总耗时: {total_elapsed:.2f}s")
    return results, total_elapsed


# ============================================================
# 排名计算
# ============================================================

def calculate_rankings(results: list, weights: dict) -> list:
    """计算各维度排名和综合排名"""
    successful = [r for r in results if r.get("_success")]

    for r in successful:
        weighted_sum = 0
        for dim, weight in weights.items():
            score = r.get(dim, {}).get("score", 0)
            weighted_sum += score * weight
        r["_weighted_score"] = round(weighted_sum, 2)

    # 综合排名
    by_weighted = sorted(successful, key=lambda x: x["_weighted_score"], reverse=True)
    for rank, r in enumerate(by_weighted, 1):
        r["_rank_weighted"] = rank

    # 各维度排名
    for dim in ["硬性匹配", "岗位适配", "信息质量"]:
        by_dim = sorted(successful, key=lambda x: x.get(dim, {}).get("score", 0), reverse=True)
        for rank, r in enumerate(by_dim, 1):
            r[f"_rank_{dim}"] = rank

    return successful


# ============================================================
# 输出
# ============================================================

def print_results(results: list, total_elapsed: float):
    """打印测试结果"""
    successful = [r for r in results if r.get("_success")]
    failed = [r for r in results if not r.get("_success")]

    print(f"\n{'='*60}")
    print(f"测试结果汇总")
    print(f"{'='*60}")
    print(f"总简历数: {len(results)}")
    print(f"成功: {len(successful)} | 失败: {len(failed)}")
    print(f"总耗时: {total_elapsed:.2f}s")
    if successful:
        avg_time = sum(r["_elapsed"] for r in successful) / len(successful)
        max_time = max(r["_elapsed"] for r in successful)
        min_time = min(r["_elapsed"] for r in successful)
        print(f"单次调用 - 平均: {avg_time:.2f}s | 最慢: {max_time:.2f}s | 最快: {min_time:.2f}s")

    if failed:
        print(f"\n--- 失败详情 ---")
        for r in failed:
            print(f"  简历#{r['_index']+1}: {r.get('_error', 'unknown')}")

    # 综合排名表
    print(f"\n{'='*60}")
    print(f"综合排名（权重: 硬性匹配{DEFAULT_WEIGHTS['硬性匹配']:.0%} / 岗位适配{DEFAULT_WEIGHTS['岗位适配']:.0%} / 信息质量{DEFAULT_WEIGHTS['信息质量']:.0%}）")
    print(f"{'='*60}")
    print(f"{'排名':<4} {'姓名':<8} {'综合分':<8} {'硬性匹配':<10} {'岗位适配': <10} {'信息质量':<10} {'耗时':<6}")
    print(f"{'-'*60}")

    sorted_results = sorted(successful, key=lambda x: x["_rank_weighted"])
    for r in sorted_results:
        name = r.get("candidate_name", "?")[:6]
        w_score = r.get("_weighted_score", 0)
        s1 = r.get("硬性匹配", {}).get("score", "?")
        s2 = r.get("岗位适配", {}).get("score", "?")
        s3 = r.get("信息质量", {}).get("score", "?")
        elapsed = r.get("_elapsed", 0)
        rank = r.get("_rank_weighted", "?")
        print(f"{rank:<4} {name:<8} {w_score:<8} {s1:<10} {s2:<10} {s3:<10} {elapsed:<6}")

    # 打印每份简历的详细评分理由
    print(f"\n{'='*60}")
    print(f"详细评分")
    print(f"{'='*60}")
    for r in sorted_results:
        name = r.get("candidate_name", "?")
        print(f"\n【{name}】综合分: {r.get('_weighted_score', 0)}")
        for dim in ["硬性匹配", "岗位适配", "信息质量"]:
            d = r.get(dim, {})
            print(f"  {dim}: {d.get('score', '?')}/10 (置信:{d.get('confidence', '?')}) — {d.get('reason', '?')}")


# ============================================================
# 主流程
# ============================================================

async def main():
    # 检查配置
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    model = os.getenv("MODEL_NAME")

    if not api_key or api_key.startswith("sk-xxx"):
        print("错误: 请先在 .env 文件中配置 OPENAI_API_KEY")
        print("复制 .env.template 为 .env，填入真实的 API Key")
        sys.exit(1)

    print(f"配置检查:")
    print(f"  API Key: {api_key[:8]}...{api_key[-4:]}")
    print(f"  Base URL: {base_url}")
    print(f"  Model: {model}")
    print(f"  简历数: {len(RESUMES)}")
    print(f"  并发数: {CONCURRENCY}")

    # 1. 并发打分
    results, total_elapsed = await run_scoring()

    # 2. 计算排名
    ranked = calculate_rankings(results, DEFAULT_WEIGHTS)

    # 3. 输出结果
    print_results(results, total_elapsed)

    # 4. 保存结果到文件
    output_path = Path(__file__).parent / "results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(ranked, f, ensure_ascii=False, indent=2)
    print(f"\n详细结果已保存到: {output_path}")


if __name__ == "__main__":
    asyncio.run(main())
