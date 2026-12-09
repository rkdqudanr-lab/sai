'use strict';
const $=id=>document.getElementById(id), levels=['전체','가벼운','편안한','깊은','진솔한'], icons={전체:'✿',가족:'🏡',친구:'🤝',일상:'☕',연말연초:'✨',창업:'🚀'};
let auth=null,state=null,working=false,polling=false,pollTimer,toastTimer,lastMix=-1,lastReveal=-1,lastSaved=-1,failures=0,saved=[];
const prefill=new URL(location.href).searchParams.get('room')||'';$('code').value=prefill.toUpperCase();$('welcome').src=POSES.wave;$('mascotMain').src=POSES.wave;
try{saved=JSON.parse(localStorage.getItem('sai-room-saved-v2')||'[]');if(!Array.isArray(saved))saved=[]}catch{saved=[]}
function toast(t){$('toast').textContent=t;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,2500)}
async function api(action,data={}){const res=await fetch('/api/room',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...auth,...data,action}),cache:'no-store'});let r;try{r=await res.json()}catch{throw Error('서버에 연결할 수 없어요. 실행 주소를 확인해 주세요.')}if(!res.ok){let e=Error(r.error||'요청에 실패했어요.');e.status=res.status;throw e}return r}
function pose(p,message,symbol='✦'){if($('mascotMain').src!==POSES[p])$('mascotMain').src=POSES[p];$('speech').textContent=message;$('reaction').textContent=symbol}
async function enter(action){if(working)return;let name=$('name').value.trim(),code=$('code').value.trim().toUpperCase();if(!name){$('err').textContent='닉네임을 입력해 주세요.';$('name').focus();return}if(action==='join'&&!/^[A-Z0-9]{6}$/.test(code)){$('err').textContent='초대 코드를 확인해 주세요.';return}working=true;$('create').disabled=$('join').disabled=true;$('err').textContent='';try{let r=await api(action,{name,code});auth={code:r.state.code,token:r.token};try{sessionStorage.setItem('sai-room-auth',JSON.stringify(auth))}catch{}openRoom(r.state)}catch(e){$('err').textContent=e.message}finally{working=false;$('create').disabled=$('join').disabled=false;controls()}}
function openRoom(s){lastMix=lastReveal=lastSaved=-1;$('entry').hidden=true;$('room').hidden=false;$('roomCode').textContent=s.code;const url=new URL('/',location.origin);url.searchParams.set('room',s.code);$('inviteUrl').value=url.href;$('qr').src='/api/room?url='+encodeURIComponent(url.href);$('linkNote').textContent=['localhost','127.0.0.1'].includes(location.hostname)?'다른 휴대폰과 공유하려면 PC의 Wi-Fi 주소로 다시 접속해 주세요.':'';history.replaceState(null,'',url);apply(s);schedule()}
function turnAction(){
 if(!state||state.mixing)return null;
 if(!state.question||state.completed)return state.host&&state.remaining?'draw':null;
 if(state.answerer!==state.me)return null;
 return state.turn_index===state.order.length-1&&state.remaining?'draw':'advance';
}
function controls(){
 if(!state)return;
 const lock=working||state.mixing||failures>0,action=turnAction(),mine=state.answerer===state.me,last=state.question&&state.turn_index===state.order.length-1;
 for(const id of ['cat','level','reset'])$(id).disabled=lock||!state.host;
 $('draw').disabled=lock||!action;
 $('card').disabled=lock||!state.host||!!state.question||!state.remaining;
 $('draw').textContent=state.mixing?'카드 섞는 중…':!state.question?'첫 질문 뽑기 →':state.completed?'다음 질문 뽑기 →':last?(state.remaining?'답변 완료 · 다음 질문 뽑기 →':'마지막 답변 완료 ✓'):'답변 완료 · 다음 사람으로 →';
 $('reroll').hidden=!state.question||!mine||state.turn_index!==0||last;
 $('reroll').disabled=lock||$('reroll').hidden||!state.remaining;
 const current=state.order.find(m=>m.status==='current');
 $('skip').hidden=!(state.host&&current&&!current.online&&!state.mixing);
 $('skip').disabled=lock||$('skip').hidden;
 $('save').disabled=$('copyQuestion').disabled=!state.question||state.mixing;
 $('reset').hidden=!state.host;
 $('hostNote').textContent=state.host?'첫 질문만 방장이 시작해요. 이후에는 참가자가 차례를 넘겨요. 방장이 나가면 방이 종료됩니다.':'새로 들어온 참가자는 다음 질문부터 참여해요.';
 $('actionNote').textContent=state.mixing?'같은 질문을 모두에게 공개할게요.':!state.question?'방장이 첫 질문을 뽑아 주세요.':state.completed?'모두 답변했어요!':mine?'내 차례예요. 답변을 마치면 버튼을 눌러 주세요.':'현재 답변자가 차례를 넘길 때까지 기다려 주세요.';
}
function renderOrder(s){
 const panel=$('orderPanel'),list=$('orderList');panel.hidden=!s.question||s.mixing;list.replaceChildren();
 if(panel.hidden)return;
 const done=s.order.filter(m=>m.status==='done').length,total=s.order.length;
 $('progressLabel').textContent=done+' / '+total+'명 답변 완료';
 $('progressFill').style.width=(total?done/total*100:100)+'%';
 for(const [i,m] of s.order.entries()){
  const li=document.createElement('li');li.className='order-row '+m.status;
  const name=document.createElement('span');name.textContent=(i+1)+'. '+m.name+(m.id===s.me?' (나)':'');
  const status=document.createElement('small');status.textContent=m.status==='done'?'✓ 답변 완료':m.status==='current'?(m.online?'답변 중':'자리 비움'):'대기 중';
  li.append(name,status);list.append(li);
 }
}
function apply(s){if(!Array.isArray(s.order)||typeof s.turn_index!=='number')throw Error('서버가 이전 버전입니다. 새 배포를 확인해 주세요.');state=s;failures=0;$('connection').textContent='● 연결됨 · '+(s.host?'방장':'참가자');$('connection').classList.remove('bad');$('role').textContent=s.host?'방장':'게스트';$('memberCount').textContent=s.members.filter(m=>m.online).length+'명 접속 중';$('people').replaceChildren();for(const m of s.members){let el=document.createElement('span');el.className='person'+(m.online?'':' off')+(s.answerer===m.id?' active':'');el.textContent=m.name+(m.host?' 👑':'')+(m.id===s.me?' (나)':'')+(m.online?'':' · 자리 비움');$('people').append(el)}$('cat').value=s.cat;$('level').value=s.level;$('remaining').textContent='남은 질문 '+s.remaining+'개';$('round').textContent=s.round?s.round+'번째 이야기':'첫 번째 이야기';const wrap=$('card').closest('.card-wrap');
if(s.mixing){if(lastMix!==s.revision){lastMix=s.revision;wrap.classList.add('mixing');$('shuffleStage').hidden=false;$('companion').classList.add('mixing');$('card').classList.remove('flip');$('answerer').textContent='두근두근…';$('turnHint').textContent='사이콩이 카드를 섞고 있어요.';pose('shuffle','이번에는 누가 이야기할까?');}}
else{wrap.classList.remove('mixing');$('shuffleStage').hidden=true;$('companion').classList.remove('mixing');if(s.question){let q=s.question;$('answerer').textContent=s.completed?'모두 답변 완료!':(s.answerer_name||'참가자')+' 님 차례!';$('turnHint').textContent=s.answerer===s.me?'내 차례예요! 편하게 이야기해 보세요.':'서로의 이야기를 들어주세요.';$('card').dataset.cat=q.cat;$('card').dataset.level=q.level;$('cardCat').textContent=icons[q.cat]+' '+q.cat;$('cardLevel').textContent='LEVEL '+q.level+' · '+levels[q.level];$('cardIcon').textContent=icons[q.cat];$('question').textContent=q.q;$('cardHint').textContent='하나의 질문, 모두의 이야기';$('dots').querySelectorAll('i').forEach((d,i)=>d.classList.toggle('on',i<q.level));if(lastReveal!==s.revision){lastReveal=s.revision;pose('reveal','짜잔! '+(s.answerer_name||'친구')+'의 이야기가 궁금해!');$('card').classList.remove('flip');$('turn').classList.remove('flash');void $('card').offsetWidth;$('card').classList.add('flip');$('turn').classList.add('flash')}}else{$('question').textContent='방장이 첫 질문을 뽑아 주세요.';$('cardCat').textContent='THE QUESTION CARD';$('cardLevel').textContent='랜덤 질문';$('cardIcon').textContent='✿';$('card').dataset.cat='전체';$('card').dataset.level=0;$('dots').querySelectorAll('i').forEach(d=>d.classList.remove('on'));$('answerer').textContent='누구의 차례일까요?';$('turnHint').textContent='질문과 함께 랜덤으로 공개됩니다.';pose('wave','친구들을 초대해 볼까?')}}renderOrder(s);renderSaved();controls()}
function schedule(){clearTimeout(pollTimer);if(auth)pollTimer=setTimeout(poll,state?.mixing?300:1200)}
async function poll(){if(!auth||polling)return;if(working){schedule();return}polling=true;try{const s=await api('state');if(auth&&!working)apply(s)}catch(e){if(e.status===404){exitRoom('방장이 방을 종료했거나 방이 만료되었어요.');return}failures++;$('connection').textContent='연결 끊김 · 다시 연결하는 중';$('connection').classList.add('bad');controls()}finally{polling=false;schedule()}}
async function command(action,data={}){if(working||!auth)return;working=true;while(polling)await new Promise(r=>setTimeout(r,20));controls();$('roomErr').textContent='';try{apply(await api(action,data))}catch(e){$('roomErr').textContent=e.message;if(e.status===404)exitRoom(e.message)}finally{working=false;controls();schedule()}}
function exitRoom(message=''){auth=null;state=null;clearTimeout(pollTimer);try{sessionStorage.removeItem('sai-room-auth')}catch{}$('room').hidden=true;$('entry').hidden=false;$('err').textContent=message;history.replaceState(null,'','/')}
async function copy(t){try{if(navigator.clipboard&&isSecureContext)await navigator.clipboard.writeText(t);else{const el=document.createElement('textarea');el.value=t;document.body.append(el);el.select();let ok=document.execCommand('copy');el.remove();if(!ok)throw Error()}toast('복사했어요.')}catch{prompt('아래 내용을 복사해 주세요.',t)}}
function renderSaved(){let q=state?.question;$('save').textContent=q&&saved.some(x=>x.id===q.id)?'♥ 저장됨':'♡ 질문 저장';$('savedCount').textContent=saved.length;const list=$('savedList');list.replaceChildren();for(const x of saved){let p=document.createElement('p');p.className='deck-item';p.textContent=x.q;let b=document.createElement('button');b.className='remove';b.textContent='×';b.onclick=()=>{saved=saved.filter(y=>y.id!==x.id);persistSaved();renderSaved()};p.append(b);list.append(p)}}function persistSaved(){try{localStorage.setItem('sai-room-saved-v2',JSON.stringify(saved))}catch{}}
$('create').onclick=()=>enter('create');$('join').onclick=()=>enter('join');$('name').onkeydown=e=>{if(e.key==='Enter')enter($('code').value?'join':'create')};$('code').onkeydown=e=>{if(e.key==='Enter')enter('join')};$('cat').onchange=$('level').onchange=()=>command('settings',{cat:$('cat').value,level:+$('level').value});function turnCommand(action){if(!state||!action)return;command(action,{revision:state.revision,turn_index:state.turn_index,answerer:state.answerer})} $('draw').onclick=()=>turnCommand(turnAction());$('card').onclick=()=>{if(!state?.question)turnCommand(turnAction())};$('skip').onclick=()=>turnCommand('recover');$('reroll').onclick=()=>turnCommand('reroll');$('reset').onclick=()=>{if(confirm('이미 뽑은 질문을 다시 뽑을 수 있도록 초기화할까요?'))command('reset')};$('leave').onclick=async()=>{if(working||!auth||!confirm(state?.host?'방을 종료할까요? 모든 참가자가 나가게 됩니다.':'방에서 나갈까요?'))return;working=true;controls();try{await api('leave');exitRoom()}catch(e){if(e.status===404)exitRoom(e.message);else $('roomErr').textContent=e.message}finally{working=false;controls();schedule()}};$('copyInvite').onclick=()=>copy($('inviteUrl').value);$('copyCode').onclick=()=>copy(state.code);$('copyQuestion').onclick=()=>state?.question&&copy(state.question.q);$('save').onclick=()=>{const q=state?.question;if(!q)return;if(saved.some(x=>x.id===q.id))saved=saved.filter(x=>x.id!==q.id);else{saved.push(q);pose('heart','좋은 질문은 간직하자!','♥');toast('저장했어요.')}persistSaved();renderSaved()};
(async()=>{try{const a=JSON.parse(sessionStorage.getItem('sai-room-auth')||'null');if(a&&(!prefill||prefill===a.code)){auth=a;openRoom(await api('state'))}}catch{auth=null;try{sessionStorage.removeItem('sai-room-auth')}catch{}}})();
