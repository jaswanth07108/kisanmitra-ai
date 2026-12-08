import React, { useEffect, useState } from 'react';
import { Settings, Cpu, CheckCircle2, Languages, Volume2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { LANGUAGES } from '../i18n/translations';
import { api } from '../services/api';
import StatusBadge from '../components/StatusBadge';

export default function SettingsPage() {
  const { farmer, updateProfile } = useAuth();
  const { language, setLanguage, t } = useLanguage();
  const [unitPref, setUnitPref] = useState(farmer?.unit_preference || 'acres');
  const [voiceAuto, setVoiceAuto] = useState(Boolean(farmer?.voice_auto_read));
  const [systemStatus, setSystemStatus] = useState(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    api.getSystemStatus().then(setSystemStatus).catch(() => {});
  }, []);

  const handleSave = async () => {
    setSaved(false);
    await updateProfile({
      preferred_language: language,
      unit_preference: unitPref,
      voice_auto_read: voiceAuto,
    });
    setSaved(true);
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.settings.title}</h1>
        <p className="text-slate-600 mt-1">{t.settings.subtitle}</p>
      </div>

      <div className="card-surface p-6 space-y-5">
        <div>
          <label className="block text-sm font-bold text-kisan-900 mb-2 flex items-center gap-2">
            <Languages className="w-4 h-4" />
            App & AI Assistant Language
          </label>
          <div className="flex flex-wrap gap-2">
            {LANGUAGES.map((l) => (
              <button
                key={l.code}
                type="button"
                onClick={() => setLanguage(l.code)}
                className={`px-4 py-2.5 rounded-xl border text-sm font-bold transition ${
                  language === l.code
                    ? 'bg-kisan-700 text-white border-kisan-700'
                    : 'bg-white text-slate-700 border-slate-200 hover:bg-kisan-50'
                }`}
              >
                {l.label} ({l.native})
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm font-bold text-kisan-900 mb-2">Land Area Display Unit</label>
          <div className="flex gap-3">
            {['acres', 'bigha'].map((u) => (
              <button
                key={u}
                type="button"
                onClick={() => setUnitPref(u)}
                className={`px-4 py-2 rounded-xl border text-sm font-bold capitalize ${
                  unitPref === u
                    ? 'bg-kisan-700 text-white border-kisan-700'
                    : 'bg-white text-slate-700 border-slate-200'
                }`}
              >
                {u}
              </button>
            ))}
          </div>
        </div>

        <label className="flex items-center gap-3 cursor-pointer p-3.5 rounded-xl bg-kisan-50/70 border border-kisan-100">
          <input
            type="checkbox"
            checked={voiceAuto}
            onChange={(e) => setVoiceAuto(e.target.checked)}
            className="w-4 h-4 accent-kisan-700"
          />
          <Volume2 className="w-4 h-4 text-kisan-700" />
          <span className="text-sm font-semibold text-slate-800">
            Automatically speak AI Farming Assistant replies aloud
          </span>
        </label>

        {saved && (
          <div className="p-3 rounded-xl bg-kisan-50 border border-kisan-200 text-kisan-900 text-sm font-semibold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-kisan-700" />
            Preferences saved!
          </div>
        )}

        <button
          type="button"
          onClick={handleSave}
          className="px-5 py-2.5 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold text-sm"
        >
          {t.common.save}
        </button>
      </div>

      {/* Transparent System Diagnostics */}
      <div className="card-surface p-6 space-y-3">
        <h2 className="text-lg font-bold text-kisan-900 flex items-center gap-2">
          <Cpu className="w-5 h-5 text-kisan-700" />
          Live Platform Integration Diagnostics
        </h2>
        {!systemStatus ? (
          <p className="text-sm text-slate-500">Checking backend services...</p>
        ) : (
          <div className="divide-y divide-slate-100 text-sm">
            <div className="py-2.5 flex items-center justify-between gap-2">
              <span className="font-medium text-slate-700">Database Storage</span>
              <StatusBadge variant="green">{systemStatus.database_backend}</StatusBadge>
            </div>
            <div className="py-2.5 flex items-center justify-between gap-2">
              <span className="font-medium text-slate-700">Disease Detection AI</span>
              <StatusBadge variant={systemStatus.trained_weights_found ? 'green' : 'yellow'}>
                {systemStatus.trained_weights_found
                  ? 'Trained PyTorch MobileNetV2'
                  : 'Development Demo Mode (No PlantVillage .pt)'}
              </StatusBadge>
            </div>
            <div className="py-2.5 flex items-center justify-between gap-2">
              <span className="font-medium text-slate-700">Weather API</span>
              <StatusBadge variant="green">{systemStatus.weather_api}</StatusBadge>
            </div>
            <div className="py-2.5 flex items-center justify-between gap-2">
              <span className="font-medium text-slate-700">Mandi Price Feed</span>
              <StatusBadge variant={systemStatus.mandi_api.startsWith('Live') ? 'green' : 'yellow'}>
                {systemStatus.mandi_api}
              </StatusBadge>
            </div>
            <div className="py-2.5 flex items-center justify-between gap-2">
              <span className="font-medium text-slate-700">AI Farming Assistant</span>
              <StatusBadge variant={systemStatus.ai_assistant.startsWith('Gemini') ? 'green' : 'yellow'}>
                {systemStatus.ai_assistant}
              </StatusBadge>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
