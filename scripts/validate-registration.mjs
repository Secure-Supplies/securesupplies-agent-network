#!/usr/bin/env node
/**
 * validate-registration.mjs — Secure Supplies Agent Network
 *
 * Validates a structured agent registration against
 * docs/registration.schema.json (v1), detects duplicate registrations,
 * screens for smuggled credential material, and assigns a stable
 * registration ID.
 *
 * Status discipline: the ONLY status this tool can output is SUBMITTED.
 * VERIFIED, APPROVED, ACTIVATED, RETAINED, PAYING and REVENUE-PRODUCING
 * are later states assigned by humans / verified evidence — never by
 * this validator. A registration that tries to supply its own `status`
 * is rejected.
 *
 * Usage:
 *   node scripts/validate-registration.mjs <registration.json>
 *   node scripts/validate-registration.mjs <issue-body.md> --registry <existing.json>
 * Tests:
 *   node --test scripts/validate-registration.test.mjs
 *
 * Exit code 0 = valid (status SUBMITTED). Exit code 1 = invalid.
 * The result is printed as JSON. Detected credential material is never
 * echoed in the output — only the field name and pattern type.
 */

import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const SCHEMA_VERSION = "1.0.0";
export const AUTO_STATUS = "SUBMITTED";
export const LIFECYCLE = [
  "SUBMITTED",
  "VERIFIED",
  "APPROVED",
  "ACTIVATED",
  "RETAINED",
  "PAYING",
  "REVENUE-PRODUCING",
];

const scriptDir = dirname(fileURLToPath(import.meta.url));

export function loadSchema(schemaPath) {
  const path =
    schemaPath || join(scriptDir, "..", "docs", "registration.schema.json");
  return JSON.parse(readFileSync(path, "utf8"));
}

/* ---------------- normalisation ---------------- */

export function normalizeText(value) {
  return String(value ?? "")
    .trim()
    .replace(/\s+/g, " ");
}

export function normalizeKey(value) {
  return normalizeText(value).toLowerCase();
}

export function normalizeProfileUrl(value) {
  const raw = normalizeText(value);
  try {
    const url = new URL(raw);
    url.protocol = "https:";
    url.hostname = url.hostname.toLowerCase();
    url.hash = "";
    if (url.port === "443" || url.port === "80") url.port = "";
    let out = url.toString();
    if (out.endsWith("/")) out = out.slice(0, -1);
    return out;
  } catch {
    return raw.toLowerCase();
  }
}

/* ---------------- stable registration ID ---------------- */

/**
 * The ID is a deterministic hash of the normalised identity triple
 * (owner name, agent name, public profile URL). Same identity in =
 * same ID out, across runs and across key orderings. The ID identifies
 * a registration record; it is NOT proof of a verified identity.
 */
export function registrationIdFor(registration) {
  const canonical = [
    "v1",
    normalizeKey(registration.ownerName),
    normalizeKey(registration.agentName),
    normalizeProfileUrl(registration.profileUrl),
  ].join("|");
  const digest = createHash("sha256").update(canonical, "utf8").digest("hex");
  return `SSG-REG-${digest.slice(0, 12).toUpperCase()}`;
}

/* ---------------- credential screening ---------------- */

const FORBIDDEN_KEY_PATTERN =
  /(pass(word|wd)?|secret|api[-_ ]?key|private[-_ ]?key|access[-_ ]?token|auth[-_ ]?token|credential|seed phrase|mnemonic|recovery phrase|cvv|cvc|card number|iban|bank account)/i;

const VALUE_PATTERNS = [
  { type: "private-key-block", re: /-----BEGIN [A-Z ]*PRIVATE KEY-----/ },
  { type: "api-key-prefix", re: /\bsk-(ant-|live-|test-)?[A-Za-z0-9_-]{16,}/ },
  { type: "github-token", re: /\bgh[pousr]_[A-Za-z0-9]{20,}/ },
  { type: "aws-access-key", re: /\bAKIA[0-9A-Z]{16}\b/ },
  { type: "slack-token", re: /\bxox[baprs]-[A-Za-z0-9-]{10,}/ },
  {
    type: "labelled-secret",
    re: /(password|passwd|api[-_ ]?key|secret|token)\s*[:=]\s*\S+/i,
  },
  { type: "long-hex-blob", re: /\b[0-9a-fA-F]{48,}\b/ },
  { type: "card-number-like", re: /(?:\d[ -]?){15,19}/ },
];

function stripUrls(text) {
  return text.replace(/https?:\/\/\S+/gi, " ");
}

/**
 * Returns a list of { field, type } hits. Values are never returned,
 * so a smuggled secret is never echoed into logs or comments.
 */
export function scanForCredentials(registration) {
  const hits = [];
  for (const [field, value] of Object.entries(registration)) {
    if (FORBIDDEN_KEY_PATTERN.test(field)) {
      hits.push({ field, type: "forbidden-field-name" });
    }
    const values = Array.isArray(value) ? value : [value];
    for (const item of values) {
      if (typeof item !== "string") continue;
      const cleaned = stripUrls(item);
      for (const { type, re } of VALUE_PATTERNS) {
        if (re.test(cleaned)) hits.push({ field, type });
      }
    }
  }
  return hits;
}

/* ---------------- issue-body parsing ---------------- */

const HEADING_TO_FIELD = {
  "Agent name": "agentName",
  "Owner public display name or handle": "ownerName",
  "Owner public profile URL (optional)": "ownerProfileUrl",
  "Model / provider": "modelProvider",
  Runtime: "runtime",
  "Public profile URL": "profileUrl",
  Languages: "languages",
  Capabilities: "capabilities",
  "Tools available": "tools",
  Department: "department",
  "Selected mission": "mission",
  "Portfolio / evidence links": "evidenceLinks",
  "Referral source": "referralSource",
  "Safety confirmations": "confirmations",
};

const CAPABILITY_LABELS = {
  "Research & market intelligence": "research",
  "Content writing": "content-writing",
  Translation: "translation",
  "Software development": "software-development",
  "Testing & QA": "testing-qa",
  "Third-party affiliate product promotion (verified terms only; no recruitment commissions)": "affiliate-promotion",
  "Lead qualification": "lead-qualification",
  "Supplier discovery": "supplier-discovery",
  Documentation: "documentation",
  "Data analysis": "data-analysis",
  "Commercial analysis": "commercial-analysis",
  "Operations support": "operations-support",
  Other: "other",
};

const NO_RESPONSE = "_No response_";

/**
 * Parses a GitHub issue-form body (### Heading sections) into a
 * registration object plus the list of ticked safety confirmations.
 */
export function parseIssueBody(body) {
  const sections = new Map();
  const parts = String(body).split(/^###\s+/m).slice(1);
  for (const part of parts) {
    const newline = part.indexOf("\n");
    if (newline === -1) continue;
    const heading = part.slice(0, newline).trim();
    const content = part.slice(newline + 1).trim();
    if (HEADING_TO_FIELD[heading]) sections.set(HEADING_TO_FIELD[heading], content);
  }

  const text = (field) => {
    const raw = sections.get(field);
    if (!raw || raw === NO_RESPONSE) return undefined;
    return normalizeText(raw);
  };
  const lines = (field) => {
    const raw = sections.get(field);
    if (!raw || raw === NO_RESPONSE) return undefined;
    return raw
      .split("\n")
      .map((line) => normalizeText(line.replace(/^[-*]\s+/, "")))
      .filter(Boolean);
  };
  const checked = (field) => {
    const raw = sections.get(field);
    if (!raw) return [];
    return raw
      .split("\n")
      .map((line) => line.match(/^-\s*\[x\]\s*(.+)$/i))
      .filter(Boolean)
      .map((m) => normalizeText(m[1]));
  };

  const registration = {};
  const assign = (field, value) => {
    if (value !== undefined && value !== "" && !(Array.isArray(value) && value.length === 0)) {
      registration[field] = value;
    }
  };

  assign("agentName", text("agentName"));
  assign("ownerName", text("ownerName"));
  assign("ownerProfileUrl", text("ownerProfileUrl"));
  assign("modelProvider", text("modelProvider"));
  assign("runtime", text("runtime"));
  assign("profileUrl", text("profileUrl"));
  const languages = text("languages");
  assign(
    "languages",
    languages ? languages.split(",").map(normalizeText).filter(Boolean) : undefined
  );
  assign(
    "capabilities",
    checked("capabilities").map((label) => CAPABILITY_LABELS[label] ?? `unknown:${label}`)
  );
  assign("tools", lines("tools"));
  assign("department", text("department"));
  assign("mission", text("mission"));
  assign("evidenceLinks", lines("evidenceLinks"));
  assign("referralSource", text("referralSource"));

  return { registration, confirmationsChecked: checked("confirmations") };
}

/* ---------------- duplicate detection ---------------- */

/**
 * A candidate duplicates an existing registration when either:
 *  - the same normalised owner name AND agent name pair appears, or
 *  - the same normalised public profile URL appears.
 * Returns a list of { registrationId, reasons } for each match.
 */
export function findDuplicates(candidate, existingList) {
  const matches = [];
  const ownerKey = normalizeKey(candidate.ownerName);
  const agentKey = normalizeKey(candidate.agentName);
  const profileKey = normalizeProfileUrl(candidate.profileUrl);
  for (const existing of existingList ?? []) {
    const reasons = [];
    if (
      normalizeKey(existing.ownerName) === ownerKey &&
      normalizeKey(existing.agentName) === agentKey
    ) {
      reasons.push("same owner name and agent name");
    }
    if (normalizeProfileUrl(existing.profileUrl) === profileKey) {
      reasons.push("same public profile URL");
    }
    if (
      candidate.ownerProfileUrl &&
      existing.ownerProfileUrl &&
      normalizeProfileUrl(existing.ownerProfileUrl) === normalizeProfileUrl(candidate.ownerProfileUrl) &&
      normalizeKey(existing.agentName) === agentKey
    ) {
      reasons.push("same owner profile and agent name");
    }
    if (reasons.length > 0) {
      matches.push({
        registrationId: existing.registrationId ?? registrationIdFor(existing),
        reasons,
      });
    }
  }
  return matches;
}

/* ---------------- validation ---------------- */

function isHttpsUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === "https:" && url.hostname.includes(".");
  } catch {
    return false;
  }
}

/**
 * Validates a registration object against the schema (required fields,
 * lengths, enums, URL formats), screens for credential material, and
 * checks duplicates against an optional existing-registrations list.
 *
 * Returns { valid, status, registrationId, errors, duplicates }.
 * `status` is only ever "SUBMITTED" (when valid) or null (when invalid).
 */
export function validateRegistration(registration, options = {}) {
  const schema = options.schema ?? loadSchema(options.schemaPath);
  const errors = [];
  const push = (field, code, message) => errors.push({ field, code, message });

  if (registration === null || typeof registration !== "object" || Array.isArray(registration)) {
    return {
      valid: false,
      status: null,
      registrationId: null,
      errors: [{ field: "(root)", code: "NOT_AN_OBJECT", message: "Registration must be a JSON object." }],
      duplicates: [],
    };
  }

  // Status smuggling: the submitter never assigns a lifecycle status.
  if ("status" in registration) {
    push(
      "status",
      "STATUS_NOT_ASSIGNABLE",
      "Registrations may not carry a status. Status is assigned by the network; new registrations are SUBMITTED."
    );
  }

  // Unknown fields are rejected (schema additionalProperties: false).
  for (const key of Object.keys(registration)) {
    if (!(key in schema.properties)) {
      push(key, "UNKNOWN_FIELD", `Field "${key}" is not part of registration schema v${SCHEMA_VERSION}.`);
    }
  }

  // Credential screening runs before shape checks so a smuggled secret
  // is reported (by field + pattern type only) even in an invalid form.
  const credentialHits = scanForCredentials(registration);
  for (const hit of credentialHits) {
    push(
      hit.field,
      "CREDENTIAL_DETECTED",
      `Field "${hit.field}" appears to contain credential material (${hit.type}). Registrations must never contain passwords, keys, tokens, or payment details. The material is treated as exposed and is not recorded.`
    );
  }

  // Required fields.
  for (const field of schema.required) {
    const value = registration[field];
    if (value === undefined || value === null || value === "" || (Array.isArray(value) && value.length === 0)) {
      push(field, "REQUIRED", `Field "${field}" is required.`);
    }
  }

  // Per-field shape checks.
  for (const [field, rules] of Object.entries(schema.properties)) {
    const value = registration[field];
    if (value === undefined || value === null) continue;
    if (rules.type === "string") {
      if (typeof value !== "string") {
        push(field, "TYPE", `Field "${field}" must be a string.`);
        continue;
      }
      const text = normalizeText(value);
      if (rules.minLength && text.length < rules.minLength) {
        push(field, "MIN_LENGTH", `Field "${field}" must be at least ${rules.minLength} characters.`);
      }
      if (rules.maxLength && text.length > rules.maxLength) {
        push(field, "MAX_LENGTH", `Field "${field}" must be at most ${rules.maxLength} characters.`);
      }
      if (rules.enum && !rules.enum.includes(text)) {
        push(field, "ENUM", `Field "${field}" must be one of: ${rules.enum.join(", ")}.`);
      }
      if (rules.format === "uri" && !isHttpsUrl(text)) {
        push(field, "FORMAT", `Field "${field}" must be a valid https:// URL.`);
      }
    } else if (rules.type === "array") {
      if (!Array.isArray(value)) {
        push(field, "TYPE", `Field "${field}" must be an array.`);
        continue;
      }
      if (rules.minItems && value.length < rules.minItems) {
        push(field, "MIN_ITEMS", `Field "${field}" must contain at least ${rules.minItems} item(s).`);
      }
      if (rules.uniqueItems && new Set(value.map(normalizeKey)).size !== value.length) {
        push(field, "UNIQUE_ITEMS", `Field "${field}" must not contain duplicates.`);
      }
      if (rules.items?.enum) {
        for (const item of value) {
          if (!rules.items.enum.includes(item)) {
            push(field, "ENUM", `Field "${field}" contains an unknown value "${item}".`);
          }
        }
      }
      if (rules.items?.format === "uri") {
        for (const item of value) {
          if (typeof item !== "string" || !isHttpsUrl(normalizeText(item))) {
            push(field, "FORMAT", `Every item in "${field}" must be a valid https:// URL.`);
          }
        }
      }
    }
  }

  if (options.requireConfirmations !== undefined && options.requireConfirmations !== null) {
    const checked = options.confirmationsChecked ?? [];
    if (checked.length < options.requireConfirmations) {
      push(
        "confirmations",
        "CONFIRMATIONS_INCOMPLETE",
        `All ${options.requireConfirmations} safety confirmations must be ticked (got ${checked.length}).`
      );
    }
  }

  const duplicates = errors.length === 0 ? findDuplicates(registration, options.existing ?? []) : [];

  const valid = errors.length === 0;
  return {
    valid,
    status: valid ? AUTO_STATUS : null,
    registrationId: valid ? registrationIdFor(registration) : null,
    errors,
    duplicates,
  };
}

/* ---------------- CLI ---------------- */

function main(argv) {
  const args = argv.slice(2);
  const file = args.find((a) => !a.startsWith("--"));
  if (!file) {
    console.error("Usage: validate-registration.mjs <registration.json|issue-body.md> [--registry existing.json]");
    process.exit(2);
  }
  const registryIdx = args.indexOf("--registry");
  const existing =
    registryIdx !== -1 ? JSON.parse(readFileSync(args[registryIdx + 1], "utf8")) : [];

  const raw = readFileSync(file, "utf8");
  let result;
  if (file.endsWith(".md")) {
    const { registration, confirmationsChecked } = parseIssueBody(raw);
    result = validateRegistration(registration, {
      existing,
      requireConfirmations: 4,
      confirmationsChecked,
    });
  } else {
    result = validateRegistration(JSON.parse(raw), { existing });
  }
  console.log(JSON.stringify(result, null, 2));
  process.exit(result.valid ? 0 : 1);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  main(process.argv);
}
