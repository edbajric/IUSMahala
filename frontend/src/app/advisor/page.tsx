import React from 'react';
import AdvisorForm from './AdvisorForm';

export const metadata = {
  title: 'Agentic Advisor',
  description: 'Ask the AI Advisor and view execution metrics.',
};

export default function AdvisorPage() {
  return (
    <main className="max-w-2xl mx-auto py-10 px-4">
      <h1 className="text-3xl font-bold mb-4">Agentic Advisor</h1>
      <AdvisorForm />
    </main>
  );
}
