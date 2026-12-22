/* Real local engine + mocked layout, trusted events and deterministic browser clock.
   JSDOM_MODULE=/local/node_modules/jsdom node test_dom.cjs /local/voltaire-local.user.js */
const {JSDOM}=require(process.env.JSDOM_MODULE || 'jsdom');
const fs=require('fs'), assert=require('node:assert/strict');
const script=fs.readFileSync(process.argv[2],'utf8');

function fixture(html,source=script,url='https://apprentissage.appli3.projet-voltaire.fr/niveaux') {
  const dom=new JSDOM(html,{url,runScripts:'outside-only',pretendToBeVisual:true});
  const w=dom.window,d=w.document, shadows=[], warnings=[], paintedWords=[];let key,network=0,time=0,next=1;
  const timers=new Map();
  w.setTimeout=(fn,delay=0)=>{const id=next++;timers.set(id,{fn,due:time+delay});return id;};
  w.clearTimeout=id=>timers.delete(id);
  w.requestAnimationFrame=fn=>w.setTimeout(()=>fn(time),16);w.cancelAnimationFrame=w.clearTimeout;
  const rectangle=(left=10,top=10,width=500)=>({left,right:left+width,top,bottom:top+25,width,height:25});
  w.Element.prototype.getClientRects=function(){
    if(this.hidden || this.closest('[hidden]'))return [];
    return [rectangle(10,this.closest('[data-offscreen]')?2000:10)];
  };
  const oldRange=d.createRange.bind(d);
  d.createRange=()=>{const r=oldRange();r.getClientRects=()=>{
    if(r.toString().length>1)paintedWords.push(r.toString());
    const parent=r.startContainer.parentElement;
    const word=parent?.closest('[data-word]');
    const left=word?Number(word.dataset.word)+r.startOffset*7:20;
    return [rectangle(left,10,Math.max(1,r.toString().length)*7)];
  };return r;};
  const oldShadow=w.Element.prototype.attachShadow;
  w.Element.prototype.attachShadow=function(options){const root=oldShadow.call(this,options);shadows.push(root);return root;};
  const oldAdd=d.addEventListener.bind(d);
  d.addEventListener=(type,listener,...args)=>{if(type==='keydown')key=listener;oldAdd(type,listener,...args);};
  w.console.warn=(...args)=>warnings.push(args.join(' '));
  const forbidden=()=>{network++;throw Error('Network forbidden');};
  w.fetch=forbidden;w.XMLHttpRequest=forbidden;w.WebSocket=forbidden;
  w.eval(source);
  const flush=async()=>{for(let i=0;i<5;i++)await Promise.resolve();};
  async function advance(ms){
    await flush();const end=time+ms;
    while(true){const item=[...timers].filter(([,v])=>v.due<=end).sort((a,b)=>a[1].due-b[1].due)[0];if(!item)break;
      time=item[1].due;timers.delete(item[0]);item[1].fn();await flush();
    }time=end;await flush();
  }
  function press(value='h',target=d.body,extra={}){let prevented=false;key({key:value,target,isTrusted:true,repeat:false,isComposing:false,ctrlKey:false,metaKey:false,altKey:false,shiftKey:false,composedPath:()=>[target],preventDefault(){prevented=true;},...extra});return prevented;}
  const count=()=>d.querySelectorAll('[data-local-french-overlay]').length;
  const shown=()=>shadows.at(-1)?.children.length||0;
  return {w,d,dom,advance,press,count,shown,warnings,paintedWords,timers,network:()=>network};
}
const exercise=text=>`<h1>Cliquez sur la faute</h1><p>Si vous voyez une faute, cliquez dessus ; sinon, cliquez sur le bouton « Il n’y a pas de faute ».</p><section id="exercise"><p id="sentence">${text}</p><button>IL N'Y A PAS DE FAUTE</button></section>`;
(async()=>{
  const f=fixture(exercise('Les enfants <strong>joue</strong> dans le jardin.')+'<input id="typing"><aside>Ces fleurs sont belle.</aside>');
  const {d,press,advance,count}=f, phrase=d.querySelector('#sentence'),original=phrase.innerHTML;
  await advance(5000);assert.equal(count(),0); // Nothing without H; no selection or selector.
  assert.equal(press(),true);await advance(0);assert.equal(count(),1);assert.equal(f.shown(),1);assert.equal(f.paintedWords.at(-1),'joue');
  assert.equal(phrase.innerHTML,original);assert.equal(f.w.getSelection().isCollapsed,true);
  await advance(799);assert.equal(count(),1);await advance(1);assert.equal(count(),0);assert.equal(f.timers.size,0); // Exact 800-ms lifetime.
  press();await advance(0);await advance(700);press();await advance(0);await advance(799);assert.equal(count(),1);await advance(1);assert.equal(count(),0); // H restarts a fresh flash.
  press();await advance(0);await advance(500);press('h',d.body,{repeat:true});await advance(500);assert.equal(count(),0); // Holding H never extends it.
  phrase.textContent='Elle est aller au marché.';await advance(100);assert.equal(count(),0); // Changing exercise never reveals answers on its own.
  press();await advance(0);assert.equal(count(),1);
  phrase.textContent='Les enfants jouent dans le jardin.';await advance(0);assert.equal(count(),0); // Cancel stale flash immediately.
  press();await advance(0);assert.equal(count(),0);assert.equal(f.timers.size,0);await advance(1200);assert.equal(count(),0);assert.equal(f.warnings.length,0);
  for(const extra of [{repeat:true},{isComposing:true},{ctrlKey:true},{metaKey:true},{altKey:true},{shiftKey:true},{isTrusted:false}]) assert.equal(press('h',d.body,extra),false);
  assert.equal(press('h',d.querySelector('#typing')),false);
  phrase.textContent='Ces fleurs sont belle.';press();await advance(0);assert.equal(count(),1);
  const replacement=phrase.cloneNode(true);phrase.replaceWith(replacement);await advance(0);assert.equal(count(),0);press();await advance(0);assert.equal(count(),1);
  f.w.dispatchEvent(new f.w.Event('popstate'));assert.equal(count(),0);assert.equal(f.network(),0);f.dom.window.close();

  // Straight apostrophes/glyphs are not exercise errors: never create even a transient overlay.
  for (const text of ["Il viendra s'il fait beau.", "L'enfant joue dans le jardin.",
      "Ces assurés attendent l'avis de l'expert.", 'Il répond : "Tout va bien."', 'Il attend encore...']) {
    const clean=fixture(exercise(text)),before=clean.d.querySelector('#sentence').innerHTML;
    for (let i=0;i<2;i++) {
      clean.press();await clean.advance(0);assert.equal(clean.count(),0,text);assert.equal(clean.shown(),0);
      assert.equal(clean.timers.size,0);await clean.advance(800);assert.equal(clean.count(),0);
    }
    assert.equal(clean.d.querySelector('#sentence').innerHTML,before);assert.equal(clean.warnings.length,0);
    assert.equal(clean.network(),0);clean.dom.window.close();
  }
  const apostropheError=fixture(exercise("Ces assurés attendes l'avis de l'expert."));
  apostropheError.press();await apostropheError.advance(0);assert.equal(apostropheError.count(),1);
  assert.equal(apostropheError.shown(),1);assert.equal(apostropheError.paintedWords.at(-1),'attendes');
  await apostropheError.advance(799);assert.equal(apostropheError.count(),1);
  await apostropheError.advance(1);assert.equal(apostropheError.count(),0);assert.equal(apostropheError.timers.size,0);apostropheError.dom.window.close();

  // One element per word, no DOM spaces: use rendered word gaps without altering HTML.
  const split=fixture(exercise('<span data-word="10">Les</span><span data-word="40">enfants</span><strong data-word="100">joue</strong><span data-word="140">dans</span><span data-word="180">le</span><span data-word="200">jardin.</span>'));
  split.press();await split.advance(0);assert.equal(split.count(),1);assert.equal(split.shown(),1);assert.equal(split.paintedWords.at(-1),'joue');assert.equal(split.warnings.length,0);split.dom.window.close();

  // Expo/RN Web renders grammatical blocks containing several separately focusable words.
  // The final block is only part of the phrase: it must not replace the complete word flow.
  const pressable=word=>'<div tabindex="0" style="display:flex;flex-direction:row"><div><span>'+word+'</span></div></div>';
  const block=words=>'<div style="display:flex;flex-direction:row">'+words.map(pressable).join('<span> </span>')+'</div>';
  const rn=fixture('<main><div style="display:flex"><div id="rn-sentence" style="display:flex;flex-direction:row;flex-wrap:wrap">'+block(['Ces','assurés'])+'<span> </span>'+block(['attendes'])+'<span> </span>'+block(["l’avis",'de',"l’expert."])+'</div><div style="display:flex"><div role="button"><span>Il n’y a pas de faute</span></div></div></div></main>');
  const rnOriginal=rn.d.querySelector('#rn-sentence').innerHTML;
  rn.press();await rn.advance(0);assert.equal(rn.count(),1,'RN word-block flow must target the whole phrase');assert.ok(rn.paintedWords.includes('attendes'));assert.equal(rn.warnings.length,0);assert.equal(rn.d.querySelector('#rn-sentence').innerHTML,rnOriginal);await rn.advance(800);assert.equal(rn.count(),0);rn.dom.window.close();

  const flow=words=>'<div style="display:flex;flex-direction:row;flex-wrap:wrap">'+words.map(pressable).join('<span> </span>')+'</div>';
  const nested=fixture('<main><section><div style="display:flex;flex-direction:row;flex-wrap:wrap">'+flow(['Les','enfants','jouent','dans','le','jardin.'])+flow(['Ces','fleurs','sont','belle.'])+'</div><button>Il n’y a pas de faute</button></section></main>');
  nested.press();await nested.advance(0);assert.equal(nested.count(),0);assert.ok(nested.warnings.length);nested.dom.window.close();

  // Menus, hidden/offscreen exercises and ambiguous visible exercises must not be checked.
  for (const html of ['<nav>'+exercise('Les enfants joue dans le jardin.')+'</nav>', '<div hidden>'+exercise('Les enfants joue dans le jardin.')+'</div>', exercise('Les enfants joue dans le jardin.')+exercise('Ces fleurs sont belle.'), '<section>'+exercise('Les enfants joue dans le jardin.').replace('<section id="exercise">','<section id="exercise" data-offscreen>')+'</section>']) {
    const a=fixture(html);a.press();await a.advance(1200);assert.equal(a.count(),0);assert.ok(a.warnings.length);assert.equal(a.network(),0);a.dom.window.close();
  }
  // Multiple prose blocks hidden behind a single content wrapper are still ambiguous.
  const history=fixture('<main><section><div class="exercise-content"><p>Les enfants jouent dans le jardin.</p><div><span>Phrase précédente :</span><p>Ces fleurs sont belle.</p></div></div><div><button>Il n’y a pas de faute</button></div></section></main>');
  history.press();await history.advance(0);assert.equal(history.count(),0);assert.ok(history.warnings.length);history.dom.window.close();
  // Existing custom selectors and manual selection on unsupported layouts still work.
  const configured=script.replace('"sentenceSelector": ""','"sentenceSelector": "#custom"');
  const custom=fixture('<p id="custom">Elle est aller au marché.</p>',configured);custom.press();await custom.advance(0);assert.equal(custom.count(),1);custom.dom.window.close();
  const manual=fixture('<p id="custom">Ces fleurs sont belle.</p>');const range=manual.d.createRange();range.selectNodeContents(manual.d.querySelector('p'));manual.w.getSelection().addRange(range);manual.press();await manual.advance(0);assert.equal(manual.count(),1);manual.dom.window.close();

  // Delayed analysis must not draw an old sentence after replacement or another H.
  const delayed=script.replace('const reply=await analyzeLocalSentence(source.text);','const reply=await new Promise(resolve=>setTimeout(()=>resolve(analyzeLocalSentence(source.text)),200));');
  const a=fixture(exercise('Les enfants joue dans le jardin.'),delayed);a.press();await a.advance(50);a.d.querySelector('#sentence').textContent='Les enfants jouent dans le jardin.';await a.advance(400);assert.equal(a.count(),0);a.dom.window.close();
  const b=fixture(exercise('Les enfants joue dans le jardin.'),delayed);b.press();await b.advance(100);b.press();await b.advance(99);assert.equal(b.count(),0);await b.advance(101);assert.equal(b.count(),1);await b.advance(799);assert.equal(b.count(),1);await b.advance(1);assert.equal(b.count(),0);b.dom.window.close();
  console.log('Passed: automatic targeting, 800-ms lifetime/retrigger, stale-result cancellation, clean sentences, split words, key guards, ambiguous/hidden/offscreen layouts, manual/custom targets and zero network (mocked layout/events; not live Safari).');
})().catch(error=>{console.error(error);process.exit(1);});
