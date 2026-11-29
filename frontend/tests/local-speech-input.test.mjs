import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import ts from 'typescript';
const source=readFileSync(new URL('../src/app/local-speech-input.ts',import.meta.url),'utf8');
const output=ts.transpileModule(source,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ES2022}}).outputText;
const {LocalSpeechInput,VoiceUploadError,whisperLanguage}=await import('data:text/javascript;base64,'+Buffer.from(output).toString('base64'));
const flush=()=>new Promise(resolve=>setTimeout(resolve,0));
function setup(upload=async()=>({text:'نحب terrain à Sousse',model:'whisper-large-v3-turbo-local'}),monitor){
  const updates=[],calls=[],recorders=[];let stopped=0;
  const stream={getTracks:()=>[{stop(){stopped++;}}]};
  const createRecorder=()=>{
    const recorder={state:'inactive',ondataavailable:null,onstop:null,onerror:null,start(){this.state='recording';},stop(){this.state='inactive';this.ondataavailable?.({data:new Blob(['sample audio'.repeat(30)],{type:'audio/webm'})});this.onstop?.();}};
    recorders.push(recorder);return recorder;
  };
  const input=new LocalSpeechInput(async(...args)=>{calls.push(args);return upload(...args);},(state,text)=>updates.push({state,text}),{supported:true,getStream:async()=>stream,createRecorder,monitor});
  return {input,updates,calls,recorders,stopped:()=>stopped,lastText:()=>updates.filter(x=>x.text!==undefined).at(-1)?.text};
}
test('recording does not upload until Stop; transcript stays in an editable draft',async()=>{
  const x=setup();await x.input.start('Projet :','auto');assert.equal(x.calls.length,0);assert.equal(x.input.state.active,true);
  x.input.stop();await flush();assert.equal(x.calls.length,1);assert.equal(x.calls[0][2],'auto');assert.equal(x.lastText(),'Projet : نحب terrain à Sousse');
  assert.equal(x.input.state.review,true);assert.equal(x.input.state.active,false);assert.ok(x.stopped()>0);
  assert.ok(x.input.recordingUrl?.startsWith('blob:'));x.input.cancel();assert.equal(x.input.recordingUrl,null);
});
test('cancel during recording stops microphone without uploading',async()=>{
  const x=setup();await x.input.start('','auto');x.input.cancel();await flush();assert.equal(x.calls.length,0);assert.ok(x.stopped()>0);
});
test('cancel during transcription aborts request and ignores late words',async()=>{
  let complete;const x=setup(()=>new Promise(resolve=>complete=resolve));await x.input.start('','auto');x.input.stop();await flush();
  x.input.cancel();complete({text:'late words',model:'whisper-large-v3-turbo-local'});await flush();
  assert.equal(x.calls[0][3].aborted,true);assert.equal(x.lastText(),undefined);assert.equal(x.input.state.review,false);
});
test('long transcripts are preserved and require shortening before sending',async()=>{
  const x=setup(async()=>({text:'a'.repeat(650),model:'whisper-large-v3-turbo-local'}));await x.input.start('','auto');x.input.stop();await flush();
  assert.equal(x.lastText().length,650);assert.equal(x.input.state.issue,'limit');
});
test('busy engine errors release microphone and do not overwrite typed text',async()=>{
  const x=setup(async()=>{throw new VoiceUploadError('voice_busy');});await x.input.start('typed draft','auto');x.input.stop();await flush();
  assert.equal(x.input.state.issue,'busy');assert.equal(x.input.state.active,false);assert.equal(x.lastText(),undefined);assert.ok(x.stopped()>0);
});
test('cancelling while permission is pending releases a stream granted later',async()=>{
  let grant;let stopped=0;const calls=[];
  const input=new LocalSpeechInput(async()=>{calls.push('upload');return {text:'',model:''};},()=>{}, {supported:true,getStream:()=>new Promise(resolve=>grant=resolve),createRecorder(){throw Error('must not create recorder after cancellation');}});
  const pending=input.start('','auto');input.stop();grant({getTracks:()=>[{stop(){stopped++;}}]});await pending;
  assert.equal(stopped,1);assert.equal(calls.length,0);assert.equal(input.state.active,false);
});
test('Whisper language hints use ISO codes and mixed mode uses detection',()=>{
  assert.equal(whisperLanguage('auto'),'auto');assert.equal(whisperLanguage('ar-TN'),'ar');assert.equal(whisperLanguage('fr-FR'),'fr');
});
test('live preview appears before Stop; full transcription replaces provisional words',async()=>{
  let count=0;const x=setup(async()=>({text:++count===1?'terrain à Sousse':'نحب terrain à Sousse de 3000 m²',model:'whisper-large-v3-turbo-local'}));
  await x.input.start('Projet :','auto');x.recorders[0].ondataavailable({data:new Blob(['audio'.repeat(40)],{type:'audio/webm'})});await x.input.preview(x.input.generation);
  assert.equal(x.input.state.active,true);assert.equal(x.input.state.stopping,false);assert.equal(x.lastText(),'Projet : terrain à Sousse');
  x.input.stop();await flush();assert.equal(x.lastText(),'Projet : نحب terrain à Sousse de 3000 m²');assert.equal(x.input.state.active,false);
  x.input.cancel();
});
test('cumulative previews replace guesses and retain the original audio header',async()=>{
  let count=0;const x=setup(async()=>({text:++count===1?'wrong guess':'correct words',model:'whisper-large-v3-turbo-local'}));
  await x.input.start('','en-US');
  x.recorders[0].ondataavailable({data:new Blob(['HEADER'+'a'.repeat(150)],{type:'audio/webm'})});
  await x.input.preview(x.input.generation);
  x.recorders[0].ondataavailable({data:new Blob(['tail'],{type:'audio/webm'})});
  await x.input.preview(x.input.generation);
  assert.equal(x.lastText(),'correct words');assert.equal(x.recorders.length,1);
  assert.equal(await x.calls[1][0].text(),'HEADER'+'a'.repeat(150)+'tail');x.input.cancel();
});
test('silence does not upload previews or a final recording',async()=>{
  const x=setup(undefined,()=>({hasVoice:()=>false,revision:()=>0,stop(){}}));
  await x.input.start('typed','auto');
  x.recorders[0].ondataavailable({data:new Blob(['silence'.repeat(40)],{type:'audio/webm'})});
  await x.input.preview(x.input.generation);x.input.stop();await flush();
  assert.equal(x.calls.length,0);assert.equal(x.lastText(),undefined);assert.equal(x.input.state.issue,'no-speech');
});
test('re-recording replaces the previous dictation but preserves the typed prefix',async()=>{
  let count=0;const x=setup(async()=>({text:++count===1?'old words':'new words',model:'whisper-large-v3-turbo-local'}));
  await x.input.start('Project:','auto');x.input.stop();await flush();
  await x.input.start(x.lastText(),'en-US');x.input.stop();await flush();
  assert.equal(x.lastText(),'Project: new words');x.input.cancel();
});

test('a server returning HTML is identified as missing API proxy',async()=>{
  const x=setup(async()=>{throw new VoiceUploadError('voice_proxy_missing');});await x.input.start('','auto');x.input.stop();await flush();
  assert.equal(x.input.state.issue,'connection');x.input.cancel();
});
test('a failing final request preserves already displayed preview text',async()=>{
  let count=0;const x=setup(async()=>{if(++count===1)return {text:'terrain Sousse',model:'whisper-large-v3-turbo-local'};throw new VoiceUploadError('voice_unavailable');});
  await x.input.start('','auto');x.recorders[0].ondataavailable({data:new Blob(['audio'.repeat(40)],{type:'audio/webm'})});await x.input.preview(x.input.generation);x.input.stop();await flush();
  assert.equal(x.lastText(),'terrain Sousse');assert.equal(x.input.state.active,false);x.input.cancel();
});

test('a rejected final transcript retracts provisional guesses and preserves typed prefix',async()=>{
  let count=0;const x=setup(async()=>{if(++count===1)return {text:'guess',model:'whisper-large-v3-turbo-local'};throw new VoiceUploadError('no_speech');});
  await x.input.start('Typed:','auto');x.recorders[0].ondataavailable({data:new Blob(['x'.repeat(200)],{type:'audio/webm'})});
  await x.input.preview(x.input.generation);x.input.stop();await flush();
  assert.equal(x.lastText(),'Typed:');assert.equal(x.input.state.review,false);assert.equal(x.input.state.issue,'no-speech');x.input.cancel();
});
