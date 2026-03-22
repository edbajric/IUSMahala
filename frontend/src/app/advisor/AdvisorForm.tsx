// src/app/advisor/AdvisorForm.tsx
'use client';
import React, { useState } from 'react';
import { fetchAdvisorResponse, AdvisorResponse } from '@/lib/api';

export default function AdvisorForm() {
  const [question, setQuestion] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<AdvisorResponse | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setData(null);
    if (question.trim().length < 10) {
      setError('Question must be at least 10 characters.');
      return;
    }
    setLoading(true);
    try {
      const res = await fetchAdvisorResponse({ question });
      setData(res);
    } catch (err: any) {
      if (err?.detail) setError(err.detail);
      else if (err?.status === 422) setError('String too short (min_length=10)');
      else setError('An error occurred.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <label className="block font-medium">Your Question</label>
      <textarea
        className="w-full border rounded p-2"
        rows={3}
        value={question}
        onChange={e => setQuestion(e.target.value)}
        minLength={10}
        required
        placeholder="Ask the advisor..."
      />
      {error && <div className="text-red-600">{error}</div>}
      <button
        type="submit"
        className="bg-blue-600 text-white px-4 py-2 rounded disabled:opacity-50"
        disabled={loading}
      >
        {loading ? 'The Advisor is thinking...' : 'Ask Advisor'}
      </button>
      {data && (
        <div className="mt-6 p-4 border rounded bg-gray-50">
          <div className="font-semibold text-black mb-2">Advisor Answer:</div>
          <div className="mb-4 text-black">{data.answer}</div>
          {data.metrics ? (
            <>
              <div className="text-xs text-black">Execution Details:</div>
              <ul className="text-xs text-black">
                {data.metrics.latency_metrics && (
                  <li>Latency: {data.metrics.latency_metrics.total_latency}s</li>
                )}
                {data.metrics.cost_metrics && <li>Cost: ${data.metrics.cost_metrics.cost_usd}</li>}
                {data.metrics.accuracy_metrics?.score !== undefined && (
                  <li>Accuracy: {data.metrics.accuracy_metrics.score}</li>
                )}
              </ul>
            </>
          ) : (
            <div className="text-xs text-red-600">No metrics returned.</div>
          )}
        </div>
      )}
    </form>
  );
}
