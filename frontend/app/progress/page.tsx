import { Suspense } from "react";

import ProgressClient from "./ProgressClient";

export const dynamic = "force-dynamic";

const ProgressPage = () => {
  return (
    <Suspense
      fallback={
        <main className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
          <p className="animate-pulse text-lg">正在准备分析上下文...</p>
        </main>
      }
    >
      <ProgressClient />
    </Suspense>
  );
};

export default ProgressPage;
