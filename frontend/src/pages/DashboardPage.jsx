import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ScanLine,
  CloudSun,
  Store,
  MessageSquareHeart,
  Sprout,
  AlertTriangle,
  Droplets,
  Wind,
  ThermometerSun,
  ArrowUpRight,
  CheckCircle2,
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import StatusBadge from '../components/StatusBadge';

const HEALTH_COLORS = {
  Healthy: '#238438',
  Watch: '#eab308',
  'Needs Attention': '#dc2626',
  Harvested: '#64748b',
};

export default function DashboardPage() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .getDashboard()
      .then((res) => setData(res))
      .catch((err) => setError(err.message || 'Failed to load dashboard'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-36 rounded-2xl bg-kisan-100/70 animate-pulse" />
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-24 rounded-2xl bg-white animate-pulse border border-kisan-100" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-5 rounded-2xl bg-red-50 border border-red-200 text-red-800 font-medium">
        {error}
      </div>
    );
  }

  const { farmer, registered_crops, crop_health_summary, recent_scans, weather, mandi_highlights, alerts } =
    data;

  const quickActions = [
    {
      to: '/detect',
      label: t.dashboard.actionScan,
      icon: ScanLine,
      color: 'bg-kisan-700 text-white hover:bg-kisan-800',
    },
    {
      to: '/weather',
      label: t.dashboard.actionWeather,
      icon: CloudSun,
      color: 'bg-white text-kisan-900 border border-kisan-200 hover:bg-kisan-50',
    },
    {
      to: '/mandi',
      label: t.dashboard.actionMandi,
      icon: Store,
      color: 'bg-haldi-100 text-amber-950 border border-haldi-300 hover:bg-haldi-200',
    },
    {
      to: '/assistant',
      label: t.dashboard.actionAssistant,
      icon: MessageSquareHeart,
      color: 'bg-white text-kisan-900 border border-kisan-200 hover:bg-kisan-50',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <section className="rounded-3xl bg-gradient-to-r from-kisan-800 via-kisan-700 to-kisan-600 text-white p-6 sm:p-7 shadow-lg">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <p className="text-haldi-300 text-xs font-bold uppercase tracking-wider">
              {farmer.district}, Uttar Pradesh • {farmer.village || 'UP Farm'}
            </p>
            <h1 className="text-2xl sm:text-3xl font-extrabold mt-1">
              {t.dashboard.welcome}, {farmer.full_name}
            </h1>
            <p className="text-kisan-100 text-sm sm:text-base mt-1">
              {t.dashboard.subtitle} {farmer.district} ({farmer.farm_size_acres} Acres)
            </p>
          </div>

          {weather?.weather_available && weather.current && (
            <div className="bg-white/15 backdrop-blur rounded-2xl px-5 py-3.5 flex items-center gap-4 border border-white/20">
              <ThermometerSun className="w-8 h-8 text-haldi-300 shrink-0" />
              <div>
                <div className="text-2xl font-extrabold">{weather.current.temperature_c}°C</div>
                <div className="text-xs text-kisan-100">
                  {weather.current.condition} • {weather.current.humidity_percent}% RH
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Quick Actions */}
      <section>
        <h2 className="text-sm font-bold text-slate-600 uppercase tracking-wider mb-3">
          {t.dashboard.quickActions}
        </h2>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
          {quickActions.map((act) => {
            const Icon = act.icon;
            return (
              <Link
                key={act.to}
                to={act.to}
                className={`rounded-2xl p-4 font-bold text-sm sm:text-base flex items-center justify-between shadow-sm transition transform hover:-translate-y-0.5 ${act.color}`}
              >
                <div className="flex items-center gap-3">
                  <Icon className="w-5 h-5 shrink-0" />
                  <span>{act.label}</span>
                </div>
                <ArrowUpRight className="w-4 h-4 opacity-70 shrink-0" />
              </Link>
            );
          })}
        </div>
      </section>

      {/* Important Agricultural Alerts & Weather Summary */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 card-surface p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-kisan-900 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-500" />
              {t.dashboard.importantAlerts}
            </h2>
            <Link to="/weather" className="text-xs font-bold text-kisan-700 hover:underline">
              Full Forecast →
            </Link>
          </div>
          <div className="space-y-3">
            {alerts.map((al, idx) => (
              <div
                key={idx}
                className={`p-4 rounded-xl border ${
                  al.severity === 'high'
                    ? 'bg-red-50 border-red-200 text-red-900'
                    : al.severity === 'medium'
                    ? 'bg-haldi-50 border-haldi-300 text-amber-950'
                    : 'bg-kisan-50 border-kisan-200 text-kisan-900'
                }`}
              >
                <div className="font-bold text-sm">{al.title}</div>
                <p className="text-sm mt-0.5 opacity-90">{al.message}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Live District Weather Card */}
        <div className="card-surface p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-lg font-bold text-kisan-900">{t.dashboard.weatherSummary}</h2>
              <StatusBadge variant={weather?.weather_available ? 'green' : 'yellow'}>
                {weather?.weather_available ? 'Live Open-Meteo' : 'Unavailable'}
              </StatusBadge>
            </div>
            {weather?.weather_available && weather.current ? (
              <div className="grid grid-cols-2 gap-3 mt-3">
                <div className="p-3 rounded-xl bg-kisan-50">
                  <div className="text-xs text-slate-500 flex items-center gap-1">
                    <ThermometerSun className="w-3.5 h-3.5" /> Temp
                  </div>
                  <div className="text-xl font-extrabold text-kisan-900 mt-0.5">
                    {weather.current.temperature_c}°C
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-sky-50">
                  <div className="text-xs text-slate-500 flex items-center gap-1">
                    <Droplets className="w-3.5 h-3.5" /> Humidity
                  </div>
                  <div className="text-xl font-extrabold text-sky-900 mt-0.5">
                    {weather.current.humidity_percent}%
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-blue-50">
                  <div className="text-xs text-slate-500">Rain Now</div>
                  <div className="text-lg font-bold text-blue-900 mt-0.5">
                    {weather.current.rainfall_mm} mm
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-slate-50">
                  <div className="text-xs text-slate-500 flex items-center gap-1">
                    <Wind className="w-3.5 h-3.5" /> Wind
                  </div>
                  <div className="text-lg font-bold text-slate-900 mt-0.5">
                    {weather.current.wind_speed_kmh} km/h
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-sm text-amber-800 bg-amber-50 p-3 rounded-xl mt-2">
                Live weather servers are unreachable right now.
              </p>
            )}
          </div>
          <p className="text-xs text-slate-500 mt-4">
            KVK: {weather?.kvk_center || 'District Krishi Vigyan Kendra'}
          </p>
        </div>
      </div>

      {/* Crops + Crop Health Chart + Recent Scans */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card-surface p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-kisan-900 flex items-center gap-2">
              <Sprout className="w-5 h-5 text-kisan-600" />
              {t.dashboard.registeredCrops}
            </h2>
            <Link to="/crops" className="text-xs font-bold text-kisan-700 hover:underline">
              Manage →
            </Link>
          </div>
          {registered_crops.length === 0 ? (
            <p className="text-sm text-slate-500">{t.dashboard.noCrops}</p>
          ) : (
            <div className="space-y-2.5">
              {registered_crops.slice(0, 4).map((c) => (
                <div
                  key={c.id}
                  className="p-3 rounded-xl bg-kisan-50/60 border border-kisan-100 flex items-center justify-between"
                >
                  <div>
                    <div className="font-bold text-slate-900 text-sm">
                      {c.crop_name} {c.variety ? `• ${c.variety}` : ''}
                    </div>
                    <div className="text-xs text-slate-500">
                      {c.area_acres} Acres • Sown {c.sowing_date}
                    </div>
                  </div>
                  <StatusBadge
                    variant={
                      c.health_status === 'Healthy'
                        ? 'green'
                        : c.health_status === 'Watch'
                        ? 'yellow'
                        : 'red'
                    }
                  >
                    {c.health_status}
                  </StatusBadge>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card-surface p-5">
          <h2 className="text-lg font-bold text-kisan-900 mb-3">{t.dashboard.cropHealthOverview}</h2>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={crop_health_summary}>
                <XAxis dataKey="status" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                  {crop_health_summary.map((entry, index) => (
                    <Cell key={index} fill={HEALTH_COLORS[entry.status] || '#238438'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-kisan-900">{t.dashboard.recentScans}</h2>
            <Link to="/history" className="text-xs font-bold text-kisan-700 hover:underline">
              All Scans →
            </Link>
          </div>
          {recent_scans.length === 0 ? (
            <p className="text-sm text-slate-500">{t.dashboard.noScans}</p>
          ) : (
            <div className="space-y-3">
              {recent_scans.slice(0, 3).map((s) => (
                <div key={s.id} className="p-3 rounded-xl border border-slate-100 bg-slate-50/70">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-sm text-slate-900 truncate">
                      {s.predicted_disease}
                    </span>
                    <span className="text-xs font-bold text-kisan-700 shrink-0">
                      {s.confidence}%
                    </span>
                  </div>
                  <div className="flex items-center gap-2 mt-1.5">
                    <span className="text-xs text-slate-500">{s.crop_type}</span>
                    {s.is_demo_mode && (
                      <StatusBadge variant="yellow">{t.common.demoModeBadge}</StatusBadge>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Mandi Price Highlights */}
      <section className="card-surface p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
          <div>
            <h2 className="text-lg font-bold text-kisan-900 flex items-center gap-2">
              <Store className="w-5 h-5 text-kisan-700" />
              {t.dashboard.mandiHighlights}
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">{mandi_highlights.source_label}</p>
          </div>
          <div className="flex items-center gap-2">
            <StatusBadge variant={mandi_highlights.is_sample_data ? 'yellow' : 'green'}>
              {mandi_highlights.is_sample_data ? t.common.sampleDataBadge : t.common.liveDataBadge}
            </StatusBadge>
            <Link to="/mandi" className="text-xs font-bold text-kisan-700 hover:underline">
              Compare All →
            </Link>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
          {mandi_highlights.records.map((item, idx) => (
            <div key={idx} className="p-4 rounded-xl bg-kisan-50/60 border border-kisan-100">
              <div className="flex items-center justify-between">
                <span className="font-bold text-kisan-900">{item.crop}</span>
                <span className="text-xs text-slate-500">{item.district}</span>
              </div>
              <div className="text-xs text-slate-600 mt-0.5">{item.mandi}</div>
              <div className="text-xl font-extrabold text-kisan-800 mt-2">
                ₹{item.modal_price}
                <span className="text-xs font-normal text-slate-500"> / qtl</span>
              </div>
              <div className="text-xs text-slate-500 mt-1">
                Range: ₹{item.min_price} – ₹{item.max_price}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
