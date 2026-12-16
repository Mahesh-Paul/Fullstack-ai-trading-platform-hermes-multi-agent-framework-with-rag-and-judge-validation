export type AnalysisMode = "investing" | "trading";

export interface JudgeEvaluation {
  ticker?: string;
  s_risk: number;
  s_accuracy: number;
  s_reasoning: number;
  s_overall: number;
  s_final: number;
  s_final_pct?: number;
  verdict?: string;
  rating?: string;
  predicted_action?: string;
  actual_movement?: string;
  executive_summary?: string;
}

export interface AnalysisResult {
  ticker: string;
  mode: AnalysisMode;
  analysis: string;
  news?: string;
  current_price?: number;
  rsi?: number | null;
  macd?: number | null;
  supertrend?: string;
  judge?: JudgeEvaluation;
}

export interface SignalRecord {
  ticker: string;
  final_decision: string;
}

export interface BacktestRecord {
  ticker: string;
  total_return: number;
  sharpe_ratio: number;
  max_drawdown: number;
}

export interface RiskRecord {
  ticker: string;
  risk_assessment: string;
}
