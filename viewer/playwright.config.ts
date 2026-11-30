import { defineConfig, devices } from "@playwright/test";
import { FIXTURES, folder, port } from "./e2e/servers";

export default defineConfig({
  testDir: "e2e",
  timeout: 60_000,
  fullyParallel: true,
  reporter: [["list"]],
  use: { ...devices["Desktop Chrome"], trace: "retain-on-failure" },
  webServer: FIXTURES.map((fixture) => ({
    command:
      fixture === "broken"
        ? `node scripts/broken-fixture.mjs && npx next start -p ${port(fixture)}`
        : `npx next start -p ${port(fixture)}`,
    port: port(fixture),
    reuseExistingServer: false,
    timeout: 60_000,
    env: {
      SEEKER_VIEW_DATA: fixture === "unset" ? "" : folder(fixture),
      ADOBE_KIT_ID: "",
    },
  })),
});
