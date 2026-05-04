import React from 'react';

const Clarity = () => {
  return (
    <main className="w-full max-w-container-max mx-auto px-6 py-8 md:py-12 flex flex-col gap-8">
      <section className="text-center">
        <h1 className="font-headline-lg text-headline-lg text-on-surface mb-4">Clarity</h1>
        <p className="font-body-lg text-body-lg text-on-surface-variant max-w-2xl mx-auto">
          AI-powered medical insights and educational resources to help you better understand your health.
        </p>
      </section>

      <section className="bg-surface-container-lowest border border-outline-variant rounded-xl p-8 shadow-sm text-center">
        <span className="material-symbols-outlined text-6xl text-primary mb-4" style={{ fontVariationSettings: "'FILL' 1" }}>psychology</span>
        <h2 className="font-headline-md text-headline-md text-on-surface mb-2">Coming Soon</h2>
        <p className="font-body-md text-body-md text-on-surface-variant">
          This feature is currently under development. Stay tuned for AI-powered health insights.
        </p>
      </section>
    </main>
  );
};

export default Clarity;
