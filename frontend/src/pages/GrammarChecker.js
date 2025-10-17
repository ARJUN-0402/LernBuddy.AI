import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import { grammarAPI } from '../services/api';
import {
  MessageSquare,
  CheckCircle,
  AlertCircle,
  Lightbulb,
  RotateCcw,
  Copy,
  Volume2
} from 'lucide-react';

const GrammarChecker = () => {
  const { user } = useAuth();
  const [inputText, setInputText] = useState('');
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [history, setHistory] = useState([]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;

    setIsLoading(true);
    setError('');

    try {
      const response = await grammarAPI.correctText(inputText);
      setResult(response.data);

      // Add to history
      const newEntry = {
        id: Date.now(),
        original: inputText,
        corrected: response.data.corrected_text,
        timestamp: new Date(),
        confidence: response.data.confidence
      };
      setHistory([newEntry, ...history.slice(0, 9)]); // Keep last 10

    } catch (err) {
      setError('Error checking grammar. Please try again.');
      console.error('Grammar check error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClear = () => {
    setInputText('');
    setResult(null);
    setError('');
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    // You could add a toast notification here
  };

  const speakText = (text) => {
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = 'de-DE';
      utterance.rate = 0.8;
      speechSynthesis.speak(utterance);
    }
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-600';
    if (confidence >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getConfidenceLabel = (confidence) => {
    if (confidence >= 0.8) return 'Excellent';
    if (confidence >= 0.6) return 'Good';
    return 'Needs improvement';
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Content */}
        <div className="lg:col-span-2">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              AI Grammar Checker
            </h1>
            <p className="text-gray-600">
              Get instant feedback on your German sentences with AI-powered grammar correction
            </p>
          </motion.div>

          {/* Input Form */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="card mb-8"
          >
            <form onSubmit={handleSubmit}>
              <div className="mb-4">
                <label htmlFor="german-text" className="block text-sm font-medium text-gray-700 mb-2">
                  Enter your German text
                </label>
                <textarea
                  id="german-text"
                  rows={6}
                  className="input-field resize-none"
                  placeholder="Type your German sentence here... (e.g., 'Ich bin ein Student und ich studiere Deutsch.')"
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                />
              </div>

              <div className="flex space-x-4">
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  type="submit"
                  disabled={isLoading || !inputText.trim()}
                  className="btn-primary flex items-center space-x-2 flex-1"
                >
                  {isLoading ? (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  ) : (
                    <MessageSquare className="w-4 h-4" />
                  )}
                  <span>{isLoading ? 'Checking...' : 'Check Grammar'}</span>
                </motion.button>

                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  type="button"
                  onClick={handleClear}
                  className="btn-secondary flex items-center space-x-2"
                >
                  <RotateCcw className="w-4 h-4" />
                  <span>Clear</span>
                </motion.button>
              </div>
            </form>
          </motion.div>

          {/* Results */}
          {result && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="card mb-8"
            >
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-900">Correction Results</h2>
                <div className={`flex items-center space-x-2 ${getConfidenceColor(result.confidence)}`}>
                  <CheckCircle className="w-5 h-5" />
                  <span className="font-medium">
                    {getConfidenceLabel(result.confidence)} ({Math.round(result.confidence * 100)}%)
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Original */}
                <div>
                  <h3 className="font-medium text-gray-900 mb-2">Original Text</h3>
                  <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-gray-900">{result.original_text}</p>
                  </div>
                </div>

                {/* Corrected */}
                <div>
                  <h3 className="font-medium text-gray-900 mb-2">Corrected Text</h3>
                  <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <p className="text-gray-900">{result.corrected_text}</p>
                    <div className="mt-2 flex space-x-2">
                      <button
                        onClick={() => copyToClipboard(result.corrected_text)}
                        className="text-xs text-gray-600 hover:text-gray-800 flex items-center space-x-1"
                      >
                        <Copy className="w-3 h-3" />
                        <span>Copy</span>
                      </button>
                      <button
                        onClick={() => speakText(result.corrected_text)}
                        className="text-xs text-gray-600 hover:text-gray-800 flex items-center space-x-1"
                      >
                        <Volume2 className="w-3 h-3" />
                        <span>Speak</span>
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              {/* Corrections */}
              {result.corrections && result.corrections.length > 0 && (
                <div className="mt-6">
                  <h3 className="font-medium text-gray-900 mb-3">Specific Corrections</h3>
                  <div className="space-y-3">
                    {result.corrections.map((correction, index) => (
                      <div key={index} className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                        <div className="flex items-start space-x-2">
                          <AlertCircle className="w-5 h-5 text-blue-600 mt-0.5" />
                          <div className="flex-1">
                            <p className="text-sm text-gray-600 mb-1">
                              <strong>Issue:</strong> {correction.message}
                            </p>
                            {correction.original && correction.suggestion && (
                              <p className="text-sm text-gray-900">
                                <span className="text-red-600 line-through">{correction.original}</span>
                                {' → '}
                                <span className="text-green-600 font-medium">{correction.suggestion}</span>
                              </p>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Explanation */}
              {result.explanation && (
                <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <div className="flex items-start space-x-2">
                    <Lightbulb className="w-5 h-5 text-yellow-600 mt-0.5" />
                    <div>
                      <h4 className="font-medium text-gray-900 mb-1">Explanation</h4>
                      <p className="text-sm text-gray-700">{result.explanation}</p>
                    </div>
                  </div>
                </div>
              )}
            </motion.div>
          )}

          {/* Error Display */}
          {error && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              className="card border-red-200 bg-red-50"
            >
              <div className="flex items-center space-x-2">
                <AlertCircle className="w-5 h-5 text-red-600" />
                <p className="text-red-600">{error}</p>
              </div>
            </motion.div>
          )}
        </div>

        {/* Sidebar - History */}
        <div>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="card"
          >
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Checks</h2>
            {history.length === 0 ? (
              <p className="text-gray-500 text-sm">No recent checks</p>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {history.map((entry) => (
                  <div
                    key={entry.id}
                    className="p-3 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50"
                    onClick={() => {
                      setInputText(entry.original);
                      setResult({
                        original_text: entry.original,
                        corrected_text: entry.corrected,
                        confidence: entry.confidence,
                        corrections: [],
                        explanation: ''
                      });
                    }}
                  >
                    <p className="text-sm text-gray-900 line-clamp-2 mb-1">
                      {entry.original}
                    </p>
                    <div className="flex items-center justify-between">
                      <span className={`text-xs ${getConfidenceColor(entry.confidence)}`}>
                        {Math.round(entry.confidence * 100)}%
                      </span>
                      <span className="text-xs text-gray-500">
                        {entry.timestamp.toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </motion.div>

          {/* Tips */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="card mt-6"
          >
            <h3 className="font-semibold text-gray-900 mb-3">💡 Tips for Better Results</h3>
            <ul className="text-sm text-gray-600 space-y-2">
              <li>• Write complete sentences for better analysis</li>
              <li>• Include proper punctuation</li>
              <li>• Try different sentence structures</li>
              <li>• Use the audio feature to practice pronunciation</li>
            </ul>
          </motion.div>
        </div>
      </div>
    </div>
  );
};

export default GrammarChecker;