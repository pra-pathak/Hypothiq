import { defineConfig } from "@playwright/test";
export default defineConfig({
  testMatch: "**/*.spec.ts",
  workers: 1,
  timeout: 90000,
  webServer: [
    {
      command: "uv run --locked uvicorn services.api.app.main:app --port 8217",
      cwd: "../..",
      env: { APP_ENV: "local", WEB_PORT: "3217" },
      url: "http://127.0.0.1:8217/api/v1/health/ready",
      timeout: 120000,
    },
    {
      command: "npm run dev -- --port 3217",
      env: { NEXT_PUBLIC_API_URL: "http://127.0.0.1:8217/api/v1" },
      url: "http://127.0.0.1:3217",
      timeout: 120000,
    },
  ],
  use: { baseURL: "http://127.0.0.1:3217" },
});
