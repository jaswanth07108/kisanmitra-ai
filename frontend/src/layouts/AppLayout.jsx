import React, { useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  LayoutDashboard,
  ScanLine,
  CloudSun,
  Store,
  FlaskConical,
  MessageSquareHeart,
  Sprout,
  History,
  UserCircle,
  Settings,
  LogOut,
  Menu,
  X,
  PhoneCall,
  MapPin,
  Languages,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { LANGUAGES } from '../i18n/translations';

export default function AppLayout() {
  const { farmer, logout } = useAuth();
  const { language, setLanguage, t } = useLanguage();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { to: '/', label: t.nav.dashboard, icon: LayoutDashboard, end: true },
    { to: '/detect', label: t.nav.detect, icon: ScanLine },
    { to: '/weather', label: t.nav.weather, icon: CloudSun },
    { to: '/mandi', label: t.nav.mandi, icon: Store },
    { to: '/soil', label: t.nav.soil, icon: FlaskConical },
    { to: '/assistant', label: t.nav.assistant, icon: MessageSquareHeart },
    { to: '/crops', label: t.nav.crops, icon: Sprout },
    { to: '/history', label: t.nav.history, icon: History },
    { to: '/profile', label: t.nav.profile, icon: UserCircle },
    { to: '/settings', label: t.nav.settings, icon: Settings },
  ];

  const renderLinks = (onClickItem) => (
    <nav className="space-y-1">
      {navItems.map((item) => {
        const Icon = item.icon;
        return (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            onClick={onClickItem}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-[15px] font-medium transition-all ${
                isActive
                  ? 'bg-kisan-700 text-white shadow-sm'
                  : 'text-slate-700 hover:bg-kisan-50 hover:text-kisan-800'
              }`
            }
          >
            <Icon className="w-5 h-5 shrink-0" />
            <span className="truncate">{item.label}</span>
          </NavLink>
        );
      })}
    </nav>
  );

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-[#f6f9f4]">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-72 lg:flex-col lg:fixed lg:inset-y-0 bg-white border-r border-kisan-100 z-30">
        <div className="p-5 border-b border-kisan-100 bg-gradient-to-br from-kisan-800 to-kisan-700 text-white">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-haldi-400 text-kisan-900 flex items-center justify-center shadow">
              <Sprout className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-lg font-extrabold tracking-tight leading-tight">{t.brandName}</h1>
              <p className="text-xs text-kisan-100">{t.brandTag}</p>
            </div>
          </div>
          {farmer && (
            <div className="mt-4 px-3 py-2 rounded-xl bg-kisan-900/40 flex items-center gap-2 text-xs text-kisan-50">
              <MapPin className="w-4 h-4 text-haldi-300 shrink-0" />
              <span className="truncate">
                {farmer.district}, Uttar Pradesh • {farmer.farm_size_acres} Acres
              </span>
            </div>
          )}
        </div>

        <div className="flex-1 overflow-y-auto p-4">{renderLinks()}</div>

        <div className="p-4 border-t border-kisan-100 space-y-3 bg-kisan-50/40">
          <div className="flex items-center gap-2 text-xs font-medium text-kisan-800 bg-haldi-100 border border-haldi-200 px-3 py-2 rounded-xl">
            <PhoneCall className="w-4 h-4 text-amber-700 shrink-0" />
            <span>{t.common.helpline}</span>
          </div>
          <button
            type="button"
            onClick={logout}
            className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl border border-red-200 text-red-700 hover:bg-red-50 text-sm font-semibold transition"
          >
            <LogOut className="w-4 h-4" />
            {t.common.logout}
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-black/40"
            onClick={() => setMobileMenuOpen(false)}
          />
          <div className="relative w-72 max-w-[85vw] bg-white h-full flex flex-col shadow-2xl z-10">
            <div className="p-4 bg-kisan-800 text-white flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <Sprout className="w-6 h-6 text-haldi-300" />
                <span className="font-bold text-lg">{t.brandName}</span>
              </div>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                className="p-1.5 rounded-lg hover:bg-kisan-700"
                aria-label="Close navigation menu"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto p-4">
              {renderLinks(() => setMobileMenuOpen(false))}
            </div>
            <div className="p-4 border-t border-slate-100">
              <button
                type="button"
                onClick={logout}
                className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl border border-red-200 text-red-700 font-semibold"
              >
                <LogOut className="w-4 h-4" />
                {t.common.logout}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 lg:pl-72 flex flex-col min-h-screen pb-20 lg:pb-0">
        {/* Top Bar */}
        <header className="sticky top-0 z-20 bg-white/95 backdrop-blur border-b border-kisan-100 px-4 sm:px-6 py-3 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              className="lg:hidden p-2 rounded-xl border border-kisan-200 text-kisan-800 hover:bg-kisan-50"
              aria-label="Open navigation menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="lg:hidden flex items-center gap-2">
              <Sprout className="w-5 h-5 text-kisan-700" />
              <span className="font-bold text-kisan-900">{t.brandName}</span>
            </div>
            {farmer && (
              <div className="hidden sm:flex items-center gap-2 text-sm text-slate-600">
                <span className="font-semibold text-kisan-800">{farmer.full_name}</span>
                <span>•</span>
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-kisan-50 text-kisan-800 border border-kisan-200 text-xs font-semibold">
                  <MapPin className="w-3.5 h-3.5" />
                  {farmer.district}
                </span>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2">
            <Languages className="w-4 h-4 text-kisan-700 hidden sm:block" />
            <div className="inline-flex rounded-xl border border-kisan-200 bg-kisan-50 p-0.5">
              {LANGUAGES.map((lang) => (
                <button
                  key={lang.code}
                  type="button"
                  onClick={() => setLanguage(lang.code)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition ${
                    language === lang.code
                      ? 'bg-kisan-700 text-white shadow-sm'
                      : 'text-kisan-800 hover:bg-kisan-100'
                  }`}
                >
                  {lang.native}
                </button>
              ))}
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto animate-fadeIn">
          <Outlet />
        </main>
      </div>

      {/* Mobile Bottom Quick Nav */}
      <nav className="lg:hidden fixed bottom-0 inset-x-0 bg-white border-t border-kisan-200 flex justify-around py-1.5 z-30">
        {[
          { to: '/', label: 'Home', icon: LayoutDashboard, end: true },
          { to: '/detect', label: 'Scan', icon: ScanLine },
          { to: '/weather', label: 'Weather', icon: CloudSun },
          { to: '/mandi', label: 'Mandi', icon: Store },
          { to: '/assistant', label: 'AI Chat', icon: MessageSquareHeart },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 px-2 py-1 rounded-lg text-[11px] font-semibold ${
                  isActive ? 'text-kisan-700' : 'text-slate-500'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
}
