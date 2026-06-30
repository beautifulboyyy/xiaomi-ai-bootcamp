import { test, expect } from "./fixtures";

test.describe("归档评估页", () => {
  test.beforeEach(async ({ page, mockAll }) => {
    await mockAll();
    // 进入工作台后跳转到归档页
    await page.goto("/");
    await page.evaluate(() => localStorage.setItem("resume-screening-session-id", "99"));
    await page.reload();
    await page.getByText("归档评估").click();
    await expect(page.getByText("返回排名")).toBeVisible();
  });

  test("展示归档状态 tab", async ({ page }) => {
    await expect(page.getByText("候选", { exact: true })).toBeVisible();
    await expect(page.getByText("待定", { exact: true })).toBeVisible();
    await expect(page.getByText("淘汰", { exact: true })).toBeVisible();
  });

  test("归档状态 tab 保持紧凑横向筛选样式", async ({ page }) => {
    const tab = page.locator(".archiveTabs .archiveTabButton").filter({ hasText: "候选" });
    const box = await tab.boundingBox();

    expect(box?.height).toBeLessThanOrEqual(44);
    expect(box?.width).toBeLessThanOrEqual(84);
  });

  test("归档状态 tab 没有外层白色底框", async ({ page }) => {
    const tabs = page.locator(".archiveTabs");

    await expect(tabs).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
    await expect(tabs).toHaveCSS("border-top-style", "none");
  });

  test("切换归档状态筛选", async ({ page }) => {
    await page.getByText("候选", { exact: true }).first().click();
    // 候选列表应加载
    await expect(page.getByText("张三")).toBeVisible();
  });

  test("选择候选人进行对比", async ({ page }) => {
    // 点击候选 tab 加载列表
    await page.getByText("候选", { exact: true }).first().click();
    await page.getByRole("button", { name: /张三/ }).click();

    // 选中后应有图表区域
    await expect(page.locator("canvas").first()).toBeVisible();
  });

  test("生成 AI 建议", async ({ page }) => {
    await page.getByText("候选", { exact: true }).first().click();
    await page.getByText("张三").click();

    // 点生成建议
    await page.getByText("生成建议").click();

    // 建议面板显示内容
    await expect(page.getByText("推荐动作")).toBeVisible();
    await expect(page.getByText("关键结论")).toBeVisible();
    await expect(page.getByText("张三综合素质突出")).toBeVisible();
    await expect(page.getByText("985背景")).toBeVisible();
    await expect(page.getByText("请描述你最复杂的项目经历")).toBeVisible();
  });

  test("AI 建议横向放在图表底部", async ({ page }) => {
    await page.getByText("候选", { exact: true }).first().click();
    await page.getByText("张三").click();
    await page.getByText("生成建议").click();
    await expect(page.getByText("推荐动作")).toBeVisible();

    const chartBox = await page.locator(".chartGrid").boundingBox();
    const adviceBox = await page.locator(".archiveAdviceSection .advicePanel").boundingBox();

    expect(adviceBox?.y).toBeGreaterThan((chartBox?.y ?? 0) + (chartBox?.height ?? 0) - 1);
    expect(adviceBox?.width).toBeGreaterThan(700);
  });

  test("生成后的 AI 建议不会因误点候选人而消失", async ({ page }) => {
    await page.getByText("候选", { exact: true }).first().click();
    await page.getByRole("button", { name: /张三/ }).click();
    await page.getByText("生成建议").click();
    await expect(page.getByText("张三综合素质突出")).toBeVisible();

    await page.getByRole("button", { name: /张三/ }).click();

    await expect(page.getByText("张三综合素质突出")).toBeVisible();
    await expect(page.getByText("基于上次选择")).toBeVisible();
  });

  test("提交建议反馈", async ({ page }) => {
    await page.getByText("候选", { exact: true }).first().click();
    await page.getByText("张三").click();
    await page.getByText("生成建议").click();

    // 等建议出来
    await expect(page.getByText("张三综合素质突出")).toBeVisible();

    // 填反馈
    await page.getByPlaceholder("补充你对这条建议的判断").fill("同意建议");

    // 点认可
    await page.getByText("认可建议").click();
  });

  test("返回排名页", async ({ page }) => {
    await page.getByText("返回排名").click();
    await expect(page.getByText("开始评分")).toBeVisible();
  });
});
