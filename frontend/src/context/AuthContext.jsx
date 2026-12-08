import React, { createContext, useContext, useEffect, useState } from 'react';
import { api, getToken, setToken } from '../services/api';
import { useLanguage } from './LanguageContext';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [farmer, setFarmer] = useState(null);
  const [loading, setLoading] = useState(true);
  const { setLanguage } = useLanguage();

  useEffect(() => {
    const token = getToken();
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .getProfile()
      .then((profile) => {
        setFarmer(profile);
        if (profile.preferred_language) {
          setLanguage(profile.preferred_language);
        }
      })
      .catch(() => {
        setToken('');
        setFarmer(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (identifier, password) => {
    const res = await api.login({ identifier, password });
    setToken(res.access_token);
    setFarmer(res.farmer);
    if (res.farmer?.preferred_language) {
      setLanguage(res.farmer.preferred_language);
    }
    return res.farmer;
  };

  const register = async (payload) => {
    const res = await api.register(payload);
    setToken(res.access_token);
    setFarmer(res.farmer);
    if (res.farmer?.preferred_language) {
      setLanguage(res.farmer.preferred_language);
    }
    return res.farmer;
  };

  const updateProfile = async (payload) => {
    const updated = await api.updateProfile(payload);
    setFarmer(updated);
    if (updated?.preferred_language) {
      setLanguage(updated.preferred_language);
    }
    return updated;
  };

  const logout = () => {
    setToken('');
    setFarmer(null);
  };

  return (
    <AuthContext.Provider
      value={{
        farmer,
        loading,
        isAuthenticated: Boolean(farmer),
        login,
        register,
        updateProfile,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
