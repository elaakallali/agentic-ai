import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import ts from 'typescript';

const source=readFileSync(new URL('../src/app/speech-input.ts',import.meta.url),'utf8');
const output=ts.transpileModule(source,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ES2022}}).outputText;
const {SpeechInput,speechLocale}=await import('data:text/javascript;base64,'+Buffer.from(output).toString('base64'));
class Engine {
  static current;
  constructor(){Engine.current=this;}
  start(){this.onstart?.();}
  stop(){this.stopped=true;}
  abort(){this.aborted=true;}
  result(parts){this.onresult?.({results:parts.map(([transcript,isFinal])=>({isFinal,length:1,0:{transcript}}))});}
  end(){this.onend?.();}
}
function setup(ctor=Engine){
  const updates=[];
  const input=new SpeechInput(ctor,(state,text)=>updates.push({state,text}));
  return {input,updates,lastText:()=>updates.filter(u=>u.text!==undefined).at(-1)?.text};
}
test('dictation previews repeated interim snapshots without duplication and preserves typed text',()=>{
  const {input,lastText}=setup();input.start('Projet :','fr-FR');const e=Engine.current;
  e.result([['Sousse',false]]);assert.equal(lastText(),'Projet : Sousse');
  e.result([['Sousse 3000 mètres',false]]);assert.equal(lastText(),'Projet : Sousse 3000 mètres');
  e.result([['Sousse 3000 mètres carrés',true]]);e.end();
  assert.equal(lastText(),'Projet : Sousse 3000 mètres carrés');
  assert.equal(input.state.active,false);assert.equal(input.state.review,true);
});
test('stopping waits for the final result before making the draft editable',()=>{
  const {input,lastText}=setup();input.start('','en-US');const e=Engine.current;
  e.result([['land',false]]);input.stop();assert.equal(e.stopped,true);assert.equal(input.state.active,true);
  e.result([['land in Sfax',true]]);e.end();assert.equal(lastText(),'land in Sfax');assert.equal(input.state.active,false);
});
test('permission rejection preserves the typed draft and permits another attempt',()=>{
  const {input,lastText}=setup();input.start('Existing draft','fr-FR');Engine.current.onerror({error:'not-allowed'});
  assert.equal(lastText(),'Existing draft');assert.equal(input.state.issue,'permission');assert.equal(input.state.active,false);
  input.start('Existing draft','fr-FR');assert.equal(input.state.issue,null);input.cancel();
});
test('reset or navigation cancels capture and ignores late results',()=>{
  const {input,updates}=setup();input.start('','fr-FR');const e=Engine.current;const stale=e.onresult;
  input.cancel();const count=updates.length;stale({results:[{isFinal:true,length:1,0:{transcript:'stale words'}}]});
  assert.equal(updates.length,count);assert.equal(e.aborted,true);assert.equal(input.state.active,false);
});
test('speech without a final event remains editable after recognition ends',()=>{
  const {input,lastText}=setup();input.start('Original','fr-FR');Engine.current.result([['uncertain',false]]);Engine.current.end();
  assert.equal(lastText(),'Original uncertain');assert.equal(input.state.issue,null);assert.equal(input.state.review,true);
});
test('network errors preserve the visible transcription for correction and sending',()=>{
  const {input,lastText}=setup();input.start('Projet','ar-TN');Engine.current.result([['terrain Sousse',false]]);Engine.current.onerror({error:'network'});
  assert.equal(lastText(),'Projet terrain Sousse');assert.equal(input.state.issue,'network');assert.equal(input.state.review,true);assert.equal(input.state.active,false);
});
test('a final segment does not erase later interim words when recognition ends',()=>{
  const {input,lastText}=setup();input.start('','ar-TN');Engine.current.result([['n7eb terrain',true],['à Sousse',false]]);Engine.current.end();
  assert.equal(lastText(),'n7eb terrain à Sousse');assert.equal(input.state.review,true);
});
test('empty results cannot erase an already visible transcript',()=>{
  const {input,lastText}=setup();input.start('','ar-TN');Engine.current.result([['terrain',false]]);Engine.current.result([]);Engine.current.end();
  assert.equal(lastText(),'terrain');assert.equal(input.state.review,true);
});
test('recognized speech obeys the API 500 character limit',()=>{
  const {input,lastText}=setup();input.start('a'.repeat(495),'fr-FR');const e=Engine.current;
  e.result([['long transcript',true]]);assert.equal(lastText().length,500);assert.equal(e.stopped,true);e.end();
  assert.equal(input.state.issue,'limit');assert.equal(lastText().length,500);
});
test('unsupported browsers keep a non-recording state',()=>{
  const {input}=setup(null);input.start('','fr-FR');assert.equal(input.supported,false);assert.equal(input.state.issue,'unsupported');assert.equal(input.state.active,false);
});
test('selected UI language maps to speech locales',()=>{
  assert.equal(speechLocale('fr'),'fr-FR');assert.equal(speechLocale('en'),'en-US');assert.equal(speechLocale('tn-latn'),'ar-TN');
});
