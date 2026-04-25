import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { getPatients } from '../services/api';
import PatientCard from '../components/PatientCard';
import './Login.css';

const Login = () => {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchPatients = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await getPatients();
        setPatients(response.data);
      } catch (err) {
        setError(err.message || 'Failed to load patients');
      } finally {
        setLoading(false);
      }
    };

    fetchPatients();
  }, []);

  const handlePatientSelect = (patientId) => {
    localStorage.setItem('patientId', patientId.toString());
    navigate('/symptoms');
  };

  if (loading) {
    return (
      <div className="login-container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading patients...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="login-container">
        <div className="error-state">
          <h2>Error</h2>
          <p className="error-message">{error}</p>
          <button onClick={() => window.location.reload()} className="retry-button">
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="login-container">
      <div className="login-header">
        <h1>Select Your Profile</h1>
        <p>Choose your patient profile to continue</p>
      </div>

      {patients.length === 0 ? (
        <div className="empty-state">
          <p>No patients registered yet.</p>
          <Link to="/register" className="register-link">
            Register as a new patient
          </Link>
        </div>
      ) : (
        <>
          <div className="patients-grid">
            {patients.map((patient) => (
              <PatientCard
                key={patient.id}
                patient={patient}
                onSelect={handlePatientSelect}
              />
            ))}
          </div>
          <div className="register-prompt">
            <p>New patient?</p>
            <Link to="/register" className="register-link">
              Register here
            </Link>
          </div>
        </>
      )}
    </div>
  );
};

export default Login;
