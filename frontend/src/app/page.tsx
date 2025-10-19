'use client';

import { useState } from 'react';
import { Info, BookOpen, MessageSquare } from 'lucide-react';
import AddressInput from '@/components/AddressInput';
import AddressResult from '@/components/AddressResult';
import { addressApi } from '@/lib/api';
import type { AddressNormalizationResult } from '@/types';

export default function Home() {
  const [address, setAddress] = useState('');
  const [result, setResult] = useState<AddressNormalizationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [copyMessage, setCopyMessage] = useState('');

  const handleNormalizeAddress = async (inputAddress: string) => {
    setLoading(true);
    setError('');
    setResult(null);
    
    try {
      const normalizationResult = await addressApi.normalizeAddress(inputAddress);
      setResult(normalizationResult);
    } catch (err) {
      console.error('Normalization error:', err);
      setError('住所の正規化に失敗しました。しばらく待ってから再試行してください。');
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = (text: string) => {
    setCopyMessage('コピーしました！');
    setTimeout(() => setCopyMessage(''), 2000);
  };

  const handleUseSuggestion = (suggestionText: string) => {
    setAddress(suggestionText);
    handleNormalizeAddress(suggestionText);
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Introduction */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">
          日本住所正規化システム
        </h1>
        <p className="text-lg text-gray-600 mb-6">
          住所を入力して、標準化された形式に自動変換します
        </p>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <div className="flex items-center justify-center p-4 bg-blue-50 rounded-lg">
            <Info className="h-6 w-6 text-blue-600 mr-2" />
            <span className="text-blue-800 font-medium">住所の標準化</span>
          </div>
          <div className="flex items-center justify-center p-4 bg-green-50 rounded-lg">
            <BookOpen className="h-6 w-6 text-green-600 mr-2" />
            <span className="text-green-800 font-medium">郵便番号照合</span>
          </div>
          <div className="flex items-center justify-center p-4 bg-purple-50 rounded-lg">
            <MessageSquare className="h-6 w-6 text-purple-600 mr-2" />
            <span className="text-purple-800 font-medium">候補提案</span>
          </div>
        </div>
      </div>

      {/* Address Input */}
      <div className="mb-8">
        <AddressInput
          value={address}
          onChange={setAddress}
          onSubmit={handleNormalizeAddress}
          loading={loading}
        />
      </div>

      {/* Copy Message */}
      {copyMessage && (
        <div className="mb-4">
          <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded relative">
            {copyMessage}
          </div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="mb-8">
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative">
            <strong className="font-bold">エラー: </strong>
            <span className="block sm:inline">{error}</span>
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <AddressResult
          result={result}
          onCopy={handleCopy}
          onUseSuggestion={handleUseSuggestion}
        />
      )}

      {/* Examples */}
      {!result && !loading && (
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">使用例</h3>
          <div className="space-y-3">
            <div>
              <p className="text-sm text-gray-600 mb-1">一般的な住所:</p>
              <button
                onClick={() => {
                  const exampleAddress = "東京都渋谷区恵比寿1-1-1";
                  setAddress(exampleAddress);
                  handleNormalizeAddress(exampleAddress);
                }}
                className="text-japanese-600 hover:text-japanese-700 font-medium underline"
              >
                東京都渋谷区恵比寿1-1-1
              </button>
            </div>
            <div>
              <p className="text-sm text-gray-600 mb-1">郵便番号付きの住所:</p>
              <button
                onClick={() => {
                  const exampleAddress = "〒150-0013 東京都渋谷区恵比寿1丁目1番1号";
                  setAddress(exampleAddress);
                  handleNormalizeAddress(exampleAddress);
                }}
                className="text-japanese-600 hover:text-japanese-700 font-medium underline"
              >
                〒150-0013 東京都渋谷区恵比寿1丁目1番1号
              </button>
            </div>
            <div>
              <p className="text-sm text-gray-600 mb-1">全角数字を含む住所:</p>
              <button
                onClick={() => {
                  const exampleAddress = "大阪府大阪市北区梅田１－２－３";
                  setAddress(exampleAddress);
                  handleNormalizeAddress(exampleAddress);
                }}
                className="text-japanese-600 hover:text-japanese-700 font-medium underline"
              >
                大阪府大阪市北区梅田１－２－３
              </button>
            </div>
            <div>
              <p className="text-sm text-gray-600 mb-1">省略形の住所:</p>
              <button
                onClick={() => {
                  const exampleAddress = "神奈川横浜市中区";
                  setAddress(exampleAddress);
                  handleNormalizeAddress(exampleAddress);
                }}
                className="text-japanese-600 hover:text-japanese-700 font-medium underline"
              >
                神奈川横浜市中区
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="mt-16 py-8 border-t border-gray-200">
        <div className="text-center text-gray-500 text-sm">
          <p>Japanese Address Normalization System</p>
          <p className="mt-2">
            日本郵便の郵便番号データを使用して、住所の正規化を行います。
          </p>
        </div>
      </footer>
    </div>
  );
}
