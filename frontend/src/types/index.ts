export interface FileUploadResponse {
  hash: string;
  filename: string;
  size: number;
  timestamp: string;
}

export interface VerifyResponse {
  verified: boolean;
  filename?: string;
  timestamp?: string;
  hash: string;
}

export interface ToastMessage {
  id: string;
  type: 'success' | 'error' | 'info';
  message: string;
}

export interface WalletState {
  address: string | null;
  connected: boolean;
}

export type Theme = 'light' | 'dark';
