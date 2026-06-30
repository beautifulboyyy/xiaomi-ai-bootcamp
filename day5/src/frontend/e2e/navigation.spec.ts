import { test, expect } from "./fixtures";

test.describe("全局导航", () => {
  test.beforeEach(async ({ mockAll }) => {
    await mockAll();
  });

  test("完整导航链路：首页→工作台→归档→返回", async ({ page }) => {
    // 首页
    await page.goto("/");
    await expect(page.getByText("后端开发工程师")).toBeVisible();

    // 进入筛选 → 工作台
    await page.getByText("进入筛选").first().click();
    await expect(page.getByText("开始评分")).toBeVisible();

    // 进入归档评估
    await page.getByText("归档评估").click();
    await expect(page.getByText("返回排名")).toBeVisible();

    // 返回排名
    await page.getByText("返回排名").click();
    await expect(page.getByText("开始评分")).toBeVisible();

    // 返回 JD 首页
    await page.getByText("返回 JD").click();
    await expect(page.getByText("新建 JD")).toBeVisible();
  });

  test("localStorage 恢复 session 直接进入工作台", async ({ page }) => {
    await page.goto("/");
    // 写入 session ID
    await page.evaluate(() => localStorage.setItem("resume-screening-session-id", "99"));
    // 刷新
    await page.reload();

    // 应直接进入工作台而非首页
    await expect(page.getByText("开始评分")).toBeVisible();
    await expect(page.getByText("新建 JD")).not.toBeVisible();
  });

  test("清除 session 后回到首页", async ({ page }) => {
    await page.goto("/");
    await page.evaluate(() => localStorage.setItem("resume-screening-session-id", "99"));
    await page.reload();

    // 在工作台点返回 JD
    await page.getByText("返回 JD").click();

    // 应回到首页，session 被清除
    await expect(page.getByText("新建 JD")).toBeVisible();

    // 刷新后也不应恢复
    await page.reload();
    await expect(page.getByText("新建 JD")).toBeVisible();
  });
});
