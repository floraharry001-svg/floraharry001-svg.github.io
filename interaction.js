'use strict';
const $=(s,c=document)=>c.querySelector(s),all=(s,c=document)=>Array.from(c.querySelectorAll(s));
const dlg=$('dialog'),drop=$('details.drop');
all('[data-open]').forEach(b=>b.onclick=()=>{dlg.showModal();document.body.classList.add('modal-up')});
$('.close',dlg).onclick=()=>dlg.close();
dlg.onclick=e=>{if(e.target===dlg)dlg.close()};
dlg.onclose=()=>document.body.classList.remove('modal-up');
all('a',dlg).forEach(a=>a.addEventListener('click',()=>dlg.close()));
document.addEventListener('click',e=>{if(!drop.contains(e.target))drop.open=false});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drop.open){drop.open=false;$('summary',drop).focus()}});
function file(text,name,mime){
 const a=document.createElement('a'),u=URL.createObjectURL(new Blob([text],{type:mime+';charset=utf-8'}));
 a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),4000);
}
const tool=$('#tool');
if(tool&&tool.dataset.kind==='sheet'){
 const rows=$('.rows'),base=rows.innerHTML;
 const money=n=>n.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
 function read(){
  let total=0,bad=false;
  const list=all('.entry',rows).map((row,i)=>{
   const fields=all('input',row),del=$('.delete',row);
   fields.forEach(input=>input.setAttribute('aria-label',input.dataset.label+' row '+(i+1)));
   del.setAttribute('aria-label','Remove row '+(i+1));del.disabled=rows.children.length===1;
   const [name,n,p,extra]=fields,valid=fields.every(x=>x.checkValidity());
   const sub=valid?Math.round((Number(n.value)*Number(p.value)+Number(extra.value))*100)/100:0;
   $('output',row).textContent=valid?money(sub):'—';total+=sub;bad||=!valid;
   return [name.value,n.value,p.value,extra.value,sub.toFixed(2)];
  });
  $('#sum').textContent=bad?'—':money(total);
  $('#export').disabled=bad;$('#error').hidden=!bad;
  return list;
 }
 rows.oninput=read;
 rows.onclick=e=>{const b=e.target.closest('.delete');if(b&&rows.children.length>1){b.closest('.entry').remove();read()}};
 $('#add').onclick=()=>{
  let row=rows.firstElementChild.cloneNode(true);
  all('input',row).forEach((el,i)=>el.value=['','1','0','0'][i]);
  rows.append(row);read();$('input',row).focus()
 };
 $('#reset').onclick=()=>{if(confirm('Replace the current rows with the original example?')){rows.innerHTML=base;read()}};
 $('#export').onclick=()=>{
  const quote=s=>'"'+(/^[\s\uFEFF]*[=+@-]/.test(s)?"'":"")+String(s).replaceAll('"','""')+'"';
  const data=[['Item','Quantity','Unit cost','Extras','Row total'],...read()];
  file('\uFEFF'+data.map(r=>r.map(quote).join(',')).join('\r\n'),tool.dataset.id+'.csv','text/csv');
 };
 read()
}
if(tool&&tool.dataset.kind==='qc'){
 const tests=all('.test'), states=()=>tests.map(t=>$('input:checked',t)?.value||'Open');
 function score(){
  const values=states(),issues=values.filter(x=>x==='Issue').length,ask=values.filter(x=>x==='Ask').length;
  const num=values.filter(x=>x!=='Open').length;
  $('#score').textContent=num+' / '+values.length+' reviewed';
  $('progress').value=num;
  $('#advice').textContent=issues?'Record the issue and check your support options before dispatch.':ask?'Request the missing evidence before deciding.':num===values.length?'All marked clear. Save your notes before leaving.':'Mark only the details visible in your photos.';
 }
 tool.onchange=score;
 $('#notes-file').onclick=()=>{
  const lines=tests.map((t,i)=>(i+1)+'. '+$('legend',t).innerText+' ['+states()[i]+']\n'+$('p',t).innerText);
  file([tool.dataset.id,...lines,$('#note').value].join('\n\n'),tool.dataset.id+'.txt','text/plain')
 };
 const pick=$('#upload'),view=$('#view');let urls=[];
 function clearImages(){urls.forEach(u=>URL.revokeObjectURL(u));urls=[];view.replaceChildren();$('#clear-pics').hidden=true}
 pick.onchange=()=>{
  clearImages();Array.from(pick.files).slice(0,2).forEach(f=>{
   if(!['image/jpeg','image/png','image/webp'].includes(f.type))return;
   const b=document.createElement('button'),el=new Image();const src=URL.createObjectURL(f);
   urls.push(src);el.src=src;el.alt=f.name;b.type='button';b.setAttribute('aria-label','Toggle photo size for '+f.name);
   b.onclick=()=>b.classList.toggle('large');b.append(el);view.append(b)
  });
  $('#clear-pics').hidden=!urls.length;
 };
 $('#clear-pics').onclick=()=>{pick.value='';clearImages()};score()
}
