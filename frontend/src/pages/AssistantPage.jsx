import React, { useEffect, useRef, useState } from 'react';
import {
  Send,
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  Trash2,
  Bot,
  User,
} from 'lucide-react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { useSpeech } from '../hooks/useSpeech';
import StatusBadge from '../components/StatusBadge';

const EXAMPLE_QUESTIONS = {
  en: [
    'Why are my tomato leaves turning yellow?',
    'How can I reduce water usage?',
    'What precautions should I take during heavy rainfall?',
    'How can I improve soil fertility?',
    'How do I compare mandi prices?',
  ],
  hi: [
    'टमाटर की पत्तियाँ पीली क्यों हो रही हैं?',
    'मैं सिंचाई का पानी कैसे बचा सकता हूँ?',
    'तेज बारिश के समय क्या सावधानी रखें?',
    'मिट्टी की उर्वरा शक्ति कैसे बढ़ाएँ?',
    'मंडी भाव की तुलना कैसे करें?',
  ],
  te: [
    'టమాటా ఆకులు పసుపు రంగులోకి ఎందుకు మారుతున్నాయి?',
    'సాగునీటి వినియోగాన్ని ఎలా తగ్గించాలి?',
    'భారీ వర్షాల సమయంలో ఎలాంటి జాగ్రత్తలు తీసుకోవాలి?',
    'నేల సారాన్ని ఎలా పెంచాలి?',
    'మండి ధరలను ఎలా పోల్చాలి?',
  ],
};

export default function AssistantPage() {
  const { farmer } = useAuth();
  const { language, t } = useLanguage();
  const {
    speechSupported,
    listening,
    speaking,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
  } = useSpeech(language);

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [voiceError, setVoiceError] = useState('');
  const endRef = useRef(null);

  useEffect(() => {
    api.getChatHistory().then(setMessages).catch(() => {});
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (textToSend) => {
    const trimmed = (textToSend ?? input).trim();
    if (!trimmed || sending) return;
    setVoiceError('');
    setInput('');

    const tempUser = {
      id: `temp-${Date.now()}`,
      role: 'user',
      message: trimmed,
      language,
    };
    setMessages((prev) => [...prev, tempUser]);
    setSending(true);

    try {
      const res = await api.askAssistant({
        message: trimmed,
        language,
        district: farmer?.district,
      });
      setMessages((prev) => [...prev, res]);
      if (farmer?.voice_auto_read) {
        speak(res.message);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          message: `Error: ${err.message || 'Could not reach assistant backend.'}`,
          ai_mode: 'error',
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleVoiceToggle = () => {
    setVoiceError('');
    if (listening) {
      stopListening();
    } else {
      startListening(
        (transcript) => {
          setInput(transcript);
          sendMessage(transcript);
        },
        (err) => setVoiceError(err)
      );
    }
  };

  const handleClear = async () => {
    await api.clearChatHistory().catch(() => {});
    setMessages([]);
  };

  const prompts = EXAMPLE_QUESTIONS[language] || EXAMPLE_QUESTIONS.en;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.assistant.title}</h1>
          <p className="text-slate-600 mt-1">{t.assistant.subtitle}</p>
        </div>
        <div className="flex items-center gap-2">
          {speaking && (
            <button
              type="button"
              onClick={stopSpeaking}
              className="px-3 py-2 rounded-xl bg-haldi-100 border border-haldi-300 text-amber-950 text-xs font-bold flex items-center gap-1.5"
            >
              <VolumeX className="w-4 h-4" />
              {t.assistant.stopBtn}
            </button>
          )}
          <button
            type="button"
            onClick={handleClear}
            className="px-3 py-2 rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50 text-xs font-semibold flex items-center gap-1.5"
          >
            <Trash2 className="w-4 h-4" />
            Clear Chat
          </button>
        </div>
      </div>

      {/* Suggested Example Questions */}
      <div className="flex flex-wrap gap-2">
        {prompts.map((q) => (
          <button
            key={q}
            type="button"
            onClick={() => sendMessage(q)}
            className="px-3.5 py-2 rounded-full bg-white border border-kisan-200 hover:bg-kisan-50 text-kisan-900 text-xs sm:text-sm font-semibold shadow-sm transition"
          >
            {q}
          </button>
        ))}
      </div>

      {/* Chat Thread */}
      <div className="card-surface flex flex-col h-[58vh] min-h-[400px]">
        <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-4">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center text-slate-500 p-4">
              <Bot className="w-12 h-12 text-kisan-500 mb-3" />
              <p className="font-bold text-slate-700">Ask KisanMitra AI anything about your farm</p>
              <p className="text-sm max-w-md mt-1">
                Tap any question above, type below, or use the microphone button to speak in English, Hindi, or Telugu.
              </p>
            </div>
          ) : (
            messages.map((m) => (
              <div
                key={m.id}
                className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {m.role !== 'user' && (
                  <div className="w-8 h-8 rounded-full bg-kisan-700 text-white flex items-center justify-center shrink-0 mt-1">
                    <Bot className="w-4 h-4" />
                  </div>
                )}
                <div
                  className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm whitespace-pre-line ${
                    m.role === 'user'
                      ? 'bg-kisan-700 text-white rounded-br-sm'
                      : 'bg-kisan-50 border border-kisan-100 text-slate-800 rounded-bl-sm'
                  }`}
                >
                  <div>{m.message}</div>
                  {m.role === 'assistant' && (
                    <div className="mt-2.5 pt-2 border-t border-kisan-200/70 flex flex-wrap items-center justify-between gap-2">
                      <StatusBadge variant={m.is_live_ai ? 'green' : 'yellow'}>
                        {m.is_live_ai ? 'Gemini Live AI' : 'Guided Offline Advisory'}
                      </StatusBadge>
                      <button
                        type="button"
                        onClick={() => speak(m.message)}
                        className="inline-flex items-center gap-1 text-xs font-bold text-kisan-800 hover:underline"
                      >
                        <Volume2 className="w-3.5 h-3.5" />
                        {t.assistant.listenBtn}
                      </button>
                    </div>
                  )}
                </div>
                {m.role === 'user' && (
                  <div className="w-8 h-8 rounded-full bg-haldi-300 text-kisan-900 flex items-center justify-center shrink-0 mt-1">
                    <User className="w-4 h-4" />
                  </div>
                )}
              </div>
            ))
          )}
          {sending && (
            <div className="text-xs text-kisan-700 font-semibold animate-pulse">
              KisanMitra AI is preparing an answer...
            </div>
          )}
          <div ref={endRef} />
        </div>

        {voiceError && (
          <div className="mx-4 mb-2 px-3 py-2 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900">
            {voiceError}
          </div>
        )}

        {/* Composer */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
          className="p-3 sm:p-4 border-t border-kisan-100 flex items-center gap-2 bg-kisan-50/40"
        >
          <button
            type="button"
            onClick={handleVoiceToggle}
            title={speechSupported ? t.assistant.speakPrompt : 'Voice not supported'}
            className={`p-3 rounded-xl border font-semibold transition shrink-0 ${
              listening
                ? 'bg-red-600 text-white border-red-600 animate-pulse'
                : 'bg-white border-kisan-200 text-kisan-800 hover:bg-kisan-100'
            }`}
          >
            {listening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
          </button>

          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={t.assistant.placeholder}
            className="flex-1 px-4 py-3 rounded-xl border border-kisan-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-kisan-500"
          />

          <button
            type="submit"
            disabled={sending || !input.trim()}
            className="px-4 py-3 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold text-sm flex items-center gap-1.5 disabled:opacity-50 shrink-0"
          >
            <Send className="w-4 h-4" />
            <span className="hidden sm:inline">{t.assistant.sendBtn}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
