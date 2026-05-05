import axios from 'axios';

// Create axios instance configured for backend API
const apiClient = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 150000, // 150 seconds to accommodate AI processing time
});

// Request interceptor for error handling
apiClient.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      const status = error.response.status;
      const detail = error.response.data?.detail || 'An error occurred';
      
      switch (status) {
        case 404:
          error.message = 'Resource not found';
          break;
        case 422:
          error.message = detail; // Use specific validation error
          break;
        case 500:
          error.message = 'Server error occurred';
          break;
        case 503:
          error.message = 'Service temporarily unavailable';
          break;
        case 504:
          error.message = 'Request timed out';
          break;
        default:
          error.message = detail;
      }
    } else if (error.request) {
      // Request made but no response received
      error.message = 'Unable to connect to server';
    } else if (error.code === 'ECONNABORTED') {
      // Request timeout
      error.message = 'Request timed out';
    } else {
      // Something else happened
      error.message = 'An unexpected error occurred';
    }
    
    return Promise.reject(error);
  }
);

// API functions

/**
 * Create a new patient
 * @param {Object} data - Patient data (name, email, password, age, gender, blood_type, allergies, chronic_conditions)
 * @returns {Promise} Response with created patient data
 */
export const createPatient = (data) => {
  return apiClient.post('/patients', data);
};

/**
 * Login a patient
 * @param {Object} data - Login data (email, password)
 * @returns {Promise} Response with patient data
 */
export const login = (data) => {
  return apiClient.post('/patients/login', data);
};

/**
 * Get list of all patients
 * @returns {Promise} Response with array of patients
 */
export const getPatients = () => {
  return apiClient.get('/patients');
};

/**
 * Get a specific patient by ID
 * @param {number} id - Patient ID
 * @returns {Promise} Response with patient data
 */
export const getPatient = (id) => {
  return apiClient.get(`/patients/${id}`);
};

/**
 * Get patient's visit history
 * @param {number} id - Patient ID
 * @returns {Promise} Response with array of visits
 */
export const getHistory = (id) => {
  return apiClient.get(`/patients/${id}/history`);
};

/**
 * Submit chat messages for diagnosis or clarification
 * @param {Object} data - Diagnosis request (patient_id, messages)
 * @returns {Promise} Response with diagnosis data or clarification question
 */
export const submitDiagnosis = (data) => {
  return apiClient.post('/diagnose', data);
};

/**
 * Get a specific visit by ID
 * @param {number} id - Visit ID
 * @returns {Promise} Response with visit data
 */
export const getVisit = (id) => {
  return apiClient.get(`/diagnose/${id}`);
};

export default {
  createPatient,
  login,
  getPatients,
  getPatient,
  getHistory,
  submitDiagnosis,
  getVisit,
};
