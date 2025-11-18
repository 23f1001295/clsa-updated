"use client";
import React, { useState, useEffect } from "react";
import axios from "axios";

interface TickerSuggestion {
  ticker: string;
  name: string;
}

interface TickerInputProps {
  onTickerSelect: (ticker: string, companyName?: string) => void;
  initialTicker?: string;
}

export default function TickerInput({ onTickerSelect, initialTicker = "" }: TickerInputProps) {
  const [ticker, setTicker] = useState(initialTicker);
  const [suggestions, setSuggestions] = useState<TickerSuggestion[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (ticker.length >= 2) {
      // In production, call backend autocomplete endpoint
      // For now, use local suggestions
      const commonTickers = [
        { ticker: "AAPL", name: "Apple Inc." },
        { ticker: "MSFT", name: "Microsoft Corporation" },
        { ticker: "GOOGL", name: "Alphabet Inc." },
        { ticker: "AMZN", name: "Amazon.com Inc." },
        { ticker: "RIL", name: "Reliance Industries Limited" },
        { ticker: "TSLA", name: "Tesla Inc." },
        { ticker: "META", name: "Meta Platforms Inc." },
      ];
      
      const filtered = commonTickers.filter(
        t => t.ticker.toLowerCase().includes(ticker.toUpperCase()) ||
             t.name.toLowerCase().includes(ticker.toLowerCase())
      );
      setSuggestions(filtered);
      setShowSuggestions(filtered.length > 0);
    } else {
      setSuggestions([]);
      setShowSuggestions(false);
    }
  }, [ticker]);

  const handleSelect = (suggestion: TickerSuggestion) => {
    setTicker(suggestion.ticker);
    setShowSuggestions(false);
    onTickerSelect(suggestion.ticker, suggestion.name);
  };

  const handleSubmit = () => {
    if (ticker.trim()) {
      onTickerSelect(ticker.toUpperCase());
    }
  };

  return (
    <div className="relative w-full">
      <div className="flex gap-2">
        <div className="flex-1 relative">
          <input
            type="text"
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            onKeyPress={(e) => e.key === "Enter" && handleSubmit()}
            onFocus={() => setShowSuggestions(suggestions.length > 0)}
            placeholder="Enter ticker symbol (e.g., AAPL, RIL)"
            className="w-full border border-gray-300 rounded-md px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          {showSuggestions && suggestions.length > 0 && (
            <div className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-md shadow-lg max-h-60 overflow-auto">
              {suggestions.map((suggestion, idx) => (
                <div
                  key={idx}
                  onClick={() => handleSelect(suggestion)}
                  className="px-4 py-2 hover:bg-gray-100 cursor-pointer"
                >
                  <div className="font-semibold">{suggestion.ticker}</div>
                  <div className="text-sm text-gray-600">{suggestion.name}</div>
                </div>
              ))}
            </div>
          )}
        </div>
        <button
          onClick={handleSubmit}
          disabled={!ticker.trim() || loading}
          className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          Generate Report
        </button>
      </div>
    </div>
  );
}

