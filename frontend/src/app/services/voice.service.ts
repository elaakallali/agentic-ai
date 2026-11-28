import { Injectable } from '@angular/core';
import { RecordedTranscript, VoiceUploadError } from '../local-speech-input';

@Injectable({providedIn:'root'})
export class VoiceService {
  async transcribe(audio:Blob,filename:string,language:string,signal:AbortSignal):Promise<RecordedTranscript>{
    const form=new FormData();form.append('audio',audio,filename);form.append('language',language);form.append('preview',String(filename.startsWith('preview.')));
    const timeout=new AbortController();
    const abort=()=>timeout.abort();signal.addEventListener('abort',abort,{once:true});
    if(signal.aborted)timeout.abort();
    const timer=setTimeout(()=>timeout.abort(),180000);
    try{
      // Voice always uses the real backend even when chat and land results use mock data.
      const response=await fetch('/api/v1/voice/transcribe',{method:'POST',body:form,signal:timeout.signal});
      if(response.ok && !response.headers.get('content-type')?.includes('application/json'))throw new VoiceUploadError('voice_proxy_missing');
      if(!response.ok){let code='voice_unavailable';try{const body=await response.json();if(typeof body?.detail?.code==='string')code=body.detail.code;}catch{}throw new VoiceUploadError(code);}
      const result=await response.json();
      if(typeof result?.text!=='string'||typeof result?.model!=='string')throw new VoiceUploadError('voice_invalid_response');
      return result;
    }finally{clearTimeout(timer);signal.removeEventListener('abort',abort);}
  }
}
