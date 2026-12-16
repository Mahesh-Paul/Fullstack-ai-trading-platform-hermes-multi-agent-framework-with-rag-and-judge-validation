import os
import sys
import time
from typing import TypedDict

HERMES_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERMES_DIR not in sys.path:
    sys.path.insert(0, HERMES_DIR)

import pandas as pd
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

from agents.news_analysis import analyze_news
from agents.sim_trading_analyst import generate_signal
from agents.risk_analyst import assess_risk
from agents.manager import make_final_decision
from agents.judge_agent import evaluate_all_agents

load_dotenv(os.path.join(HERMES_DIR, ".env"))


class HermesPipelineState(TypedDict):
    ticker: str
    news_analysis: str
    trading_signal: str
    risk_assessment: str
    final_decision: str
    judge_result: dict


def _to_text(val) -> str:
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        return " ".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in val)
    if isinstance(val, dict):
        return val.get("text", str(val))
    return str(val)


def _load_backtest_row(ticker: str) -> dict:
    bt_path = os.path.join(HERMES_DIR, "data", "storage", "backtest_results.csv")
    df = pd.read_csv(bt_path)
    row = df[df["ticker"] == ticker].iloc[0]
    return {
        "total_return": float(row["total_return"]),
        "sharpe_ratio": float(row["sharpe_ratio"]),
        "max_drawdown": float(row["max_drawdown"]),
    }


def news_analyst_node(state: HermesPipelineState) -> dict:
    res = analyze_news(state["ticker"])
    text = _to_text(res["analysis"]) if res else "No news found"
    return {"news_analysis": text}


def sim_trading_node(state: HermesPipelineState) -> dict:
    bt = _load_backtest_row(state["ticker"])
    res = generate_signal(state["ticker"], state["news_analysis"], bt)
    return {"trading_signal": _to_text(res["signal"])}


def risk_analyst_node(state: HermesPipelineState) -> dict:
    bt = _load_backtest_row(state["ticker"])
    res = assess_risk(state["ticker"], state["trading_signal"], bt)
    return {"risk_assessment": _to_text(res["risk_assessment"])}


def manager_node(state: HermesPipelineState) -> dict:
    res = make_final_decision(
        state["ticker"],
        state["news_analysis"],
        state["trading_signal"],
        state["risk_assessment"],
    )
    return {"final_decision": _to_text(res["final_decision"])}


def judge_node(state: HermesPipelineState) -> dict:
    res = evaluate_all_agents(
        ticker=state["ticker"],
        news_analysis=state["news_analysis"],
        technical_signal=state["trading_signal"],
        risk_assessment=state["risk_assessment"],
        final_decision=state["final_decision"],
    )
    return {"judge_result": res}


def build_hermes_graph():
    workflow = StateGraph(HermesPipelineState)
    workflow.add_node("news_analyst", news_analyst_node)
    workflow.add_node("sim_trading", sim_trading_node)
    workflow.add_node("risk_analyst", risk_analyst_node)
    workflow.add_node("manager", manager_node)
    workflow.add_node("judge", judge_node)

    workflow.set_entry_point("news_analyst")
    workflow.add_edge("news_analyst", "sim_trading")
    workflow.add_edge("sim_trading", "risk_analyst")
    workflow.add_edge("risk_analyst", "manager")
    workflow.add_edge("manager", "judge")
    workflow.add_edge("judge", END)
    return workflow.compile()


if __name__ == "__main__":
    import re
    base_dir = os.path.dirname(HERMES_DIR)
    paper_assets = os.path.join(base_dir, "paper_assets")
    os.makedirs(paper_assets, exist_ok=True)

    # Ensure relative paths inside existing agent modules resolve from HERMES_DIR
    os.chdir(HERMES_DIR)

    app = build_hermes_graph()
    mermaid_str = app.get_graph().draw_mermaid()
    mmd_path = os.path.join(paper_assets, "langgraph_pipeline.mmd")
    with open(mmd_path, "w", encoding="utf-8") as f:
        f.write(mermaid_str)
    print(f"Saved Mermaid graph to {mmd_path}")

    try:
        png_bytes = app.get_graph().draw_mermaid_png()
        png_path = os.path.join(paper_assets, "langgraph_pipeline.png")
        with open(png_path, "wb") as f:
            f.write(png_bytes)
        print(f"Saved LangGraph PNG to {png_path}")
    except Exception as e:
        print(f"draw_mermaid_png skipped/unavailable: {e}")

    existing_df = pd.read_csv(os.path.join(HERMES_DIR, "data", "storage", "final_decisions.csv"))
    rows = []
    for t in ["AAPL", "MSFT", "GOOGL", "META", "NVDA"]:
        t0 = time.perf_counter()
        out = app.invoke({"ticker": t})
        elapsed = time.perf_counter() - t0

        new_dec = out["final_decision"]
        m_act = re.search(r"Final Action:\s*(BUY|SELL|HOLD)", new_dec, re.I)
        m_sz = re.search(r"Position Size:\s*([0-9]+%)", new_dec, re.I)
        new_act = m_act.group(1).upper() if m_act else "N/A"
        new_sz = m_sz.group(1) if m_sz else "N/A"

        old_raw = _to_text(existing_df[existing_df["ticker"] == t].iloc[0]["final_decision"])
        om_act = re.search(r"Final Action:\s*(BUY|SELL|HOLD)", old_raw, re.I)
        om_sz = re.search(r"Position Size:\s*([0-9]+%)", old_raw, re.I)
        old_act = om_act.group(1).upper() if om_act else "N/A"
        old_sz = om_sz.group(1) if om_sz else "N/A"

        jr = out["judge_result"]
        rows.append({
            "ticker": t,
            "runtime_sec": round(elapsed, 2),
            "new_action": new_act,
            "new_size": new_sz,
            "old_action": old_act,
            "old_size": old_sz,
            "action_match": new_act == old_act,
            "size_match": new_sz == old_sz,
            "judge_s_final": jr.get("s_final"),
            "judge_verdict": str(jr.get("verdict", "")).split("\n")[0].strip(),
            "new_final_decision": new_dec,
        })
        print(f"{t}: {elapsed:.2f}s | New={new_act} ({new_sz}) vs Old={old_act} ({old_sz}) | Judge={jr.get('s_final')} ({rows[-1]['judge_verdict']})")
        time.sleep(2)

    out_csv = os.path.join(paper_assets, "langgraph_pipeline_results.csv")
    pd.DataFrame(rows).to_csv(out_csv, index=False)
    print(f"Saved LangGraph run results to {out_csv}")
