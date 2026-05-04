import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getPatient } from '../services/api';

const Profile = () => {
  const [patient, setPatient] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const patientId = localStorage.getItem('patientId');

  useEffect(() => {
    if (!patientId) { navigate('/'); return; }
    const fetchPatient = async () => {
      try {
        const res = await getPatient(patientId);
        setPatient(res.data);
      } catch { /* ignore */ }
      finally { setLoading(false); }
    };
    fetchPatient();
  }, [patientId, navigate]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="w-12 h-12 border-4 border-primary/20 border-t-primary rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <main className="flex-grow w-full max-w-container-max mx-auto px-gutter py-xl">
      {/* Profile Header Area */}
      <section className="mb-xl">
        <h1 className="font-headline-lg text-headline-lg text-on-background mb-lg">User Profile</h1>
        <div className="bg-surface-container-lowest rounded-xl p-lg shadow-[0px_4px_20px_rgba(26,35,126,0.05)] border border-outline-variant/30 flex flex-col md:flex-row items-center gap-lg">
          <div className="relative">
            <div className="w-32 h-32 rounded-full overflow-hidden border-4 border-surface bg-primary-container flex items-center justify-center">
              <span className="material-symbols-outlined text-6xl text-on-primary-container" style={{ fontVariationSettings: "'FILL' 1" }}>person</span>
            </div>
            <button className="absolute bottom-0 right-0 bg-primary text-on-primary rounded-full p-2 hover:bg-on-primary-fixed transition-colors shadow-sm flex items-center justify-center">
              <span className="material-symbols-outlined text-sm" style={{ fontVariationSettings: "'FILL' 0" }}>edit</span>
            </button>
          </div>
          <div className="text-center md:text-left flex-grow">
            <h2 className="font-headline-md text-headline-md text-on-background">{patient?.name || 'Patient'}</h2>
            <p className="font-body-md text-body-md text-on-surface-variant mt-1 flex items-center justify-center md:justify-start gap-2">
              <span className="material-symbols-outlined text-[18px]">verified_user</span>
              Verified Patient
            </p>
            <p className="font-label-sm text-label-sm text-on-surface-variant mt-2 bg-surface-container-high inline-block px-3 py-1 rounded-full">
              Member since {patient?.created_at ? new Date(patient.created_at).toLocaleDateString('en-US', { month: 'long', year: 'numeric' }) : 'N/A'}
            </p>
          </div>
          <div className="w-full md:w-auto flex flex-col gap-3">
            <button className="bg-primary text-on-primary font-label-sm text-label-sm py-2 px-6 rounded-lg hover:bg-on-primary-fixed transition-colors w-full md:w-auto">
              Edit Profile
            </button>
          </div>
        </div>
      </section>

      {/* Bento Grid Layout for Profile Sections */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-gutter">
        {/* Left Column: Personal & Emergency */}
        <div className="md:col-span-7 flex flex-col gap-gutter">
          {/* Personal Information */}
          <section className="bg-surface-container-lowest rounded-xl p-lg shadow-[0px_4px_20px_rgba(26,35,126,0.05)] border border-outline-variant/30 h-full">
            <div className="flex items-center gap-3 mb-6 pb-4 border-b border-surface-variant">
              <div className="bg-primary-container text-on-secondary-container p-2 rounded-lg flex items-center justify-center">
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>person</span>
              </div>
              <h3 className="font-headline-md text-body-lg text-on-background">Personal Information</h3>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div>
                <label className="block font-label-sm text-label-sm text-on-surface-variant mb-2">Full Name</label>
                <p className="font-body-md text-body-md text-on-background py-2 px-3 bg-surface-container/50 rounded-lg border border-transparent">{patient?.name || 'N/A'}</p>
              </div>
              <div>
                <label className="block font-label-sm text-label-sm text-on-surface-variant mb-2">Age</label>
                <p className="font-body-md text-body-md text-on-background py-2 px-3 bg-surface-container/50 rounded-lg border border-transparent">{patient?.age ? `${patient.age} years` : 'Not specified'}</p>
              </div>
              <div>
                <label className="block font-label-sm text-label-sm text-on-surface-variant mb-2">Email Address</label>
                <p className="font-body-md text-body-md text-on-background py-2 px-3 bg-surface-container/50 rounded-lg border border-transparent">{patient?.email || 'N/A'}</p>
              </div>
              <div>
                <label className="block font-label-sm text-label-sm text-on-surface-variant mb-2">Gender</label>
                <p className="font-body-md text-body-md text-on-background py-2 px-3 bg-surface-container/50 rounded-lg border border-transparent capitalize">{patient?.gender || 'Not specified'}</p>
              </div>
              <div className="sm:col-span-2">
                <label className="block font-label-sm text-label-sm text-on-surface-variant mb-2">Blood Type</label>
                <p className="font-body-md text-body-md text-on-background py-2 px-3 bg-surface-container/50 rounded-lg border border-transparent">{patient?.blood_type || 'Not specified'}</p>
              </div>
            </div>
          </section>

          {/* Medical Information */}
          <section className="bg-surface-container-lowest rounded-xl p-lg shadow-[0px_4px_20px_rgba(26,35,126,0.05)] border border-outline-variant/30 border-l-4 border-l-error">
            <div className="flex items-center gap-3 mb-6 pb-4 border-b border-surface-variant">
              <div className="bg-error-container text-on-error-container p-2 rounded-lg flex items-center justify-center">
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>emergency</span>
              </div>
              <h3 className="font-headline-md text-body-lg text-on-background">Medical Information</h3>
            </div>
            <div className="flex flex-col gap-6">
              <div className="bg-surface-container-low p-4 rounded-lg">
                <p className="font-label-sm text-label-sm text-on-surface-variant mb-2">Known Allergies</p>
                <p className="font-body-md text-body-md text-on-background">{patient?.allergies || 'None reported'}</p>
              </div>
              <div className="bg-surface-container-low p-4 rounded-lg">
                <p className="font-label-sm text-label-sm text-on-surface-variant mb-2">Chronic Conditions</p>
                <p className="font-body-md text-body-md text-on-background">{patient?.chronic_conditions || 'None reported'}</p>
              </div>
            </div>
          </section>
        </div>

        {/* Right Column: Security & Preferences */}
        <div className="md:col-span-5 flex flex-col gap-gutter">
          {/* Account Security */}
          <section className="bg-surface-container-lowest rounded-xl p-lg shadow-[0px_4px_20px_rgba(26,35,126,0.05)] border border-outline-variant/30">
            <div className="flex items-center gap-3 mb-6 pb-4 border-b border-surface-variant">
              <div className="bg-primary-container text-on-secondary-container p-2 rounded-lg flex items-center justify-center">
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>shield_lock</span>
              </div>
              <h3 className="font-headline-md text-body-lg text-on-background">Account Security</h3>
            </div>
            <div className="flex flex-col gap-4">
              <div className="flex justify-between items-center py-2">
                <div>
                  <p className="font-body-md text-body-md font-semibold text-on-background">Password</p>
                  <p className="font-label-sm text-label-sm text-on-surface-variant mt-1">Manage your password</p>
                </div>
                <button className="bg-transparent border-2 border-primary font-label-sm text-label-sm py-1.5 px-4 rounded-lg text-primary hover:bg-primary-container transition-colors">
                  Change
                </button>
              </div>
              <div className="h-px bg-surface-variant w-full"></div>
              <div className="flex justify-between items-center py-2">
                <div>
                  <p className="font-body-md text-body-md font-semibold text-on-background">Active Sessions</p>
                  <p className="font-label-sm text-label-sm text-on-surface-variant mt-1">1 device currently logged in</p>
                </div>
                <span className="text-secondary font-label-sm text-label-sm">Current</span>
              </div>
              <div className="h-px bg-surface-variant w-full"></div>
              <button
                onClick={() => {
                  localStorage.removeItem('patientId');
                  localStorage.removeItem('patientName');
                  navigate('/');
                }}
                className="w-full mt-2 py-2.5 px-4 bg-transparent border-2 border-error text-error font-label-sm text-label-sm rounded-lg hover:bg-error-container transition-colors flex items-center justify-center gap-2"
              >
                <span className="material-symbols-outlined text-[18px]">logout</span>
                Sign Out
              </button>
            </div>
          </section>

          {/* Health Preferences */}
          <section className="bg-surface-container-lowest rounded-xl p-lg shadow-[0px_4px_20px_rgba(26,35,126,0.05)] border border-outline-variant/30 flex-grow">
            <div className="flex items-center gap-3 mb-6 pb-4 border-b border-surface-variant">
              <div className="bg-primary-container text-on-secondary-container p-2 rounded-lg flex items-center justify-center">
                <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>tune</span>
              </div>
              <h3 className="font-headline-md text-body-lg text-on-background">Health Preferences</h3>
            </div>
            <div className="flex flex-col gap-6">
              <div>
                <label className="block font-label-sm text-label-sm text-on-surface-variant mb-2">Preferred Communication Language</label>
                <select className="w-full bg-surface-container-low border border-outline-variant text-on-background font-body-md text-body-md rounded-lg p-3 focus:ring-2 focus:ring-primary focus:border-primary outline-none">
                  <option value="en">English (US)</option>
                  <option value="ar">العربية</option>
                </select>
              </div>
              <div>
                <p className="block font-label-sm text-label-sm text-on-surface-variant mb-3">AI Diagnostic Alerts</p>
                <div className="flex flex-col gap-3">
                  <label className="flex items-center gap-3 cursor-pointer">
                    <input defaultChecked className="w-5 h-5 rounded-sm border-outline-variant text-primary focus:ring-primary" type="checkbox" />
                    <span className="font-body-md text-body-md text-on-background">Urgent finding notifications</span>
                  </label>
                  <label className="flex items-center gap-3 cursor-pointer">
                    <input defaultChecked className="w-5 h-5 rounded-sm border-outline-variant text-primary focus:ring-primary" type="checkbox" />
                    <span className="font-body-md text-body-md text-on-background">Weekly health summary emails</span>
                  </label>
                  <label className="flex items-center gap-3 cursor-pointer">
                    <input className="w-5 h-5 rounded-sm border-outline-variant text-primary focus:ring-primary" type="checkbox" />
                    <span className="font-body-md text-body-md text-on-background">Push notifications for new results</span>
                  </label>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
    </main>
  );
};

export default Profile;
