import { test, expect } from "@playwright/test";
import { VoruMail } from "voru-mail";

test("completes signup with email OTP or magic link", async ({ page }) => {
  const client = new VoruMail(process.env.VORU_MAIL_API_KEY!);
  const inbox = await client.inboxes.create({ username: `e2e-${Date.now()}` });

  await page.goto("https://app.example.com/signup");
  await page.getByLabel("Email").fill(inbox.inbox_id);
  await page.getByRole("button", { name: "Continue" }).click();

  const { code, link } = await client.inboxes.waitForVerification(inbox.inbox_id, {
    timeout: 45,
  });

  if (link) {
    await page.goto(link);
  } else {
    await page.getByLabel("Verification code").fill(code!);
  }

  await expect(page).toHaveURL(/dashboard/);
});
