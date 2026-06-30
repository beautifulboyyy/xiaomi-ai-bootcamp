import { test, expect } from "./fixtures";

test.describe("JD 首页", () => {
  test.beforeEach(async ({ mockAll }) => {
    await mockAll();
  });

  test("展示 JD 卡片列表", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByText("后端开发工程师")).toBeVisible();
    await expect(page.getByText("前端开发工程师")).toBeVisible();
    // 预设标签
    await expect(page.getByText("预置")).toBeVisible();
  });

  test("新建 JD 弹窗并提交", async ({ page }) => {
    await page.goto("/");
    await page.getByText("新建 JD").click();

    // 弹窗出现（heading 而非 button）
    await expect(page.getByRole("heading", { name: "新建 JD" })).toBeVisible();

    // 填表单
    await page.getByLabel("岗位名称").fill("测试工程师");
    await page.getByLabel("必备技能").fill("Selenium, Playwright");
    await page.getByLabel("岗位职责").fill("负责自动化测试");
    await page.getByLabel("任职要求").fill("熟悉测试框架");

    // 提交
    await page.getByText("创建并进入").click();

    // 弹窗关闭（提交后会 createSession 进入 ranking）
    await expect(page.getByText("创建新 JD")).not.toBeVisible();
  });

  test("点击进入筛选跳转到工作台", async ({ page }) => {
    await page.goto("/");
    // 点击第一张卡的进入筛选
    await page.getByText("进入筛选").first().click();

    // 跳转到工作台：应出现 JDPanel 内容（header h1 + sidebar h2 都有）
    await expect(page.getByText("后端开发工程师").first()).toBeVisible();
  });

  test("删除 JD", async ({ page }) => {
    await page.goto("/");

    // mock window.confirm 返回 true
    page.on("dialog", (d) => d.accept());

    // 找到非预设卡的删除按钮（垃圾桶图标）
    const card = page.locator("div").filter({ hasText: "前端开发工程师" }).first();
    await card.locator("button").last().click();

    // 前端开发工程师卡片应消失
    await expect(page.getByText("前端开发工程师")).not.toBeVisible();
  });
});
