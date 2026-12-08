import React, { useEffect, useState } from 'react';
import { UserCircle, Save, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { api } from '../services/api';

export default function ProfilePage() {
  const { farmer, updateProfile } = useAuth();
  const { t } = useLanguage();
  const [districts, setDistricts] = useState([]);
  const [form, setForm] = useState({
    full_name: farmer?.full_name || '',
    email: farmer?.email || '',
    district: farmer?.district || 'Lucknow',
    village: farmer?.village || '',
    farm_size_acres: String(farmer?.farm_size_acres || 2.0),
  });
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getDistricts().then((list) => setDistricts(list || [])).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSaved(false);
    setError('');
    try {
      await updateProfile({
        full_name: form.full_name,
        email: form.email || null,
        district: form.district,
        village: form.village,
        farm_size_acres: parseFloat(form.farm_size_acres) || 1.0,
      });
      setSaved(true);
    } catch (err) {
      setError(err.message || 'Could not update profile');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.profile.title}</h1>
        <p className="text-slate-600 mt-1">{t.profile.subtitle}</p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface p-6 space-y-4">
        <div className="flex items-center gap-3 pb-3 border-b border-slate-100">
          <div className="w-12 h-12 rounded-2xl bg-kisan-100 text-kisan-800 flex items-center justify-center">
            <UserCircle className="w-7 h-7" />
          </div>
          <div>
            <div className="font-bold text-slate-900">{farmer?.full_name}</div>
            <div className="text-xs text-slate-500">Registered Mobile: {farmer?.phone}</div>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Full Name</label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Email (Optional)</label>
            <input
              type="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
            />
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">UP District</label>
            <select
              value={form.district}
              onChange={(e) => setForm({ ...form, district: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
            >
              {(districts.length ? districts : [{ name: form.district }]).map((d) => (
                <option key={d.name} value={d.name}>
                  {d.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">Village / Block</label>
            <input
              type="text"
              value={form.village}
              onChange={(e) => setForm({ ...form, village: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-bold text-slate-700 mb-1">Farm Size (Acres)</label>
          <input
            type="number"
            step="0.1"
            min="0.1"
            required
            value={form.farm_size_acres}
            onChange={(e) => setForm({ ...form, farm_size_acres: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
          />
        </div>

        {error && <div className="p-3 rounded-xl bg-red-50 text-red-800 text-sm">{error}</div>}
        {saved && (
          <div className="p-3 rounded-xl bg-kisan-50 border border-kisan-200 text-kisan-900 text-sm flex items-center gap-2 font-semibold">
            <CheckCircle2 className="w-4 h-4 text-kisan-700" />
            Profile updated successfully!
          </div>
        )}

        <button
          type="submit"
          disabled={saving}
          className="px-5 py-3 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold text-sm flex items-center gap-2"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Saving...' : t.common.save}
        </button>
      </form>
    </div>
  );
}
