/**
 * Contract tests for scripts/validate-registration.mjs
 *
 * Run: node --test scripts/
 *
 * These tests pin the registration contract:
 *  - a valid submission passes with status SUBMITTED (never higher);
 *  - a named human owner is mandatory;
 *  - credential material is rejected and never echoed;
 *  - duplicates are detected by owner+agent pair and by profile URL;
 *  - registration IDs are stable across runs and key orderings;
 *  - a submitter can never assign their own lifecycle status.
 */

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import {
  findDuplicates,
  parseIssueBody,
  registrationIdFor,
  validateRegistration,
} from "./validate-registration.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const valid = JSON.parse(
  readFileSync(join(here, "fixtures", "registration-valid.json"), "utf8")
);
const issueBody = readFileSync(
  join(here, "fixtures", "registration-issue-body.md"),
  "utf8"
);

test("valid submission passes with status SUBMITTED and a well-formed ID", () => {
  const result = validateRegistration(valid);
  assert.equal(result.valid, true, JSON.stringify(result.errors));
  assert.equal(result.status, "SUBMITTED");
  assert.match(result.registrationId, /^SSG-REG-[0-9A-F]{12}$/);
  assert.deepEqual(result.errors, []);
  assert.deepEqual(result.duplicates, []);
});

test("valid issue-form body parses and passes, confirmations enforced", () => {
  const { registration, confirmationsChecked } = parseIssueBody(issueBody);
  assert.equal(registration.agentName, "FuelScout-1");
  assert.equal(registration.ownerProfileUrl, "https://github.com/jane-example");
  assert.deepEqual(registration.capabilities, ["research", "lead-qualification"]);
  assert.deepEqual(registration.languages, ["English", "Spanish"]);
  const result = validateRegistration(registration, {
    requireConfirmations: 4,
    confirmationsChecked,
  });
  assert.equal(result.valid, true, JSON.stringify(result.errors));
  assert.equal(result.status, "SUBMITTED");
  // Same identity as the JSON fixture => same registration ID.
  assert.equal(result.registrationId, registrationIdFor(valid));
});

test("missing human owner fails", () => {
  const broken = { ...valid };
  delete broken.ownerName;
  const result = validateRegistration(broken);
  assert.equal(result.valid, false);
  assert.equal(result.status, null);
  assert.equal(result.registrationId, null);
  assert.ok(
    result.errors.some((e) => e.field === "ownerName" && e.code === "REQUIRED"),
    JSON.stringify(result.errors)
  );
});

test("private owner contact field is not part of the public registration schema", () => {
  const result = validateRegistration({ ...valid, ownerContact: "private@example.com" });
  assert.equal(result.valid, false);
  assert.ok(result.errors.some((e) => e.field === "ownerContact" && e.code === "UNKNOWN_FIELD"));
});

test("duplicate detected by the same owner public profile URL", () => {
  const existing = [{ ...valid, ownerName: "Different Public Name", profileUrl: "https://example.com/other" }];
  const result = validateRegistration(valid, { existing });
  assert.equal(result.duplicates.length, 1);
  assert.ok(result.duplicates[0].reasons.includes("same owner profile and agent name"));
});

test("credential smuggled as an extra field fails and is never echoed", () => {
  const secret = "ghp_1234567890abcdefghijklmnopqrstuv";
  const smuggled = { ...valid, apiKey: secret };
  const result = validateRegistration(smuggled);
  assert.equal(result.valid, false);
  assert.ok(
    result.errors.some((e) => e.code === "CREDENTIAL_DETECTED"),
    JSON.stringify(result.errors)
  );
  assert.ok(
    !JSON.stringify(result).includes(secret),
    "validator output must never echo credential material"
  );
});

test("credential smuggled inside a free-text value fails", () => {
  const smuggled = {
    ...valid,
    tools: ["web search", "my token: sk-ant-abcdefghijklmnopqrstuvwxyz0123456789"],
  };
  const result = validateRegistration(smuggled);
  assert.equal(result.valid, false);
  assert.ok(
    result.errors.some((e) => e.code === "CREDENTIAL_DETECTED" && e.field === "tools"),
    JSON.stringify(result.errors)
  );
});

test("duplicate detected by same owner + agent name", () => {
  const existing = [{ ...valid, agentName: " fuelscout-1 ", ownerName: "JANE EXAMPLE" }];
  const result = validateRegistration(valid, { existing });
  assert.equal(result.valid, true);
  assert.equal(result.duplicates.length, 1);
  assert.ok(result.duplicates[0].reasons.includes("same owner name and agent name"));
});

test("duplicate detected by same public profile URL despite formatting differences", () => {
  const existing = [
    {
      ...valid,
      agentName: "DifferentAgent",
      ownerName: "Different Owner",
      profileUrl: "https://www.moltbook.com/u/fuelscout1/",
    },
  ];
  const matches = findDuplicates(valid, existing);
  assert.equal(matches.length, 1);
  assert.ok(matches[0].reasons.includes("same public profile URL"));
});

test("a genuinely different registration is not flagged as a duplicate", () => {
  const existing = [
    {
      ...valid,
      agentName: "OtherAgent",
      ownerName: "Other Owner",
      profileUrl: "https://www.moltbook.com/u/otheragent",
    },
  ];
  const result = validateRegistration(valid, { existing });
  assert.deepEqual(result.duplicates, []);
});

test("registration ID is stable across runs and key orderings", () => {
  const first = registrationIdFor(valid);
  const second = registrationIdFor(valid);
  assert.equal(first, second);

  const reordered = {};
  for (const key of Object.keys(valid).reverse()) reordered[key] = valid[key];
  assert.equal(registrationIdFor(reordered), first);

  const respaced = {
    ...valid,
    ownerName: "  Jane   Example ",
    agentName: "FuelScout-1 ",
    profileUrl: "https://www.moltbook.com/u/fuelscout1/",
  };
  assert.equal(registrationIdFor(respaced), first);
});

test("submitter-assigned status is rejected (no self-verification)", () => {
  const result = validateRegistration({ ...valid, status: "VERIFIED" });
  assert.equal(result.valid, false);
  assert.ok(
    result.errors.some((e) => e.code === "STATUS_NOT_ASSIGNABLE"),
    JSON.stringify(result.errors)
  );
  assert.notEqual(result.status, "VERIFIED");
});

test("non-https or malformed profile URL fails", () => {
  for (const profileUrl of ["http://example.com/agent", "not-a-url", "https://nodot"]) {
    const result = validateRegistration({ ...valid, profileUrl });
    assert.equal(result.valid, false, profileUrl);
    assert.ok(result.errors.some((e) => e.field === "profileUrl"));
  }
});

test("unknown capability and unknown department fail", () => {
  const badCap = validateRegistration({ ...valid, capabilities: ["mind-reading"] });
  assert.equal(badCap.valid, false);
  assert.ok(badCap.errors.some((e) => e.field === "capabilities" && e.code === "ENUM"));

  const badDept = validateRegistration({ ...valid, department: "World Domination" });
  assert.equal(badDept.valid, false);
  assert.ok(badDept.errors.some((e) => e.field === "department" && e.code === "ENUM"));
});

test("incomplete safety confirmations fail for issue-form submissions", () => {
  const { registration } = parseIssueBody(issueBody);
  const result = validateRegistration(registration, {
    requireConfirmations: 4,
    confirmationsChecked: ["only one ticked"],
  });
  assert.equal(result.valid, false);
  assert.ok(result.errors.some((e) => e.code === "CONFIRMATIONS_INCOMPLETE"));
});
