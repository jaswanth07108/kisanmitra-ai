import React, { useEffect, useState } from 'react';
import { FlaskConical, AlertCircle, Leaf, RefreshCw, ShieldCheck } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import StatusBadge from '../components/StatusBadge';

const SOIL_TYPES = [
  'Alluvial / Doab Loam',
  'Clayey Soil',
  'Sandy Loam',
  'Black / Mar Soil (Bundelkhand)',
  'Usar / Alkaline Soil',
];
const CROPS = ['Tomato', 'Potato', 'Rice', 'Cotton', 'Chilli'];
const LEVELS = ['Unknown', 'Low', 'Medium', 'High'];

export default function SoilAdvisorPage() {
  const { t } = useLanguage();
  const [form, setForm] = useState({
    crop_type: 'Tomato',
    soil_type: 'Alluvial / Doab Loam',
    ph: '',
    nitrogen_level: 'Unknown',
    phosphorus_level: 'Unknown',
    potassium_level: 'Unknown',
    lab_tested: false,
  });

  const [advisory, setAdvisory] = useState(null);
  const [history, setHistory] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getSoilHistory().then(setHistory).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    try {
      const res = await api.adviseSoil({
        ...form,
        ph: form.ph === '' ? null : parseFloat(form.ph),
      });
      setAdvisory(res);
      api.getSoilHistory().then(setHistory).catch(() => {});
    } catch (err) {
      setError(err.message || 'Could not evaluate soil parameters');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.soil.title}</h1>
        <p className="text-slate-600 mt-1">{t.soil.subtitle}</p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={handleSubmit} className="lg:col-span-5 card-surface p-5 sm:p-6 space-y-4">
          <div className="p-3.5 rounded-xl bg-haldi-50 border border-haldi-300 text-xs text-amber-950 font-medium">
            {t.soil.labNote}
          </div>

          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Crop Type</label>
            <select
              value={form.crop_type}
              onChange={(e) => setForm({ ...form, crop_type: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
            >
              {CROPS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Soil Type</label>
            <select
              value={form.soil_type}
              onChange={(e) => setForm({ ...form, soil_type: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
            >
              {SOIL_TYPES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">
              Soil pH (Leave blank if untested)
            </label>
            <input
              type="number"
              step="0.1"
              min="3.5"
              max="10.5"
              value={form.ph}
              onChange={(e) => setForm({ ...form, ph: e.target.value })}
              placeholder="e.g. 7.2 (optional)"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
            />
          </div>

          <div className="grid grid-cols-3 gap-2.5">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Nitrogen (N)</label>
              <select
                value={form.nitrogen_level}
                onChange={(e) => setForm({ ...form, nitrogen_level: e.target.value })}
                className="w-full px-2.5 py-2 rounded-xl border border-slate-200 bg-white text-sm"
              >
                {LEVELS.map((l) => (
                  <option key={l} value={l}>
                    {l}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Phosphorus (P)</label>
              <select
                value={form.phosphorus_level}
                onChange={(e) => setForm({ ...form, phosphorus_level: e.target.value })}
                className="w-full px-2.5 py-2 rounded-xl border border-slate-200 bg-white text-sm"
              >
                {LEVELS.map((l) => (
                  <option key={l} value={l}>
                    {l}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Potassium (K)</label>
              <select
                value={form.potassium_level}
                onChange={(e) => setForm({ ...form, potassium_level: e.target.value })}
                className="w-full px-2.5 py-2 rounded-xl border border-slate-200 bg-white text-sm"
              >
                {LEVELS.map((l) => (
                  <option key={l} value={l}>
                    {l}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <label className="flex items-center gap-2.5 text-sm text-slate-700 font-medium cursor-pointer">
            <input
              type="checkbox"
              checked={form.lab_tested}
              onChange={(e) => setForm({ ...form, lab_tested: e.target.checked })}
              className="w-4 h-4 rounded accent-kisan-700"
            />
            Values are from an official Soil Health Card / KVK Lab report
          </label>

          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-3 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold flex items-center justify-center gap-2"
          >
            <FlaskConical className="w-4 h-4" />
            {submitting ? 'Evaluating...' : t.soil.analyzeSoil}
          </button>
        </form>

        <div className="lg:col-span-7 space-y-5">
          {!advisory ? (
            <div className="card-surface p-8 text-center text-slate-500">
              <FlaskConical className="w-12 h-12 text-kisan-300 mx-auto mb-3" />
              <h3 className="font-bold text-slate-700 text-lg">Enter Soil Details for Guidance</h3>
              <p className="text-sm max-w-md mx-auto mt-1">
                Get deficiency explanations, fertilizer management steps, crop rotation plans, and Soil Health Card testing guidance.
              </p>
            </div>
          ) : (
            <div className="space-y-4 animate-fadeIn">
              <div className="card-surface p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-xl font-extrabold text-kisan-900">
                    {advisory.crop_type} • {advisory.soil_type}
                  </h2>
                  {advisory.health_score !== null ? (
                    <StatusBadge variant={advisory.health_score >= 70 ? 'green' : 'yellow'}>
                      Soil Index: {advisory.health_score}/100
                    </StatusBadge>
                  ) : (
                    <StatusBadge variant="yellow">Lab Test Needed</StatusBadge>
                  )}
                </div>
                <p className="text-sm text-slate-700 mt-2">{advisory.summary}</p>

                {advisory.needs_lab_test && (
                  <div className="mt-4 p-4 rounded-xl bg-haldi-100 border border-haldi-300 text-amber-950 text-sm flex items-start gap-2.5">
                    <AlertCircle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
                    <span>{advisory.lab_test_guidance}</span>
                  </div>
                )}
              </div>

              <div className="card-surface p-6 space-y-5">
                {advisory.soil_health_notes?.length > 0 && (
                  <div>
                    <h3 className="font-bold text-kisan-900 mb-1.5">Soil Health Information</h3>
                    <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                      {advisory.soil_health_notes.map((n, i) => (
                        <li key={i}>{n}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div>
                  <h3 className="font-bold text-kisan-900 mb-1.5">Nutrient & pH Observations</h3>
                  <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                    {advisory.deficiency_explanations.map((d, i) => (
                      <li key={i}>{d}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <h3 className="font-bold text-kisan-900 mb-1.5 flex items-center gap-2">
                    <Leaf className="w-4 h-4 text-kisan-600" />
                    Fertilizer Management Guidance
                  </h3>
                  <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                    {advisory.fertilizer_management.map((f, i) => (
                      <li key={i}>{f}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <h3 className="font-bold text-kisan-900 mb-1.5 flex items-center gap-2">
                    <RefreshCw className="w-4 h-4 text-kisan-600" />
                    Crop Rotation Suggestions
                  </h3>
                  <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                    {advisory.crop_rotation_suggestions.map((r, i) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <h3 className="font-bold text-kisan-900 mb-1.5 flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-kisan-600" />
                    Soil Conservation
                  </h3>
                  <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                    {advisory.soil_conservation.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {history.length > 0 && (
            <div className="card-surface p-5">
              <h3 className="font-bold text-kisan-900 mb-3">Recent Saved Soil Assessments</h3>
              <div className="space-y-2">
                {history.slice(0, 4).map((h) => (
                  <div key={h.id} className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-sm flex justify-between gap-3">
                    <div>
                      <span className="font-bold text-slate-900">{h.crop_type}</span> • {h.soil_type}
                      <div className="text-xs text-slate-500 mt-0.5">
                        pH: {h.ph ?? 'Untested'} | N: {h.nitrogen_level} | P: {h.phosphorus_level} | K: {h.potassium_level}
                      </div>
                    </div>
                    <StatusBadge variant={h.lab_tested ? 'green' : 'yellow'}>
                      {h.lab_tested ? 'Lab Tested' : 'Needs Lab Test'}
                    </StatusBadge>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
