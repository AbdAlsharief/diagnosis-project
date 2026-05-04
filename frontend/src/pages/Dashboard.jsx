import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getPatient, getHistory } from '../services/api';

const Dashboard = () => {
  const [patient, setPatient] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();
  const patientId = localStorage.getItem('patientId');

  useEffect(() => {
    if (!patientId) {
      navigate('/');
      return;
    }

    const fetchData = async () => {
      try {
        setLoading(true);
        const [patientRes, historyRes] = await Promise.all([
          getPatient(patientId),
          getHistory(patientId)
        ]);
        setPatient(patientRes.data);
        setHistory(historyRes.data);
      } catch (err) {
        setError(err.message || 'Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [patientId, navigate]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="w-12 h-12 border-4 border-primary/20 border-t-primary rounded-full animate-spin"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8 max-w-container-max mx-auto">
        <div className="bg-error-container text-on-error-container p-6 rounded-xl border border-error/20 text-center">
          <span className="material-symbols-outlined text-4xl mb-4">error</span>
          <h2 className="text-xl font-bold mb-2">Something went wrong</h2>
          <p className="mb-6">{error}</p>
          <button
            onClick={() => window.location.reload()}
            className="px-6 py-2 bg-error text-on-error rounded-lg hover:opacity-90"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <main className="w-full max-w-container-max mx-auto px-6 py-8 md:py-12 flex flex-col gap-8">
      {/* Welcome Header & Quick Actions */}
      <section className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-4">
        <div>
          <h1 className="font-headline-lg text-headline-lg text-on-surface mb-2">Welcome back, {patient?.name?.split(' ')[0]}</h1>
          <p className="font-body-lg text-body-lg text-on-surface-variant">Here is your clinical overview for today.</p>
        </div>
        <div className="flex flex-wrap items-center gap-4">
          <button 
            onClick={() => navigate('/symptoms')}
            className="bg-secondary text-on-secondary font-label-sm text-label-sm px-6 py-3 rounded-DEFAULT flex items-center gap-2 hover:opacity-90 transition-opacity shadow-sm"
          >
            <span className="material-symbols-outlined text-[18px]">add</span>
            Start New Consultation
          </button>
          <button 
            onClick={() => navigate('/history')}
            className="bg-transparent border-2 border-secondary text-secondary font-label-sm text-label-sm px-6 py-2.5 rounded-DEFAULT flex items-center gap-2 hover:bg-secondary-fixed transition-colors"
          >
            <span className="material-symbols-outlined text-[18px]">history</span>
            View History
          </button>
        </div>
      </section>

      {/* Bento Grid Layout */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
        {/* Health Snapshot Card */}
        <section className="col-span-1 md:col-span-4 bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm flex flex-col h-full">
          <div className="flex items-center gap-3 mb-6 pb-4 border-b border-surface-variant">
            <div className="w-10 h-10 rounded-full bg-primary-container flex items-center justify-center text-on-secondary-container">
              <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>monitor_heart</span>
            </div>
            <h2 className="font-headline-md text-headline-md text-on-surface">Health Snapshot</h2>
          </div>
          <div className="flex flex-col gap-6 flex-1">
            <div className="flex flex-col gap-1">
              <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Patient Profile</span>
              <div className="flex items-center gap-2">
                <span className="material-symbols-outlined text-outline text-[18px]">person</span>
                <span className="font-body-md text-body-md text-on-surface font-semibold">{patient?.name} ({patient?.age}y)</span>
              </div>
            </div>
            <div className="flex flex-col gap-1">
              <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Blood Type</span>
              <div className="flex items-center gap-2">
                <span className="material-symbols-outlined text-outline text-[18px]">bloodtype</span>
                <span className="font-body-md text-body-md text-on-surface font-semibold">{patient?.blood_type || 'Not specified'}</span>
              </div>
            </div>
            <div className="flex flex-col gap-1">
              <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Known Allergies</span>
              <div className="flex items-center gap-2">
                <span className="material-symbols-outlined text-outline text-[18px]">warning</span>
                <span className="font-body-md text-body-md text-on-surface font-semibold truncate">{patient?.allergies || 'None reported'}</span>
              </div>
            </div>
            <div className="mt-auto pt-6 border-t border-surface-variant flex flex-col gap-1">
              <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Recent Activity</span>
              <div className="flex items-center justify-between bg-surface-container p-3 rounded-lg border border-surface-variant">
                <span className="font-body-md text-body-md text-on-surface font-semibold">
                  {history.length > 0 ? `Last visit: ${new Date(history[0].created_at).toLocaleDateString()}` : 'No visits yet'}
                </span>
                <span className="material-symbols-outlined text-secondary">arrow_forward</span>
              </div>
            </div>
          </div>
        </section>

        {/* Recent Activity Widget */}
        <section className="col-span-1 md:col-span-8 bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm flex flex-col h-full">
          <div className="flex items-center justify-between mb-6 pb-4 border-b border-surface-variant">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-surface-container-high flex items-center justify-center text-primary">
                <span className="material-symbols-outlined">history</span>
              </div>
              <h2 className="font-headline-md text-headline-md text-on-surface">Recent Consultations</h2>
            </div>
            <button onClick={() => navigate('/history')} className="font-label-sm text-label-sm text-secondary hover:underline flex items-center gap-1">
              View All <span className="material-symbols-outlined text-[16px]">chevron_right</span>
            </button>
          </div>

          <div className="flex flex-col gap-4">
            {history.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-on-surface-variant">No consultation history found.</p>
              </div>
            ) : (
              history.slice(0, 3).map((visit) => (
                <div key={visit.id} className="flex flex-col md:flex-row md:items-center justify-between p-4 rounded-lg border border-outline-variant hover:bg-surface-container-low transition-colors gap-4">
                  <div className="flex items-start gap-4">
                    <div className="mt-1">
                      <span className="material-symbols-outlined text-primary text-[24px]">assignment_late</span>
                    </div>
                    <div className="flex flex-col">
                      <span className="font-label-sm text-label-sm text-on-surface-variant mb-1">
                        {new Date(visit.created_at).toLocaleDateString()} • AI Diagnosis
                      </span>
                      <span className="font-headline-md text-headline-md text-on-surface text-[20px] leading-tight">
                        {visit.diagnosis_title || 'General Assessment'}
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center self-start md:self-center">
                    <span className="bg-tertiary-container text-on-tertiary-container font-label-sm text-label-sm px-3 py-1 rounded-full whitespace-nowrap">
                      Completed
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>
      </div>
    </main>
  );
};

export default Dashboard;
