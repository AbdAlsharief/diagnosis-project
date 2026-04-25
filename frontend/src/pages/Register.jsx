import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { createPatient } from '../services/api';
import './Register.css';

const BLOOD_TYPES = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];

const Register = () => {
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    gender: '',
    blood_type: '',
    allergies: '',
    chronic_conditions: '',
  });
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [apiError, setApiError] = useState(null);
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Clear error for this field when user starts typing
    if (errors[name]) {
      setErrors((prev) => ({
        ...prev,
        [name]: null,
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.name || formData.name.trim() === '') {
      newErrors.name = 'Name is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError(null);

    if (!validateForm()) {
      return;
    }

    try {
      setSubmitting(true);
      
      // Convert age to number if provided, otherwise send as null
      const patientData = {
        ...formData,
        age: formData.age ? parseInt(formData.age, 10) : null,
      };

      await createPatient(patientData);
      navigate('/');
    } catch (err) {
      setApiError(err.message || 'Failed to register patient');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="register-container">
      <div className="register-header">
        <h1>Register New Patient</h1>
        <p>Enter your medical information to create a profile</p>
      </div>

      <form onSubmit={handleSubmit} className="register-form">
        {apiError && (
          <div className="api-error">
            {apiError}
          </div>
        )}

        <div className="form-group">
          <label htmlFor="name" className="form-label">
            Name <span className="required">*</span>
          </label>
          <input
            type="text"
            id="name"
            name="name"
            value={formData.name}
            onChange={handleChange}
            className={`form-input ${errors.name ? 'input-error' : ''}`}
            placeholder="Enter your full name"
          />
          {errors.name && <span className="error-text">{errors.name}</span>}
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="age" className="form-label">
              Age
            </label>
            <input
              type="number"
              id="age"
              name="age"
              value={formData.age}
              onChange={handleChange}
              className="form-input"
              placeholder="Enter your age"
              min="0"
              max="150"
            />
          </div>

          <div className="form-group">
            <label htmlFor="gender" className="form-label">
              Gender
            </label>
            <input
              type="text"
              id="gender"
              name="gender"
              value={formData.gender}
              onChange={handleChange}
              className="form-input"
              placeholder="Enter your gender"
            />
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="blood_type" className="form-label">
            Blood Type
          </label>
          <select
            id="blood_type"
            name="blood_type"
            value={formData.blood_type}
            onChange={handleChange}
            className="form-select"
          >
            <option value="">Select blood type</option>
            {BLOOD_TYPES.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="allergies" className="form-label">
            Allergies
          </label>
          <textarea
            id="allergies"
            name="allergies"
            value={formData.allergies}
            onChange={handleChange}
            className="form-textarea"
            placeholder="List any allergies (e.g., penicillin, peanuts)"
            rows="3"
          />
        </div>

        <div className="form-group">
          <label htmlFor="chronic_conditions" className="form-label">
            Chronic Conditions
          </label>
          <textarea
            id="chronic_conditions"
            name="chronic_conditions"
            value={formData.chronic_conditions}
            onChange={handleChange}
            className="form-textarea"
            placeholder="List any chronic conditions (e.g., diabetes, hypertension)"
            rows="3"
          />
        </div>

        <div className="form-actions">
          <button
            type="submit"
            className="submit-button"
            disabled={submitting}
          >
            {submitting ? 'Registering...' : 'Register'}
          </button>
          <Link to="/" className="cancel-link">
            Cancel
          </Link>
        </div>
      </form>
    </div>
  );
};

export default Register;
