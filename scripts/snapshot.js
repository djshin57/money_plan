// 사용법: node scripts/snapshot.js > private/snapshot.txt
// (data.json 이 아직 없고 예전 data.enc.json 만 있으면 MONEY_PLAN_PASS 에 비밀번호 필요)
// 저장소의 앱(index.html)을 로컬에서 열어 세 탭의 계산 결과를 텍스트로 출력합니다.
// 출력에는 개인 금액이 들어 있으므로 private/ 아래에만 저장하세요(.gitignore 처리됨).
const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'..');
const pw=process.env.MONEY_PLAN_PASS||process.argv[2]||'';
if(!pw&&!fs.existsSync(path.join(root,'data.json'))){console.error('MONEY_PLAN_PASS 환경변수(또는 첫 인자)에 비밀번호를 넣으세요.');process.exit(2)}
const types={'.html':'text/html; charset=utf-8','.json':'application/json','.js':'text/javascript'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0])==='/'?'index.html':decodeURIComponent(q.url.split('?')[0]));
  if(!f.startsWith(root)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(0,'127.0.0.1',async()=>{
  const url=`http://127.0.0.1:${srv.address().port}/`;
  const b=await chromium.launch();const p=await b.newPage();const errs=[];
  p.on('pageerror',e=>errs.push(e.message));
  await p.goto(url);await p.evaluate(x=>{localStorage.clear();if(x)localStorage.setItem('ap5__pw',x)},pw);
  await p.goto(url);await p.waitForTimeout(4000);
  const sync=await p.innerText('#syncInfo');
  if(!/설정 파일 (새 버전 적용|최신)/.test(sync)){console.error('설정을 불러오지 못했습니다 (파일 없음 또는 비밀번호 오류): '+sync);await b.close();srv.close();process.exit(3)}
  const out=['# 플래너 스냅샷 '+new Date().toISOString(),'상태: '+sync];
  for(const [t,name] of [['a','이번 달'],['b','자산'],['c','미래']]){
    await p.click(`[data-t=${t}]`);await p.waitForTimeout(800);
    await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    out.push(`\n## 탭: ${name}\n`+(await p.innerText('#t-'+t)).replace(/\n{3,}/g,'\n\n'))}
  // 원본 설정값(입력 필드)도 함께
  const raw=await p.evaluate(()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k.startsWith('ap5_')&&!['ap5__pw','ap5__remoteT','ap5__base','ap5__px'].includes(k))o[k.slice(4)]=localStorage.getItem(k)}return o});
  out.push('\n## 원본 설정값\n'+JSON.stringify(raw,null,1));
  if(errs.length)out.push('\n## JS 오류\n'+errs.join('\n'));
  console.log(out.join('\n'));await b.close();srv.close()});
