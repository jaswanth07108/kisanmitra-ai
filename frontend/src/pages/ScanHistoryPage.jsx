import React, { useEffect, useState } from 'react';
import { History, Search, Trash2, Save, ScanLine } from 'lucide-react';
import { api, resolveAssetUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import StatusBadge from '../components/StatusBadge';

const CROPS = ['All', 'Tomato', 'Potato', 'Rice', 'Cotton', 'Chilli'];

export default function ScanHistoryPage() {
  const { t } = useLanguage();
  const [scans, setScans] = useState([]);
  const [cropFilter, setCropFilter] = useState('All');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [notesDraft, setNotesDraft] = useState({});

  const load = () => {
    setLoading(true);
    api
      .getScanHistory(cropFilter, search)
      .then((list) => {
        setScans(list);
        const draft = {};
        list.forEach((s) => {
          draft[s.id] = s.farmer_observation || '';
        });
        setNotesDraft(draft);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [cropFilter, search]);

  const handleSaveNote = async (scanId) => {
    await api.updateScanObservation(scanId, notesDraft[scanId] || '');
    load();
  };

  const handleDelete = async (scanId) => {
    await api.deleteScan(scanId);
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.history.title}</h1>
        <p className="text-slate-600 mt-1">{t.history.subtitle}</p>
      </div>

      <div className="card-surface p-4 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search disease name, crop, or observation..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 text-sm"
          />
        </div>
        <select
          aria-label="Filter scan history by crop"
          value={cropFilter}
          onChange={(e) => setCropFilter(e.target.value)}
          className="px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
        >
          {CROPS.map((c) => (
            <option key={c} value={c}>
              Crop: {c}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="card-surface p-8 text-center text-slate-500">{t.common.loading}</div>
      ) : scans.length === 0 ? (
        <div className="card-surface p-8 text-center text-slate-500">
          <History className="w-10 h-10 text-kisan-300 mx-auto mb-2" />
          No disease scans found matching your filter.
        </div>
      ) : (
        <div className="space-y-4">
          {scans.map((s) => (
            <div key={s.id} className="card-surface p-5 grid md:grid-cols-12 gap-5">
              <div className="md:col-span-3">
                {s.image_url ? (
                  <img
                    src={resolveAssetUrl(s.image_url)}
                    alt={s.predicted_disease}
                    className="w-full h-40 object-cover rounded-xl border border-kisan-100"
                  />
                ) : (
                  <div className="w-full h-40 rounded-xl bg-kisan-50 border border-kisan-100 flex flex-col items-center justify-center text-kisan-600 text-xs">
                    <ScanLine className="w-7 h-7 mb-1" />
                    Sample Record
                  </div>
                )}
              </div>

              <div className="md:col-span-9 space-y-3">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <StatusBadge variant={s.is_demo_mode ? 'yellow' : 'green'}>
                        {s.is_demo_mode ? t.common.demoModeBadge : 'Trained Model'}
                      </StatusBadge>
                      <StatusBadge variant="slate">{s.crop_type}</StatusBadge>
                      <span className="text-xs text-slate-500">
                        {new Date(s.created_at).toLocaleString()}
                      </span>
                    </div>
                    <h3 className="text-lg font-extrabold text-kisan-900 mt-1.5">
                      {s.predicted_disease} ({s.confidence}%)
                    </h3>
                  </div>

                  <button
                    type="button"
                    onClick={() => handleDelete(s.id)}
                    className="p-2 rounded-xl border border-red-200 text-red-600 hover:bg-red-50"
                    aria-label="Delete scan record"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>

                <div className="text-sm text-slate-700">
                  <strong>Recommended Action:</strong>{' '}
                  {s.treatment_recommendations?.[0] || 'Monitor field and consult KVK.'}
                </div>

                <div className="flex flex-col sm:flex-row gap-2 pt-1">
                  <input
                    type="text"
                    value={notesDraft[s.id] ?? ''}
                    onChange={(e) => setNotesDraft({ ...notesDraft, [s.id]: e.target.value })}
                    placeholder="Add field follow-up observation..."
                    className="flex-1 px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
                  />
                  <button
                    type="button"
                    onClick={() => handleSaveNote(s.id)}
                    className="px-4 py-2 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white text-xs font-bold flex items-center justify-center gap-1.5"
                  >
                    <Save className="w-3.5 h-3.5" />
                    Save Note
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
