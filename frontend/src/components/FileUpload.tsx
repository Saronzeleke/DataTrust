import { useState, useRef } from 'react';
import { Upload, File, Hash, Loader2, Copy, Check } from 'lucide-react';
import { uploadFile } from '../utils/api';
import { formatFileSize } from '../utils/hash';
import type { FileUploadResponse } from '../types';

interface FileUploadProps {
  onToast: (type: 'success' | 'error' | 'info', message: string) => void;
}

export const FileUpload = ({ onToast }: FileUploadProps) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<FileUploadResponse | null>(null);
  const [copied, setCopied] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setUploadResult(null);
      setCopied(false);
    }
  };

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    const file = event.dataTransfer.files?.[0];
    if (file) {
      setSelectedFile(file);
      setUploadResult(null);
      setCopied(false);
    }
  };

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setUploading(true);
    try {
      const result = await uploadFile(selectedFile);
      setUploadResult(result);
      onToast('success', 'File uploaded and hash generated successfully!');
    } catch (error) {
      onToast('error', `Upload failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setUploading(false);
    }
  };

  const copyToClipboard = async () => {
    if (uploadResult?.hash) {
      await navigator.clipboard.writeText(uploadResult.hash);
      setCopied(true);
      onToast('success', 'Hash copied to clipboard!');
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-8 transition-colors duration-300">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-gradient-to-br from-blue-500 to-purple-600 p-3 rounded-lg shadow-md">
          <Upload className="w-6 h-6 text-white" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800 dark:text-white">Upload File</h2>
      </div>

      <div
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onClick={() => fileInputRef.current?.click()}
        className="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl p-12 text-center cursor-pointer hover:border-blue-500 dark:hover:border-cyan-400 transition-all duration-300 hover:bg-blue-50 dark:hover:bg-gray-700/50"
      >
        <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400 dark:text-gray-500" />
        <p className="text-gray-600 dark:text-gray-300 font-medium mb-2">
          Click to upload or drag and drop
        </p>
        <p className="text-sm text-gray-500 dark:text-gray-400">
          CSV, TXT, PDF, or any file format
        </p>
        <input
          ref={fileInputRef}
          type="file"
          onChange={handleFileSelect}
          className="hidden"
          title="Select a file to upload"
          placeholder="Choose a file"
        />
      </div>

      {selectedFile && (
        <div className="mt-6 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-gray-700 dark:to-gray-600 rounded-xl p-4 shadow-inner animate-fade-in">
          <div className="flex items-center gap-3">
            <File className="w-5 h-5 text-blue-600 dark:text-cyan-400" />
            <div className="flex-1">
              <p className="font-medium text-gray-800 dark:text-white">{selectedFile.name}</p>
              <p className="text-sm text-gray-600 dark:text-gray-300">
                {formatFileSize(selectedFile.size)}
              </p>
            </div>
          </div>
        </div>
      )}

      {selectedFile && !uploadResult && (
        <button
          onClick={handleUpload}
          disabled={uploading}
          className="mt-6 w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white font-semibold py-3 px-6 rounded-lg shadow-lg hover:shadow-xl transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {uploading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Generating Hash...
            </>
          ) : (
            <>
              <Hash className="w-5 h-5" />
              Generate Hash
            </>
          )}
        </button>
      )}

      {uploadResult && (
        <div className="mt-6 space-y-4 animate-fade-in">
          <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-xl p-6 shadow-md">
            <div className="flex items-center gap-2 mb-3">
              <Hash className="w-5 h-5 text-green-600 dark:text-green-400" />
              <h3 className="font-bold text-green-800 dark:text-green-300">SHA-256 Hash</h3>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg p-4 font-mono text-sm break-all text-gray-700 dark:text-gray-300 shadow-inner">
              {uploadResult.hash}
            </div>
            <button
              onClick={copyToClipboard}
              className="mt-3 w-full bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-4 rounded-lg transition-colors duration-300 flex items-center justify-center gap-2"
            >
              {copied ? (
                <>
                  <Check className="w-4 h-4" />
                  Copied!
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4" />
                  Copy Hash
                </>
              )}
            </button>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-4 shadow">
              <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Filename</p>
              <p className="font-medium text-gray-800 dark:text-white truncate">{uploadResult.filename}</p>
            </div>
            <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-4 shadow">
              <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Size</p>
              <p className="font-medium text-gray-800 dark:text-white">{formatFileSize(uploadResult.size)}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
