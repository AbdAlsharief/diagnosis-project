import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { submitDiagnosis } from '../services/api';
import './Symptoms.css';

const Symptoms = () => {
  const [symptoms, setSymptoms] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();

    // Validate symptoms are non-empty
    if (!symptoms.trim()) {
      setError('Please describe your symptoms before submitting.');
      return;
    }

    // Get patient ID from localStorage
    const patientId = localStorage.getItem('patientId');
    if (!patientId) {
      setError('Patient not authenticated. Please log in again.');
      navigate('/');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      // Call API to submit diagnosis
      const response = await submitDiagnosis({
        patient_id: parseInt(patientId),
        symptoms: symptoms.trim(),
      });

      // Navigate to result page with diagnosis data
      navigate('/result', { state: { diagnosis: response.data } });
    } catch (err) {
      setError(err.message || 'Failed to process diagnosis. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="symptoms-container">
      <div className="symptoms-header">
        <h1>Describe Your Symptoms</h1>
        <p>Please provide a detailed description of what you're experiencing</p>
      </div>

      <form onSubmit={handleSubmit} className="symptoms-form">
        <div className="form-group">
          <label htmlFor="symptoms">Symptoms</label>
          <textarea
            id="symptoms"
            value={symptoms}
            onChange={(e) => setSymptoms(e.target.value)}
            placeholder="Describe your symptoms in detail... (e.g., I've been experiencing a persistent headache for 3 days, along with sensitivity to light and nausea)"
            rows={8}
            disabled={loading}
            className={error && !symptoms.trim() ? 'input-error' : ''}
          />
          {error && !symptoms.trim() && (
            <span className="error-text">{error}</span>
          )}
        </div>

        {error && symptoms.trim() && (
          <div className="error-message">
            <p>{error}</p>
          </div>
        )}

        {loading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <div className="loading-text">
              <p className="loading-title">Processing Your Symptoms...</p>
              <p className="loading-subtitle">
                Our AI is analyzing your symptoms and medical history. This typically takes 20-30 seconds.
              </p>
            </div>
          </div>
        ) : (
          <button type="submit" className="submit-button">
            Get Diagnosis
          </button>
        )}
      </form>

      <div className="symptoms-tips">
        <h3>Tips for describing your symptoms:</h3>
        <ul>
          <li>Include when symptoms started</li>
          <li>Describe the severity and frequency</li>
          <li>Mention any factors that make it better or worse</li>
          <li>Note any other related symptoms</li>
        </ul>
      </div>
    </div>
  );
};

export default Symptoms;
