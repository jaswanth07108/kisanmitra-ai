import React, { useRef, useState } from 'react';
import {
  Camera,
  Upload,
  ScanLine,
  AlertTriangle,
  ShieldCheck,
  Stethoscope,
  CheckCircle2,
  PhoneCall,
} from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import CameraCaptureModal from '../components/CameraCaptureModal';
import StatusBadge from '../components/StatusBadge';

export default function DiseaseDetectPage() {
  const { t } = useLanguage();
  const fileInputRef = useRef(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [notes, setNotes] = useState('');
  const [cameraOpen, setCameraOpen] = useState(false);

  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const [consultNotes, setConsultNotes] = useState('');
  const [consultSuccess, setConsultSuccess] = useState(null);
  const [consulting, setConsulting] = useState(false);

  const handleFileChosen = (file) => {
    if (!file) return;
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setResult(null);
    setConsultSuccess(null);
    setError('');
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      setError('Please upload or capture a crop/leaf photograph first.');
      return;
    }
    setAnalyzing(true);
    setError('');
    try {
      const res = await api.analyzeLeaf(selectedFile, notes);
      setResult(res);
    } catch (err) {
      setError(err.message || 'Analysis failed');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleConsultExpert = async () => {
    if (!result) return;
    setConsulting(true);
    try {
      const res = await api.createExpertConsult({
        scan_id: result.id,
        crop_type: result.crop_type,
        notes:
          consultNotes ||
          `Requesting verification for ${result.predicted_disease} (${result.confidence}% confidence).`,
      });
      setConsultSuccess(res);
    } catch (err) {
      setError(err.message || 'Could not submit consultation request');
    } finally {
      setConsulting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-kisan-900">{t.detect.title}</h1>
        <p className="text-slate-600 mt-1">{t.detect.subtitle}</p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Left Upload & Controls */}
        <div className="lg:col-span-5 card-surface p-5 sm:p-6 space-y-5">
          <div>
            <label className="block text-sm font-bold text-kisan-900 mb-2.5">
              {t.detect.capturePhoto}
            </label>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={(e) => handleFileChosen(e.target.files?.[0])}
            />

            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="py-3 px-4 rounded-xl border-2 border-dashed border-kisan-300 bg-kisan-50/70 hover:bg-kisan-100/70 text-kisan-900 font-bold text-sm flex items-center justify-center gap-2 transition"
              >
                <Upload className="w-4 h-4" />
                {t.detect.uploadFile}
              </button>
              <button
                type="button"
                onClick={() => setCameraOpen(true)}
                className="py-3 px-4 rounded-xl border border-haldi-400 bg-haldi-100 hover:bg-haldi-200 text-amber-950 font-bold text-sm flex items-center justify-center gap-2 transition"
              >
                <Camera className="w-4 h-4" />
                {t.detect.openCamera}
              </button>
            </div>

            {previewUrl ? (
              <div className="mt-4 rounded-2xl overflow-hidden border border-kisan-200 bg-slate-100">
                <img
                  src={previewUrl}
                  alt="Selected crop preview"
                  className="w-full max-h-64 object-contain bg-slate-900/5"
                />
              </div>
            ) : (
              <div className="mt-4 h-48 rounded-2xl border border-dashed border-slate-300 bg-slate-50 flex flex-col items-center justify-center text-slate-400 text-sm p-4 text-center">
                <ScanLine className="w-8 h-8 mb-2 text-kisan-400" />
                <span>Upload or capture ANY crop disease photo (leaves, grain ears, stems, or fruits).</span>
              </div>
            )}
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1.5">
              Optional Symptom / Crop Note
            </label>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Optional: e.g. black powdery wheat ear (kanki), spotted leaf..."
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:ring-2 focus:ring-kisan-500 focus:outline-none"
            />
          </div>

          {error && (
            <div className="p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm font-medium">
              {error}
            </div>
          )}

          <button
            type="button"
            onClick={handleAnalyze}
            disabled={analyzing || !selectedFile}
            className="w-full py-3.5 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-extrabold text-base flex items-center justify-center gap-2 shadow-sm transition disabled:opacity-50"
          >
            <ScanLine className="w-5 h-5" />
            <span>{analyzing ? t.detect.analyzing : t.detect.analyzeBtn}</span>
          </button>
        </div>

        {/* Right Analysis Results */}
        <div className="lg:col-span-7 space-y-5">
          {!result ? (
            <div className="card-surface p-8 text-center text-slate-500 h-full flex flex-col items-center justify-center">
              <ScanLine className="w-12 h-12 text-kisan-300 mb-3" />
              <h3 className="text-lg font-bold text-slate-700">Ready for Any-Crop Image Inspection</h3>
              <p className="text-sm max-w-md mt-1">
                Upload or capture a clear daylight photograph of any affected crop (Wheat/Kanki, Rice, Maize, Tomato, Potato, Chilli, Cotton, Mustard, etc.) to inspect symptoms, prevention, and treatment guidance.
              </p>
            </div>
          ) : (
            <div className="space-y-4 animate-fadeIn">
              {(result.is_demo_mode || result.low_confidence_warning) && (
                <div className="p-4 rounded-2xl bg-haldi-100 border border-haldi-400 text-amber-950 flex items-start gap-3">
                  <AlertTriangle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
                  <div className="text-sm">
                    <div className="font-extrabold">{t.detect.lowConfidenceTitle}</div>
                    <p className="mt-1">{result.uncertainty_message}</p>
                  </div>
                </div>
              )}

              {/* Diagnosis Summary Card */}
              <div className="card-surface p-6">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <StatusBadge variant={result.is_demo_mode ? 'yellow' : 'green'}>
                        {result.is_demo_mode ? t.common.demoModeBadge : result.model_used}
                      </StatusBadge>
                      <StatusBadge variant="blue">Crop: {result.crop_type}</StatusBadge>
                      <StatusBadge
                        variant={
                          result.severity === 'High'
                            ? 'red'
                            : result.severity === 'Moderate'
                            ? 'yellow'
                            : 'green'
                        }
                      >
                        Severity: {result.severity}
                      </StatusBadge>
                    </div>
                    <h2 className="text-xl sm:text-2xl font-extrabold text-kisan-900 mt-3">
                      {result.predicted_disease}
                    </h2>
                    <p className="text-xs text-slate-500 mt-1">{result.model_used}</p>
                  </div>

                  <div className="text-right">
                    <div className="text-xs font-semibold text-slate-500">Confidence</div>
                    <div className="text-3xl font-extrabold text-kisan-800">{result.confidence}%</div>
                  </div>
                </div>

                {/* OpenCV Visual Metrics */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 mt-5">
                  <div className="p-2.5 rounded-xl bg-kisan-50 text-center">
                    <div className="text-[11px] text-slate-500">Healthy Green</div>
                    <div className="font-bold text-kisan-800">
                      {result.leaf_metrics.green_healthy_pct}%
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-haldi-50 text-center">
                    <div className="text-[11px] text-slate-500">Yellow Chlorosis</div>
                    <div className="font-bold text-amber-800">
                      {result.leaf_metrics.yellow_chlorosis_pct}%
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-red-50 text-center">
                    <div className="text-[11px] text-slate-500">Dark / Smut / Lesions</div>
                    <div className="font-bold text-red-800">
                      {result.leaf_metrics.necrotic_spot_pct}%
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-slate-50 text-center">
                    <div className="text-[11px] text-slate-500">Spot Clusters</div>
                    <div className="font-bold text-slate-800">
                      {result.leaf_metrics.detected_spot_clusters}
                    </div>
                  </div>
                </div>
              </div>

              {/* Symptoms, Prevention, Treatment */}
              <div className="card-surface p-6 space-y-5">
                <div>
                  <h3 className="font-bold text-kisan-900 mb-2">{t.detect.symptoms}</h3>
                  <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700">
                    {result.visible_symptoms.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>

                <div className="border-t border-slate-100 pt-4">
                  <h3 className="font-bold text-kisan-900 mb-2 flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-kisan-600" />
                    {t.detect.prevention}
                  </h3>
                  <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700">
                    {result.prevention_methods.map((p, i) => (
                      <li key={i}>{p}</li>
                    ))}
                  </ul>
                </div>

                <div className="border-t border-slate-100 pt-4">
                  <h3 className="font-bold text-kisan-900 mb-2 flex items-center gap-2">
                    <Stethoscope className="w-4 h-4 text-kisan-600" />
                    {t.detect.treatment}
                  </h3>
                  <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700">
                    {result.treatment_recommendations.map((tr, i) => (
                      <li key={i}>{tr}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Consult Agricultural Expert / KVK */}
              <div className="card-surface p-5 bg-kisan-50/60">
                <h3 className="font-bold text-kisan-900 flex items-center gap-2">
                  <PhoneCall className="w-4 h-4 text-kisan-700" />
                  {t.detect.consultExpert}
                </h3>
                {consultSuccess ? (
                  <div className="mt-3 p-3.5 rounded-xl bg-white border border-kisan-200 text-sm text-kisan-900 flex items-start gap-2.5">
                    <CheckCircle2 className="w-5 h-5 text-kisan-600 shrink-0 mt-0.5" />
                    <div>
                      <div className="font-bold">{consultSuccess.status}</div>
                      <p className="text-xs text-slate-600 mt-1">
                        Assigned Center: {consultSuccess.kvk_center} • Toll-free Helpline:{' '}
                        <strong>{consultSuccess.helpline_number}</strong>
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="mt-3 space-y-2.5">
                    <input
                      type="text"
                      value={consultNotes}
                      onChange={(e) => setConsultNotes(e.target.value)}
                      placeholder="Optional note for KVK specialist (e.g. number of affected plants)..."
                      className="w-full px-3.5 py-2.5 rounded-xl border border-kisan-200 bg-white text-sm"
                    />
                    <button
                      type="button"
                      disabled={consulting}
                      onClick={handleConsultExpert}
                      className="px-4 py-2.5 rounded-xl bg-kisan-700 hover:bg-kisan-800 text-white font-bold text-sm"
                    >
                      {consulting ? 'Submitting...' : 'Request KVK Expert Verification'}
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      <CameraCaptureModal
        open={cameraOpen}
        onClose={() => setCameraOpen(false)}
        onCapture={handleFileChosen}
      />
    </div>
  );
}
