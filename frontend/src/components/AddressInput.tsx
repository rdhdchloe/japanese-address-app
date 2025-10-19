'use client';

import { useState, useEffect, useRef } from 'react';
import { Search, MapPin, Loader2 } from 'lucide-react';
import { addressApi } from '@/lib/api';
import type { AddressSuggestion } from '@/types';

interface AddressInputProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: (address: string) => void;
  loading?: boolean;
  placeholder?: string;
}

export default function AddressInput({
  value,
  onChange,
  onSubmit,
  loading = false,
  placeholder = "住所を入力してください (例: 東京都渋谷区恵比寿1-1-1)"
}: AddressInputProps) {
  const [suggestions, setSuggestions] = useState<AddressSuggestion[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const inputRef = useRef<HTMLInputElement>(null);
  const suggestionsRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (value.length > 1) {
      fetchSuggestions(value);
    } else {
      setSuggestions([]);
      setShowSuggestions(false);
    }
  }, [value]);

  const fetchSuggestions = async (query: string) => {
    setLoadingSuggestions(true);
    try {
      const results = await addressApi.getSuggestions({ q: query, limit: 5 });
      setSuggestions(results);
      setShowSuggestions(results.length > 0);
      setSelectedIndex(-1);
    } catch (error) {
      console.error('Failed to fetch suggestions:', error);
      setSuggestions([]);
      setShowSuggestions(false);
    } finally {
      setLoadingSuggestions(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (value.trim()) {
      onSubmit(value.trim());
      setShowSuggestions(false);
    }
  };

  const handleSuggestionClick = (suggestion: AddressSuggestion) => {
    onChange(suggestion.text);
    setShowSuggestions(false);
    onSubmit(suggestion.text);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!showSuggestions || suggestions.length === 0) return;

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev < suggestions.length - 1 ? prev + 1 : 0
        );
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev > 0 ? prev - 1 : suggestions.length - 1
        );
        break;
      case 'Enter':
        e.preventDefault();
        if (selectedIndex >= 0) {
          handleSuggestionClick(suggestions[selectedIndex]);
        } else {
          handleSubmit(e);
        }
        break;
      case 'Escape':
        setShowSuggestions(false);
        setSelectedIndex(-1);
        break;
    }
  };

  const getSuggestionTypeIcon = (type: string) => {
    switch (type) {
      case 'postal_code':
      case 'postal_code_suggestion':
        return '📮';
      case 'prefecture':
        return '🏛️';
      case 'city':
      case 'city_suggestion':
        return '🏘️';
      default:
        return '📍';
    }
  };

  const getSuggestionTypeLabel = (type: string) => {
    switch (type) {
      case 'postal_code':
      case 'postal_code_suggestion':
        return '郵便番号';
      case 'prefecture':
        return '都道府県';
      case 'city':
      case 'city_suggestion':
        return '市区町村';
      default:
        return '住所';
    }
  };

  return (
    <div className="relative">
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative">
          <MapPin className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
          <input
            ref={inputRef}
            type="text"
            value={value}
            onChange={(e) => onChange(e.target.value)}
            onKeyDown={handleKeyDown}
            onFocus={() => value.length > 1 && setShowSuggestions(suggestions.length > 0)}
            onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
            placeholder={placeholder}
            className="input pl-10 pr-12 text-lg"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !value.trim()}
            className="absolute right-2 top-1/2 transform -translate-y-1/2 btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : (
              <Search className="h-5 w-5" />
            )}
          </button>
        </div>
      </form>

      {/* Suggestions dropdown */}
      {showSuggestions && (
        <div
          ref={suggestionsRef}
          className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-md shadow-lg max-h-80 overflow-y-auto"
        >
          {loadingSuggestions ? (
            <div className="flex items-center justify-center py-4">
              <Loader2 className="h-5 w-5 animate-spin text-gray-400" />
              <span className="ml-2 text-gray-500">候補を検索中...</span>
            </div>
          ) : (
            suggestions.map((suggestion, index) => (
              <div
                key={index}
                onClick={() => handleSuggestionClick(suggestion)}
                className={`flex items-center px-4 py-3 cursor-pointer transition-colors ${
                  index === selectedIndex
                    ? 'bg-japanese-50 border-japanese-200'
                    : 'hover:bg-gray-50'
                } ${index !== suggestions.length - 1 ? 'border-b border-gray-100' : ''}`}
              >
                <span className="text-lg mr-3">
                  {getSuggestionTypeIcon(suggestion.type)}
                </span>
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-medium text-gray-900 truncate">
                    {suggestion.text}
                  </div>
                  <div className="flex items-center text-xs text-gray-500 mt-1">
                    <span className="mr-2">
                      {getSuggestionTypeLabel(suggestion.type)}
                    </span>
                    {suggestion.postal_code && (
                      <span className="bg-gray-100 px-2 py-0.5 rounded text-xs">
                        〒{suggestion.postal_code}
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex items-center ml-2">
                  <div className="text-xs text-gray-400">
                    {suggestion.confidence}%
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
