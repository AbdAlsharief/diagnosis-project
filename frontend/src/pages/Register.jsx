import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { createPatient } from '../services/api';

const BLOOD_TYPES = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];

const Register = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    age: '',
    gender: '',
    blood_type: '',
    allergies: '',
    chronic_conditions: '',
  });
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [apiError, setApiError] = useState(null);
  const [agreedToTerms, setAgreedToTerms] = useState(false);
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: null }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    if (!formData.name || formData.name.trim() === '') newErrors.name = 'Name is required';
    if (!formData.email || formData.email.trim() === '') newErrors.email = 'Email is required';
    else if (!/\S+@\S+\.\S+/.test(formData.email)) newErrors.email = 'Please enter a valid email address';
    if (!formData.password || formData.password.length < 6) newErrors.password = 'Password must be at least 6 characters';
    if (formData.password !== formData.confirmPassword) newErrors.confirmPassword = 'Passwords do not match';
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError(null);
    if (!validateForm()) return;

    try {
      setSubmitting(true);
      const patientData = {
        name: formData.name,
        email: formData.email,
        password: formData.password,
        age: formData.age ? parseInt(formData.age, 10) : null,
        gender: formData.gender || null,
        blood_type: formData.blood_type || null,
        allergies: formData.allergies,
        chronic_conditions: formData.chronic_conditions,
      };
      const response = await createPatient(patientData);
      const patient = response.data;
      localStorage.setItem('patientId', patient.id.toString());
      localStorage.setItem('patientName', patient.name);
      navigate('/dashboard');
    } catch (err) {
      setApiError(err.response?.data?.detail || err.message || 'Failed to register');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="bg-background text-on-background antialiased min-h-screen flex flex-col justify-center items-center p-md">
      <main className="w-full max-w-md bg-surface-container-lowest rounded-xl shadow-[0px_4px_20px_rgba(26,35,126,0.05)] border border-outline-variant p-xl flex flex-col gap-lg">
        {/* Header */}
        <div className="text-center flex flex-col items-center gap-sm">
          <span aria-hidden="true" className="material-symbols-outlined text-[48px] text-primary" style={{ fontVariationSettings: "'FILL' 1" }}>medical_services</span>
          <h1 className="font-headline-lg text-headline-lg text-on-surface">MedAlign AI</h1>
          <p className="font-body-md text-body-md text-on-surface-variant">Create your account to access clinical precision.</p>
        </div>

        {apiError && (
          <div className="bg-error-container border border-error/20 rounded-lg p-3 flex items-center gap-2">
            <span className="material-symbols-outlined text-on-error-container text-[18px]">error</span>
            <span className="font-body-md text-body-md text-on-error-container">{apiError}</span>
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit} className="flex flex-col gap-md">
          {/* Full Name */}
          <div className="flex flex-col gap-xs">
            <label className="font-label-sm text-label-sm text-on-surface" htmlFor="fullName">Full Name</label>
            <div className="relative">
              <span aria-hidden="true" className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-outline" style={{ fontVariationSettings: "'FILL' 1" }}>person</span>
              <input
                className={`w-full pl-10 pr-4 py-3 rounded-lg border ${errors.name ? 'border-error' : 'border-outline-variant'} bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors`}
                id="fullName" name="name" placeholder="Dr. Jane Doe" required type="text"
                value={formData.name} onChange={handleChange}
              />
            </div>
            {errors.name && <span className="text-error text-sm">{errors.name}</span>}
          </div>

          {/* Email */}
          <div className="flex flex-col gap-xs">
            <label className="font-label-sm text-label-sm text-on-surface" htmlFor="email">Email Address</label>
            <div className="relative">
              <span aria-hidden="true" className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-outline" style={{ fontVariationSettings: "'FILL' 1" }}>mail</span>
              <input
                className={`w-full pl-10 pr-4 py-3 rounded-lg border ${errors.email ? 'border-error' : 'border-outline-variant'} bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors`}
                id="email" name="email" placeholder="jane.doe@clinic.com" required type="email"
                value={formData.email} onChange={handleChange}
              />
            </div>
            {errors.email && <span className="text-error text-sm">{errors.email}</span>}
          </div>

          {/* Password */}
          <div className="flex flex-col gap-xs">
            <label className="font-label-sm text-label-sm text-on-surface" htmlFor="password">Password</label>
            <div className="relative">
              <span aria-hidden="true" className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-outline" style={{ fontVariationSettings: "'FILL' 1" }}>lock</span>
              <input
                className={`w-full pl-10 pr-4 py-3 rounded-lg border ${errors.password ? 'border-error' : 'border-outline-variant'} bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors`}
                id="password" name="password" placeholder="••••••••" required type="password"
                value={formData.password} onChange={handleChange}
              />
            </div>
            {errors.password && <span className="text-error text-sm">{errors.password}</span>}
          </div>

          {/* Confirm Password */}
          <div className="flex flex-col gap-xs">
            <label className="font-label-sm text-label-sm text-on-surface" htmlFor="confirmPassword">Confirm Password</label>
            <div className="relative">
              <span aria-hidden="true" className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-outline" style={{ fontVariationSettings: "'FILL' 1" }}>lock_reset</span>
              <input
                className={`w-full pl-10 pr-4 py-3 rounded-lg border ${errors.confirmPassword ? 'border-error' : 'border-outline-variant'} bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors`}
                id="confirmPassword" name="confirmPassword" placeholder="••••••••" required type="password"
                value={formData.confirmPassword} onChange={handleChange}
              />
            </div>
            {errors.confirmPassword && <span className="text-error text-sm">{errors.confirmPassword}</span>}
          </div>

          {/* Divider - Medical Profile (Optional) */}
          <div className="flex items-center gap-3 mt-sm">
            <div className="flex-1 h-px bg-surface-container-high"></div>
            <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider text-[11px]">Medical Profile (Optional)</span>
            <div className="flex-1 h-px bg-surface-container-high"></div>
          </div>

          {/* Age & Gender */}
          <div className="grid grid-cols-2 gap-md">
            <div className="flex flex-col gap-xs">
              <label className="font-label-sm text-label-sm text-on-surface" htmlFor="age">Age</label>
              <input
                className="w-full px-4 py-3 rounded-lg border border-outline-variant bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors"
                id="age" name="age" placeholder="Age" type="number" min="0" max="150"
                value={formData.age} onChange={handleChange}
              />
            </div>
            <div className="flex flex-col gap-xs">
              <label className="font-label-sm text-label-sm text-on-surface" htmlFor="gender">Gender</label>
              <select
                className="w-full px-4 py-3 rounded-lg border border-outline-variant bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors"
                id="gender" name="gender" value={formData.gender} onChange={handleChange}
              >
                <option value="">Select</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
              </select>
            </div>
          </div>

          {/* Blood Type */}
          <div className="flex flex-col gap-xs">
            <label className="font-label-sm text-label-sm text-on-surface" htmlFor="blood_type">Blood Type</label>
            <select
              className="w-full px-4 py-3 rounded-lg border border-outline-variant bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors"
              id="blood_type" name="blood_type" value={formData.blood_type} onChange={handleChange}
            >
              <option value="">Select blood type</option>
              {BLOOD_TYPES.map((type) => (
                <option key={type} value={type}>{type}</option>
              ))}
            </select>
          </div>

          {/* Allergies */}
          <div className="flex flex-col gap-xs">
            <label className="font-label-sm text-label-sm text-on-surface" htmlFor="allergies">Allergies</label>
            <textarea
              className="w-full px-4 py-3 rounded-lg border border-outline-variant bg-surface-container-lowest text-on-surface font-body-md text-body-md focus:border-on-surface focus:ring-1 focus:ring-on-surface outline-none transition-colors resize-none"
              id="allergies" name="allergies" placeholder="List any allergies" rows="2"
              value={formData.allergies} onChange={handleChange}
            />
          </div>

          {/* Terms Checkbox */}
          <div className="flex items-center gap-sm mt-sm">
            <input
              className="w-5 h-5 rounded-sm border-outline-variant text-on-surface focus:ring-on-surface focus:ring-offset-background bg-surface-container-lowest cursor-pointer"
              id="terms" name="terms" type="checkbox"
              checked={agreedToTerms} onChange={(e) => setAgreedToTerms(e.target.checked)}
            />
            <label className="font-body-md text-body-md text-on-surface-variant cursor-pointer text-sm" htmlFor="terms">
              I agree to the <span className="text-primary font-semibold">Terms of Service</span> and <span className="text-primary font-semibold">Privacy Policy</span>
            </label>
          </div>

          {/* Submit */}
          <button
            className="w-full mt-md py-3 px-6 bg-on-surface text-surface-container-lowest rounded-lg font-label-sm text-label-sm hover:bg-primary transition-colors flex items-center justify-center gap-sm disabled:opacity-50"
            type="submit"
            disabled={submitting}
          >
            {submitting ? (
              <>
                <div className="w-4 h-4 border-2 border-surface-container-lowest/30 border-t-surface-container-lowest rounded-full animate-spin"></div>
                Creating Account...
              </>
            ) : (
              <>
                Create Account
                <span aria-hidden="true" className="material-symbols-outlined text-sm">arrow_forward</span>
              </>
            )}
          </button>
        </form>

        {/* Sign In Link */}
        <div className="text-center pt-md border-t border-surface-container-high">
          <p className="font-body-md text-body-md text-on-surface-variant">
            Already have an account? <Link className="text-primary font-semibold hover:underline" to="/">Sign In</Link>
          </p>
        </div>
      </main>
    </div>
  );
};

export default Register;
