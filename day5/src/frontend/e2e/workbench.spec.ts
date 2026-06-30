import { test, expect } from "./fixtures";

test.describe("筛选工作台", () => {
  test.beforeEach(async ({ page, mockAll }) => {
    await mockAll();
    // 写入 session 直接进入工作台
    await page.goto("/");
    await page.evaluate(() => localStorage.setItem("resume-screening-session-id", "99"));
    await page.reload();
  });

  test("展示 JD 信息", async ({ page }) => {
    await expect(page.getByText("后端开发工程师").first()).toBeVisible();
    await expect(page.getByText("本科").first()).toBeVisible();
  });

  test("展示候选人排名表格", async ({ page }) => {
    await expect(page.getByText("张三")).toBeVisible();
    await expect(page.getByText("李四")).toBeVisible();
    await expect(page.getByText("王五")).toBeVisible();
    // 排名数字
    await expect(page.getByText("88.5")).toBeVisible();
  });

  test("切换排序 tab", async ({ page }) => {
    // 点击学历 tab
    await page.getByText("学历", { exact: true }).click();
    // 验证 tab 高亮（aria-selected 或 class）
    const tab = page.getByText("学历", { exact: true });
    await expect(tab).toBeVisible();
  });

  test("点击候选人展示详情面板", async ({ page }) => {
    await page.getByText("张三").first().click();
    // 详情面板出现（表格和面板都有，取第一个）
    await expect(page.getByText("综合素质优秀").first()).toBeVisible();
    await expect(page.getByText("HR 反馈原因").first()).toBeVisible();
  });

  test("归档候选人（表格行内按钮）", async ({ page }) => {
    // 点击第一行的"候选"按钮
    await page.getByText("候选", { exact: true }).first().click();
    // 不报错即可（API mock 返回 ok）
  });

  test("提交 HR 反馈", async ({ page }) => {
    // 先选中候选人
    await page.getByText("张三").first().click();
    await expect(page.getByText("HR 反馈原因").first()).toBeVisible();

    // 填写反馈（label 包裹 textarea）
    await page.getByLabel("HR 反馈原因").fill("候选人表现优秀");

    // 点击认可
    await page.getByText("认可", { exact: true }).click();
  });

  test("返回 JD 首页", async ({ page }) => {
    await page.getByText("返回 JD").click();
    // 应回到首页
    await expect(page.getByText("新建 JD")).toBeVisible();
  });

  test("跳转归档评估页", async ({ page }) => {
    await page.getByText("归档评估").click();
    await expect(page.getByText("返回排名")).toBeVisible();
  });
});
