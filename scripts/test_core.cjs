// Offline synthetic tests; not experimental data.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/../RoboQuiz_App.js','utf8');
const core=src.slice(src.indexOf('const MODELS'),src.indexOf('export default function App'));
const c={Platform:{OS:'web',Version:'test'},setTimeout,clearTimeout,AbortController,console};vm.createContext(c);
vm.runInContext(core+';globalThis.test={createRun,finished,controlFinished,controlSummary,stats,judgePrompt,validateQuestion,validateJudge,verdict,resultsCSV,attemptsCSV,humanCSV,controlsCSV,prepareBlind,apiCall,runStage,MODELS};',c);
const t=c.test;
(async()=>{
 const r=t.createRun();t.prepareBlind(r);assert.equal(r.rows.length,300);assert.equal(r.controls.length,90);
 for(const level of ['Easy','Medium','Hard'])for(let g=0;g<2;g++)for(const topic of r.config.topics)assert.equal(r.rows.filter(x=>x.level===level&&x.generator===g&&x.topic===topic).length,10);
 for(const variant of ['clean','multiple_correct','no_correct'])assert.equal(r.controls.filter(x=>x.variant===variant).length,30);
 for(const x of r.controls){t.validateQuestion(x.generation.value);const q=x.generation.value;const numeric=q.options.map(s=>{const z=s.split(' ')[0];return z.includes('/')?Number(z.split('/')[0])/Number(z.split('/')[1]):Number(z)});const answer=Number(q.explanation.match(/reference: (\d+)/)[1]);assert.deepEqual(Array.from(x.expected_indices),Array.from(numeric.flatMap((v,i)=>v===answer?[i]:[])));}
 const good=(indices)=>({correct_indices:indices,scientific_correctness:true,clarity:true,difficulty_match:true,topic_relevance:true,distractor_quality:true,ambiguous:false,explanation:'Mock'});
 let calls=0,next=good([1]);c.fetch=async(_url,o)=>{calls++;const b=JSON.parse(o.body);const value=b.temperature===0?next:{question:'Mock question',options:['one','two','three','four','five'],correct_index:1,explanation:'GENERATOR_SECRET'};return {ok:true,status:200,text:async()=>JSON.stringify({id:'mock-'+calls,model:b.model,provider:'mock',usage:{prompt_tokens:100,completion_tokens:50,total_tokens:150,cost:0.0001,completion_tokens_details:{reasoning_tokens:10}},choices:[{finish_reason:'stop',message:{content:JSON.stringify(value)}}]})};};
 for(const x of r.rows){await t.runStage(x.generation,'dummy',t.MODELS[x.generator],'mock generation','generation',t.validateQuestion,async()=>{});const prompt=t.judgePrompt(x);assert.ok(!prompt.includes('GENERATOR_SECRET'));assert.ok(!prompt.includes('correct_index'));const j=x.judge_order[0];await t.runStage(x.judges[j],'dummy',t.MODELS[j],prompt,'judge',t.validateJudge,async()=>{});assert.ok(t.finished(x));assert.ok(t.verdict(x.generation.value,x.judges[j].value).accepted);}
 for(const x of r.controls){next=good(x.expected_indices);const prompt=t.judgePrompt(x);assert.ok(!prompt.includes('Analytic reference'));assert.ok(!prompt.includes('correct_index'));for(const j of x.judge_order)await t.runStage(x.judges[j],'dummy',t.MODELS[j],prompt,'judge',t.validateJudge,async()=>{});assert.ok(t.controlFinished(x));assert.equal(t.verdict(x.generation.value,next).accepted,x.variant==='clean');if(x.variant==='clean')assert.equal(t.verdict({...x.generation.value,correct_index:x.wrong_key_index},next).accepted,false);}
 assert.equal(calls,780);assert.equal(t.stats(r).accepted,300);assert.equal(t.stats(r).controls.exact_answer_sets,180);assert.equal(t.resultsCSV(r).split('\r\n').length,601);assert.equal(t.attemptsCSV(r).split('\r\n').length,781);assert.equal(t.humanCSV(r).split('\r\n').length,301);assert.equal(t.controlsCSV(r).split('\r\n').length,181);
 await t.runStage(r.rows[0].generation,'dummy',t.MODELS[r.rows[0].generator],'mock','generation',t.validateQuestion,async()=>{});assert.equal(calls,780);
 console.log('PASS: balanced design, control references, 780 mocked requests, blind prompts, gate, counterfactuals, resume guard and CSV counts.');
})().catch(e=>{console.error(e);process.exitCode=1;});
