import React, { useEffect, useState } from 'react';
import {
  CloudSun,
  Droplets,
  Wind,
  ThermometerSun,
  AlertTriangle,
  CloudRain,
  MapPin,
} from 'lucide-react';
import {
  ResponsiveContainer,
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import StatusBadge from '../components/StatusBadge';

export default function WeatherPage() {
  const { farmer } = useAuth();
  const { t } = useLanguage();
  const [districts, setDistricts] = useState([]);
  const [selectedDistrict, setSelectedDistrict] = useState(farmer?.district || 'Lucknow');
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getDistricts().then((list) => setDistricts(list || [])).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .getWeather(selectedDistrict)
      .then((data) => setWeather(data))
      .catch(() => setWeather({ weather_available: false, alerts: [], weekly_forecast: [] }))
      .finally(() => setLoading(false));
  }, [selectedDistrict]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.weather.title}</h1>
          <p className="text-slate-600 mt-1">{t.weather.subtitle}</p>
        </div>

        <div className="flex items-center gap-2">
          <MapPin className="w-4 h-4 text-kisan-700" />
          <select
            aria-label={t.weather.selectDistrict}
            value={selectedDistrict}
            onChange={(e) => setSelectedDistrict(e.target.value)}
            className="px-4 py-2.5 rounded-xl border border-kisan-200 bg-white font-semibold text-sm text-kisan-900 focus:ring-2 focus:ring-kisan-500"
          >
            {(districts.length ? districts : [{ name: selectedDistrict }]).map((d) => (
              <option key={d.name} value={d.name}>
                {d.name}, UP
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <div className="h-64 rounded-2xl bg-white animate-pulse border border-kisan-100" />
      ) : !weather?.weather_available ? (
        <div className="card-surface p-6 border-amber-300 bg-amber-50 text-amber-950">
          <h2 className="font-bold text-lg">Live Weather API Temporarily Unavailable</h2>
          <p className="text-sm mt-1">
            Could not fetch live Open-Meteo weather data for {selectedDistrict}. KisanMitra AI never invents fake weather readings.
          </p>
        </div>
      ) : (
        <>
          {/* Source & Zone Bar */}
          <div className="flex flex-wrap items-center justify-between gap-2">
            <StatusBadge variant="green">{weather.data_source}</StatusBadge>
            <span className="text-xs font-medium text-slate-600">
              Agro-Climatic Zone: <strong>{weather.agro_zone}</strong> • {weather.kvk_center}
            </span>
          </div>

          {/* Current Metrics */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="card-surface p-5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
                <ThermometerSun className="w-4 h-4 text-amber-500" />
                {t.weather.temp}
              </div>
              <div className="text-3xl font-extrabold text-kisan-900 mt-2">
                {weather.current.temperature_c}°C
              </div>
              <div className="text-xs text-slate-500 mt-1">{weather.current.condition}</div>
            </div>

            <div className="card-surface p-5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
                <Droplets className="w-4 h-4 text-sky-600" />
                {t.weather.humidity}
              </div>
              <div className="text-3xl font-extrabold text-sky-900 mt-2">
                {weather.current.humidity_percent}%
              </div>
              <div className="text-xs text-slate-500 mt-1">Relative Humidity</div>
            </div>

            <div className="card-surface p-5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
                <CloudRain className="w-4 h-4 text-blue-600" />
                {t.weather.rainfall}
              </div>
              <div className="text-3xl font-extrabold text-blue-900 mt-2">
                {weather.current.rainfall_mm} mm
              </div>
              <div className="text-xs text-slate-500 mt-1">Current Precipitation</div>
            </div>

            <div className="card-surface p-5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
                <Wind className="w-4 h-4 text-slate-600" />
                {t.weather.wind}
              </div>
              <div className="text-3xl font-extrabold text-slate-900 mt-2">
                {weather.current.wind_speed_kmh} km/h
              </div>
              <div className="text-xs text-slate-500 mt-1">10m Wind Speed</div>
            </div>
          </div>

          {/* Alerts + Crop Precautions */}
          <div className="grid lg:grid-cols-2 gap-6">
            <div className="card-surface p-5">
              <h2 className="text-lg font-bold text-kisan-900 mb-3 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-amber-500" />
                Crop Risk Alerts
              </h2>
              <div className="space-y-3">
                {weather.alerts.map((al, i) => (
                  <div
                    key={i}
                    className={`p-3.5 rounded-xl border ${
                      al.severity === 'high'
                        ? 'bg-red-50 border-red-200 text-red-900'
                        : al.severity === 'medium'
                        ? 'bg-haldi-50 border-haldi-300 text-amber-950'
                        : 'bg-kisan-50 border-kisan-200 text-kisan-900'
                    }`}
                  >
                    <div className="font-bold text-sm">{al.title}</div>
                    <p className="text-sm mt-0.5">{al.message}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="card-surface p-5">
              <h2 className="text-lg font-bold text-kisan-900 mb-3 flex items-center gap-2">
                <CloudSun className="w-5 h-5 text-kisan-600" />
                {t.weather.precautions}
              </h2>
              <div className="space-y-3">
                {weather.crop_precautions.map((p, i) => (
                  <div key={i} className="p-3.5 rounded-xl bg-kisan-50/70 border border-kisan-100">
                    <div className="font-bold text-sm text-kisan-900">{p.crop}</div>
                    <p className="text-sm text-slate-700 mt-0.5">{p.advice}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* 7-Day Forecast Chart & Cards */}
          <div className="card-surface p-5 sm:p-6">
            <h2 className="text-lg font-bold text-kisan-900 mb-4">{t.weather.weeklyForecast}</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={weather.weekly_forecast}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis yAxisId="temp" tick={{ fontSize: 12 }} unit="°C" />
                  <YAxis yAxisId="rain" orientation="right" tick={{ fontSize: 12 }} unit="mm" />
                  <Tooltip />
                  <Bar yAxisId="rain" dataKey="rain_mm" name="Rain (mm)" fill="#60a5fa" radius={[6, 6, 0, 0]} />
                  <Line yAxisId="temp" type="monotone" dataKey="temp_max" name="Max Temp (°C)" stroke="#d97706" strokeWidth={2.5} />
                  <Line yAxisId="temp" type="monotone" dataKey="temp_min" name="Min Temp (°C)" stroke="#238438" strokeWidth={2.5} />
                </ComposedChart>
              </ResponsiveContainer>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5 mt-5">
              {weather.weekly_forecast.map((day) => (
                <div key={day.date} className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-center">
                  <div className="text-xs font-bold text-slate-600">{day.date.slice(5)}</div>
                  <div className="text-xs text-kisan-800 font-medium mt-1 truncate">{day.condition}</div>
                  <div className="text-sm font-extrabold text-slate-900 mt-1.5">
                    {day.temp_max}° / {day.temp_min}°
                  </div>
                  <div className="text-xs text-blue-700 mt-0.5">{day.rain_mm} mm</div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
