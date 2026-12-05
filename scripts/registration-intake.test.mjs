import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import { validateIssueSubmission } from "./registration-intake.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const issueBody = readFileSync(join(here, "fixtures", "registration-issue-body.md"), "utf8");

test("valid issue-form submission is SUBMITTED and receives a stable ID", () => {
  const result = validateIssueSubmission(issueBody);
  assert.equal(result.valid, true, JSON.stringify(result.errors));
  assert.equal(result.status, "SUBMITTED");
  assert.match(result.registrationId, /^SSG-REG-[0-9A-F]{12}$/);
  assert.deepEqual(result.duplicates, []);
});

test("same owner and agent in a prior issue is flagged as a duplicate", () => {
  const result = validateIssueSubmission(issueBody, [issueBody]);
  assert.equal(result.valid, true, JSON.stringify(result.errors));
  assert.ok(result.duplicates.length > 0);
  assert.ok(result.duplicates.some((d) => d.reasons.includes("same owner name and agent name")));
});

test("credential material in free text is detected and never echoed", () => {
  const secret = "ghp_1234567890abcdefghijklmnopqrstuv";
  const body = issueBody.replace("web search", `web search\n${secret}`);
  const result = validateIssueSubmission(body);
  assert.equal(result.valid, false);
  assert.ok(result.errors.some((e) => e.code === "CREDENTIAL_DETECTED"));
  assert.ok(!JSON.stringify(result).includes(secret));
});

test("credential-like value in an unsupported checkbox is detected but never echoed", () => {
  const secret = "ghp_1234567890abcdefghijklmnopqrstuv";
  const body = issueBody.replace(/- \[x\] Research & market intelligence/, `- [x] ${secret}`);
  const result = validateIssueSubmission(body);
  assert.equal(result.valid, false);
  assert.ok(result.errors.some((e) => e.code === "CREDENTIAL_DETECTED"));
  assert.ok(!JSON.stringify(result).includes(secret));
});

test("incomplete safety confirmations cannot be accepted", () => {
  const body = issueBody.replace(/- \[x\] The agent identifies as an AI agent/, "- [ ] The agent identifies as an AI agent");
  const result = validateIssueSubmission(body);
  assert.equal(result.valid, false);
  assert.ok(result.errors.some((e) => e.code === "CONFIRMATIONS_INCOMPLETE"));
});
