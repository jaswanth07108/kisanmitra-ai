import { useCallback, useEffect, useRef, useState } from 'react';

const LANG_LOCALE_MAP = {
  en: 'en-IN',
  hi: 'hi-IN',
  te: 'te-IN',
};

export function useSpeech(language = 'en') {
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [speechSupported] = useState(() => {
    return typeof window !== 'undefined' &&
      Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  });
  const recognitionRef = useRef(null);

  const stopSpeaking = useCallback(() => {
    if (typeof window !== 'undefined' && window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  }, []);

  const speak = useCallback(
    (text) => {
      if (typeof window === 'undefined' || !window.speechSynthesis || !text) return;
      window.speechSynthesis.cancel();
      const cleaned = text.replace(/\*\*/g, '').replace(/#+\s?/g, '');
      const utter = new SpeechSynthesisUtterance(cleaned);
      const locale = LANG_LOCALE_MAP[language] || 'en-IN';
      utter.lang = locale;
      const voices = window.speechSynthesis.getVoices();
      const matched =
        voices.find((v) => v.lang.toLowerCase().startsWith(locale.toLowerCase())) ||
        voices.find((v) => v.lang.toLowerCase().startsWith(language));
      if (matched) utter.voice = matched;
      utter.rate = 0.95;
      utter.onstart = () => setSpeaking(true);
      utter.onend = () => setSpeaking(false);
      utter.onerror = () => setSpeaking(false);
      window.speechSynthesis.speak(utter);
    },
    [language]
  );

  const startListening = useCallback(
    (onTranscript, onError) => {
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRec) {
        onError?.('Voice input is not supported in this browser. Please use Chrome/Edge or type your question.');
        return;
      }
      const recognition = new SpeechRec();
      recognition.lang = LANG_LOCALE_MAP[language] || 'en-IN';
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;

      recognition.onstart = () => setListening(true);
      recognition.onresult = (event) => {
        const transcript = event.results?.[0]?.[0]?.transcript || '';
        if (transcript) onTranscript?.(transcript);
      };
      recognition.onerror = (event) => {
        setListening(false);
        onError?.(`Microphone error: ${event.error}`);
      };
      recognition.onend = () => setListening(false);

      recognitionRef.current = recognition;
      recognition.start();
    },
    [language]
  );

  const stopListening = useCallback(() => {
    recognitionRef.current?.stop();
    setListening(false);
  }, []);

  useEffect(() => {
    return () => {
      recognitionRef.current?.stop();
      if (typeof window !== 'undefined' && window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  return {
    speechSupported,
    listening,
    speaking,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
  };
}
