/* rows.js: a sentence that sets several controls becomes one row per control (Raz, 2026-12-12: "לא ממש ברור כאן", then "כן, לתקן את כולם").
   ROWS(text, tx) returns HTML. tx is the page's own inline formatter ({id} and [LABEL] to chips).
   A sentence is turned into rows only when every clause in it is "control(s) + position", and the whole text has at least two such clauses.
   Anything else stays as the sentence it was, so no content changes, only its layout.
   Rows are spans (display:flex in rows.css rules below), so they can sit inside <p>, <li> or <div>. */
(function(){
"use strict";
const CT=String.raw`(?:\{\w+\}|\[[^\]]+\])`;
const CTS=new RegExp(String.raw`^(?:(כל(?: שורת)?)\s+)?((?:${CT})(?:\s*(?:,\s*|\s+ו־)(?:${CT}))*)(?:\s+(של (?:הסגול|הכתום|האימפקט|הדונר|הקיק|המסנן|מתנד \d)))?\s+(.+)$`);
const VAL=[
  [/^לשעה (\d+(?: עד \d+)?)$/,m=>"שעה "+m[1]],
  [/^(\d+(?: עד \d+)?)$/,m=>"שעה "+m[1]],
  [/^משעה (\d+) לשעה (\d+)$/,m=>`משעה ${m[1]} לשעה ${m[2]}`],
  [/^על (\[[^\]]+\])$/,m=>m[1]],
  [/^על ([0-9/T]+)$/,m=>`[${m[1]}]`],
  [/^על ([A-Z][A-Z0-9/&-]*(?: [A-Z0-9/&-]+)*)$/,m=>`[${m[1]}]`],
  [/^(מ־\[[^\]]+\] ל־\[[^\]]+\])$/,m=>m[1]],
  [/^(למעלה|למטה), על (\[[^\]]+\])$/,m=>`${m[1]}, ${m[2]}`],
  [/^(?:(\S+(?: \S+)?), )?לשעה (\d+)$/,m=>(m[1]?m[1]+", ":"")+"שעה "+m[2]],
  [/^(לאט )?מאפס (?:עד |ל)שעה (\d+)$/,m=>(m[1]||"")+"מאפס עד שעה "+m[2]],
  [/^(לאפס|עד הסוף שמאלה|עד הסוף ימינה|עד הסוף|שמאלה|ימינה|נמוך|גבוה|קצר|סגור|פתוח|מהיר|לאט|כבוי|דולק|הכי קצר|הכי ארוך|פעם אחת)$/,m=>m[1]]
];
function val(s){for(const [r,f] of VAL){const m=s.match(r);if(m)return f(m)}return null}
/* one clause: "{a} לשעה 3", "{a} ו־{b} לשעה 12", "מתג {a} על [X]: comment". Returns {k:[tokens],v,note} or null */
function clause(s,dflt){
  s=s.trim().replace(/^מתג\s+/,"");let note="";
  const c=s.indexOf(": ");if(c>0){note=s.slice(c+2);s=s.slice(0,c)}
  const pr=s.match(/^(.*\S)\s+(\([^()]+\))$/);if(pr){s=pr[1];note=note?pr[2]+" "+note:pr[2]}
  const m=s.match(CTS);
  if(!m){ if(dflt&&new RegExp(`^(?:${CT})(?:\\s*(?:,\\s*|\\s+ו־)(?:${CT}))*$`).test(s))return {k:s.match(new RegExp(CT,"g")),v:dflt,note};
    if(new RegExp(`^${CT}$`).test(s))return {k:[s],v:null,note};return null}
  const v=val(m[4]);if(v===null)return null;
  let pre=(m[1]?"כל השורה, ":"")+(m[3]?m[3]+": ":"");
  return {k:m[2].match(new RegExp(CT,"g")),v:pre+v,note};
}
/* split a sentence into clauses at ", " or " ו־" that comes right before a control */
const SPLIT=new RegExp(String.raw`,\s+(?:ו־|ו(?=מתג)|עם\s+)?(?=(?:מתג\s+)?(?:כל\s+)?${CT})|\s+ו־(?=(?:מתג\s+)?${CT}\s+(?!ו־))`);
function sentence(s){
  s=s.trim().replace(/\.$/,"");let dflt=null;
  const p=s.match(/^(לאפס): (.+)$/);if(p){dflt=p[1];s=p[2]}
  const parts=s.split(SPLIT);let out=[],tail="";
  /* parse clause by clause; what is left after the first clause that isn't "control + position" stays as words after the rows */
  for(let i=0;i<parts.length;i++){const c=clause(parts[i],dflt);if(!c){tail=parts.slice(i).join(", ");break}out.push(c)}
  while(out.length&&out[out.length-1].v===null){tail=parts.slice(out.length-1).join(", ");out.pop()}
  if(!out.length)return null;
  for(let i=out.length-1;i>=0;i--){if(out[i].v===null){if(!out[i].note){out[i].v=out[i+1].v}else return null}}
  /* controls that go to the same place share one row */
  const m=[];out.forEach(c=>{const l=m[m.length-1];if(l&&!l.note&&l.v===c.v)l.k=l.k.concat(c.k),l.note=c.note;else m.push(c)});
  m.tail=tail?tail+".":"";
  return m;
}
window.ROWS=function(text,tx){
  if(!text||typeof text!=="string")return tx(text||"");
  const sents=text.split(/(?<=\.)\s+/);let n=0;
  /* a short Hebrew heading before the controls ("חזרה: ...") stays as words, in front of the rows */
  const head=[];
  const parsed=sents.map((s,i)=>{let r=sentence(s);
    if(!r){const h=s.match(/^([א-ת][א-ת ־״׳]{0,14}): (.+)$/);if(h&&(r=sentence(h[2])))head[i]=h[1]+":"}
    if(r)r.forEach(c=>n+=c.k.length);return r});
  if(n<2)return tx(text);
  let h="",open=false;
  parsed.forEach((r,i)=>{
    if(r){if(head[i]){if(open){h+=`</span>`;open=false}h+=`<span class="cpr">${tx(head[i])}</span>`}
      if(!open){h+=`<span class="crows">`;open=true}
      r.forEach(c=>{h+=`<span class="crow"><span class="ck">${c.k.map(tx).join(`<span class="cand"> · </span>`)}</span><span class="cv">${tx(c.v)}${c.note?`<span class="cn">${tx(c.note)}</span>`:""}</span></span>`})
      if(r.tail){h+=`</span><span class="cpr">${tx(r.tail)}</span>`;open=false}}
    else{if(open){h+=`</span>`;open=false}h+=`<span class="cpr">${tx(sents[i])}</span>`}
  });
  if(open)h+=`</span>`;
  return h;
};
/* the look, injected once so every page that loads rows.js gets it */
const css=`.crows{display:flex;flex-direction:column;gap:4px;margin:3px 0}
.crow{display:flex;align-items:center;gap:8px;background:var(--panel,var(--surface,#1b1a26));border:1px solid var(--line,#383650);border-radius:10px;padding:6px 8px;min-height:36px}
.crow .ck{flex:0 0 auto;max-width:55%;display:flex;flex-wrap:wrap;gap:3px;direction:ltr;unicode-bidi:isolate;justify-content:flex-start}
.crow .cand{opacity:.6;align-self:center}
.crow .cv{flex:1;font-weight:700;line-height:1.35}
.crow .cn{display:block;font-weight:400;font-size:.88em;opacity:.8}
.cpr{display:block;margin:3px 0}`;
const st=document.createElement("style");st.textContent=css;(document.head||document.documentElement).appendChild(st);
})();
