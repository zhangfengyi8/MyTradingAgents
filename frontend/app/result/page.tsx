import { Suspense } from "react";

import ResultClient from "./ResultClient";

export const dynamic = "force-dynamic";

const ResultPage = () => {
  return (
    <Suspense
      fallback={
        <main className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100 p-6">
          <p className="animate-pulse text-lg">正在准备结果页面...</p>
        </main>
      }
    >
      <ResultClient />
    </Suspense>
  );
};

export default ResultPage;
