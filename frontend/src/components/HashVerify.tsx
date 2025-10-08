import { useState } from 'react';
import { Search, CheckCircle, XCircle, Loader2, Clock, FileText } from 'lucide-react';
import { verifyHash } from '../utils/api';
import { formatTimestamp } from '../utils/hash';
import  type { VerifyResponse } from '../types';

interface HashVerifyProps {
  onToast: (type: 'success' | 'error' | 'info', message: string) => void;
}

export const HashVerify = ({ onToast }: HashVerifyProps) => {
  const [hashInput, setHashInput] = useState('');
  const [verifying, setVerifying] = useState(false);
  const [verifyResult, setVerifyResult] = useState<VerifyResponse | null>(null);

  const handleVerify = async () => {
    if (!hashInput.trim()) {
      onToast('error', 'Please enter a hash to verify');
      return;
    }

    setVerifying(true);
    try {
      const result = await verifyHash(hashInput.trim());
      setVerifyResult(result);
      if (result.verified) {
        onToast('success', 'Hash verified successfully!');
      } else {
        onToast('error', 'Hash not found in database');
      }
    } catch (error) {
      onToast('error', `Verification failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setVerifyResult(null);
    } finally {
      setVerifying(false);
    }
  };

  const handleKeyPress = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === 'Enter') {
      handleVerify();
    }
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-8 transition-colors duration-300">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-cyan-500 to-blue-600 p-3 rounded-lg shadow-md">
          <Search className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800 dark:text-white">Verify Hash</h2>
      </div>

      <div className="space-y-4">
        <div className="relative">
          <input
            type="text"
            value={hashInput}
            onChange={(e) => setHashInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Enter SHA-256 hash to verify..."
            className="w-full px-4 py-3 pl-12 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 dark:focus:ring-cyan-400 focus:border-transparent outline-none transition-all duration-300 bg-white dark:bg-gray-700 text-gray-800 dark:text-white placeholder-gray-400 dark:placeholder-gray-500"
          />
          <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
        </div>

        <button
          onClick={handleVerify}
          disabled={verifying || !hashInput.trim()}
          className="w-full bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-600 hover:to-blue-700 text-white font-semibold py-3 px-6 rounded-lg shadow-lg hover:shadow-xl transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {verifying ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Verifying...
            </>
          ) : (
            <>
              <Search className="w-5 h-5" />
              Verify Hash
            </>
          )}
        </button>
      </div>

      {verifyResult && (
        <div className={`mt-6 rounded-xl p-6 shadow-md animate-fade-in ${
          verifyResult.verified
            ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800'
            : 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800'
        }`}>
          <div className="flex items-center gap-3 mb-4">
            {verifyResult.verified ? (
              <>
                <CheckCircle className="w-8 h-8 text-green-600 dark:text-green-400" />
                <div>
                  <h3 className="text-xl font-bold text-green-800 dark:text-green-300">
                    Verified Successfully
                  </h3>
                  <p className="text-sm text-green-600 dark:text-green-400">
                    File integrity confirmed
                  </p>
                </div>
              </>
            ) : (
              <>
                <XCircle className="w-8 h-8 text-red-600 dark:text-red-400" />
                <div>
                  <h3 className="text-xl font-bold text-red-800 dark:text-red-300">
                    Not Verified
                  </h3>
                  <p className="text-sm text-red-600 dark:text-red-400">
                    Hash not found in database
                  </p>
                </div>
              </>
            )}
          </div>

          {verifyResult.verified && verifyResult.filename && verifyResult.timestamp && (
            <div className="space-y-3 mt-4">
              <div className="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-inner">
                <div className="flex items-center gap-2 mb-2">
                  <FileText className="w-4 h-4 text-gray-600 dark:text-gray-400" />
                  <p className="text-xs font-medium text-gray-500 dark:text-gray-400">Filename</p>
                </div>
                <p className="font-medium text-gray-800 dark:text-white break-all">
                  {verifyResult.filename}
                </p>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-inner">
                <div className="flex items-center gap-2 mb-2">
                  <Clock className="w-4 h-4 text-gray-600 dark:text-gray-400" />
                  <p className="text-xs font-medium text-gray-500 dark:text-gray-400">Upload Time</p>
                </div>
                <p className="font-medium text-gray-800 dark:text-white">
                  {formatTimestamp(verifyResult.timestamp)}
                </p>
              </div>
            </div>
          )}

          {!verifyResult.verified && (
            <div className="mt-4 bg-white dark:bg-gray-800 rounded-lg p-4 shadow-inner">
              <p className="text-sm text-gray-600 dark:text-gray-400">
                This hash does not match any files in our database. The file may not have been uploaded or the hash may be incorrect.
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
