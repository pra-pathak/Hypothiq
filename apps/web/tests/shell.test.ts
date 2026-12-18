import { test, expect } from "vitest";
import { catalog } from "../lib/catalog";

test("only synthetic fixtures are published", () => {
  expect(catalog.map((c) => c.data.evaluation_only.scenario)).toEqual([
    "aa",
    "ab",
    "srm",
    "missing",
  ]);
  for (const { data } of catalog) {
    expect(data.kind).toBe("synthetic");
    expect(data.allowed_uses.external_llm).toBe(false);
  }
});
