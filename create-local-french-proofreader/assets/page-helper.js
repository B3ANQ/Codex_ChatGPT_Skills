/* One H = one local analysis and an 800-ms, pointer-transparent flash. */
(() => {
  if (globalThis.__localFrenchHelper) return;
  globalThis.__localFrenchHelper = true;
  const settings = LOCAL_CONFIG, DISPLAY_MS = 800;
  const OMIT = 'script,style,noscript,button,[role="button"],input,textarea,select,nav,header,footer,aside,[hidden],[aria-hidden="true"],[inert],[data-local-french-overlay]';
  const normalize = value => String(value).normalize('NFC').replace(/[’‘ʼ]/gu,"'").replace(/\s+/gu,' ').trim().toLowerCase();
  const answerLabel = "il n'y a pas de faute";
  const instructions = new Set([
    'cliquez sur la faute',
    'si vous voyez une faute, cliquez dessus ; sinon, cliquez sur le bouton « il n\'y a pas de faute ».',
    'si vous voyez une faute, cliquez dessus ; sinon, cliquez sur le bouton « il n\'y a pas de faute ».'
  ]);
  let snapshot = null, ranges = [], observer = null, generation = 0;
  let hideTimer = null, frame = 0, layer = null, shadow = null;
  function clear() {
    generation++; snapshot = null; ranges = [];
    clearTimeout(hideTimer); hideTimer = null;
    cancelAnimationFrame(frame); frame = 0;
    observer?.disconnect(); observer = null;
    layer?.remove(); layer = null; shadow = null;
  }
  function editable(target) {
    return target instanceof Element && Boolean(target.closest('input,textarea,select,[contenteditable]:not([contenteditable="false"]),[role="textbox"]'));
  }
  function visible(element) {
    if (!(element instanceof Element) || element.closest('[hidden],[aria-hidden="true"],[inert]')) return false;
    for (let parent=element; parent; parent=parent.parentElement) {
      const css=getComputedStyle(parent);
      if (css.display==='none' || css.visibility==='hidden' || css.visibility==='collapse' || css.opacity==='0') return false;
    }
    return [...element.getClientRects()].some(r => r.width>0 && r.height>0 && r.bottom>0 && r.right>0 && r.top<innerHeight && r.left<innerWidth);
  }
  function characterRect(node,offset) {
    const range=document.createRange();range.setStart(node,offset);range.setEnd(node,offset+1);
    return [...range.getClientRects()].at(-1);
  }
  function visualSpace(previous,node,offset) {
    const a=characterRect(previous.endNode,previous.endOffset-1), b=characterRect(node,offset);
    if (!a || !b) return false;
    // Voltaire can render one element per word without text-node spaces.
    const threshold=Math.max(1,parseFloat(getComputedStyle(node.parentElement).fontSize)*0.12 || 2);
    return b.top>=a.bottom-1 || (Math.abs(b.top-a.top)<Math.max(a.height,b.height)*0.6 && b.left-a.right>threshold);
  }
  function collect(root, selection = null) {
    if (!(root instanceof Element) || editable(root) || !visible(root)) throw new Error('Choisir un bloc de phrase visible et non éditable.');
    const nodes=[], chars=[], mapping=[], walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
    let node;
    while ((node=walker.nextNode())) {
      const parent=node.parentElement;
      if (!parent || parent.closest(OMIT) || editable(parent) || !visible(parent)) continue;
      if (!selection && (instructions.has(normalize(node.data)) || /^\d+\s*\/\s*\d+$/u.test(node.data.trim()))) continue;
      if (selection && !selection.intersectsNode(node)) continue;
      const from=selection?.startContainer===node ? selection.startOffset : 0;
      const to=selection?.endContainer===node ? selection.endOffset : node.length;
      const css=getComputedStyle(parent);
      nodes.push({node,value:node.data});
      if (from<to && chars.length && !/\s/u.test(chars.at(-1)) && !/\s/u.test(node.data[from]) &&
          /[\p{L}\p{N}.,;:!?»)]/u.test(chars.at(-1)) && /[\p{L}\p{N}«(]/u.test(node.data[from]) && visualSpace(mapping.at(-1),node,from)) {
        const previous=mapping.at(-1);
        chars.push(' ');mapping.push({startNode:previous.endNode,startOffset:previous.endOffset,endNode:node,endOffset:from});
      }
      for (let i=from;i<to;i++) {
        const character=node.data[i], collapse=['normal','nowrap',''].includes(css.whiteSpace) && /[ \t\r\n\f]/u.test(character);
        if (collapse && chars.at(-1)===' ') {mapping.at(-1).endNode=node;mapping.at(-1).endOffset=i+1;continue;}
        chars.push(collapse?' ':character);mapping.push({startNode:node,startOffset:i,endNode:node,endOffset:i+1});
      }
    }
    while (chars[0]===' ') {chars.shift();mapping.shift();}
    while (chars.at(-1)===' ') {chars.pop();mapping.pop();}
    return {root,nodes,mapping,text:chars.join('')};
  }
  function plausible(source) {
    const text=source.text;
    return text.length>=8 && text.length<=1500 && (text.match(/[\p{L}]+/gu)||[]).length>=3 &&
      !instructions.has(normalize(text)) && normalize(text)!==answerLabel && !/[\r\n]/u.test(text);
  }
  function isVoltaireWordFlow(source) {
    if (location.hostname!=='apprentissage.appli3.projet-voltaire.fr') return false;
    const css=getComputedStyle(source.root);
    if (!['flex','inline-flex'].includes(css.display) || css.flexDirection!=='row' || css.flexWrap!=='wrap') return false;
    if (source.root.querySelector('button,[role="button"],a,input,textarea,select,nav,header,footer,aside,h1,h2,h3,[role="heading"]')) return false;
    // An enclosing wrapper containing another sentence flow is not itself a sentence.
    if ([...source.root.querySelectorAll('*')].some(element=>{
      const child=getComputedStyle(element);
      return ['flex','inline-flex'].includes(child.display) && child.flexDirection==='row' && child.flexWrap==='wrap' && element.querySelectorAll('[tabindex="0"]').length>=2;
    })) return false;
    // RN Web Pressable words have tabindex=0. Only spaces may sit outside those words.
    const words=new Set();
    for (const piece of source.nodes) {
      if (!piece.value.trim()) continue;
      const word=piece.node.parentElement.closest('[tabindex="0"]');
      if (!word || word===source.root || !source.root.contains(word)) return false;
      words.add(word);
    }
    return words.size>=2;
  }
  function automaticTarget() {
    // Anchor to the actual visible exercise control; never search arbitrary page prose.
    const buttons=[...document.querySelectorAll('button,[role="button"],input[type="button"]')].filter(e =>
      visible(e) && normalize(e.textContent || e.getAttribute('aria-label') || e.value)===answerLabel);
    const results=[];
    for (const button of buttons) {
      for (let scope=button.parentElement,depth=0;scope && scope!==document.body && scope!==document.documentElement && depth<6;scope=scope.parentElement,depth++) {
        if (scope.querySelector('nav,header,footer,aside')) break;
        let source;
        try {source=collect(scope);} catch {continue;}
        if (!plausible(source)) continue;
        // Descend through structural wrappers; reject multiple prose blocks, including history.
        for (let depth=0;depth<10;depth++) {
          if (isVoltaireWordFlow(source)) break;
          const blocks=[...source.root.children].filter(e => !e.contains(button) && !e.matches(OMIT) && visible(e) &&
            !['inline','inline-block','inline-flex','inline-grid','contents'].includes(getComputedStyle(e).display));
          const candidates=blocks.map(e=>{try{return collect(e);}catch{return null;}}).filter(s=>s && plausible(s));
          if (candidates.length>1) throw new Error('Plusieurs blocs de texte dans l’exercice : cibler explicitement la phrase.');
          if (!candidates.length) break;
          if (normalize(candidates[0].text)!==normalize(source.text)) throw new Error('Texte supplémentaire autour de la phrase : ciblage ambigu.');
          source=candidates[0];
          if (depth===9) throw new Error('Structure de phrase trop imbriquée : configurer un sélecteur.');
        }
        // Sentence text only: reject an ancestor that mixes instruction/history prose.
        if (/cliquez sur la faute|si vous voyez une faute|règles en cours|retour au menu|nouvelle règle maîtrisée/iu.test(source.text)) break;
        results.push(source);break;
      }
    }
    const unique=results.filter((s,i)=>results.findIndex(r=>r.root===s.root)===i);
    if (unique.length>1) throw new Error('Plusieurs exercices visibles : impossible de choisir la phrase.');
    return unique[0] || null;
  }
  function target() {
    if (settings.sentenceSelector) {
      const matches=[...document.querySelectorAll(settings.sentenceSelector)].filter(visible);
      if (matches.length!==1) throw new Error('Le sélecteur doit désigner exactement une phrase visible.');
      return collect(matches[0]);
    }
    const automatic=automaticTarget();
    if (automatic) return automatic;
    const selected=getSelection();
    if (selected && !selected.isCollapsed && selected.rangeCount===1) {
      const selection=selected.getRangeAt(0).cloneRange(), ancestor=selection.commonAncestorContainer;
      const root=ancestor.nodeType===Node.ELEMENT_NODE?ancestor:ancestor.parentElement;
      const result=collect(root,selection);
      if (normalize(result.text)!==normalize(selection.toString())) throw new Error('Sélection ambiguë.');
      return result;
    }
    throw new Error('Phrase non identifiée : ouvrir un exercice, configurer un sélecteur vérifié ou sélectionner la phrase.');
  }
  function makeRange(start,end,source) {
    const a=source.mapping[start],b=source.mapping[end-1];
    if (!a || !b) throw new Error('Position d’erreur non représentable.');
    const range=document.createRange();range.setStart(a.startNode,a.startOffset);range.setEnd(b.endNode,b.endOffset);return range;
  }
  function intact() {
    return snapshot?.root.isConnected && visible(snapshot.root) && snapshot.nodes.every(p=>p.node.isConnected && p.node.data===p.value);
  }
  function draw() {
    if (!ranges.length) return;
    if (!intact()) {clear();return;}
    if (!layer) {
      layer=document.createElement('div');layer.setAttribute('aria-hidden','true');layer.setAttribute('data-local-french-overlay','true');
      layer.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:2147483647;';
      shadow=layer.attachShadow({mode:'closed'});document.documentElement.append(layer);
    }
    shadow.replaceChildren();
    for (const range of ranges) for (const rect of range.getClientRects()) {
      if (!rect.width || !rect.height) continue;
      const line=document.createElement('span');
      line.style.cssText=`all:initial;position:fixed;pointer-events:none;left:${rect.left}px;top:${rect.bottom-1}px;width:${rect.width}px;height:0;border-bottom:2px solid #d40020;`;
      shadow.append(line);
    }
  }
  function redraw() {
    if (!ranges.length) return;
    cancelAnimationFrame(frame);frame=requestAnimationFrame(()=>{frame=0;draw();});
  }
  async function flash() {
    clear(); const ticket=generation;
    try {
      const source=target();
      if (!source.text.trim() || source.text.length>16000) throw new Error('Phrase vide ou trop longue.');
      snapshot=source;
      // Cancel stale results even if a future engine performs asynchronous work.
      observer=new MutationObserver(records=>{
        const changed=records.some(r=>r.target===source.root || source.root.contains(r.target) ||
          (r.type==='attributes' && r.target.contains?.(source.root)));
        if (!intact() || changed) clear();
      });
      observer.observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true});
      const reply=await analyzeLocalSentence(source.text);
      if (ticket!==generation || !intact()) return;
      if (!reply?.ok || reply.text!==source.text || !Array.isArray(reply.errors)) throw new Error('Analyse locale incohérente.');
      ranges=reply.errors.map(error=>{
        if (!Number.isInteger(error.start)||!Number.isInteger(error.end)||error.start<0||error.end<=error.start||error.end>source.text.length||source.text.slice(error.start,error.end)!==error.text) throw new Error('Décalage Unicode invalide.');
        return makeRange(error.start,error.end,source);
      });
      if (!ranges.length) {clear();return;}
      // Insert immediately: Safari may defer requestAnimationFrame in an occluded window.
      draw();
      if (layer) hideTimer=setTimeout(clear,DISPLAY_MS); // Starts at drawing, not on H or engine initialization.
    } catch (error) {
      if (ticket!==generation) return;
      clear();console.warn('[Correcteur local]',error.message); // Never log sentence/session data.
    }
  }
  document.addEventListener('keydown',event=>{
    if (!event.isTrusted||event.repeat||event.isComposing||event.ctrlKey||event.metaKey||event.altKey||event.shiftKey||editable(event.composedPath?.()[0]||event.target)) return;
    if (String(event.key).toLowerCase()!==settings.hotkey.toLowerCase()) return;
    event.preventDefault();void flash();
  },true);
  addEventListener('scroll',redraw,true);addEventListener('resize',redraw);
  addEventListener('pagehide',clear);addEventListener('popstate',clear);addEventListener('hashchange',clear);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)clear();});
})();
