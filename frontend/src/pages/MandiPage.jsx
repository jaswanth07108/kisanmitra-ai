import React, { useEffect, useState } from 'react';
import { Store, Search, Info, TrendingUp } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import StatusBadge from '../components/StatusBadge';

const CROPS = ['All', 'Tomato', 'Potato', 'Rice', 'Chilli', 'Cotton'];

export default function MandiPage() {
  const { t } = useLanguage();
  const [crop, setCrop] = useState('All');
  const [district, setDistrict] = useState('All');
  const [search, setSearch] = useState('');
  const [districts, setDistricts] = useState([]);
  const [mandiData, setMandiData] = useState(null);
  const [selectedTrendRecord, setSelectedTrendRecord] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getDistricts().then((list) => setDistricts(list || [])).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .getMandi({ crop, district, search })
      .then((res) => {
        setMandiData(res);
        setSelectedTrendRecord(res.records?.[0] || null);
      })
      .catch(() => setMandiData({ records: [], is_sample_data: true, source_label: 'Unavailable' }))
      .finally(() => setLoading(false));
  }, [crop, district, search]);

  const records = mandiData?.records || [];
  const chartData = records.slice(0, 8).map((r) => ({
    label: `${r.mandi.replace(' Mandi', '')} (${r.crop})`,
    min: r.min_price,
    modal: r.modal_price,
    max: r.max_price,
  }));

  const trendSeries = (selectedTrendRecord?.trend || []).map((val, idx) => ({
    day: `Day ${idx + 1}`,
    price: val,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.mandi.title}</h1>
          <p className="text-slate-600 mt-1">{t.mandi.subtitle}</p>
        </div>
        {mandiData && (
          <StatusBadge variant={mandiData.is_sample_data ? 'yellow' : 'green'}>
            {mandiData.is_sample_data ? t.common.sampleDataBadge : t.common.liveDataBadge}
          </StatusBadge>
        )}
      </div>

      {mandiData?.notice && (
        <div className="p-4 rounded-2xl bg-haldi-100 border border-haldi-300 text-amber-950 text-sm flex items-start gap-3">
          <Info className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
          <div>
            <strong>{mandiData.source_label}:</strong> {mandiData.notice}
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="card-surface p-4 flex flex-col md:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search crop, mandi, or UP district..."
            className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
          />
        </div>
        <select
          aria-label="Filter by crop"
          value={crop}
          onChange={(e) => setCrop(e.target.value)}
          className="px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
        >
          {CROPS.map((c) => (
            <option key={c} value={c}>
              Crop: {c}
            </option>
          ))}
        </select>
        <select
          aria-label="Filter by district"
          value={district}
          onChange={(e) => setDistrict(e.target.value)}
          className="px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-semibold"
        >
          <option value="All">District: All UP</option>
          {districts.map((d) => (
            <option key={d.name} value={d.name}>
              {d.name}
            </option>
          ))}
        </select>
      </div>

      {/* Charts Row */}
      {!loading && records.length > 0 && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card-surface p-5">
            <h2 className="text-base font-bold text-kisan-900 mb-3">{t.mandi.compareChart}</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="min" name={t.mandi.minPrice} fill="#92da9f" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="modal" name={t.mandi.modalPrice} fill="#238438" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="max" name={t.mandi.maxPrice} fill="#eab308" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card-surface p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-base font-bold text-kisan-900 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-kisan-700" />
                {t.mandi.trendChart}
              </h2>
              {selectedTrendRecord && (
                <span className="text-xs font-semibold text-kisan-800">
                  {selectedTrendRecord.crop} • {selectedTrendRecord.mandi}
                </span>
              )}
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendSeries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="day" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} domain={['auto', 'auto']} />
                  <Tooltip />
                  <Line type="monotone" dataKey="price" name="Modal ₹/Qtl" stroke="#1d692f" strokeWidth={3} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {/* Table / Cards */}
      <div className="card-surface overflow-hidden">
        {loading ? (
          <div className="p-8 text-center text-slate-500">{t.common.loading}</div>
        ) : records.length === 0 ? (
          <div className="p-8 text-center text-slate-500">
            No mandi records match your filters. Try selecting "All" crops or districts.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-kisan-50 text-kisan-900 text-xs uppercase tracking-wider border-b border-kisan-100">
                  <th className="py-3.5 px-4">Crop & Variety</th>
                  <th className="py-3.5 px-4">Mandi</th>
                  <th className="py-3.5 px-4">District</th>
                  <th className="py-3.5 px-4 text-right">{t.mandi.minPrice}</th>
                  <th className="py-3.5 px-4 text-right">{t.mandi.modalPrice}</th>
                  <th className="py-3.5 px-4 text-right">{t.mandi.maxPrice}</th>
                  <th className="py-3.5 px-4 text-center">Trend</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-sm">
                {records.map((r, i) => (
                  <tr
                    key={i}
                    className={`hover:bg-kisan-50/40 transition ${
                      selectedTrendRecord === r ? 'bg-kisan-50/70' : ''
                    }`}
                  >
                    <td className="py-3.5 px-4">
                      <div className="font-bold text-slate-900">{r.crop}</div>
                      <div className="text-xs text-slate-500">{r.variety}</div>
                    </td>
                    <td className="py-3.5 px-4 font-medium text-slate-800">{r.mandi}</td>
                    <td className="py-3.5 px-4 text-slate-600">{r.district}</td>
                    <td className="py-3.5 px-4 text-right font-medium text-slate-700">₹{r.min_price}</td>
                    <td className="py-3.5 px-4 text-right font-extrabold text-kisan-800">₹{r.modal_price}</td>
                    <td className="py-3.5 px-4 text-right font-medium text-slate-700">₹{r.max_price}</td>
                    <td className="py-3.5 px-4 text-center">
                      <button
                        type="button"
                        onClick={() => setSelectedTrendRecord(r)}
                        className="px-3 py-1 rounded-lg bg-kisan-100 hover:bg-kisan-200 text-kisan-900 text-xs font-bold"
                      >
                        View Trend
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
