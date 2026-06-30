"""
流式推送验证测试
模拟实时排行榜：每完成一个 AI 调用，立刻输出结果并重排排行榜
"""

import asyncio
import json
import time
import os
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from openai import AsyncOpenAI
from test_data import JD_TEXT, RESUMES

CONCURRENCY = 5  # 降低并发，避免 429
MAX_RETRIES = 3   # 429 重试次数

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

WEIGHTS = {"硬性匹配": 0.3, "岗位适配": 0.5, "信息质量": 0.2}


def calc_weighted(result):
    total = 0
    for dim, w in WEIGHTS.items():
        total += result.get(dim, {}).get("score", 0) * w
    return round(total, 2)


def print_leaderboard(board, new_name=None):
    """打印当前排行榜，新来的标记 ⬅ NEW"""
    sorted_board = sorted(board, key=lambda x: x["weighted"], reverse=True)
    print(f"\n  {'排名':<4} {'姓名':<8} {'综合分':<8} {'硬性':<6} {'适配':<6} {'质量':<6} {'耗时':<6}")
    print(f"  {'─'*50}")
    for i, r in enumerate(sorted_board, 1):
        flag = " ⬅ NEW" if r["name"] == new_name else ""
        print(f"  {i:<4} {r['name']:<8} {r['weighted']:<8} {r['硬性匹配']:<6} {r['岗位适配']:<6} {r['信息质量']:<6} {r['elapsed']:<6}{flag}")


async def score_one(client, semaphore, resume_text, idx):
    """打分一份简历，遇到 429 自动重试"""
    prompt = SCORING_PROMPT.format(jd_text=JD_TEXT, resume_text=resume_text)
    start = time.time()

    async with semaphore:
        for attempt in range(MAX_RETRIES + 1):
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
                result["_retries"] = attempt
                return result
            except Exception as e:
                if "429" in str(e) and attempt < MAX_RETRIES:
                    wait = 2 ** attempt  # 1s, 2s, 4s 退避
                    print(f"  ⏳ 简历#{idx+1} 被限流，等待 {wait}s 后重试 ({attempt+1}/{MAX_RETRIES})")
                    await asyncio.sleep(wait)
                    continue
                elapsed = time.time() - start
                return {
                    "_index": idx,
                    "_elapsed": round(elapsed, 2),
                    "_success": False,
                    "_error": str(e),
                    "candidate_name": f"简历#{idx+1}",
                }


async def main():
    client = AsyncOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
    )
    semaphore = asyncio.Semaphore(CONCURRENCY)

    print(f"{'='*60}")
    print(f"流式推送测试：{len(RESUMES)} 份简历，并发 {CONCURRENCY}，429 自动重试 {MAX_RETRIES} 次")
    print(f"每完成一个立刻更新排行榜")
    print(f"{'='*60}")

    total_start = time.time()

    # 创建所有任务
    tasks = [
        asyncio.create_task(score_one(client, semaphore, r, i))
        for i, r in enumerate(RESUMES)
    ]

    # 实时收集结果，谁先完成谁先显示
    board = []
    completed = 0

    for coro in asyncio.as_completed(tasks):
        result = await coro
        completed += 1

        if result.get("_success"):
            name = result.get("candidate_name", "?")
            elapsed = result.get("_elapsed", 0)

            # 计算加权分
            weighted = calc_weighted(result)

            # 加入排行榜
            board.append({
                "name": name,
                "weighted": weighted,
                "硬性匹配": result.get("硬性匹配", {}).get("score", 0),
                "岗位适配": result.get("岗位适配", {}).get("score", 0),
                "信息质量": result.get("信息质量", {}).get("score", 0),
                "elapsed": f"{elapsed}s",
            })

            retries = result.get("_retries", 0)
            retry_info = f" (重试{retries}次)" if retries > 0 else ""
            print(f"\n✅ [{completed}/{len(RESUMES)}] {name} 到达！综合分: {weighted}  (耗时: {elapsed}s){retry_info}")
            print_leaderboard(board, new_name=name)
        else:
            name = result.get("candidate_name", "?")
            print(f"\n❌ [{completed}/{len(RESUMES)}] {name} 失败: {result.get('_error', '?')}")

    total_elapsed = time.time() - total_start
    print(f"\n{'='*60}")
    print(f"全部完成！总耗时: {total_elapsed:.2f}s")
    print(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(main())
