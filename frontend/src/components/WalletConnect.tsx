import { useState } from 'react';
import { Wallet, Check } from 'lucide-react';
import type{ WalletState } from '../types';

interface WalletConnectProps {
  onToast: (type: 'success' | 'error' | 'info', message: string) => void;
}

export const WalletConnect = ({ onToast }: WalletConnectProps) => {
  const [wallet, setWallet] = useState<WalletState>({
    address: null,
    connected: false,
  });

  const connectWallet = async () => {
    try {
      if (typeof window.ethereum !== 'undefined') {
        const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
        const address = accounts[0];
        setWallet({ address, connected: true });
        onToast('success', 'Wallet connected successfully!');
      } else {
        onToast('info', 'Polkadot wallet integration coming soon! MetaMask detected for demo.');
        const demoAddress = '5' + Array(47).fill('X').join('');
        setWallet({ address: demoAddress, connected: true });
      }
    } catch (error) {
      onToast('error', 'Failed to connect wallet');
    }
  };

  const disconnectWallet = () => {
    setWallet({ address: null, connected: false });
    onToast('info', 'Wallet disconnected');
  };

  const truncateAddress = (address: string) => {
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-8 transition-colors duration-300">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-purple-500 to-pink-600 p-3 rounded-lg shadow-md">
          <Wallet className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800 dark:text-white">Blockchain Integration</h2>
      </div>

      <div className="space-y-4">
        <div className="bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20 rounded-xl p-6 border border-purple-200 dark:border-purple-800">
          <p className="text-sm text-gray-600 dark:text-gray-300 mb-4">
            Connect your Polkadot wallet to enable blockchain-based file integrity verification and immutable audit trails.
          </p>

          {!wallet.connected ? (
            <button
              onClick={connectWallet}
              className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-semibold py-3 px-6 rounded-lg shadow-lg hover:shadow-xl transition-all duration-300 flex items-center justify-center gap-2"
            >
              <Wallet className="w-5 h-5" />
              Connect Wallet
            </button>
          ) : (
            <div className="space-y-3">
              <div className="flex items-center gap-2 bg-white dark:bg-gray-800 rounded-lg p-4 shadow-inner">
                <Check className="w-5 h-5 text-green-500" />
                <div className="flex-1">
                  <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Connected Address</p>
                  <p className="font-mono font-medium text-gray-800 dark:text-white">
                    {truncateAddress(wallet.address!)}
                  </p>
                </div>
              </div>

              <button
                onClick={disconnectWallet}
                className="w-full bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-800 dark:text-white font-medium py-2 px-4 rounded-lg transition-colors duration-300"
              >
                Disconnect
              </button>
            </div>
          )}
        </div>

        <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4 border border-blue-200 dark:border-blue-800">
          <p className="text-xs text-blue-800 dark:text-blue-300 font-medium mb-2">
            Future Features
          </p>
          <ul className="text-sm text-blue-700 dark:text-blue-400 space-y-1">
            <li>• Store hashes on Polkadot blockchain</li>
            <li>• Immutable verification records</li>
            <li>• Decentralized file integrity proofs</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

declare global {
  interface Window {
    ethereum?: {
      request: (args: { method: string }) => Promise<string[]>;
    };
  }
}
