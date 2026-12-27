const sleep=ms=>new Promise(r=>setTimeout(r,ms));
window.__findTxt=re=>[...document.querySelectorAll('yt-formatted-string,span,div,tp-yt-paper-item')].find(e=>e.children.length===0&&e.offsetParent&&re.test(e.textContent.trim()));
window.__cl=async()=>{for(let i=0;i<3;i++){ const bs=[...document.querySelectorAll('ytcp-button,button,ytcp-icon-button')].filter(b=>b.offsetParent&&(/^Закрыть$/.test(b.innerText.trim())||/Закрыть/.test(b.getAttribute('aria-label')||'')) && !b.closest('ytcp-uploads-dialog')); bs.forEach(b=>b.click()); await sleep(800);} };
window.__up=async function(url,fname,title,desc,lang){
 const blob=await fetch(url,{cache:'no-store'}).then(r=>{if(!r.ok) throw new Error('fetch '+r.status); return r.blob()}); const f=new File([blob],fname,{type:'video/mp4'});
 { const od=document.querySelector('ytcp-uploads-dialog'); if(od&&od.offsetParent){ od.querySelector('#close-button')?.click(); await sleep(1500); await window.__cl(); } }
 if(!window.__findTxt(/^Добавить видео$/)){ [...document.querySelectorAll('ytcp-button, button')].find(b=>/Создать/.test(b.innerText)&&b.offsetParent).click(); await sleep(1200);}
 window.__findTxt(/^Добавить видео$/).click(); await sleep(3000);
 const inp=document.querySelector('ytcp-uploads-dialog input[type=file]'); const dt=new DataTransfer(); dt.items.add(f); inp.files=dt.files; inp.dispatchEvent(new Event('change',{bubbles:true}));
 let d; for(let i=0;i<30;i++){await sleep(1000); d=document.querySelector('ytcp-uploads-dialog'); if(d&&d.querySelectorAll('#textbox').length>=2) break; if(d&&/лимит|Загрузка недоступна/i.test(d.innerText)) return 'LIMIT';}
 if(/лимит|Загрузка недоступна/i.test(d.innerText)) return 'LIMIT';
 const boxes=[...d.querySelectorAll('#textbox')];
 const fill=(el,t)=>{el.focus();document.execCommand('selectAll');document.execCommand('insertText',false,t);el.dispatchEvent(new Event('input',{bubbles:true}));};
 fill(boxes[0],title); fill(boxes[1],desc);
 d.querySelector('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_MFK]').click();
 d.querySelector('#toggle-button').click(); await sleep(1500);
 for(const n of ['VIDEO_PAID_PRODUCT_PLACEMENT_NO','VIDEO_HAS_ALTERED_CONTENT_YES']) d.querySelector(`tp-yt-paper-radio-button[name=${n}]`)?.click();
 const t=[...d.querySelectorAll('ytcp-dropdown-trigger')].find(e=>e.innerText.includes('Язык видео')); t.click(); await sleep(1200);
 [...document.querySelectorAll('tp-yt-paper-item')].filter(e=>e.offsetParent&&e.innerText.trim()===lang)[0]?.click(); await sleep(800);
 const ok=[...d.querySelectorAll('ytcp-dropdown-trigger')].some(e=>e.innerText.includes(lang)) && ['VIDEO_MADE_FOR_KIDS_MFK','VIDEO_PAID_PRODUCT_PLACEMENT_NO','VIDEO_HAS_ALTERED_CONTENT_YES'].every(n=>d.querySelector(`tp-yt-paper-radio-button[name=${n}]`)?.hasAttribute('checked'));
 return ok?'filled':'CHECK';
};
window.__pubX=async function(){const d=document.querySelector('ytcp-uploads-dialog');
 for(let i=0;i<3;i++){d.querySelector('#next-button').click(); await sleep(1800);}
 d.querySelector('tp-yt-paper-radio-button[name=PUBLIC]').click(); await sleep(800);
 d.querySelector('#done-button').click(); await sleep(4000);
 const w=[...document.querySelectorAll('ytcp-dialog')].find(e=>e.offsetParent&&/Проверка видео ещё продолжается/.test(e.innerText));
 if(w){[...w.querySelectorAll('ytcp-button, button')].find(b=>/Опубликовать/.test(b.innerText))?.click(); await sleep(4000);} else await sleep(2000);
 [...document.querySelectorAll('ytcp-uploads-still-processing-dialog ytcp-button, ytcp-video-share-dialog ytcp-button')].find(b=>/Закрыть/.test(b.innerText))?.click();
 [...document.querySelectorAll('ytcp-video-share-dialog ytcp-icon-button')].find(b=>/Закрыть/.test(b.getAttribute('aria-label')||''))?.click();
 return 'published';};
window.__wait=async function(){for(let i=0;i<90;i++){const t=document.querySelector('ytcp-multi-progress-monitor')?.innerText||''; if(!t||/завершена/.test(t)) return 'up-ok'; await sleep(2000);} return 'up-slow';};
const MON=['янв.','февр.','мар.','апр.','мая','июн.','июл.','авг.','сент.','окт.','нояб.','дек.'];
window.__fmt=d=>d.getDate()+' '+MON[d.getMonth()]+' '+d.getFullYear()+' г.';
window.__setTime=async(ti,v)=>{ti.click(); ti.focus(); await sleep(1000); const it=[...document.querySelectorAll('tp-yt-paper-item')].find(e=>e.offsetParent&&e.textContent.trim()===v); if(!it) return 'noitem'; it.click(); await sleep(700); return ti.value;};
const MU=['ЯНВ.','ФЕВР.','МАР.','АПР.','МАЯ','ИЮН.','ИЮЛ.','АВГ.','СЕНТ.','ОКТ.','НОЯБ.','ДЕК.'];
window.__pickDay=async(dt)=>{const lab=MU[dt.getMonth()]+' '+dt.getFullYear(); for(let s=0;s<12;s++){ const cal=document.querySelector('ytcp-scrollable-calendar'); if(!cal) return false; const m=[...cal.querySelectorAll('.calendar-month')].find(e=>e.innerText.trim().toUpperCase().startsWith(lab)); if(m){ const sp=[...m.querySelectorAll('span.calendar-day')].find(e=>e.textContent.trim()===String(dt.getDate())&&!/invisible|disabled/.test(e.className)); if(sp){sp.scrollIntoView({block:'center'}); await sleep(300); sp.click(); await sleep(1000); return true;} } const scr=[cal,...cal.querySelectorAll('*')].find(e=>e.scrollHeight>e.clientHeight+20&&getComputedStyle(e).overflowY!=='visible'); (scr||cal).scrollTop+=250; await sleep(600);} return false;};
window.__setDate=async(sc,dateStr,dt)=>{const n=s=>s.replace(/\s+/g,' ').trim(); for(let a=0;a<2;a++){ document.body.click(); await sleep(400); sc.querySelector('#datepicker-trigger').click(); await sleep(1500); await window.__pickDay(dt); await sleep(800); if(n(sc.innerText).includes(n(dateStr))) return true;} return false;};
window.__sched=async function(dateStr,time,dt){const d=document.querySelector('ytcp-uploads-dialog');
 if(!d.querySelector('ytcp-visibility-scheduler')){ for(let i=0;i<3;i++){d.querySelector('#next-button').click(); await sleep(1800);} d.querySelector('#second-container-expand-button')?.click(); await sleep(1500);}
 const sc=d.querySelector('ytcp-visibility-scheduler'); if(!sc) return 'NOSCHED';
 const okd=await window.__setDate(sc,dateStr,dt);
 const ti=sc.querySelector('#time-of-day-container input'); let tv=await window.__setTime(ti,time); if(tv!==time){document.body.click(); await sleep(600); tv=await window.__setTime(ti,time);} await sleep(500);
 if(!okd||tv!==time) return 'SCHEDCHECK:'+sc.innerText.replace(/\s+/g,' ').slice(0,60)+' t='+tv;
 return 'sched-ok';};
window.__done=async function(){const d=document.querySelector('ytcp-uploads-dialog'); d.querySelector('#done-button').click(); await sleep(4000);
 const w=[...document.querySelectorAll('ytcp-dialog')].find(e=>e.offsetParent&&/Проверка видео ещё продолжается/.test(e.innerText));
 if(w){[...w.querySelectorAll('ytcp-button, button')].find(b=>/Запланировать|Опубликовать|Сохранить/.test(b.innerText))?.click(); await sleep(4000);} else await sleep(1500);
 [...document.querySelectorAll('ytcp-dialog ytcp-button, ytcp-video-share-dialog ytcp-button')].filter(b=>b.offsetParent&&/Закрыть/.test(b.innerText)).forEach(b=>b.click());
 [...document.querySelectorAll('ytcp-video-share-dialog ytcp-icon-button, ytcp-dialog ytcp-icon-button')].filter(b=>b.offsetParent&&/Закрыть/.test(b.getAttribute('aria-label')||'')).forEach(b=>b.click());
 await sleep(1500); await window.__cl(); return 'scheduled';};
window.__runS=async function(q,start,time){ window.__log=[]; window.__fin=0; const d0=new Date(start+'T12:00:00');
 for(let k=0;k<q.length;k++){ const it=q[k]; if(window.__stop){window.__log.push('STOPPED');break;}
  const dt=new Date(d0); dt.setDate(d0.getDate()+k); const ds=window.__fmt(dt);
  try{ const r=await window.__up(...it); if(r==='LIMIT'){window.__log.push(it[1]+' LIMIT at '+ds); window.__next={k,ds}; break;}
   const s=await window.__sched(ds,time,dt); if(s!=='sched-ok'){window.__log.push(it[1]+' '+s+' STOP'); window.__next={k,ds}; break;}
   const p=await window.__done(); const w=await window.__wait(); window.__log.push(it[1]+' '+r+' '+ds+' '+time+' '+p+' '+w);
  }catch(e){ window.__log.push(it[1]+' ERR '+e); window.__next={k,ds}; break;} }
 window.__fin=1; };

