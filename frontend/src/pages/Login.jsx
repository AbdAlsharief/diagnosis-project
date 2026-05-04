import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { login } from '../services/api';

const Login = () => {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (error) setError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (!formData.email || !formData.password) {
      setError('Please enter both email and password');
      return;
    }

    try {
      setLoading(true);
      const response = await login(formData);
      const patient = response.data;
      localStorage.setItem('patientId', patient.id.toString());
      localStorage.setItem('patientName', patient.name);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Invalid email or password');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-surface text-on-surface antialiased min-h-screen relative flex items-center justify-center p-4 md:p-8 overflow-hidden">
      {/* Background Decoration Gradients */}
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] rounded-full bg-primary-container blur-[120px] opacity-60 z-0"></div>
      <div className="absolute bottom-[-20%] right-[-10%] w-[60%] h-[60%] rounded-full bg-surface-container-high blur-[100px] opacity-70 z-0"></div>

      {/* Main Login Card Container */}
      <main className="w-full max-w-[460px] bg-surface-container-lowest rounded-xl shadow-[0_8px_32px_rgba(7,30,39,0.06)] border border-outline-variant/30 relative z-10 overflow-hidden backdrop-blur-sm">
        {/* Top Accent Bar */}
        <div className="h-2 w-full bg-primary"></div>
        <div className="p-8 md:p-10">
          {/* Brand Header */}
          <div className="flex flex-col items-center mb-10 text-center">
            <div className="w-16 h-16 bg-primary-container rounded-full flex items-center justify-center mb-md text-primary">
              <span className="material-symbols-outlined text-[32px]" style={{ fontVariationSettings: "'FILL' 1" }}>
                health_metrics
              </span>
            </div>
            <h1 className="font-headline-lg text-headline-lg text-on-surface tracking-tight mb-unit">MedAlign AI</h1>
            <p className="font-body-md text-body-md text-on-surface-variant">Secure Patient Portal Access</p>
          </div>

          {/* Login Form */}
          <form onSubmit={handleSubmit} className="space-y-6">
            {error && (
              <div className="bg-error-container border border-error/20 rounded-lg p-3 flex items-center gap-2">
                <span className="material-symbols-outlined text-on-error-container text-[18px]">error</span>
                <span className="font-body-md text-body-md text-on-error-container">{error}</span>
              </div>
            )}

            {/* Email Field */}
            <div>
              <label className="block font-label-sm text-label-sm text-on-surface-variant mb-unit ml-1" htmlFor="email">Email Address</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <span className="material-symbols-outlined text-outline text-[20px]">mail</span>
                </div>
                <input
                  autoComplete="email"
                  className="block w-full pl-10 pr-3 py-3 border border-outline-variant rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent font-body-md text-body-md text-on-surface placeholder-outline transition-shadow"
                  id="email"
                  name="email"
                  placeholder="patient@example.com"
                  required
                  type="email"
                  value={formData.email}
                  onChange={handleChange}
                />
              </div>
            </div>

            {/* Password Field */}
            <div>
              <div className="flex items-center justify-between mb-unit ml-1">
                <label className="block font-label-sm text-label-sm text-on-surface-variant" htmlFor="password">Password</label>
                <button type="button" className="font-label-sm text-label-sm text-primary hover:text-on-primary-fixed-variant transition-colors">
                  Forgot Password?
                </button>
              </div>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <span className="material-symbols-outlined text-outline text-[20px]">lock</span>
                </div>
                <input
                  autoComplete="current-password"
                  className="block w-full pl-10 pr-10 py-3 border border-outline-variant rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent font-body-md text-body-md text-on-surface placeholder-outline transition-shadow"
                  id="password"
                  name="password"
                  placeholder="••••••••"
                  required
                  type={showPassword ? 'text' : 'password'}
                  value={formData.password}
                  onChange={handleChange}
                />
                <button
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-outline hover:text-on-surface transition-colors focus:outline-none"
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  <span className="material-symbols-outlined text-[20px]">
                    {showPassword ? 'visibility' : 'visibility_off'}
                  </span>
                </button>
              </div>
            </div>

            {/* Remember Me Checkbox */}
            <div className="flex items-center mt-sm">
              <input
                className="h-4 w-4 text-primary focus:ring-primary border-outline-variant rounded bg-surface"
                id="remember-me"
                name="remember-me"
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
              />
              <label className="ml-2 block font-body-md text-body-md text-on-surface-variant text-[14px]" htmlFor="remember-me">
                Remember me for 30 days
              </label>
            </div>

            {/* Submit Button */}
            <div className="pt-2">
              <button
                className="w-full flex justify-center items-center gap-2 py-3 px-4 border border-transparent rounded-lg shadow-sm font-label-sm text-label-sm uppercase tracking-wider text-on-primary bg-primary hover:bg-on-primary-fixed-variant focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary transition-colors disabled:opacity-50"
                type="submit"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-on-primary/30 border-t-on-primary rounded-full animate-spin"></div>
                    Signing In...
                  </>
                ) : (
                  'Sign In to Portal'
                )}
              </button>
            </div>
          </form>

          {/* Divider */}
          <div className="mt-8 mb-6 relative">
            <div aria-hidden="true" className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-outline-variant/50"></div>
            </div>
            <div className="relative flex justify-center">
              <span className="px-3 bg-surface-container-lowest font-body-md text-body-md text-[13px] text-outline">
                New to MedAlign AI?
              </span>
            </div>
          </div>

          {/* Create Account Link */}
          <div className="text-center">
            <Link className="font-body-md text-body-md font-medium text-primary hover:text-on-primary-fixed-variant transition-colors flex items-center justify-center gap-xs" to="/register">
              Create a Patient Account
              <span className="material-symbols-outlined text-[18px]">arrow_forward</span>
            </Link>
          </div>
        </div>

        {/* Secure Footer Indicator */}
        <div className="bg-surface py-3 px-6 border-t border-outline-variant/30 flex items-center justify-center gap-sm">
          <span className="material-symbols-outlined text-[16px] text-tertiary">shield_lock</span>
          <span className="font-label-sm text-label-sm text-on-surface-variant text-[11px] uppercase tracking-widest">
            End-to-End Encrypted Access
          </span>
        </div>
      </main>
    </div>
  );
};

export default Login;
