import React, { useEffect, useState } from 'react';
import { Sprout, Plus, Trash2, Calendar } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import StatusBadge from '../components/StatusBadge';

const CROP_OPTIONS = ['Tomato', 'Potato', 'Rice', 'Cotton', 'Chilli', 'Wheat', 'Sugarcane', 'Mustard'];
const HEALTH_OPTIONS = ['Healthy', 'Watch', 'Needs Attention', 'Harvested'];

export default function CropsPage() {
  const { t } = useLanguage();
  const [crops, setCrops] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    crop_name: 'Tomato',
    variety: '',
    area_acres: '1.0',
    sowing_date: new Date().toISOString().slice(0, 10),
    health_status: 'Healthy',
    notes: '',
  });
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    api
      .getCrops()
      .then(setCrops)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.createCrop({
        ...form,
        area_acres: parseFloat(form.area_acres) || 1.0,
      });
      setForm({ ...form, variety: '', notes: '' });
      load();
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (cropId, nextStatus) => {
    await api.updateCrop(cropId, { health_status: nextStatus });
    load();
  };

  const handleDelete = async (cropId) => {
    await api.deleteCrop(cropId);
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.crops.title}</h1>
        <p className="text-slate-600 mt-1">{t.crops.subtitle}</p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Add Crop Form */}
        <form onSubmit={handleAdd} className="lg:col-span-4 card-surface p-5 space-y-3.5 h-fit">
          <h2 className="font-bold text-kisan-900 flex items-center gap-2">
            <Plus className="w-5 h-5 text-kisan-700" />
            {t.crops.addCrop}
          </h2>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Crop</label>
            <select
              value={form.crop_name}
              onChange={(e) => setForm({ ...form, crop_name: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
            >
              {CROP_OPTIONS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Variety (Optional)</label>
            <input
              type="text"
              value={form.variety}
              onChange={(e) => setForm({ ...form, variety: e.target.value })}
              placeholder="e.g. Kufri Bahar, Kashi Vishesh"
              className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Area (Acres)</label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                required
                value={form.area_acres}
                onChange={(e) => setForm({ ...form, area_acres: e.target.value })}
                className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Sowing Date</label>
              <input
                type="date"
                required
                value={form.sowing_date}
                onChange={(e) => setForm({ ...form, sowing_date: e.target.value })}
                className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Observation Notes</label>
            <textarea
              rows={2}
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
              placeholder="Field location, irrigation schedule, or health notes..."
              className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm"
            />
          </div>

          <button
            type="submit"
            disabled={saving}
            className="w-full py-3 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold text-sm"
          >
            {saving ? 'Saving...' : 'Save Crop Record'}
          </button>
        </form>

        {/* Registered Crops List */}
        <div className="lg:col-span-8 space-y-3.5">
          {loading ? (
            <div className="card-surface p-8 text-center text-slate-500">{t.common.loading}</div>
          ) : crops.length === 0 ? (
            <div className="card-surface p-8 text-center text-slate-500">
              No crops registered yet. Add your first plot on the left.
            </div>
          ) : (
            crops.map((c) => (
              <div key={c.id} className="card-surface p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2.5">
                    <Sprout className="w-5 h-5 text-kisan-700" />
                    <h3 className="text-lg font-extrabold text-kisan-900">
                      {c.crop_name} {c.variety ? `(${c.variety})` : ''}
                    </h3>
                    <StatusBadge
                      variant={
                        c.health_status === 'Healthy'
                          ? 'green'
                          : c.health_status === 'Watch'
                          ? 'yellow'
                          : c.health_status === 'Needs Attention'
                          ? 'red'
                          : 'slate'
                      }
                    >
                      {c.health_status}
                    </StatusBadge>
                  </div>
                  <div className="text-xs text-slate-600 flex items-center gap-3">
                    <span>{c.area_acres} Acres</span>
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5" /> Sown: {c.sowing_date}
                    </span>
                  </div>
                  {c.notes && <p className="text-sm text-slate-700 pt-1">{c.notes}</p>}
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  <select
                    aria-label="Update crop health status"
                    value={c.health_status}
                    onChange={(e) => handleStatusChange(c.id, e.target.value)}
                    className="px-3 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                  >
                    {HEALTH_OPTIONS.map((opt) => (
                      <option key={opt} value={opt}>
                        {opt}
                      </option>
                    ))}
                  </select>
                  <button
                    type="button"
                    onClick={() => handleDelete(c.id)}
                    className="p-2 rounded-xl border border-red-200 text-red-600 hover:bg-red-50"
                    aria-label="Delete crop"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
