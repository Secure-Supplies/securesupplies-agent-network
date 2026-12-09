import { createHash } from "node:crypto";
import type { SqliteAdapter } from "./durable-verification.ts";

export const ROUTER_WORKSTREAMS = ["ws1_supabase_p0", "ws2_chatgpt_gemini_loop", "ws3_durable_harness"] as const;
export type RouterWorkstream = typeof ROUTER_WORKSTREAMS[number];
export type RouterStatus = "PENDING" | "RUNNING" | "AWAITING_CHATGPT_REVIEW" | "BLOCKED" | "VERIFIED" | "FAILED" | "PENDING_HUMAN_APPROVAL";
const UTC = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/;

export function canonicalUtcMs(value: string): number {
  if (typeof value !== "string" || !UTC.test(value)) throw new Error("NON_CANONICAL_UTC");
  const ms = Date.parse(value);
  if (!Number.isFinite(ms) || new Date(ms).toISOString() !== value) throw new Error("INVALID_UTC_CALENDAR_VALUE");
  return ms;
}
export function batchWindow(cycle: number, size = 200) {
  if (!Number.isSafeInteger(cycle) || cycle < 1 || !Number.isSafeInteger(size) || size < 1) throw new Error("INVALID_ABSOLUTE_CYCLE");
  const start = Math.floor((cycle - 1) / size) * size + 1;
  return { batchNumber: Math.floor((cycle - 1) / size) + 1, startCycle: start, endCycle: start + size - 1, rangeLabel: `${start}-${start + size - 1}` };
}
function sha(value: unknown): string {
  return createHash("sha256").update(JSON.stringify(value), "utf8").digest("hex");
}
export interface AuthenticatedReceipt {
  receiptId: string; cycleId: string; workstreamId: RouterWorkstream; inputDigest: string;
  reviewerIdentity: string; outputDigest: string; verifiedAtUtc: string; signature: string;
}
export interface ReceiptAuthenticator { verify(payload: Omit<AuthenticatedReceipt, "signature">, signature: string): Promise<boolean> }
export interface Lease { ownerId: string; epoch: number; expiresAtUtc: string }

export class RouterSafetyLedger {
  private readonly db: SqliteAdapter;
  constructor(db: SqliteAdapter) { this.db = db; }
  initialize(): void {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS router_safety_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS router_safety_leases(workstream TEXT PRIMARY KEY,owner_id TEXT NOT NULL,epoch INTEGER NOT NULL,expires_at_utc TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS router_safety_state(workstream TEXT PRIMARY KEY,status TEXT NOT NULL,tick_count INTEGER NOT NULL DEFAULT 0,harness_attempt_count INTEGER NOT NULL DEFAULT 0,harness_verified_count INTEGER NOT NULL DEFAULT 0,last_verified_harness_cycle INTEGER NOT NULL DEFAULT 0,last_completed_paired_cycle INTEGER NOT NULL DEFAULT 0);
      CREATE TABLE IF NOT EXISTS router_safety_cycles(cycle_id TEXT PRIMARY KEY,cycle_index INTEGER NOT NULL UNIQUE,input_digest TEXT NOT NULL,output_digest TEXT NOT NULL,status TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS router_safety_receipts(receipt_id TEXT PRIMARY KEY,receipt_digest TEXT NOT NULL UNIQUE,cycle_id TEXT NOT NULL UNIQUE,reviewer TEXT NOT NULL,verified_at_utc TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS router_safety_attempts(attempt_id TEXT PRIMARY KEY,status TEXT NOT NULL,created_at_utc TEXT NOT NULL,evidence_digest TEXT);
      CREATE TABLE IF NOT EXISTS router_safety_audit(id INTEGER PRIMARY KEY AUTOINCREMENT,workstream TEXT NOT NULL,event TEXT NOT NULL,recorded_at_utc TEXT NOT NULL,detail_json TEXT NOT NULL);
    `);
    this.db.run("INSERT OR IGNORE INTO router_safety_meta(key,value) VALUES(?,?)", ["schema_version", "1"]);
    const version=this.db.get<{value:string}>("SELECT value FROM router_safety_meta WHERE key=?", ["schema_version"]);
    if (version?.value !== "1") throw new Error("UNSUPPORTED_ROUTER_SCHEMA_VERSION");
    for (const w of ROUTER_WORKSTREAMS) this.db.run("INSERT OR IGNORE INTO router_safety_state(workstream,status) VALUES(?,?)", [w, w === "ws1_supabase_p0" ? "PENDING_HUMAN_APPROVAL" : "PENDING"]);
  }
  private audit(w: RouterWorkstream, event: string, at: string, detail: unknown): void {
    canonicalUtcMs(at);
    this.db.run("INSERT INTO router_safety_audit(workstream,event,recorded_at_utc,detail_json) VALUES(?,?,?,?)", [w,event,at,JSON.stringify(detail)]);
  }
  acquireOrReclaim(workstream: RouterWorkstream, ownerId: string, nowUtc: string, expiresAtUtc: string): Lease {
    const now=canonicalUtcMs(nowUtc), exp=canonicalUtcMs(expiresAtUtc);
    if (!ownerId.trim() || exp<=now) throw new Error("INVALID_LEASE");
    return this.db.transactionImmediate(() => {
      const old=this.db.get<{owner_id:string;epoch:number;expires_at_utc:string}>("SELECT owner_id,epoch,expires_at_utc FROM router_safety_leases WHERE workstream=?",[workstream]);
      if (old && canonicalUtcMs(old.expires_at_utc)>now) throw new Error("LEASE_ALREADY_HELD");
      const epoch=(old?.epoch ?? 0)+1;
      this.db.run("INSERT INTO router_safety_leases(workstream,owner_id,epoch,expires_at_utc) VALUES(?,?,?,?) ON CONFLICT(workstream) DO UPDATE SET owner_id=excluded.owner_id,epoch=excluded.epoch,expires_at_utc=excluded.expires_at_utc",[workstream,ownerId,epoch,expiresAtUtc]);
      this.audit(workstream,"LEASE_ACQUIRED_OR_RECLAIMED",nowUtc,{ownerId,epoch,expiresAtUtc});
      return {ownerId,epoch,expiresAtUtc};
    });
  }
  renew(workstream: RouterWorkstream, ownerId: string, expectedEpoch: number, nowUtc: string, newExpiryUtc: string): Lease {
    const now=canonicalUtcMs(nowUtc), next=canonicalUtcMs(newExpiryUtc);
    return this.db.transactionImmediate(() => {
      const old=this.db.get<{owner_id:string;epoch:number;expires_at_utc:string}>("SELECT owner_id,epoch,expires_at_utc FROM router_safety_leases WHERE workstream=?",[workstream]);
      if (!old || old.owner_id!==ownerId || old.epoch!==expectedEpoch) throw new Error("STALE_FENCING_TOKEN");
      const current=canonicalUtcMs(old.expires_at_utc);
      if (current<=now) throw new Error("EXPIRED_LEASE_REQUIRES_RECLAIM");
      if (next<=current) throw new Error("LEASE_RENEWAL_MUST_EXTEND");
      this.db.run("UPDATE router_safety_leases SET expires_at_utc=? WHERE workstream=?",[newExpiryUtc,workstream]);
      this.audit(workstream,"LEASE_RENEWED",nowUtc,{ownerId,epoch:expectedEpoch,newExpiryUtc});
      return {ownerId,epoch:expectedEpoch,expiresAtUtc:newExpiryUtc};
    });
  }
  assertFence(workstream: RouterWorkstream, ownerId: string, expectedEpoch: number, nowUtc: string): void {
    const now=canonicalUtcMs(nowUtc);
    const row=this.db.get<{owner_id:string;epoch:number;expires_at_utc:string}>("SELECT owner_id,epoch,expires_at_utc FROM router_safety_leases WHERE workstream=?",[workstream]);
    if (!row || row.owner_id!==ownerId || row.epoch!==expectedEpoch || canonicalUtcMs(row.expires_at_utc)<=now) throw new Error("FENCED_WRITE_REJECTED");
  }
  recordTick(workstream: RouterWorkstream, nowUtc: string): number {
    canonicalUtcMs(nowUtc);
    return this.db.transactionImmediate(() => {
      this.db.run("UPDATE router_safety_state SET tick_count=tick_count+1 WHERE workstream=?",[workstream]);
      this.audit(workstream,"TICK_RECORDED",nowUtc,{});
      return Number(this.db.get<{tick_count:number}>("SELECT tick_count FROM router_safety_state WHERE workstream=?",[workstream])?.tick_count ?? 0);
    });
  }
  submitGemini(ownerId: string, epoch: number, cycleIndex: number, input: unknown, output: unknown, cycleId: string, nowUtc: string): string {
    canonicalUtcMs(nowUtc);
    if (!Number.isSafeInteger(cycleIndex) || cycleIndex<1 || !cycleId.trim()) throw new Error("INVALID_CYCLE");
    return this.db.transactionImmediate(() => {
      this.assertFence("ws2_chatgpt_gemini_loop",ownerId,epoch,nowUtc);
      const last=Number(this.db.get<{n:number}>("SELECT COALESCE(MAX(cycle_index),0) AS n FROM router_safety_cycles")?.n ?? 0);
      if (cycleIndex!==last+1) throw new Error("NON_CONTIGUOUS_CYCLE_INDEX");
      const inputDigest=sha(input), outputDigest=sha(output);
      this.db.run("INSERT INTO router_safety_cycles(cycle_id,cycle_index,input_digest,output_digest,status) VALUES(?,?,?,?,?)",[cycleId,cycleIndex,inputDigest,outputDigest,"AWAITING_CHATGPT_REVIEW"]);
      this.db.run("UPDATE router_safety_state SET status='AWAITING_CHATGPT_REVIEW' WHERE workstream='ws2_chatgpt_gemini_loop'");
      this.audit("ws2_chatgpt_gemini_loop","GEMINI_SUBMISSION_RECORDED",nowUtc,{cycleId,cycleIndex,inputDigest,outputDigest});
      return inputDigest;
    });
  }
  async verifyChatGptReceipt(receipt: AuthenticatedReceipt, nowUtc: string, auth: ReceiptAuthenticator): Promise<number> {
    canonicalUtcMs(nowUtc); canonicalUtcMs(receipt.verifiedAtUtc);
    if (!receipt.receiptId.trim() || !receipt.reviewerIdentity.trim() || receipt.reviewerIdentity.toLowerCase().startsWith("gemini") || receipt.workstreamId!=="ws2_chatgpt_gemini_loop") throw new Error("INVALID_REVIEWER_OR_RECEIPT_BINDING");
    const {signature,...payload}=receipt;
    if (!(await auth.verify(payload,signature))) throw new Error("RECEIPT_AUTHENTICATION_FAILED");
    return this.db.transactionImmediate(() => {
      const c=this.db.get<{cycle_index:number;input_digest:string;output_digest:string;status:string}>("SELECT cycle_index,input_digest,output_digest,status FROM router_safety_cycles WHERE cycle_id=?",[receipt.cycleId]);
      if (!c || c.status!=="AWAITING_CHATGPT_REVIEW") throw new Error("UNKNOWN_OR_COMPLETED_CYCLE");
      if (c.input_digest!==receipt.inputDigest || c.output_digest!==receipt.outputDigest) throw new Error("RECEIPT_DIGEST_MISMATCH");
      const rd=sha(payload);
      if (this.db.get("SELECT 1 FROM router_safety_receipts WHERE receipt_id=? OR receipt_digest=?",[receipt.receiptId,rd])) throw new Error("RECEIPT_REPLAY_REJECTED");
      const last=Number(this.db.get<{last_completed_paired_cycle:number}>("SELECT last_completed_paired_cycle FROM router_safety_state WHERE workstream='ws2_chatgpt_gemini_loop'")?.last_completed_paired_cycle ?? 0);
      if (c.cycle_index!==last+1) throw new Error("NON_CONTIGUOUS_PAIRED_COMPLETION");
      this.db.run("INSERT INTO router_safety_receipts VALUES(?,?,?,?,?)",[receipt.receiptId,rd,receipt.cycleId,receipt.reviewerIdentity,receipt.verifiedAtUtc]);
      this.db.run("UPDATE router_safety_cycles SET status='VERIFIED' WHERE cycle_id=?",[receipt.cycleId]);
      this.db.run("UPDATE router_safety_state SET status='VERIFIED',last_completed_paired_cycle=? WHERE workstream='ws2_chatgpt_gemini_loop'",[c.cycle_index]);
      this.audit("ws2_chatgpt_gemini_loop","PAIRED_CYCLE_VERIFIED",nowUtc,{cycleId:receipt.cycleId,receiptId:receipt.receiptId});
      return c.cycle_index;
    });
  }
  recoverAbandonedAttempts(ownerId: string, epoch: number, cutoffUtc: string, nowUtc: string): number {
    const cutoff=canonicalUtcMs(cutoffUtc), now=canonicalUtcMs(nowUtc);
    if (cutoff>now) throw new Error("RECOVERY_CUTOFF_IN_FUTURE");
    return this.db.transactionImmediate(() => {
      this.assertFence("ws3_durable_harness",ownerId,epoch,nowUtc);
      const rows=this.db.all<{attempt_id:string}>("SELECT attempt_id FROM router_safety_attempts WHERE status='ATTEMPTED' AND created_at_utc<=?",[cutoffUtc]);
      for (const row of rows) this.db.run("UPDATE router_safety_attempts SET status='FAILED' WHERE attempt_id=?",[row.attempt_id]);
      if (rows.length) {
        this.db.run("UPDATE router_safety_state SET status='FAILED' WHERE workstream='ws3_durable_harness'");
        this.audit("ws3_durable_harness","ABANDONED_ATTEMPTS_RECOVERED",nowUtc,{count:rows.length});
      }
      return rows.length;
    });
  }
  recordHarnessAttempt(ownerId: string, epoch: number, attemptId: string, nowUtc: string): void {
    canonicalUtcMs(nowUtc);
    this.db.transactionImmediate(() => {
      this.assertFence("ws3_durable_harness",ownerId,epoch,nowUtc);
      this.db.run("INSERT INTO router_safety_attempts(attempt_id,status,created_at_utc) VALUES(?,?,?)",[attemptId,"ATTEMPTED",nowUtc]);
      this.db.run("UPDATE router_safety_state SET status='RUNNING',harness_attempt_count=harness_attempt_count+1 WHERE workstream='ws3_durable_harness'");
      this.audit("ws3_durable_harness","HARNESS_ATTEMPT_RECORDED",nowUtc,{attemptId});
    });
  }
  verifyHarnessAttempt(ownerId: string, epoch: number, attemptId: string, evidence: {result:boolean;costUsd:number;runner:string;evidenceDigest:string;timestampUtc:string}, nowUtc: string, verify: (evidence: unknown)=>boolean): number {
    canonicalUtcMs(nowUtc); canonicalUtcMs(evidence.timestampUtc);
    if (evidence.result!==true || evidence.costUsd!==0 || !evidence.runner || !evidence.evidenceDigest || !verify(evidence)) throw new Error("HARNESS_EVIDENCE_NOT_VERIFIED_ZERO_COST");
    return this.db.transactionImmediate(() => {
      this.assertFence("ws3_durable_harness",ownerId,epoch,nowUtc);
      const a=this.db.get<{status:string}>("SELECT status FROM router_safety_attempts WHERE attempt_id=?",[attemptId]);
      if (!a || a.status!=="ATTEMPTED") throw new Error("ATTEMPT_UNKNOWN_OR_CONSUMED");
      const state=this.db.get<{last_verified_harness_cycle:number}>("SELECT last_verified_harness_cycle FROM router_safety_state WHERE workstream='ws3_durable_harness'");
      const next=(state?.last_verified_harness_cycle ?? 0)+1;
      this.db.run("UPDATE router_safety_attempts SET status='VERIFIED',evidence_digest=? WHERE attempt_id=?",[evidence.evidenceDigest,attemptId]);
      this.db.run("UPDATE router_safety_state SET status='VERIFIED',harness_verified_count=harness_verified_count+1,last_verified_harness_cycle=? WHERE workstream='ws3_durable_harness'",[next]);
      this.audit("ws3_durable_harness","HARNESS_CYCLE_VERIFIED",nowUtc,{attemptId,cycle:next,evidenceDigest:evidence.evidenceDigest});
      return next;
    });
  }
}
