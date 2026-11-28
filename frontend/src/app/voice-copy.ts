const FR={
  send:'Envoyer',mic:'Enregistrer un message',stop:'Arrêter la dictée',
  listening:'Whisper local · enregistrement en cours, aperçu dès que le calcul est terminé.',stopping:'Finalisation du texte avec Whisper…',
  review:'Texte reconnu : relisez ou corrigez-le, puis cliquez sur Envoyer.',
  notice:'Whisper local · le son est traité sur cet ordinateur, sans API externe. Aperçus pendant la dictée ; le délai dépend du processeur. Aucun envoi automatique au chat.',
  unsupported:'Enregistrement indisponible. Utilisez un navigateur récent sur localhost ou HTTPS ; le clavier reste disponible.',
  permission:'Microphone refusé. Autorisez-le dans les réglages du site ou écrivez votre message.',
  noSpeech:'Audio silencieux ou transcription incertaine. Vérifiez le micro et réessayez.',
  network:'Transcription inaccessible. Vérifiez que le backend est démarré sur cet ordinateur.',
  audio:'Audio non exploitable ou microphone indisponible. Réessayez avec un autre navigateur ou appareil.',
  language:'Langue non prise en charge. Essayez le mode Auto.',failed:'La dictée a été interrompue. Réessayez ou utilisez le clavier.',
  limit:'Limite atteinte. Le texte est conservé : réduisez-le à 500 caractères avant envoi.',
  dialect:'Mode Auto conseillé pour le mélange Derja / français. Whisper peut produire des caractères arabes plutôt que de l’arabizi. Vérifiez les lieux et les nombres.',
  busy:'Whisper local est occupé. Patientez puis réessayez ; le clavier reste disponible.',
  configuration:'Whisper local indisponible. Vérifiez le modèle téléchargé et FFmpeg, puis redémarrez le backend.',
};
type VoiceCopy=typeof FR;
const EN:VoiceCopy={
  send:'Send',mic:'Record a message',stop:'Stop dictation',listening:'Local Whisper · recording, preview updates when processing finishes.',stopping:'Finalizing text with Whisper…',
  review:'Recognized text: review or edit it, then select Send.',
  notice:'Local Whisper · audio is processed on this computer without an external API. Dictation previews depend on CPU speed. Text is never submitted to chat automatically.',
  unsupported:'Recording is unavailable. Use a recent browser on localhost or HTTPS; typing remains available.',
  permission:'Microphone access was denied. Allow it in site settings or type your message.',noSpeech:'Silent audio or uncertain transcription. Check your microphone and try again.',
  network:'Transcription is unavailable. Check that the backend is running on this computer.',audio:'The audio could not be processed or no microphone is available. Try another browser or device.',
  language:'Unsupported language. Try Auto mode.',failed:'Dictation was interrupted. Try again or type instead.',
  limit:'Limit reached. The text is preserved: shorten it to 500 characters before sending.',
  dialect:'Use Auto for mixed Derja/French. Whisper may return Arabic script rather than Arabizi. Check locations and numbers.',
  busy:'Local Whisper is busy. Wait and try again; typing remains available.',configuration:'Local Whisper is unavailable. Check the downloaded model and FFmpeg installation, then restart the backend.',
};
const AR:VoiceCopy={
  send:'إرسال',mic:'تسجيل رسالة',stop:'إيقاف وتحويل إلى نص',listening:'Whisper محلي · التسجيل جارٍ، يتحدث النص عند اكتمال المعالجة.',stopping:'إنهاء النص باستخدام Whisper…',
  review:'النص المتعرف عليه: راجعه أو صححه ثم اضغط إرسال.',
  notice:'Whisper محلي · تتم معالجة الصوت على هذا الحاسوب دون خدمة خارجية. تعتمد سرعة تحديث النص على المعالج. لا يُرسل النص تلقائيًا إلى المحادثة.',
  unsupported:'التسجيل غير متاح. استخدم متصفحًا حديثًا على localhost أو HTTPS. يمكنك الكتابة.',permission:'تم رفض الوصول إلى الميكروفون. اسمح به في إعدادات الموقع أو اكتب رسالتك.',
  noSpeech:'لم يتم التعرف على كلام. حاول مرة أخرى أو اكتب رسالتك.',network:'خدمة تحويل الصوت غير متاحة. تأكد من تشغيل الخادم والاتصال بالإنترنت.',
  audio:'تعذر معالجة الصوت أو الميكروفون غير متاح. جرّب متصفحًا أو جهازًا آخر.',language:'اللغة غير مدعومة. جرّب الوضع التلقائي.',failed:'انقطع التسجيل. حاول مرة أخرى أو اكتب رسالتك.',
  limit:'بلغت الحد. النص محفوظ: اختصره إلى 500 حرف قبل الإرسال.',dialect:'الوضع التلقائي مناسب لمزج التونسي والفرنسي. قد تكون النتيجة بالأحرف العربية. راجع الأماكن والأرقام.',
  busy:'Whisper المحلي مشغول. انتظر ثم حاول مرة أخرى، أو اكتب رسالتك.',configuration:'تحقق من تنزيل نموذج Whisper المحلي وتثبيت FFmpeg ثم أعد تشغيل الخادم.',
};
export function voiceCopyFor(language:string):VoiceCopy{return language==='en'?EN:language==='ar'||language==='tn-ar'?AR:FR;}
