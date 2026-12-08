import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { LanguageProvider } from './context/LanguageContext';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import AppLayout from './layouts/AppLayout';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import DiseaseDetectPage from './pages/DiseaseDetectPage';
import WeatherPage from './pages/WeatherPage';
import MandiPage from './pages/MandiPage';
import SoilAdvisorPage from './pages/SoilAdvisorPage';
import AssistantPage from './pages/AssistantPage';
import CropsPage from './pages/CropsPage';
import ScanHistoryPage from './pages/ScanHistoryPage';
import ProfilePage from './pages/ProfilePage';
import SettingsPage from './pages/SettingsPage';

export default function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/auth" element={<AuthPage />} />
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<DashboardPage />} />
              <Route path="detect" element={<DiseaseDetectPage />} />
              <Route path="weather" element={<WeatherPage />} />
              <Route path="mandi" element={<MandiPage />} />
              <Route path="soil" element={<SoilAdvisorPage />} />
              <Route path="assistant" element={<AssistantPage />} />
              <Route path="crops" element={<CropsPage />} />
              <Route path="history" element={<ScanHistoryPage />} />
              <Route path="profile" element={<ProfilePage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </LanguageProvider>
  );
}
