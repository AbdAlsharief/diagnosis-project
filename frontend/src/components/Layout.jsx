import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';

const Layout = ({ children }) => {
  const location = useLocation();
  const navigate = useNavigate();

  const navLinks = [
    { name: 'Dashboard', path: '/dashboard' },
    { name: 'Consultations', path: '/symptoms' },
    { name: 'Health Records', path: '/history' },
    { name: 'Profile', path: '/profile' },
  ];

  const mobileLinks = [
    { name: 'Home', path: '/dashboard', icon: 'dashboard' },
    { name: 'Chat', path: '/symptoms', icon: 'chat_bubble' },
    { name: 'History', path: '/history', icon: 'history' },
    { name: 'Profile', path: '/profile', icon: 'person' },
  ];

  const isActive = (path) => location.pathname === path;

  return (
    <div className="min-h-screen flex flex-col bg-background text-on-background font-body-md text-body-md antialiased">
      {/* TopNavBar Component - matching Stitch design exactly */}
      <nav className="bg-white dark:bg-slate-950 font-manrope antialiased tracking-tight sticky top-0 w-full z-50 border-b border-blue-100 dark:border-slate-800 shadow-sm dark:shadow-none">
        <div className="flex justify-between items-center w-full px-6 py-4 max-w-screen-2xl mx-auto">
          {/* Brand */}
          <Link to="/dashboard" className="flex items-center gap-4">
            <span className="material-symbols-outlined text-blue-900 text-3xl" style={{ fontVariationSettings: "'FILL' 1" }}>ecg_heart</span>
            <span className="text-2xl font-extrabold text-blue-900 dark:text-blue-300 tracking-tighter">MedAI Pulse</span>
          </Link>

          {/* Navigation Links (Desktop) */}
          <ul className="hidden md:flex items-center gap-8">
            {navLinks.map((link) => (
              <li key={link.path}>
                <Link
                  to={link.path}
                  className={
                    isActive(link.path)
                      ? 'text-blue-700 dark:text-blue-400 font-bold border-b-2 border-blue-700 dark:border-blue-400 pb-1 opacity-80 scale-[0.99] transition-all duration-200'
                      : 'text-slate-500 dark:text-slate-400 font-medium hover:text-blue-900 dark:hover:text-blue-200 hover:bg-blue-50/50 dark:hover:bg-slate-900 transition-all duration-200 px-2 py-1 rounded'
                  }
                >
                  {link.name}
                </Link>
              </li>
            ))}
          </ul>

          {/* Trailing Actions */}
          <div className="flex items-center gap-4">
            <button className="text-slate-500 hover:text-blue-900 transition-colors p-2 rounded-full hover:bg-blue-50/50">
              <span className="material-symbols-outlined">notifications</span>
            </button>
            <button 
              onClick={() => {
                localStorage.removeItem('patientId');
                localStorage.removeItem('patientName');
                navigate('/');
              }}
              className="text-slate-500 hover:text-red-600 transition-colors p-2 rounded-full hover:bg-red-50/50"
              title="Logout"
            >
              <span className="material-symbols-outlined">logout</span>
            </button>
            <img
              alt="Patient profile avatar"
              className="w-10 h-10 rounded-full border border-blue-100 object-cover cursor-pointer"
              src="https://lh3.googleusercontent.com/aida-public/AB6AXuBinNC3iKyxqkh2_8g3x6KN7AzRLGrsYtBG67yKx_-9Y5XX7vtFxLayCRJm4t_jXnAmozgcYqb39LTxVFxv8QMII7ZXBSKRYCm9QYocby6dLyMAZFcY-1UnIMKt8qo-_24Kw6s2kUWIv2BErXMpwPP_-eIZ7ZuAPs3Yi5mCjuDz7PSFKNGIStERJJ9LaTwyLQ8Fj9bSh4UlIxwrHgcpXO6Xc_6FTN_fkHg-S5cXLjRjOKtUKVqWVXqi0s28V1pCvN6fSctcZPWIu1M"
              onClick={() => navigate('/profile')}
            />
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="flex-1 flex flex-col relative">
        {children}
      </main>

      {/* Footer Component - matching Stitch design */}
      <footer className="bg-slate-50 dark:bg-slate-900 w-full py-8 mt-auto border-t border-slate-200 dark:border-slate-800 font-manrope text-sm hidden md:block">
        <div className="flex flex-col md:flex-row justify-between items-center px-8 max-w-7xl mx-auto gap-4">
          <div className="flex items-center gap-2">
            <span className="font-bold text-slate-900 dark:text-white">© 2024 MedAI Clinical Intelligence. HIPAA Compliant.</span>
          </div>
          <ul className="flex flex-wrap justify-center gap-6">
            <li><a className="text-slate-500 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-300 transition-colors" href="#">Privacy Policy</a></li>
            <li><a className="text-slate-500 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-300 transition-colors" href="#">Terms of Service</a></li>
            <li><a className="text-slate-500 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-300 transition-colors" href="#">Security</a></li>
            <li><a className="text-slate-500 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-300 transition-colors" href="#">Help Center</a></li>
          </ul>
        </div>
      </footer>

      {/* BottomNavBar (Mobile) - matching Stitch design */}
      <nav className="md:hidden bg-white/95 dark:bg-slate-950/95 backdrop-blur-lg text-blue-900 dark:text-blue-100 font-manrope text-[10px] font-medium uppercase tracking-wider fixed bottom-0 left-0 w-full z-50 flex justify-around items-center px-4 h-20 pb-safe shadow-[0_-4px_20px_rgba(26,35,126,0.05)] border-t border-blue-50 dark:border-slate-900">
        {mobileLinks.map((link) => (
          <Link
            key={link.path}
            to={link.path}
            className={`flex flex-col items-center justify-center active:translate-y-0.5 transition-all w-16 ${
              isActive(link.path)
                ? 'text-blue-900 dark:text-blue-200 bg-blue-50/50 dark:bg-blue-900/30 rounded-xl px-3 py-1'
                : 'text-slate-400 dark:text-slate-500 hover:text-blue-700 dark:hover:text-blue-300'
            }`}
          >
            <span className="material-symbols-outlined mb-1" style={isActive(link.path) ? { fontVariationSettings: "'FILL' 1" } : {}}>{link.icon}</span>
            <span>{link.name}</span>
          </Link>
        ))}
      </nav>
    </div>
  );
};

export default Layout;
