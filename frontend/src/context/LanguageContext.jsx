import React, { createContext, useContext, useState } from 'react';
import { TRANSLATIONS } from '../i18n/translations';

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(
    () => localStorage.getItem('kisanmitra_lang') || 'en'
  );

  const setLanguage = (lang) => {
    const next = TRANSLATIONS[lang] ? lang : 'en';
    localStorage.setItem('kisanmitra_lang', next);
    setLanguageState(next);
  };

  const t = TRANSLATIONS[language] || TRANSLATIONS.en;

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error('useLanguage must be used within LanguageProvider');
  return ctx;
}
