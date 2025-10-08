import { Sun, Moon, Shield } from 'lucide-react';
import  type { Theme } from '../types';

interface HeaderProps {
  theme: Theme;
  onThemeToggle: () => void;
}

export const Header = ({ theme, onThemeToggle }: HeaderProps) => {
  return (
    <header className="bg-gradient-to-r from-blue-900 via-purple-700 to-cyan-500 dark:from-blue-950 dark:via-purple-900 dark:to-cyan-700 shadow-lg">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-white dark:bg-gray-800 p-2 rounded-lg shadow-md">
              <Shield className="w-8 h-8 text-blue-900 dark:text-cyan-400" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">DataTrust</h1>
              <p className="text-cyan-100 text-sm">File Integrity Verification System</p>
            </div>
          </div>

          <button
            onClick={onThemeToggle}
            className="bg-white/20 hover:bg-white/30 backdrop-blur-sm p-3 rounded-lg transition-all duration-300 shadow-md hover:shadow-lg hover:scale-105"
            aria-label="Toggle theme"
          >
            {theme === 'light' ? (
              <Moon className="w-5 h-5 text-white" />
            ) : (
              <Sun className="w-5 h-5 text-white" />
            )}
          </button>
        </div>
      </div>
    </header>
  );
};
