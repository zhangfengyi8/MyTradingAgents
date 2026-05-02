export interface PortfolioPosition {
  ticker: string;
  company_name: string;
  sector: string;
  weight: number;
  amount: number;
  shares_hint?: number | null;
  rating: string;
  confidence: number;
  risk_level: string;
  reason: string;
}

export interface AnalysisResponse {
  analysis_date: string;
  investment_amount: number;
  risk_profile: string;
  investment_horizon: string;
  market_summary: string;
  recommended_portfolio: PortfolioPosition[];
  cash_ratio: number;
  cash_amount: number;
  buying_instructions: string[];
  risk_disclaimer: string;
  status: string;
  warnings: string[];
}

export interface SyncAnalysisResponse {
  mode: "sync";
  result: AnalysisResponse;
}

export interface AnalysisTaskAccepted {
  task_id: number;
  status: string;
  stage: string;
  progress: number;
  status_message?: string | null;
}

export interface AnalysisTaskStatus {
  task_id: number;
  status: string;
  stage: string;
  progress: number;
  status_message?: string | null;
  result?: AnalysisResponse | null;
  error_message?: string | null;
}
