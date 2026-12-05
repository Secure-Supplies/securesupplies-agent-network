import { parseIssueBody, validateRegistration } from "./validate-registration.mjs";

/**
 * Validate one public GitHub issue-form submission against the current schema
 * and prior valid registration issue bodies. Returns no submitted field values.
 * The only automatically assignable lifecycle state remains SUBMITTED.
 */
export function validateIssueSubmission(issueBody, existingBodies = []) {
  const current = parseIssueBody(issueBody);
  const existing = [];

  for (const body of existingBodies) {
    const prior = parseIssueBody(body);
    const checked = validateRegistration(prior.registration, {
      requireConfirmations: 4,
      confirmationsChecked: prior.confirmationsChecked,
    });
    if (checked.valid) {
      existing.push({ ...prior.registration, registrationId: checked.registrationId });
    }
  }

  return validateRegistration(current.registration, {
    existing,
    requireConfirmations: 4,
    confirmationsChecked: current.confirmationsChecked,
  });
}
