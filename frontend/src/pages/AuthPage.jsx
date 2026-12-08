import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sprout, Phone, Lock, MapPin, User, ArrowRight, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { api } from '../services/api';
import { LANGUAGES } from '../i18n/translations';

export default function AuthPage() {
  const { login, register, isAuthenticated } = useAuth();
  const { language, setLanguage } = useLanguage();
  const navigate = useNavigate();

  const [mode, setMode] = useState('login'); // 'login' | 'register'
  const [districts, setDistricts] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const [loginForm, setLoginForm] = useState({ identifier: '', password: '' });
  const [regForm, setRegForm] = useState({
    full_name: '',
    phone: '',
    email: '',
    password: '',
    district: 'Lucknow',
    village: '',
    farm_size_acres: '2.0',
    preferred_language: language,
  });

  useEffect(() => {
    if (isAuthenticated) navigate('/', { replace: true });
  }, [isAuthenticated, navigate]);

  useEffect(() => {
    api
      .getDistricts()
      .then((list) => setDistricts(list || []))
      .catch(() => setDistricts([{ name: 'Lucknow' }, { name: 'Varanasi' }, { name: 'Prayagraj' }]));
  }, []);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(loginForm.identifier, loginForm.password);
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.message || 'Login failed');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoLogin = async () => {
    setError('');
    setSubmitting(true);
    try {
      await login('9876543210', 'kisan123');
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.message || 'Demo login failed');
    } finally {
      setSubmitting(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await register({
        ...regForm,
        farm_size_acres: parseFloat(regForm.farm_size_acres) || 2.0,
      });
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.message || 'Registration failed');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-kisan-900 via-kisan-800 to-kisan-700 flex items-center justify-center p-4">
      <div className="max-w-4xl w-full grid md:grid-cols-5 bg-white rounded-3xl shadow-2xl overflow-hidden">
        {/* Left Hero Panel */}
        <div className="md:col-span-2 bg-gradient-to-b from-kisan-800 to-kisan-900 text-white p-7 flex flex-col justify-between">
          <div>
            <div className="w-12 h-12 rounded-2xl bg-haldi-400 text-kisan-900 flex items-center justify-center mb-5 shadow-md">
              <Sprout className="w-7 h-7" />
            </div>
            <h1 className="text-2xl font-extrabold tracking-tight">KisanMitra AI</h1>
            <p className="text-kisan-100 text-sm mt-2 leading-relaxed">
              Smart farming companion built for small & marginal farmers across Uttar Pradesh.
            </p>
            <ul className="mt-6 space-y-3 text-sm text-kisan-100">
              <li className="flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-haldi-400 mt-1.5 shrink-0" />
                <span>AI leaf disease detection & KVK guidance</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-haldi-400 mt-1.5 shrink-0" />
                <span>Live UP district weather & crop risk alerts</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-haldi-400 mt-1.5 shrink-0" />
                <span>Mandi price comparison & soil health advisory</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="w-2 h-2 rounded-full bg-haldi-400 mt-1.5 shrink-0" />
                <span>Voice & text AI assistant in English, Hindi & Telugu</span>
              </li>
            </ul>
          </div>

          <div className="mt-8 pt-4 border-t border-kisan-700">
            <p className="text-xs text-kisan-200 mb-2">Language / भाषा / భాష</p>
            <div className="flex gap-1.5">
              {LANGUAGES.map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => {
                    setLanguage(l.code);
                    setRegForm((f) => ({ ...f, preferred_language: l.code }));
                  }}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${
                    language === l.code
                      ? 'bg-haldi-400 text-kisan-900'
                      : 'bg-kisan-700/60 text-white hover:bg-kisan-700'
                  }`}
                >
                  {l.native}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Right Form Panel */}
        <div className="md:col-span-3 p-6 sm:p-8">
          <div className="flex gap-2 bg-kisan-50 p-1 rounded-xl mb-6">
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError('');
              }}
              className={`flex-1 py-2 rounded-lg text-sm font-bold transition ${
                mode === 'login' ? 'bg-white text-kisan-800 shadow-sm' : 'text-slate-600'
              }`}
            >
              Farmer Login
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('register');
                setError('');
              }}
              className={`flex-1 py-2 rounded-lg text-sm font-bold transition ${
                mode === 'register' ? 'bg-white text-kisan-800 shadow-sm' : 'text-slate-600'
              }`}
            >
              Create Account
            </button>
          </div>

          {error && (
            <div className="mb-4 p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm font-medium">
              {error}
            </div>
          )}

          {mode === 'login' ? (
            <form onSubmit={handleLogin} className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1.5">
                  Mobile Number or Email
                </label>
                <div className="relative">
                  <Phone className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                  <input
                    type="text"
                    required
                    value={loginForm.identifier}
                    onChange={(e) => setLoginForm({ ...loginForm, identifier: e.target.value })}
                    placeholder="e.g. 9876543210"
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-kisan-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1.5">
                  Password
                </label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={loginForm.password}
                    onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                    placeholder="Enter password"
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-kisan-500"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="w-full py-3 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold flex items-center justify-center gap-2 transition disabled:opacity-60"
              >
                <span>{submitting ? 'Signing in...' : 'Sign In to My Farm'}</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <div className="pt-3 border-t border-slate-100">
                <button
                  type="button"
                  disabled={submitting}
                  onClick={handleDemoLogin}
                  className="w-full py-2.5 px-4 rounded-xl bg-haldi-100 hover:bg-haldi-200 border border-haldi-300 text-amber-950 font-semibold text-sm flex items-center justify-center gap-2 transition"
                >
                  <Sparkles className="w-4 h-4 text-amber-700" />
                  Try Demo Farmer Account (Rajesh Kumar • Lucknow)
                </button>
                <p className="text-xs text-slate-500 text-center mt-2">
                  Preloaded with sample crops & scans for quick platform evaluation.
                </p>
              </div>
            </form>
          ) : (
            <form onSubmit={handleRegister} className="space-y-3.5">
              <div className="grid sm:grid-cols-2 gap-3.5">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
                  <div className="relative">
                    <User className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                    <input
                      type="text"
                      required
                      value={regForm.full_name}
                      onChange={(e) => setRegForm({ ...regForm, full_name: e.target.value })}
                      placeholder="Ramesh Yadav"
                      className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Mobile Number *</label>
                  <input
                    type="tel"
                    required
                    minLength={8}
                    value={regForm.phone}
                    onChange={(e) => setRegForm({ ...regForm, phone: e.target.value })}
                    placeholder="98XXXXXXXX"
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
                  />
                </div>
              </div>

              <div className="grid sm:grid-cols-2 gap-3.5">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">UP District *</label>
                  <div className="relative">
                    <MapPin className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                    <select
                      value={regForm.district}
                      onChange={(e) => setRegForm({ ...regForm, district: e.target.value })}
                      className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-200 text-sm bg-white focus:ring-2 focus:ring-kisan-500 focus:outline-none"
                    >
                      {districts.map((d) => (
                        <option key={d.name} value={d.name}>
                          {d.name}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Village / Block</label>
                  <input
                    type="text"
                    value={regForm.village}
                    onChange={(e) => setRegForm({ ...regForm, village: e.target.value })}
                    placeholder="e.g. Mohanlalganj"
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
                  />
                </div>
              </div>

              <div className="grid sm:grid-cols-2 gap-3.5">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Farm Size (Acres) *</label>
                  <input
                    type="number"
                    step="0.1"
                    min="0.1"
                    required
                    value={regForm.farm_size_acres}
                    onChange={(e) => setRegForm({ ...regForm, farm_size_acres: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Password (min 6 chars) *</label>
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={regForm.password}
                    onChange={(e) => setRegForm({ ...regForm, password: e.target.value })}
                    placeholder="Create password"
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="w-full py-3 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold flex items-center justify-center gap-2 transition disabled:opacity-60"
              >
                <span>{submitting ? 'Creating Account...' : 'Register & Start Farming Smarter'}</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
