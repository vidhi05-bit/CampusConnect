const form=document.getElementById('chat-form'), input=document.getElementById('message'), messages=document.getElementById('messages');
function add(text,who){const el=document.createElement('div');el.className='bubble '+who;el.textContent=text;messages.appendChild(el);el.scrollIntoView({behavior:'smooth',block:'end'});}
async function ask(message){add(message,'user');const wait=document.createElement('div');wait.className='bubble bot';wait.textContent='Typing…';messages.appendChild(wait);try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message})});const data=await res.json();wait.textContent=data.answer||data.error||'Something went wrong.';}catch(e){wait.textContent='Could not connect. Please try again.';}}
form?.addEventListener('submit',e=>{e.preventDefault();const value=input.value.trim();if(value){input.value='';ask(value);}});
document.querySelectorAll('.suggestions button').forEach(b=>b.addEventListener('click',()=>ask(b.textContent)));
document.getElementById('clear')?.addEventListener('click',async()=>{await fetch('/api/clear',{method:'POST'});messages.replaceChildren();});
