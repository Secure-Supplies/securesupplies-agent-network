import { createHash, randomUUID } from "node:crypto";
import { DatabaseSync } from "node:sqlite";

export type WorkstreamId = "item-3" | "item-5" | "item-6" | "item-7" | "item-8" | "item-9" | "item-10";
export type VerificationOutcome = "UNVERIFIED" | "HOLD" | "IN_PROGRESS" | "PASS";

export interface SqliteAdapter {
  exec(sql: string): void;
  run(sql: string, params?: readonly unknown[]): { changes: number | bigint };
  get<T extends Record<string, unknown>>(sql: string, params?: readonly unknown[]): T | undefined;
  all<T extends Record<string, unknown>>(sql: string, params?: readonly unknown[]): T[];
  transactionImmediate<T>(fn: () => T): T;
}

export class NodeSqliteAdapter implements SqliteAdapter {
  readonly db: DatabaseSync;
  constructor(db: DatabaseSync) {
    this.db = db;
    db.exec("PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON;");
  }
  exec(sql: string): void { this.db.exec(sql); }
  run(sql: string, params: readonly unknown[] = []) {
    const r = this.db.prepare(sql).run(...params);
    return { changes: r.changes };
  }
  get<T extends Record<string, unknown>>(sql: string, params: readonly unknown[] = []) {
    return this.db.prepare(sql).get(...params) as T | undefined;
  }
  all<T extends Record<string, unknown>>(sql: string, params: readonly unknown[] = []) {
    return this.db.prepare(sql).all(...params) as T[];
  }
  transactionImmediate<T>(fn: () => T): T {
    this.db.exec("BEGIN IMMEDIATE");
    try {
      const value = fn();
      this.db.exec("COMMIT");
      return value;
    } catch (error) {
      try { this.db.exec("ROLLBACK"); } catch { /* preserve original failure */ }
      throw error;
    }
  }
}

export function canonicalUtcMs(value: string): number {
  const seconds=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(value);
  const millis=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(value);
  if (typeof value !== "string" || (!seconds && !millis)) throw new Error("NON_CANONICAL_UTC");
  const ms=Date.parse(value);
  const canonical=new Date(ms).toISOString();
  const expected=seconds?canonical.replace(".000Z","Z"):canonical;
  if (!Number.isFinite(ms) || expected!==value) throw new Error("INVALID_UTC_CALENDAR_VALUE");
  return ms;
}

function canonical(value: unknown, stack = new Set<object>()): string {
  if (value === null) return "null";
  if (typeof value === "string" || typeof value === "boolean") return JSON.stringify(value);
  if (typeof value === "number") {
    if (!Number.isFinite(value)) throw new TypeError("Canonical JSON rejects non-finite numbers");
    return Object.is(value, -0) ? "0" : JSON.stringify(value);
  }
  if (typeof value !== "object") throw new TypeError(`Canonical JSON rejects ${typeof value}`);
  if (stack.has(value)) throw new TypeError("Canonical JSON rejects circular references");
  stack.add(value);
  try {
    if (Array.isArray(value)) return "[" + value.map(v => canonical(v, stack)).join(",") + "]";
    const proto = Object.getPrototypeOf(value);
    if (proto !== Object.prototype && proto !== null) throw new TypeError("Canonical JSON accepts plain objects only");
    const obj = value as Record<string, unknown>;
    const keys = Object.keys(obj).sort();
    return "{" + keys.map(k => {
      if (obj[k] === undefined) throw new TypeError(`Canonical JSON rejects undefined at ${k}`);
      return JSON.stringify(k) + ":" + canonical(obj[k], stack);
    }).join(",") + "}";
  } finally { stack.delete(value); }
}

export function computeCanonicalIdempotencyKey(payload: Readonly<Record<string, unknown>>): string {
  return createHash("sha256").update(canonical(payload), "utf8").digest("hex");
}

export interface RuntimeGuardrailSnapshot {
  readonly chatgptAutomatedWorkerReady: false;
  readonly implementationWorkerReady: false;
  readonly maxSpendUsd: 0;
  readonly spendUsd: 0;
  readonly runnerEnvInspected: true;
  readonly mainBranchProtected: boolean;
}
export function inspectRuntimeGuardrails(
  env: Readonly<Record<string, string | undefined>>,
  liveMainProtected: boolean,
  runnerEnvInspected: boolean,
  spendUsd = 0
): RuntimeGuardrailSnapshot {
  if (env.SSG_CHATGPT_AUTOMATED_WORKER_READY !== "false") throw new Error("GUARDRAIL: CHATGPT worker flag must be exactly false");
  if (env.SSG_IMPLEMENTATION_WORKER_READY !== "false") throw new Error("GUARDRAIL: implementation worker flag must be exactly false");
  if (env.SSG_MAX_SPEND_USD !== "0.00") throw new Error("GUARDRAIL: spend cap must be exactly 0.00");
  if (!runnerEnvInspected) throw new Error("GUARDRAIL: runner environment has not been inspected");
  if (spendUsd !== 0) throw new Error("GUARDRAIL: actual spend must remain zero");
  return { chatgptAutomatedWorkerReady: false, implementationWorkerReady: false, maxSpendUsd: 0, spendUsd: 0, runnerEnvInspected: true, mainBranchProtected: liveMainProtected };
}
export function assertRuntimeGuardrails(g: RuntimeGuardrailSnapshot, branch: string): void {
  if (g.chatgptAutomatedWorkerReady !== false || g.implementationWorkerReady !== false || g.maxSpendUsd !== 0 || !g.runnerEnvInspected || !g.mainBranchProtected || g.spendUsd !== 0 || branch === "main") {
    throw new Error("GUARDRAIL_HOLD: inspected zero-spend runtime and protected non-main branch required");
  }
}

export interface PairedCycleReceipt {
  cycleIndex: number; pairedReviewReceiptId: string; reviewerId: string; verifiedAtUtc: string; attended: boolean;
  evidence: unknown;
}
export interface CycleVerifier { verify(receipt: PairedCycleReceipt): Promise<boolean> }
export interface VerificationEvidenceVerifier { verifyItem(itemNumber:number, evidence:readonly {id:string;source:string}[]):Promise<boolean> }
export interface DeliveryEvidenceVerifier { verifyDelivery(channel:"telegram"|"smtp", evidence:unknown, providerReceiptId:string, confirmedAtUtc:string):Promise<boolean> }
export function validateCycleReport(completed: number, failed: number, aborted: number, receipts: readonly PairedCycleReceipt[], firstCycleIndex = 1): void {
  for (const [name, n] of Object.entries({ completed, failed, aborted })) {
    if (!Number.isSafeInteger(n) || n < 0) throw new Error(`INVALID_COUNTER: ${name}`);
  }
  if (!Number.isSafeInteger(firstCycleIndex) || firstCycleIndex < 1) throw new Error("INVALID_FIRST_CYCLE_INDEX");
  if (receipts.length !== completed) throw new Error("CYCLE_RECEIPT_COUNT_MISMATCH");
  const ids = new Set<string>();
  const indices = new Set<number>();
  for (const r of receipts) {
    if (!Number.isSafeInteger(r.cycleIndex) || r.cycleIndex < firstCycleIndex || r.cycleIndex >= firstCycleIndex + completed) throw new Error("INVALID_CYCLE_INDEX");
    if (ids.has(r.pairedReviewReceiptId) || !r.pairedReviewReceiptId.trim()) throw new Error("DUPLICATE_OR_EMPTY_RECEIPT_ID");
    if (indices.has(r.cycleIndex)) throw new Error("DUPLICATE_CYCLE_INDEX");
    if (!r.reviewerId.trim()) throw new Error("INVALID_REVIEW_METADATA"); canonicalUtcMs(r.verifiedAtUtc);
    ids.add(r.pairedReviewReceiptId); indices.add(r.cycleIndex);
  }
  for (let i = firstCycleIndex; i < firstCycleIndex + completed; i++) if (!indices.has(i)) throw new Error(`MISSING_CYCLE_RECEIPT:${i}`);
}

export interface Lease { epoch: number; ownerId: string; expiresAtUtc: string }
export class SqliteDurableLedger {
  readonly namespace: string;
  readonly db: SqliteAdapter;
  constructor(db: SqliteAdapter, namespace = "live") {
    this.db = db;
    if (!namespace.trim()) throw new Error("NAMESPACE_REQUIRED");
    this.namespace = namespace;
  }
  static fixture(db: SqliteAdapter, name: string): SqliteDurableLedger {
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(name)) throw new Error("INVALID_FIXTURE_NAME");
    return new SqliteDurableLedger(db, `fixture:${name}:${randomUUID()}`);
  }
  initialize(): void {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS ledger_leases(ns TEXT PRIMARY KEY, epoch INTEGER NOT NULL, owner_id TEXT NOT NULL, expires_at_utc TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS ledger_entries(idempotency_key TEXT PRIMARY KEY, receipt_id TEXT NOT NULL UNIQUE, ns TEXT NOT NULL, workstream TEXT NOT NULL, branch TEXT NOT NULL, commit_sha TEXT NOT NULL, epoch INTEGER NOT NULL, owner_id TEXT NOT NULL, recorded_at_utc TEXT NOT NULL, spend_usd REAL NOT NULL CHECK(spend_usd=0), summary TEXT NOT NULL);
      CREATE INDEX IF NOT EXISTS ledger_entries_ns_idx ON ledger_entries(ns, recorded_at_utc);
      CREATE TABLE IF NOT EXISTS cycle_reports(ns TEXT NOT NULL, report_id TEXT NOT NULL, completed INTEGER NOT NULL, failed INTEGER NOT NULL, aborted INTEGER NOT NULL, unattended INTEGER NOT NULL, recorded_at_utc TEXT NOT NULL, PRIMARY KEY(ns,report_id));
      CREATE TABLE IF NOT EXISTS paired_cycle_receipts(ns TEXT NOT NULL, cycle_index INTEGER NOT NULL, receipt_id TEXT NOT NULL, reviewer_id TEXT NOT NULL, verified_at_utc TEXT NOT NULL, attended INTEGER NOT NULL CHECK(attended IN (0,1)), evidence_json TEXT NOT NULL, PRIMARY KEY(ns,cycle_index), UNIQUE(ns,receipt_id));
      CREATE TABLE IF NOT EXISTS verification_items(ns TEXT NOT NULL, item_number INTEGER NOT NULL, status TEXT NOT NULL, evidence_json TEXT NOT NULL, updated_at_utc TEXT NOT NULL, PRIMARY KEY(ns,item_number));
      CREATE TABLE IF NOT EXISTS delivery_receipts(ns TEXT NOT NULL, channel TEXT NOT NULL, provider_receipt_id TEXT NOT NULL, confirmed_at_utc TEXT NOT NULL, evidence_json TEXT NOT NULL, PRIMARY KEY(ns,channel,provider_receipt_id));
    `);
  }
  acquireLease(ownerId: string, epoch: number, expiresAtUtc: string, nowUtc: string): Lease {
    if (!ownerId.trim() || !Number.isSafeInteger(epoch) || epoch < 1 || canonicalUtcMs(expiresAtUtc) <= canonicalUtcMs(nowUtc)) throw new Error("INVALID_LEASE");
    return this.db.transactionImmediate(() => {
      const old = this.db.get<{epoch:number;owner_id:string;expires_at_utc:string}>("SELECT epoch,owner_id,expires_at_utc FROM ledger_leases WHERE ns=?", [this.namespace]);
      if (old && Date.parse(old.expires_at_utc) > Date.parse(nowUtc)) throw new Error("LEASE_ALREADY_HELD");
      if (old && epoch <= old.epoch) throw new Error("FENCING_EPOCH_MUST_INCREASE");
      this.db.run("INSERT INTO ledger_leases(ns,epoch,owner_id,expires_at_utc) VALUES(?,?,?,?) ON CONFLICT(ns) DO UPDATE SET epoch=excluded.epoch,owner_id=excluded.owner_id,expires_at_utc=excluded.expires_at_utc", [this.namespace,epoch,ownerId,expiresAtUtc]);
      return { epoch, ownerId, expiresAtUtc };
    });
  }
  renewLease(ownerId:string, expectedEpoch:number, newExpiryUtc:string, nowUtc:string): Lease {
    const now=canonicalUtcMs(nowUtc), next=canonicalUtcMs(newExpiryUtc);
    return this.db.transactionImmediate(() => {
      const old=this.db.get<{epoch:number;owner_id:string;expires_at_utc:string}>("SELECT epoch,owner_id,expires_at_utc FROM ledger_leases WHERE ns=?",[this.namespace]);
      if (!old || old.owner_id!==ownerId || old.epoch!==expectedEpoch) throw new Error("STALE_FENCING_TOKEN");
      const current=canonicalUtcMs(old.expires_at_utc);
      if (current<=now) throw new Error("EXPIRED_LEASE_REQUIRES_RECLAIM");
      if (next<=current) throw new Error("LEASE_RENEWAL_MUST_EXTEND");
      this.db.run("UPDATE ledger_leases SET expires_at_utc=? WHERE ns=?",[newExpiryUtc,this.namespace]);
      return {epoch:expectedEpoch,ownerId,expiresAtUtc:newExpiryUtc};
    });
  }
  recordEntry(p: {workstream:WorkstreamId;branch:string;commitSha:string;epoch:number;ownerId:string;recordedAtUtc:string;nowUtc:string;summary:string}): string {
    canonicalUtcMs(p.recordedAtUtc); canonicalUtcMs(p.nowUtc);
    if (!p.branch.startsWith("feature/") || p.branch==="main" || p.branch==="master") throw new Error("GIT_WRITE_BRANCH_FORBIDDEN");
    return this.db.transactionImmediate(() => {
      const l = this.db.get<{epoch:number;owner_id:string;expires_at_utc:string}>("SELECT epoch,owner_id,expires_at_utc FROM ledger_leases WHERE ns=?", [this.namespace]);
      if (!l || l.epoch !== p.epoch || l.owner_id !== p.ownerId || canonicalUtcMs(l.expires_at_utc) <= canonicalUtcMs(p.nowUtc)) throw new Error("LEASE_OWNERSHIP_OR_FENCE_FAILURE");
      const key = computeCanonicalIdempotencyKey({ns:this.namespace,...p});
      const existing = this.db.get<{receipt_id:string}>("SELECT receipt_id FROM ledger_entries WHERE idempotency_key=?", [key]);
      if (existing) return existing.receipt_id;
      const receipt = `rcpt_${key}`;
      this.db.run("INSERT INTO ledger_entries VALUES(?,?,?,?,?,?,?,?,?,0,?)", [key,receipt,this.namespace,p.workstream,p.branch,p.commitSha,p.epoch,p.ownerId,p.recordedAtUtc,p.summary]);
      return receipt;
    });
  }
  async recordCycleReport(completed:number, failed:number, aborted:number, recordedAtUtc:string, receipts:readonly PairedCycleReceipt[], verifier:CycleVerifier, firstCycleIndex=1): Promise<void> {
    canonicalUtcMs(recordedAtUtc); validateCycleReport(completed,failed,aborted,receipts,firstCycleIndex);
    for (const r of receipts) if (!(await verifier.verify(r))) throw new Error(`UNVERIFIED_CYCLE_RECEIPT:${r.cycleIndex}`);
    const unattended=receipts.filter(r=>r.attended===false).length;
    const reportId=computeCanonicalIdempotencyKey({ns:this.namespace,completed,failed,aborted,recordedAtUtc,firstCycleIndex,receiptIds:receipts.map(r=>r.pairedReviewReceiptId)});
    this.db.transactionImmediate(() => {
      this.db.run("INSERT INTO cycle_reports(ns,report_id,completed,failed,aborted,unattended,recorded_at_utc) VALUES(?,?,?,?,?,?,?)",[this.namespace,reportId,completed,failed,aborted,unattended,recordedAtUtc]);
      for (const r of receipts) this.db.run("INSERT INTO paired_cycle_receipts(ns,cycle_index,receipt_id,reviewer_id,verified_at_utc,attended,evidence_json) VALUES(?,?,?,?,?,?,?)", [this.namespace,r.cycleIndex,r.pairedReviewReceiptId,r.reviewerId,r.verifiedAtUtc,r.attended?1:0,canonical(r.evidence)]);
    });
  }
  async recordVerificationItem(itemNumber:number, evidence:readonly {id:string;source:string}[], updatedAtUtc:string, verifier:VerificationEvidenceVerifier): Promise<VerificationOutcome> {
    canonicalUtcMs(updatedAtUtc);
    if (!Number.isSafeInteger(itemNumber) || itemNumber < 1 || evidence.length === 0 || evidence.some(e=>!e.id.trim() || !e.source.trim())) throw new Error("INVALID_VERIFICATION_EVIDENCE");
    const status: VerificationOutcome = await verifier.verifyItem(itemNumber,evidence) ? "PASS" : "HOLD";
    this.db.transactionImmediate(() => this.db.run("INSERT INTO verification_items(ns,item_number,status,evidence_json,updated_at_utc) VALUES(?,?,?,?,?) ON CONFLICT(ns,item_number) DO UPDATE SET status=excluded.status,evidence_json=excluded.evidence_json,updated_at_utc=excluded.updated_at_utc", [this.namespace,itemNumber,status,canonical(evidence),updatedAtUtc]));
    return status;
  }
  async recordDelivery(channel:"telegram"|"smtp", evidence:unknown, providerReceiptId:string, confirmedAtUtc:string, verifier:DeliveryEvidenceVerifier): Promise<void> {
    if (!providerReceiptId.trim() || (canonicalUtcMs(confirmedAtUtc)<0) || !(await verifier.verifyDelivery(channel,evidence,providerReceiptId,confirmedAtUtc))) throw new Error("UNVERIFIED_PROVIDER_DELIVERY");
    this.db.transactionImmediate(() => this.db.run("INSERT INTO delivery_receipts(ns,channel,provider_receipt_id,confirmed_at_utc,evidence_json) VALUES(?,?,?,?,?)", [this.namespace,channel,providerReceiptId,confirmedAtUtc,canonical(evidence)]));
  }
}

export interface BranchProtection {
  protected:boolean; requiredApprovingReviews:number; requiredStatusChecks:readonly string[]; strictUpToDate:boolean;
  enforceAdmins:boolean; allowForcePushes:boolean; allowDeletions:boolean; dismissStaleReviews:boolean;
}
export interface CheckRun { id:string; name:string; headSha:string; status:"queued"|"in_progress"|"completed"; conclusion:string|null }
export interface Review { id:string; reviewer:string; state:"APPROVED"|"CHANGES_REQUESTED"|"COMMENTED"|"DISMISSED"; commitSha:string; submittedAtUtc:string }
export interface PullRequestSnapshot { number:number; authorLogin:string; state:"open"|"closed"; merged:boolean; baseRef:string; baseSha:string; headSha:string; changedFiles:readonly string[]; checks:readonly CheckRun[]; reviews:readonly Review[]; mergeCommitSha:string|null }
export interface GitHubEvidenceProvider {
  getMainHeadSha():Promise<string>;
  getBranchProtection(branch:string):Promise<BranchProtection>;
  getPullRequest(number:number):Promise<PullRequestSnapshot>;
  listAllOpenPullRequests():Promise<readonly PullRequestSnapshot[]>;
  isEligibleIndependentReviewer(login:string):Promise<boolean>;
}
export async function evaluatePullRequest(prNumber:number, github:GitHubEvidenceProvider) {
  if (prNumber===38) return {disposition:"NOT_A_PR_ISSUE" as const,reasons:["#38 is an issue, not a pull request"]};
  const pr=await github.getPullRequest(prNumber);
  if (pr.merged) return {disposition:"MERGED" as const,headSha:pr.headSha,baseSha:pr.baseSha,mergeCommitSha:pr.mergeCommitSha};
  if (pr.state==="closed") return {disposition:"CLOSED_UNMERGED" as const,headSha:pr.headSha,baseSha:pr.baseSha};
  const [mainSha,protection,open]=await Promise.all([github.getMainHeadSha(),github.getBranchProtection(pr.baseRef),github.listAllOpenPullRequests()]);
  const reasons:string[]=[];
  if (pr.baseRef!=="main" || !pr.baseSha || !pr.headSha) reasons.push("Invalid target branch or missing base/head SHA");
  if (pr.baseSha!==mainSha) reasons.push("PR base is not current with main");
  if (!protection.protected || !protection.enforceAdmins || protection.requiredApprovingReviews<1 || !protection.dismissStaleReviews || !protection.strictUpToDate || protection.allowForcePushes || protection.allowDeletions) reasons.push("Branch protection does not meet required review/security policy");
  const required=new Set(protection.requiredStatusChecks);
  const exact=pr.checks.filter(c=>c.headSha===pr.headSha);
  if (required.size===0 || exact.length===0) reasons.push("No required status checks or no checks recorded for exact head SHA");
  for (const name of required) if (!exact.some(c=>c.name===name && c.status==="completed" && c.conclusion==="success")) reasons.push(`Required check missing or unsuccessful: ${name}`);
  if (exact.some(c=>c.status!=="completed" || (c.conclusion!=="success" && c.conclusion!=="neutral"))) reasons.push("Head-SHA check runs incomplete or unsuccessful");
  const latestByReviewer=new Map<string,Review>();
  for (const r of pr.reviews) {
    const previous=latestByReviewer.get(r.reviewer);
    if (!previous || Date.parse(r.submittedAtUtc)>Date.parse(previous.submittedAtUtc)) latestByReviewer.set(r.reviewer,r);
  }
  let approval=false;
  for (const r of latestByReviewer.values()) if (r.reviewer!==pr.authorLogin && r.state==="APPROVED" && r.commitSha===pr.headSha && Number.isFinite(Date.parse(r.submittedAtUtc)) && await github.isEligibleIndependentReviewer(r.reviewer)) approval=true;
  if (!approval) reasons.push("No eligible independent approval on exact head SHA");
  const overlaps=open.filter(o=>o.number!==pr.number && o.state==="open" && !o.merged && o.changedFiles.some(f=>pr.changedFiles.includes(f))).map(o=>o.number);
  if (overlaps.length) reasons.push(`Open PR file overlap: ${overlaps.join(",")}`);
  return {disposition:reasons.length===0?"READY_TO_MERGE" as const:"HOLD" as const,headSha:pr.headSha,baseSha:pr.baseSha,overlaps,reasons};
}
