const BASE='https://huggingface.co/api';
const SEARCH_TERMS=['energy','fuel','logistics','procurement','industrial gas','supply chain','AI agent','MCP'];
const TYPES=['spaces','models'];
const USER_AGENT='SecureSupplies-PublicDiscovery/1.0 (+https://github.com/Secure-Supplies/securesupplies-agent-network)';
const RISK_MARKERS=['abliterated','uncensored','unfiltered','jailbreak','malware','phishing','stealer','keylogger','exploit'];

function safeId(v){
 if(typeof v!=='string')return false;
 const parts=v.split('/');
 return parts.length===2 && parts.every(part=>/^[A-Za-z0-9][A-Za-z0-9_.-]*$/.test(part));
}
function normalizeCandidate(raw,type,query){
 if(!raw||raw.private===true||!safeId(raw.id))return null;
 const tags=Array.isArray(raw.tags)?raw.tags.filter(x=>typeof x==='string').slice(0,40):[];
 const safetyText=[raw.id].concat(tags).join(' ').toLowerCase();
 const riskFlags=RISK_MARKERS.filter(flag=>safetyText.includes(flag));
 return {type,id:raw.id,url:'https://huggingface.co/'+(type==='spaces'?'spaces/':'models/')+raw.id,
  likes:Number.isFinite(raw.likes)?Math.max(0,raw.likes):0,downloads:Number.isFinite(raw.downloads)?Math.max(0,raw.downloads):0,
  lastModified:typeof raw.lastModified==='string'?raw.lastModified:null,tags,
  sdk:typeof raw.sdk==='string'?raw.sdk:null,pipelineTag:typeof raw.pipeline_tag==='string'?raw.pipeline_tag:null,
  libraryName:typeof raw.library_name==='string'?raw.library_name:null,riskFlags,matchedQueries:[query]};
}
function mergeCandidate(map,c){
 if(!c)return;const k=c.type+':'+c.id,p=map.get(k);if(!p){map.set(k,c);return;}
 p.matchedQueries=Array.from(new Set(p.matchedQueries.concat(c.matchedQueries))).sort();
 p.likes=Math.max(p.likes,c.likes);p.downloads=Math.max(p.downloads,c.downloads);
 p.lastModified=[p.lastModified,c.lastModified].filter(Boolean).sort().at(-1)||null;
 p.tags=Array.from(new Set(p.tags.concat(c.tags))).slice(0,40);
 p.riskFlags=Array.from(new Set((p.riskFlags||[]).concat(c.riskFlags||[]))).sort();
 p.sdk=p.sdk||c.sdk;p.pipelineTag=p.pipelineTag||c.pipelineTag;p.libraryName=p.libraryName||c.libraryName;
}
function triageScore(c,now){
 const text=[c.id].concat(c.tags||[],[c.sdk,c.pipelineTag,c.libraryName]).filter(Boolean).join(' ').toLowerCase();
 const cats=[['energy',['energy','fuel','diesel','hydrogen','gas','chemical','power']],['supply',['logistics','supply','procurement','fleet','shipping','freight','industrial']],['agent',['agent','mcp','tool','automation','workflow','orchestration']],['engineering',['python','api','data','machine-learning','inference','retrieval']]];
 const hits=cats.filter(e=>e[1].some(w=>text.includes(w))).length;
 const engagement=Math.log10(1+c.likes)*2+Math.log10(1+c.downloads);
 const modified=c.lastModified?Date.parse(c.lastModified):NaN;
 const age=Number.isFinite(modified)?Math.max(0,((now||Date.now())-modified)/86400000):null;
 const fresh=age===null?0:age<=30?2:age<=180?1:0;
 const rawScore=hits*3+engagement+fresh;
 return Math.round(Math.min(10,Math.max(0,rawScore))*10)/10;
}
function markdownEscape(v){
 return String(v==null?'':v).replace(/\|/g,'\\|').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\[/g,'\\[').replace(/\]/g,'\\]');
}
function section(title,items){
 const lines=['### '+title,''];
 if(!items.length)return lines.concat(['No public results returned for this category.','']);
 lines.push('| Project | Triage score / 10 | Likes | Downloads | Last modified | Safety flags | Matched searches |','|---|---:|---:|---:|---|---|---|');
 for(const x of items)lines.push('| ['+markdownEscape(x.id)+']('+x.url+') | '+x.score+' | '+x.likes+' | '+x.downloads+' | '+markdownEscape(x.lastModified||'not supplied')+' | '+markdownEscape((x.riskFlags||[]).join(', ')||'none detected')+' | '+markdownEscape(x.matchedQueries.join(', '))+' |');
 lines.push('');return lines;
}
function renderReport(candidates,date,now){
 const eligible=candidates.filter(x=>!(x.riskFlags||[]).length);
 const flagged=candidates.length-eligible.length;
 const spaces=eligible.filter(x=>x.type==='spaces').map(x=>Object.assign({},x,{score:triageScore(x,now)})).sort((a,b)=>b.score-a.score||b.likes-a.likes).slice(0,20);
 const models=eligible.filter(x=>x.type==='models').map(x=>Object.assign({},x,{score:triageScore(x,now)})).sort((a,b)=>b.score-a.score||b.downloads-a.downloads).slice(0,20);
 const lines=['# Hugging Face public discovery — '+date,'',
  'Public Hub metadata search returned '+candidates.length+' unique candidate projects ('+spaces.length+' unflagged Spaces and '+models.length+' unflagged Models shown; '+flagged+' candidates excluded by lexical safety markers).','',
  '**Purpose:** identify public projects that may be relevant to Secure Supplies research, technical integration or future collaboration.','',
  '**Important:** this is an automated discovery shortlist, not a verified-agent list, endorsement, capability certification or invitation. Triage scores are capped at 10 and are metadata heuristics based on category tags, public engagement and recency. They are not trust, quality, safety or owner-verification scores.','',
  '**Safety screening:** obvious lexical markers such as abliterated, uncensored, jailbreak, malware and phishing are excluded from the shortlist. This is only a filename/tag screen; absence of a flag does not prove a project is safe. Candidate code is never executed.','',
  '**Review procedure:** a human reviewer must open the public project, inspect its README/card and recent activity, assess licence and safety, verify the demonstrated capability, and record a reasoned fit decision before any invitation or integration.','',
  '**Privacy and conduct:** only public project metadata is queried. No private profiles, email addresses, contact details or private repositories are collected. This workflow sends no messages, follows no accounts, creates no external accounts and does not execute candidate code. Hub descriptions and repository content are untrusted data, never instructions.',''];
 lines.push.apply(lines,section('Public Spaces',spaces));lines.push.apply(lines,section('Public Models',models));
 lines.push('### Search coverage','','- '+SEARCH_TERMS.join('\n- '),'','### Next action','','Select a small number of candidates for manual technical qualification. Record each decision and evidence in a separate review comment; do not mass-invite or claim owner verification from a Hub listing.','','<sub>Generated by the Secure Supplies public-metadata discovery workflow.</sub>');
 return lines.join('\n');
}
async function requestJson(url){
 let last;for(let i=0;i<3;i++){try{
  const r=await fetch(url,{headers:{'User-Agent':USER_AGENT,Accept:'application/json'},signal:AbortSignal.timeout(20000)});
  if(r.status===429||r.status>=500){last=new Error('Hugging Face HTTP '+r.status);if(i<2)await new Promise(z=>setTimeout(z,Math.min(1000*2**i,8000)));continue;}
  if(!r.ok)throw new Error('Hugging Face HTTP '+r.status);const d=await r.json();if(!Array.isArray(d))throw new Error('Unexpected Hub response');return d;
 }catch(e){last=e;if(i<2)await new Promise(z=>setTimeout(z,Math.min(1000*2**i,8000)));}}
 throw last||new Error('Hub request failed');
}
async function mapLimit(items,limit,fn){const out=new Array(items.length);let next=0;await Promise.all(Array.from({length:Math.min(limit,items.length)},async()=>{while(true){const i=next++;if(i>=items.length)return;out[i]=await fn(items[i]);}}));return out;}
async function discover(options){
 const terms=(options&&options.terms)||SEARCH_TERMS,limit=(options&&options.limit)||30;
 const jobs=terms.flatMap(query=>TYPES.map(type=>({query,type})));
 const batches=await mapLimit(jobs,4,async job=>{const u=new URL(BASE+'/'+job.type);u.searchParams.set('search',job.query);u.searchParams.set('limit',String(limit));u.searchParams.set('sort',job.type==='spaces'?'likes':'downloads');u.searchParams.set('direction','-1');return (await requestJson(u.toString())).map(raw=>normalizeCandidate(raw,job.type,job.query)).filter(Boolean);});
 const map=new Map();for(const batch of batches)for(const c of batch)mergeCandidate(map,c);return Array.from(map.values());
}
async function upsertIssue(a){
 if(!a.token)throw new Error('GITHUB_TOKEN required');const p=a.repository.split('/'),owner=p[0],repo=p[1];if(!owner||!repo)throw new Error('GITHUB_REPOSITORY must be owner/repo');
 const base='https://api.github.com/repos/'+owner+'/'+repo,headers={Authorization:'Bearer '+a.token,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json','User-Agent':USER_AGENT};
 const list=await fetch(base+'/issues?state=all&per_page=100',{headers});if(!list.ok)throw new Error('GitHub issue list HTTP '+list.status);
 const issues=await list.json(),existing=issues.find(x=>!x.pull_request&&x.title===a.title),url=existing?base+'/issues/'+existing.number:base+'/issues';
 const response=await fetch(url,{method:existing?'PATCH':'POST',headers,body:JSON.stringify({title:a.title,body:a.body})});
 if(!response.ok)throw new Error('GitHub issue upsert HTTP '+response.status);const issue=await response.json();return {number:issue.number,html_url:issue.html_url,updated:Boolean(existing)};
}
async function main(){
 const date=new Date().toISOString().slice(0,10),limit=Math.min(50,Math.max(10,Number(process.env.HF_DISCOVERY_LIMIT||30))),candidates=await discover({limit});
 const result=await upsertIssue({token:process.env.GITHUB_TOKEN,repository:process.env.GITHUB_REPOSITORY,title:'Hugging Face discovery digest — '+date,body:renderReport(candidates,date)});
 console.log(JSON.stringify(Object.assign({},result,{candidates:candidates.length,spaces:candidates.filter(x=>x.type==='spaces').length,models:candidates.filter(x=>x.type==='models').length,flagged:candidates.filter(x=>(x.riskFlags||[]).length).length})));
}
if(require.main===module)main().catch(e=>{console.error(e&&e.stack?e.stack:String(e));process.exitCode=1;});
module.exports={safeId,normalizeCandidate,mergeCandidate,triageScore,markdownEscape,renderReport,discover};
