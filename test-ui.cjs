// Exercise actual inline scripts with a minimal DOM and mocked network.
const vm=require('node:vm'), fs=require('node:fs'), assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8').replace('__SESSION__','mock');
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).join('\n');
const noop=()=>{}, ctx=new Proxy({createRadialGradient:()=>({addColorStop:noop})},{get:(o,k)=>o[k]||noop});
const storage={};
function build(){
 const nodes={};
 const el=()=>({value:'',children:[],append(x){this.children.push(x)},replaceChildren(){this.children=[]},getContext:()=>ctx,focus:noop});
 const find=k=>nodes[k]??=el();
 const env={window:{},localStorage:storage,document:{createElement:el,querySelector:find,addEventListener:noop},setInterval:noop,matchMedia:()=>({matches:false}),cancelAnimationFrame:noop,requestAnimationFrame:noop,AbortSignal};
 vm.runInNewContext(scripts,vm.createContext(env));
 return {find,env,send:q=>{find('input').value=q;return find('form').onsubmit({preventDefault:noop})}};
}
(async()=>{
 await build().send('task <b>demo</b>');
 const {find,env,send}=build();
 const task=find('#items').children[0];
 assert.equal(task.textContent,'<b>demo</b>');
 task.children[0].onclick();assert.equal(storage.ultronTasks,'[]');
 assert.match(env.local('timer 0 sec'),/Choose/);
 env.local('timer 1 min');assert.match(find('#timer').textContent,/remaining/);
 env.local('cancel timer');assert.equal(find('#timer').textContent,'');
 find('#motion').onclick();assert.equal(find('#motion').textContent,'Resume motion');
 let calls=0;
 env.fetch=async()=>{calls++;return {ok:true,text:async()=>'mock answer'}};
 await send('hi');assert.equal(calls,0);
 find('#cloud').onclick();await send('hi');assert.equal(calls,1);
 const latest=()=>find('#log').children.at(-1).textContent;
 assert.equal(latest(),'mock answer');
 env.fetch=async()=>{throw Error()};await send('hello');assert.match(latest(),/unavailable/);
 assert.equal(find('form button').disabled,false);
 console.log('UI logic passed');
})().catch(e=>{console.error(e);process.exitCode=1});
