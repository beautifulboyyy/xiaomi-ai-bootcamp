import { test as base, type Page } from "@playwright/test";

/** Helper: mock a single API route */
export async function mockApi(
  page: Page,
  method: "GET" | "POST" | "PATCH" | "DELETE",
  urlPattern: string,
  response: unknown,
  status = 200
) {
  await page.route(`**${urlPattern}`, (route) => {
    if (route.request().method() !== method) return route.fallback();
    route.fulfill({
      status,
      contentType: "application/json",
      body: JSON.stringify(response),
    });
  });
}

/**
 * Extended test with a `mockAll` helper that wires up the common API mocks.
 */
export const test = base.extend<{ mockAll: () => Promise<void> }>({
  mockAll: async ({ page }, use) => {
    const fn = async () => {
      const data = await import("./fixtures/data");

      // JD list
      await mockApi(page, "GET", "/api/jds", [data.presetJD, data.customJD]);

      // Sessions by JD (for openJD flow)
      await mockApi(page, "GET", "/api/jds/1/sessions", [{ id: 99, jd_id: 1, status: "ready", weights: { education: 25, project: 25, internship: 25, skill: 25 } }]);
      await mockApi(page, "GET", "/api/jds/2/sessions", []);

      // Create session
      await mockApi(page, "POST", "/api/sessions", {
        id: 99,
        jd_id: 1,
        status: "ready",
        weights: { education: 25, project: 25, internship: 25, skill: 25 },
      });

      // Session detail
      await mockApi(page, "GET", "/api/sessions/99", data.mockSession);

      // Rankings (any sort_by)
      await page.route("**/api/sessions/99/rankings**", (route) => {
        route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify(data.rankings),
        });
      });

      // Weights update
      await mockApi(page, "PATCH", "/api/sessions/99/weights", {
        id: 99, jd_id: 1, status: "ready",
        weights: { education: 25, project: 25, internship: 25, skill: 25 },
      });

      // Upload resumes
      await mockApi(page, "POST", "/api/sessions/99/resumes", { uploaded: [], failed: [] });

      // Archive
      await mockApi(page, "PATCH", "/api/resumes/101/archive", { ok: true });
      await mockApi(page, "PATCH", "/api/resumes/102/archive", { ok: true });
      await mockApi(page, "PATCH", "/api/resumes/103/archive", { ok: true });

      // Feedback
      await mockApi(page, "POST", "/api/resumes/101/feedback", { ok: true });
      await mockApi(page, "POST", "/api/resumes/102/feedback", { ok: true });

      // Create JD
      await mockApi(page, "POST", "/api/jds", { ...data.customJD, id: 3 });

      // Delete JD
      await mockApi(page, "DELETE", "/api/jds/2", { id: 2, deleted: true });

      // Archive list (by status)
      await page.route("**/api/sessions/99/archive**", (route) => {
        const url = new URL(route.request().url());
        const status = url.searchParams.get("status") as "候选" | "待定" | "淘汰" | null;
        const result = status ? data.archiveCandidates[status] : [];
        route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify(result),
        });
      });

      // Archive advice
      await mockApi(page, "POST", "/api/sessions/99/archive/advice", data.mockArchiveAdvice);

      // Advice feedback
      await mockApi(page, "POST", "/api/archive-advices/501/feedback", { ok: true });

      // SSE scoring stream — return a simple completed event
      await page.route("**/api/sessions/99/scores/stream**", (route) => {
        route.fulfill({
          status: 200,
          contentType: "text/event-stream",
          body: `data: {"event":"completed"}\n\n`,
        });
      });
    };
    await use(fn);
  },
});

export { expect } from "@playwright/test";
