import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#f6f9f4]">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-kisan-600 border-t-transparent rounded-full animate-spin" />
          <p className="text-kisan-800 font-semibold">Loading KisanMitra AI...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/auth" replace />;
  }

  return children;
}
