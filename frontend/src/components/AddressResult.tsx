'use client';

import { CheckCircle, AlertTriangle, Copy, RefreshCw } from 'lucide-react';
import type { AddressNormalizationResult } from '@/types';

interface AddressResultProps {
  result: AddressNormalizationResult;
  onCopy?: (text: string) => void;
  onUseSuggestion?: (address: string) => void;
}

export default function AddressResult({ 
  result, 
  onCopy,
  onUseSuggestion 
}: AddressResultProps) {
  const getConfidenceColor = (score: number) => {
    if (score >= 80) return 'text-green-600 bg-green-50 border-green-200';
    if (score >= 60) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
    return 'text-red-600 bg-red-50 border-red-200';
  };

  const getConfidenceIcon = (score: number) => {
    if (score >= 80) return <CheckCircle className="h-5 w-5 text-green-600" />;
    return <AlertTriangle className="h-5 w-5 text-yellow-600" />;
  };

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
    onCopy?.(text);
  };

  return (
    <div className="space-y-6">
      {/* Main Result */}
      <div className="card">
        <div className="flex items-start justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-900">正規化結果</h2>
          <div className={`flex items-center px-3 py-1 rounded-full border text-sm font-medium ${getConfidenceColor(result.confidence_score)}`}>
            {getConfidenceIcon(result.confidence_score)}
            <span className="ml-2">信頼度 {result.confidence_score}%</span>
          </div>
        </div>

        <div className="space-y-4">
          {/* Original Address */}
          <div>
            <label className="block text-sm font-medium text-gray-600 mb-1">
              元の住所
            </label>
            <div className="relative">
              <div className="bg-gray-50 border border-gray-200 rounded-md p-3 pr-10">
                <p className="text-gray-800">{result.original_address}</p>
              </div>
            </div>
          </div>

          {/* Normalized Address */}
          <div>
            <label className="block text-sm font-medium text-gray-600 mb-1">
              正規化された住所
            </label>
            <div className="relative">
              <div className="bg-white border border-gray-300 rounded-md p-3 pr-10">
                <p className="text-gray-900 font-medium">{result.normalized_address}</p>
              </div>
              <button
                onClick={() => handleCopy(result.normalized_address)}
                className="absolute right-2 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                title="コピー"
              >
                <Copy className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Address Components */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">住所要素</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {result.components.postal_code && (
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                郵便番号
              </label>
              <div className="bg-blue-50 border border-blue-200 rounded-md p-2">
                <p className="text-blue-900 font-mono">〒{result.components.postal_code}</p>
              </div>
            </div>
          )}
          {result.components.prefecture && (
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                都道府県
              </label>
              <div className="bg-purple-50 border border-purple-200 rounded-md p-2">
                <p className="text-purple-900">{result.components.prefecture}</p>
              </div>
            </div>
          )}
          {result.components.city && (
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                市区町村
              </label>
              <div className="bg-indigo-50 border border-indigo-200 rounded-md p-2">
                <p className="text-indigo-900">{result.components.city}</p>
              </div>
            </div>
          )}
          {result.components.building_number && (
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                建物番号
              </label>
              <div className="bg-green-50 border border-green-200 rounded-md p-2">
                <p className="text-green-900">{result.components.building_number}</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Matches */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">データベース照合</h3>
        <div className="space-y-3">
          <div className="flex items-center justify-between py-2 border-b border-gray-100">
            <span className="text-sm text-gray-600">郵便番号</span>
            <span className={`text-sm font-medium ${
              result.matches.postal_code ? 'text-green-600' : 'text-gray-400'
            }`}>
              {result.matches.postal_code ? `〒${result.matches.postal_code}` : '該当なし'}
            </span>
          </div>
          <div className="flex items-center justify-between py-2 border-b border-gray-100">
            <span className="text-sm text-gray-600">都道府県</span>
            <span className={`text-sm font-medium ${
              result.matches.prefecture ? 'text-green-600' : 'text-gray-400'
            }`}>
              {result.matches.prefecture || '該当なし'}
            </span>
          </div>
          <div className="flex items-center justify-between py-2">
            <span className="text-sm text-gray-600">市区町村</span>
            <span className={`text-sm font-medium ${
              result.matches.city ? 'text-green-600' : 'text-gray-400'
            }`}>
              {result.matches.city || '該当なし'}
            </span>
          </div>
        </div>
      </div>

      {/* Applied Rules */}
      {result.applied_rules.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">適用された正規化ルール</h3>
          <div className="flex flex-wrap gap-2">
            {result.applied_rules.map((rule, index) => (
              <span
                key={index}
                className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-japanese-100 text-japanese-800"
              >
                <RefreshCw className="h-3 w-3 mr-1" />
                {rule}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Suggestions */}
      {result.suggestions.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">住所候補</h3>
          <div className="space-y-2">
            {result.suggestions.map((suggestion, index) => (
              <div
                key={index}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-md hover:bg-gray-100 transition-colors"
              >
                <div className="flex-1">
                  <p className="text-sm font-medium text-gray-900">
                    {suggestion.text}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    {suggestion.type} • 信頼度 {suggestion.confidence}%
                    {suggestion.postal_code && ` • 〒${suggestion.postal_code}`}
                  </p>
                </div>
                <button
                  onClick={() => onUseSuggestion?.(suggestion.text)}
                  className="ml-4 btn-secondary text-xs"
                >
                  使用
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
