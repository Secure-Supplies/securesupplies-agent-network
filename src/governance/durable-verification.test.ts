import test from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { NodeSqliteAdapter, SqliteDurableLedger, computeCanonicalIdempotencyKey, inspectRuntimeGuardrails, validateCycleReport, evaluatePullRequest, canonicalUtcMs } from "./durable-verification.ts";

test("canonical JSON is recursively key-order independent and preserves array order", () => {
  assert.equal(computeCanonicalIdempotencyKey({a:{x:1,y:2},b:[1,2]}), computeCanonicalIdempotencyKey({b:[1,2],a:{y:2,x:1}}));
  assert.notEqual(computeCanonicalIdempotencyKey({a:{x:1}}), computeCanonicalIdempotencyKey({a:{x:2}}));
  assert.notEqual(computeCanonicalIdempotencyKey({a:[1,2]}), computeCanonicalIdempotencyKey({a:[2,1]}));
  assert.notEqual(computeCanonicalIdempotencyKey({a:null}), computeCanonicalIdempotencyKey({}));
  assert.throws(() => computeCanonicalIdempotencyKey({a:undefined}));
  const circular:any={}; circular.self=circular;
  assert.throws(() => computeCanonicalIdempotencyKey(circular));
  assert.throws(() => computeCanonicalIdempotencyKey({a:1n}));
});

test("runtime guardrails require exact values and inspected runner", () => {
  const env={SSG_CHATGPT_AUTOMATED_WORKER_READY:"false",SSG_IMPLEMENTATION_WORKER_READY:"false",SSG_MAX_SPEND_USD:"0.00"};
  assert.equal(inspectRuntimeGuardrails(env,true,true).spendUsd,0);
  assert.throws(() => inspectRuntimeGuardrails(env,true,false));
  assert.throws(() => inspectRuntimeGuardrails({...env,SSG_MAX_SPEND_USD:"0"},true,true));
});

test("cycle receipts must exactly cover 1..N", () => {
  const receipt=(cycleIndex:number)=>({cycleIndex,pairedReviewReceiptId:`r${cycleIndex}`,reviewerId:"reviewer",verifiedAtUtc:"2026-12-09T00:00:00Z",attended:true,evidence:{source:"test"}});
  validateCycleReport(2,0,0,[receipt(1),receipt(2)]);
  assert.throws(() => validateCycleReport(2,0,0,[receipt(201),receipt(202)]));
  assert.throws(() => validateCycleReport(2,0,0,[receipt(1),receipt(1)]));
  assert.throws(() => validateCycleReport(Number.NaN,0,0,[]));
  assert.throws(() => validateCycleReport(1.5,0,0,[]));
});

test("SQLite ledger persists entries, receipts and item status; fixture namespaces isolate", async () => {
  const db=new DatabaseSync(":memory:");
  const adapter=new NodeSqliteAdapter(db);
  const live=new SqliteDurableLedger(adapter);
  const fixture=SqliteDurableLedger.fixture(adapter,"isolated");
  live.initialize();
  fixture.initialize();
  const now="2026-12-09T00:00:00Z";
  live.acquireLease("owner",1,"2026-12-10T00:00:00Z",now);
  const id=live.recordEntry({workstream:"item-7",branch:"feature/test",commitSha:"abc",epoch:1,ownerId:"owner",recordedAtUtc:now,nowUtc:now,summary:"test"});
  assert.match(id,/^rcpt_[a-f0-9]{64}$/);
  assert.throws(() => live.recordEntry({workstream:"item-7",branch:"feature/test",commitSha:"def",epoch:0,ownerId:"stale",recordedAtUtc:now,nowUtc:now,summary:"stale"}));
  assert.equal(await live.recordVerificationItem(7,[{id:"e1",source:"test"}],now,{verifyItem:async()=>true}),"PASS");
  assert.equal(db.prepare("SELECT COUNT(*) n FROM ledger_entries WHERE ns='live'").get().n,1);
  assert.equal(db.prepare("SELECT COUNT(*) n FROM ledger_entries WHERE ns LIKE 'fixture:%'").get().n,0);
  assert.notEqual(fixture.namespace,live.namespace);
  db.close();
});

test("PR readiness is blocked by missing exact-head approval and branch protection", async () => {
  const sha="a".repeat(40);
  const pr={number:9,authorLogin:"author",state:"open" as const,merged:false,baseRef:"main",baseSha:sha,headSha:sha,changedFiles:["a.ts"],checks:[{id:"1",name:"verify",headSha:sha,status:"completed" as const,conclusion:"success"}],reviews:[],mergeCommitSha:null};
  const provider={getMainHeadSha:async()=>sha,getBranchProtection:async()=>({protected:true,requiredApprovingReviews:1,requiredStatusChecks:["verify"],strictUpToDate:true,enforceAdmins:true,allowForcePushes:false,allowDeletions:false,dismissStaleReviews:true}),getPullRequest:async()=>pr,listAllOpenPullRequests:async()=>[pr],isEligibleIndependentReviewer:async()=>true};
  assert.equal((await evaluatePullRequest(9,provider)).disposition,"HOLD");
  assert.equal((await evaluatePullRequest(38,provider)).disposition,"NOT_A_PR_ISSUE");
});


test("file-backed SQLite survives reopen and immediate transactions roll back atomically", () => {
  const dir=mkdtempSync(join(tmpdir(),"ssg-ledger-"));
  const file=join(dir,"ledger.sqlite");
  try {
    let db=new DatabaseSync(file);
    let adapter=new NodeSqliteAdapter(db);
    let ledger=new SqliteDurableLedger(adapter);
    ledger.initialize();
    const now="2026-12-09T00:00:00Z";
    ledger.acquireLease("owner",1,"2026-12-10T00:00:00Z",now);
    ledger.recordEntry({workstream:"item-7",branch:"feature/persist",commitSha:"persist-sha",epoch:1,ownerId:"owner",recordedAtUtc:now,nowUtc:now,summary:"persisted"});
    assert.throws(()=>adapter.transactionImmediate(()=>{adapter.run("INSERT INTO ledger_entries VALUES(?,?,?,?,?,?,?,?,?,0,?)",["rollback-key","rollback-id","live","item-7","b","c",1,"owner",now,"rollback"]); throw new Error("interrupt");}));
    assert.equal(db.prepare("SELECT COUNT(*) n FROM ledger_entries WHERE idempotency_key='rollback-key'").get().n,0);
    db.close();
    db=new DatabaseSync(file);
    assert.equal(db.prepare("SELECT COUNT(*) n FROM ledger_entries WHERE ns='live'").get().n,1);
    db.close();
  } finally { rmSync(dir,{recursive:true,force:true}); }
});


test("independent SQLite connections enforce active lease ownership and epoch fencing", () => {
  const dir=mkdtempSync(join(tmpdir(),"ssg-lease-"));
  const file=join(dir,"lease.sqlite");
  try {
    const db1=new DatabaseSync(file); const db2=new DatabaseSync(file);
    const a=new SqliteDurableLedger(new NodeSqliteAdapter(db1));
    const b=new SqliteDurableLedger(new NodeSqliteAdapter(db2));
    a.initialize(); b.initialize();
    const t0="2026-12-09T00:00:00Z";
    a.acquireLease("worker-a",1,"2026-12-10T00:00:00Z",t0);
    assert.throws(()=>b.acquireLease("worker-b",2,"2026-12-12T00:00:00Z",t0),/LEASE_ALREADY_HELD/);
    const t1="2026-12-11T00:00:00Z";
    b.acquireLease("worker-b",2,"2026-12-12T00:00:00Z",t1);
    assert.throws(()=>a.recordEntry({workstream:"item-7",branch:"feature/old",commitSha:"old",epoch:1,ownerId:"worker-a",recordedAtUtc:t1,nowUtc:t1,summary:"stale"}),/LEASE_OWNERSHIP_OR_FENCE_FAILURE/);
    db1.close(); db2.close();
  } finally { rmSync(dir,{recursive:true,force:true}); }
});

test("existing ledger enforces canonical UTC and preserves lease epoch on renewal",()=>{assert.equal(canonicalUtcMs("2026-12-09T00:00:00.000Z"),Date.parse("2026-12-09T00:00:00.000Z"));assert.throws(()=>canonicalUtcMs("2026-02-30T00:00:00.000Z"));assert.throws(()=>canonicalUtcMs("2026-12-09T00:00:00+07:00"));const db=new DatabaseSync(":memory:");const ledger=new SqliteDurableLedger(new NodeSqliteAdapter(db));ledger.initialize();const t0="2026-12-09T00:00:00.000Z";ledger.acquireLease("owner",1,"2026-12-10T00:00:00.000Z",t0);assert.equal(ledger.renewLease("owner",1,"2026-12-11T00:00:00.000Z",t0).epoch,1);assert.throws(()=>ledger.renewLease("owner",0,"2026-12-12T00:00:00.000Z",t0),/STALE_FENCING_TOKEN/);assert.throws(()=>ledger.renewLease("owner",1,"2026-12-11T00:00:00.000Z",t0),/LEASE_RENEWAL_MUST_EXTEND/);db.close();});

test("existing cycle report validation supports absolute batch offsets 201-202",()=>{const r=(cycleIndex:number)=>({cycleIndex,pairedReviewReceiptId:`r${cycleIndex}`,reviewerId:"reviewer",verifiedAtUtc:"2026-12-09T00:00:00.000Z",attended:true,evidence:{source:"batch"}});validateCycleReport(2,0,0,[r(201),r(202)],201);assert.throws(()=>validateCycleReport(2,0,0,[r(201),r(202)]));});
