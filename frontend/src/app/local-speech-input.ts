import type { VoiceIssue, VoiceState } from './speech-input';

export interface RecordedTranscript { text: string; model: string; language?: string | null; }
export type UploadRecording = (audio: Blob, filename: string, language: string, signal: AbortSignal) => Promise<RecordedTranscript>;
interface AudioStream { getTracks(): Array<{stop(): void}>; }
interface AudioRecorder {
  state: string;
  ondataavailable: ((event: {data: Blob}) => void) | null;
  onstop: (() => void) | null;
  onerror: (() => void) | null;
  start(timeslice?: number): void; stop(): void;
}
export interface RecorderEnvironment {
  supported: boolean;
  getStream(): Promise<AudioStream>;
  createRecorder(stream: AudioStream): AudioRecorder;
  monitor?(stream: AudioStream): {hasVoice(): boolean; revision(): number; stop(): void};
}
export function recorderEnvironment(): RecorderEnvironment {
  return {
    supported: typeof window !== 'undefined' && window.isSecureContext && !!navigator.mediaDevices?.getUserMedia && typeof MediaRecorder !== 'undefined',
    getStream: () => navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}}),
    monitor: stream => {
      const context=new AudioContext();
      void context.resume().catch(()=>{});
      const source=context.createMediaStreamSource(stream as MediaStream);
      const analyser=context.createAnalyser();analyser.fftSize=2048;source.connect(analyser);
      const samples=new Float32Array(analyser.fftSize);let voicedFrames=0;
      const timer=setInterval(()=>{
        analyser.getFloatTimeDomainData(samples);
        const rms=Math.sqrt(samples.reduce((sum,value)=>sum+value*value,0)/samples.length);
        // Energy gate, not a speech classifier: reject silence before contacting Whisper.
        if(rms>0.008)voicedFrames++;
      },50);
      return {hasVoice:()=>voicedFrames>=5,revision:()=>voicedFrames,stop:()=>{clearInterval(timer);source.disconnect();void context.close().catch(()=>{});}};
    },
    createRecorder: stream => {
      const mimeType=['audio/webm;codecs=opus','audio/mp4','audio/ogg;codecs=opus'].find(mime=>MediaRecorder.isTypeSupported(mime));
      return new MediaRecorder(stream as MediaStream,mimeType?{mimeType}:undefined) as unknown as AudioRecorder;
    },
  };
}
export function whisperLanguage(locale: string): string {
  if(locale==='fr-FR') return 'fr'; if(locale==='en-US') return 'en';
  if(locale==='ar-TN'||locale==='ar-SA') return 'ar'; return 'auto';
}
export class VoiceUploadError extends Error { constructor(readonly code: string){super(code);} }
export class LocalSpeechInput {
  state: VoiceState={active:false,stopping:false,review:false,issue:null};
  recordingUrl: string | null=null;
  private recorder: AudioRecorder | null=null;
  private stream: AudioStream | null=null;
  private timer: ReturnType<typeof setTimeout> | null=null;
  private aborter: AbortController | null=null;
  private generation=0;
  private chunks: Blob[]=[];
  private base='';
  private locale='auto';
  private liveStartTimer:ReturnType<typeof setInterval>|null=null;
  private monitor: ReturnType<NonNullable<RecorderEnvironment["monitor"]>> | null=null;
  private previewRevision=0;
  private lastDraft: string | null=null;
  private lastBase="";
  private liveBusy=false;
  constructor(private readonly upload: UploadRecording,
    private readonly update: (state: VoiceState,text?: string)=>void,
    private readonly environment: RecorderEnvironment=recorderEnvironment()){}
  get supported(){return this.environment.supported;}
  async start(draft:string,locale:string){
    if(this.state.active) return;
    if(!this.supported){this.publish({issue:'unsupported'});return;}
    if(draft.length>=500 && draft!==this.lastDraft){this.publish({issue:'limit'});return;}
    const generation=++this.generation;
    this.clearRecording();
    this.base=draft===this.lastDraft?this.lastBase:draft.trimEnd();this.locale=locale;this.chunks=[];this.liveBusy=false;this.previewRevision=0;
    this.publish({active:true,stopping:false,review:false,issue:null});
    try{
      const stream=await this.environment.getStream();
      if(generation!==this.generation){stream.getTracks().forEach(t=>t.stop());return;}
      this.stream=stream;
      this.monitor=this.environment.monitor?.(stream)??null;
      const recorder=this.environment.createRecorder(stream);this.recorder=recorder;
      recorder.ondataavailable=event=>{
        if(generation!==this.generation||!event.data.size)return;
        this.chunks.push(event.data);
        if(this.chunks.reduce((total,chunk)=>total+chunk.size,0)>8*1024*1024){this.cancel();this.publish({issue:'limit'});}
      };
      recorder.onerror=()=>{if(generation===this.generation){this.cancel();this.publish({issue:'audio'});}};
      recorder.onstop=()=>{if(generation===this.generation)void this.transcribe(generation);};
      recorder.start(250);
      // Always include the container header and all preceding audio. Each response
      // replaces the provisional transcript rather than joining uncertain fragments.
      this.liveStartTimer=setInterval(()=>void this.preview(generation),4000);
      this.timer=setTimeout(()=>this.stop(),60000);
    }catch(error){
      if(generation!==this.generation)return;
      this.cleanup();
      this.publish({active:false,stopping:false,issue:error instanceof Error && ['NotAllowedError','SecurityError'].includes(error.name)?'permission':'audio'});
    }
  }
  stop(){
    if(this.state.stopping)return;
    if(!this.recorder){this.cancel();return;}
    this.publish({stopping:true});
    if(this.timer)clearTimeout(this.timer);this.timer=null;
    if(this.recorder.state==='inactive')void this.transcribe(this.generation);
    else {try{this.recorder.stop();}catch{this.cancel();this.publish({issue:'audio'});}}
  }
  cancel(){
    this.generation++;this.aborter?.abort();this.aborter=null;
    this.cleanup();this.chunks=[];this.clearRecording();
    this.publish({active:false,stopping:false,review:false,issue:null});
  }
  private async transcribe(generation:number){
    this.publish({stopping:true});
    this.aborter?.abort();
    const mime=this.chunks.find(chunk=>chunk.type)?.type||'audio/webm';
    const audio=new Blob(this.chunks,{type:mime});this.chunks=[];
    const hasVoice=this.monitor?.hasVoice()??true;
    this.cleanup();
    if(!audio.size || !hasVoice){this.publish({active:false,stopping:false,issue:'no-speech'});return;}
    this.clearRecording();
    this.recordingUrl=URL.createObjectURL(audio);
    this.publish({stopping:true});
    const extension=mime.includes('mp4')?'mp4':mime.includes('ogg')?'ogg':'webm';
    const aborter=new AbortController();this.aborter=aborter;
    try{
      const response=await this.upload(audio,`recording.${extension}`,whisperLanguage(this.locale),aborter.signal);
      if(generation!==this.generation)return;
      const transcript=response.text.trim();
      if(!transcript){this.lastDraft=this.base;this.lastBase=this.base;this.publish({active:false,stopping:false,review:false,issue:'no-speech'},this.base);return;}
      const draft=this.base+(this.base?' ':'')+transcript;
      // Keep every recognized word; ask the user to shorten rather than silently truncate.
      this.lastDraft=draft;this.lastBase=this.base;
      this.publish({active:false,stopping:false,review:true,issue:draft.length>500?'limit':null},draft);
    }catch(error){
      if(generation!==this.generation)return;
      const code=error instanceof VoiceUploadError?error.code:'';
      const issue:VoiceIssue=code==='voice_proxy_missing'?'connection':code==='voice_busy'?'busy':code==='voice_model_missing'||code==='voice_local_failed'||code==='voice_decoder_missing'?'configuration':code==='no_speech'?'no-speech':code==='audio_rejected'||code==='audio_format_unsupported'?'audio':code==='audio_too_large'?'limit':'network';
      if(issue==='no-speech'){this.lastDraft=this.base;this.lastBase=this.base;this.publish({active:false,stopping:false,review:false,issue},this.base);}
      else this.publish({active:false,stopping:false,issue});
    }finally{if(this.aborter===aborter)this.aborter=null;}
  }
  private cleanup(){
    if(this.timer)clearTimeout(this.timer);this.timer=null;
    if(this.liveStartTimer)clearInterval(this.liveStartTimer);this.liveStartTimer=null;
    this.monitor?.stop();this.monitor=null;
    const recorder=this.recorder;this.recorder=null;
    if(recorder){recorder.ondataavailable=null;recorder.onstop=null;recorder.onerror=null;if(recorder.state!=='inactive'){try{recorder.stop();}catch{}}}
    this.stream?.getTracks().forEach(t=>t.stop());this.stream=null;
  }
  private async preview(generation:number){
    if(generation!==this.generation||!this.state.active||this.state.stopping||this.liveBusy)return;
    if(this.monitor && (!this.monitor.hasVoice()||this.monitor.revision()<=this.previewRevision))return;
    const mime=this.chunks.find(chunk=>chunk.type)?.type||'audio/webm';
    const audio=new Blob(this.chunks,{type:mime});
    if(audio.size<128)return;
    this.previewRevision=this.monitor?.revision()??0;
    this.liveBusy=true;
    const aborter=new AbortController();this.aborter=aborter;
    const extension=audio.type.includes('mp4')?'mp4':audio.type.includes('ogg')?'ogg':'webm';
    try{
      const result=await this.upload(audio,`preview.${extension}`,whisperLanguage(this.locale),aborter.signal);
      if(generation!==this.generation||!this.state.active||this.state.stopping)return;
      if(result.text.trim()){
        const draft=this.base+(this.base?' ':'')+result.text.trim();
        this.lastDraft=draft;this.lastBase=this.base;
        this.publish({review:true,issue:draft.length>500?'limit':null},draft);
      }
    }catch(error){
      if(generation!==this.generation||!this.state.active||this.state.stopping)return;
      const code=error instanceof VoiceUploadError?error.code:'';
      if(code!=='no_speech')this.publish({issue:code==='voice_proxy_missing'?'connection':code==='voice_busy'?'busy':code==='voice_model_missing'||code==='voice_local_failed'||code==='voice_decoder_missing'?'configuration':'network'});
    }finally{if(generation===this.generation)this.liveBusy=false;if(this.aborter===aborter)this.aborter=null;}
  }
  private clearRecording(){if(this.recordingUrl)URL.revokeObjectURL(this.recordingUrl);this.recordingUrl=null;}
  private publish(patch:Partial<VoiceState>,text?:string){this.state={...this.state,...patch};this.update(this.state,text);}
}
