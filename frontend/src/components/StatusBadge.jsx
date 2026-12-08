import React from 'react';

const VARIANTS = {
  green: 'bg-kisan-100 text-kisan-800 border-kisan-200',
  yellow: 'bg-haldi-100 text-amber-900 border-haldi-300',
  red: 'bg-red-100 text-red-800 border-red-200',
  blue: 'bg-sky-100 text-sky-800 border-sky-200',
  slate: 'bg-slate-100 text-slate-700 border-slate-200',
};

export default function StatusBadge({ variant = 'green', children, className = '' }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border ${VARIANTS[variant] || VARIANTS.green} ${className}`}
    >
      {children}
    </span>
  );
}
