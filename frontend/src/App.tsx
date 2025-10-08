import { useState, useEffect } from 'react';
import { Header } from './components/Header.tsx';

import { Footer } from './components/Footer.tsx';
import { FileUpload } from './components/FileUpload.tsx';
import { HashVerify } from './components/HashVerify.tsx';
import { WalletConnect } from './components/WalletConnect.tsx';
import { ToastContainer } from './components/Toast.tsx';
import type { Theme, ToastMessage } from './types';
function App() {
  const [theme, setTheme] = useState<Theme>(() => {
    const saved = localStorage.getItem('theme') as Theme;
    return saved || 'light';
  });

  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'light' ? 'dark' : 'light'));
  };

  const addToast = (type: 'success' | 'error' | 'info', message: string) => {
    const id = Date.now().toString();
    setToasts((prev) => [...prev, { id, type, message }]);
  };

  const removeToast = (id: string) => {
    setToasts((prev) => prev.filter((toast) => toast.id !== id));
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 transition-colors duration-300">
      <Header theme={theme} onThemeToggle={toggleTheme} />

      <main className="container mx-auto px-4 py-12">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12 animate-fade-in">
            <h2 className="text-4xl font-bold text-gray-800 dark:text-white mb-4">
              Secure File Integrity Verification
            </h2>
            <p className="text-lg text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
              Upload files to generate SHA-256 hashes and verify file integrity with our
              blockchain-ready verification system.
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
            <FileUpload onToast={addToast} />
            <HashVerify onToast={addToast} />
          </div>

          <div className="max-w-2xl mx-auto">
            <WalletConnect onToast={addToast} />
          </div>

          <div className="mt-12 bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-8 transition-colors duration-300">
            <h3 className="text-2xl font-bold text-gray-800 dark:text-white mb-4">
              How It Works
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center group cursor-pointer p-4 rounded-xl transition-all duration-300 hover:bg-gradient-to-br hover:from-blue-50 hover:to-purple-50 dark:hover:from-blue-900/20 dark:hover:to-purple-900/20 hover:shadow-lg hover:-translate-y-2">
                <div className="bg-gradient-to-br from-blue-500 to-purple-600 text-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3 shadow-lg group-hover:shadow-2xl group-hover:scale-110 group-hover:animate-pulse transition-all duration-300">
                  1
                </div>
                <h4 className="font-bold text-gray-800 dark:text-white mb-2 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors duration-300">Upload File</h4>
                <p className="text-sm text-gray-600 dark:text-gray-300 group-hover:text-gray-800 dark:group-hover:text-gray-200 transition-colors duration-300">
                  Select any file from your device to generate a unique hash
                </p>
              </div>
              <div className="text-center group cursor-pointer p-4 rounded-xl transition-all duration-300 hover:bg-gradient-to-br hover:from-cyan-50 hover:to-blue-50 dark:hover:from-cyan-900/20 dark:hover:to-blue-900/20 hover:shadow-lg hover:-translate-y-2">
                <div className="bg-gradient-to-br from-cyan-500 to-blue-600 text-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3 shadow-lg group-hover:shadow-2xl group-hover:scale-110 group-hover:animate-pulse transition-all duration-300">
                  2
                </div>
                <h4 className="font-bold text-gray-800 dark:text-white mb-2 group-hover:text-cyan-600 dark:group-hover:text-cyan-400 transition-colors duration-300">Generate Hash</h4>
                <p className="text-sm text-gray-600 dark:text-gray-300 group-hover:text-gray-800 dark:group-hover:text-gray-200 transition-colors duration-300">
                  SHA-256 hash is created and stored securely in the database
                </p>
              </div>
              <div className="text-center group cursor-pointer p-4 rounded-xl transition-all duration-300 hover:bg-gradient-to-br hover:from-purple-50 hover:to-pink-50 dark:hover:from-purple-900/20 dark:hover:to-pink-900/20 hover:shadow-lg hover:-translate-y-2">
                <div className="bg-gradient-to-br from-purple-500 to-pink-600 text-white w-12 h-12 rounded-full flex items-center justify-center mx-auto mb-3 shadow-lg group-hover:shadow-2xl group-hover:scale-110 group-hover:animate-pulse transition-all duration-300">
                  3
                </div>
                <h4 className="font-bold text-gray-800 dark:text-white mb-2 group-hover:text-purple-600 dark:group-hover:text-purple-400 transition-colors duration-300">Verify Integrity</h4>
                <p className="text-sm text-gray-600 dark:text-gray-300 group-hover:text-gray-800 dark:group-hover:text-gray-200 transition-colors duration-300">
                  Check file authenticity anytime by verifying the hash
                </p>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
      <ToastContainer toasts={toasts} onClose={removeToast} />
    </div>
  );
}

export default App;
