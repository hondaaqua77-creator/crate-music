/* 自動確認用（CIのシミュレーターだけ。ストアに出すビルドには入らない）：移調 → バックアップ → 端末のファイルへ書き出し → 消す → 復元 → 開く */
setTimeout(async()=>{const R={steps:[],ok:false,ua:navigator.userAgent},W=ms=>new Promise(r=>setTimeout(r,ms)),P=window.Capacitor.Plugins,FS=P.Filesystem||window.Capacitor.registerPlugin('Filesystem');
  const say=(k,v)=>{R.steps.push([k,v]);console.log('SELFTEST',k,JSON.stringify(v))},save=()=>FS.writeFile({path:'selftest.json',data:JSON.stringify(R),directory:'DATA',encoding:'utf8'});
  const hash=async b=>{const u=new Uint8Array(await b.arrayBuffer());let h=2166136261;for(let i=0;i<u.length;i++)h=Math.imul(h^u[i],16777619)>>>0;return u.length+':'+h.toString(16)};
  const need=(c,m)=>{if(!c)throw new Error(m)},until=async(f,ms,m)=>{const t=Date.now();while(!(await f())){if(Date.now()-t>ms)throw new Error('timeout '+m);await W(200)}};
  const tap=s=>{const e=[...document.querySelectorAll(s)].find(x=>x.offsetParent!==null);need(e,'no '+s);e.click()},getPdf=id=>tx('blobs','readonly',s=>s.get('pdf:'+id));
  try{closeSheet();await W(500);const bin=atob('__PDF__'),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);
    await importScoreFiles([new File([u],'自動確認.pdf',{type:'application/pdf'})]);await until(()=>SV.doc&&SV.g,30000,'open');await W(1500);const id=SV.id;say('open',true);
    if(document.querySelector('[data-act="tipsClose"]'))document.querySelector('[data-act="tipsClose"]').click();await W(300);
    tap('[data-act="svTp"]');await until(()=>!SV.tpRead&&tpOf(S.tracks.get(id)).key,60000,'read');await W(500);tap('[data-act="tpStep"][data-d="-1"]');tap('[data-act="tpStep"][data-d="-1"]');tap('[data-act="tpDone"]');
    await until(()=>document.querySelector('.prog-undo'),60000,'transpose');say('transpose',document.querySelector('#prog').textContent);
    const t=S.tracks.get(id),ann=JSON.stringify(t.score.edit),out=await buildEditedPdf(t,{ann:true,keyLabel:true,credit:true,pages:null});say('pdf bytes',out.length);need(out.length>20000,'pdf too small');
    closeScore();const big=new Uint8Array(11*1048576);big.set(new TextEncoder().encode('%PDF-1.4\n'));for(let i=9;i<big.length;i++)big[i]=(i*2654435761>>>13)&255;
    S.tracks.set('selftestbig',{id:'selftestbig',title:'大きい楽譜',scoreOnly:true,addedAt:Date.now(),score:{},plays:0});saveTrack(S.tracks.get('selftestbig'));await tx('blobs','readwrite',s=>s.put(new Blob([big],{type:'application/pdf'}),'pdf:selftestbig'));
    const h1=await hash(await getPdf(id)),h2=await hash(await getPdf('selftestbig')),bk=await backupBlob();say('backup',{size:bk.blob.size,n:bk.n,skip:bk.skip});need(bk.n===2,'pdf count');
    const t0=Date.now();nativeShareFile(bk.blob,'selftest-backup.json',{title:'selftest'}).catch(e=>say('share',String(e)));say('second press blocked',(await nativeShareFile(bk.blob,'selftest-backup.json',{}))===false);
    let sz=0;await until(async()=>{try{sz=(await FS.stat({path:'share/selftest-backup.json',directory:'CACHE'})).size}catch(_){}return sz>=bk.blob.size},90000,'write '+sz);await W(500);say('written',{size:sz,ms:Date.now()-t0});
    const rd=(await FS.readFile({path:'share/selftest-backup.json',directory:'CACHE'})).data,rb=atob(rd),ru=new Uint8Array(rb.length);for(let i=0;i<rb.length;i++)ru[i]=rb.charCodeAt(i);const back=new Blob([ru]),same=(await hash(back))===(await hash(bk.blob));say('file identical',same);need(same,'file differs');
    for(const x of[id,'selftestbig']){S.tracks.delete(x);await tx('blobs','readwrite',s=>s.delete('pdf:'+x));await tx('tracks','readwrite',s=>s.delete(x)).catch(()=>{})}need(!(await getPdf(id)),'not erased');say('erased',true);
    await importBackup(new File([back],'b.json',{type:'application/json'}));await W(800);const a=(await hash(await getPdf(id)))===h1,b=(await hash(await getPdf('selftestbig')))===h2,c=JSON.stringify(S.tracks.get(id).score.edit)===ann;say('restored',{score:a,big:b,edits:c});need(a&&b&&c,'restore differs');
    await openScore(id);await until(()=>SV.doc&&SV.g,30000,'reopen');await W(1500);say('reopen',tpOf(S.tracks.get(id)).semi);need(tpOf(S.tracks.get(id)).semi===-2,'semi lost');R.ok=true}
  catch(e){say('ERROR',String(e&&e.stack||e).slice(0,400))}
  await save();console.log('SELFTEST DONE '+R.ok)},6000);
