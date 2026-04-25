import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import Login from './pages/Login';
import Register from './pages/Register';
import Symptoms from './pages/Symptoms';
import Result from './pages/Result';
import History from './pages/History';
import ProtectedRoute from './components/ProtectedRoute';
import * as api from './services/api';

// Mock the API module
vi.mock('./services/api', () => ({
  getPatients: vi.fn(),
  createPatient: vi.fn(),
  getHistory: vi.fn(),
}));

describe('App Routing', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
    // Mock successful API response for getPatients
    api.getPatients.mockResolvedValue({ data: [] });
  });

  it('renders Login page at root path', async () => {
    render(
      <MemoryRouter initialEntries={['/']}>
        <Routes>
          <Route path="/" element={<Login />} />
        </Routes>
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText('Select Your Profile')).toBeDefined();
    });
  });

  it('renders Register page at /register', () => {
    render(
      <MemoryRouter initialEntries={['/register']}>
        <Routes>
          <Route path="/register" element={<Register />} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText('Register New Patient')).toBeDefined();
  });

  it('renders Result page at /result', () => {
    render(
      <MemoryRouter initialEntries={['/result']}>
        <Routes>
          <Route path="/result" element={<Result />} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText('No Diagnosis Data')).toBeDefined();
  });

  it('renders History page at /history', async () => {
    // Mock getHistory to return empty array
    api.getHistory.mockResolvedValue({ data: [] });
    localStorage.setItem('patientId', '123');
    
    render(
      <MemoryRouter initialEntries={['/history']}>
        <Routes>
          <Route path="/" element={<Login />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </MemoryRouter>
    );
    
    await waitFor(() => {
      expect(screen.getByText('Visit History')).toBeDefined();
    });
  });

  it('redirects to Login when accessing /symptoms without patientId', async () => {
    render(
      <MemoryRouter initialEntries={['/symptoms']}>
        <Routes>
          <Route path="/" element={<Login />} />
          <Route 
            path="/symptoms" 
            element={
              <ProtectedRoute>
                <Symptoms />
              </ProtectedRoute>
            } 
          />
        </Routes>
      </MemoryRouter>
    );
    // Should redirect to login page
    await waitFor(() => {
      expect(screen.getByText('Select Your Profile')).toBeDefined();
    });
  });

  it('renders Symptoms page when patientId exists in localStorage', () => {
    localStorage.setItem('patientId', '123');
    render(
      <MemoryRouter initialEntries={['/symptoms']}>
        <Routes>
          <Route 
            path="/symptoms" 
            element={
              <ProtectedRoute>
                <Symptoms />
              </ProtectedRoute>
            } 
          />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText('Describe Your Symptoms')).toBeDefined();
  });
});
