"""
RiskAgent — quantitative risk analysis using only free tools.
Computes VaR, Sharpe ratio, max drawdown, and volatility via scipy + numpy.
Uses yfinance for data (FREE, no API key).
"""
import asyncio
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import yfinance as yf
from scipy import stats

from app.utils.logger import get_logger

logger = get_logger(__name__)

RISK_FREE_RATE_ANNUAL = 0.05
TRADING_DAYS = 252


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


class RiskAgent:
    """Computes quantitative risk metrics — fully free (yfinance + scipy + numpy)."""

    async def analyze(
        self, symbols: List[str], period: str = "1y"
    ) -> Dict[str, Dict[str, Any]]:
        loop = asyncio.get_event_loop()
        results: Dict[str, Dict[str, Any]] = {}
        for symbol in symbols:
            try:
                rs = await loop.run_in_executor(None, self._compute, symbol, period)
                results[symbol] = rs
            except Exception as exc:
                logger.error("risk_agent.error", symbol=symbol, error=str(exc))
                results[symbol] = self._default(symbol)
        return results

    def _compute(self, symbol: str, period: str) -> Dict[str, Any]:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval="1d", auto_adjust=True)
        if hist.empty or len(hist) < 20:
            return self._default(symbol)

        close = hist["Close"].dropna()
        returns = close.pct_change().dropna()

        mu = float(returns.mean())
        sigma = float(returns.std())

        var_95 = float(stats.norm.ppf(0.05, mu, sigma))
        var_99 = float(stats.norm.ppf(0.01, mu, sigma))
        vol_annual = sigma * np.sqrt(TRADING_DAYS)

        rf_daily = RISK_FREE_RATE_ANNUAL / TRADING_DAYS
        sharpe = ((mu - rf_daily) / sigma) * np.sqrt(TRADING_DAYS) if sigma > 0 else 0.0

        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.cummax()
        max_dd = float(((cumulative - rolling_max) / rolling_max).min())

        beta = self._compute_beta(returns, period)
        score, factors = self._score(_clamp(vol_annual, 0, 2), max_dd, var_99, sharpe, beta)

        level = "low" if score < 25 else "medium" if score < 50 else "high" if score < 75 else "critical"

        return {
            "symbol": symbol,
            "score": round(score, 1),
            "level": level,
            "var_95_pct": round(abs(var_95) * 100, 2),
            "var_99_pct": round(abs(var_99) * 100, 2),
            "sharpe_ratio": round(sharpe, 3) if not np.isnan(sharpe) else None,
            "max_drawdown_pct": round(max_dd * 100, 2),
            "volatility_annual_pct": round(vol_annual * 100, 2),
            "beta": round(beta, 3) if beta is not None else None,
            "risk_factors": factors,
        }

    def _compute_beta(self, asset_returns: pd.Series, period: str) -> Optional[float]:
        try:
            spy = yf.Ticker("SPY").history(period=period, interval="1d", auto_adjust=True)
            if spy.empty:
                return None
            spy_ret = spy["Close"].pct_change().dropna()
            aligned = pd.concat([asset_returns, spy_ret], axis=1, join="inner").dropna()
            if len(aligned) < 20:
                return None
            cov = np.cov(aligned.iloc[:, 0], aligned.iloc[:, 1])
            return float(cov[0, 1] / cov[1, 1])
        except Exception:
            return None

    @staticmethod
    def _score(
        vol: float, max_dd: float, var_99: float, sharpe: float, beta: Optional[float]
    ) -> Tuple[float, List[str]]:
        factors: List[str] = []
        score = 0.0

        # Volatility (0–30)
        if vol < 0.15:
            score += 5
        elif vol < 0.25:
            score += 12
        elif vol < 0.40:
            score += 22
            factors.append(f"High annualized volatility ({vol*100:.1f}%)")
        else:
            score += 30
            factors.append(f"Very high annualized volatility ({vol*100:.1f}%)")

        # Max drawdown (0–30)
        dd = abs(max_dd)
        if dd < 0.10:
            score += 5
        elif dd < 0.20:
            score += 12
        elif dd < 0.35:
            score += 22
            factors.append(f"Significant max drawdown ({dd*100:.1f}%)")
        else:
            score += 30
            factors.append(f"Severe max drawdown ({dd*100:.1f}%)")

        # VaR 99 (0–20)
        va = abs(var_99)
        if va < 0.02:
            score += 3
        elif va < 0.04:
            score += 8
        elif va < 0.07:
            score += 15
            factors.append(f"Elevated 99% VaR ({va*100:.2f}%)")
        else:
            score += 20
            factors.append(f"High tail risk ({va*100:.2f}% daily VaR)")

        # Sharpe (0–20)
        if np.isnan(sharpe) or sharpe < 0:
            score += 20
            factors.append("Negative Sharpe ratio")
        elif sharpe < 0.5:
            score += 15
            factors.append(f"Low Sharpe ratio ({sharpe:.2f})")
        elif sharpe < 1.0:
            score += 8
        else:
            score += 2

        # Beta bonus (0–10)
        if beta is not None:
            if beta > 1.5:
                score += 10
                factors.append(f"High market beta ({beta:.2f})")
            elif beta > 1.2:
                score += 5

        return _clamp(score, 0.0, 100.0), factors

    @staticmethod
    def _default(symbol: str) -> Dict[str, Any]:
        return {
            "symbol": symbol,
            "score": 50.0,
            "level": "medium",
            "var_95_pct": -2.0,
            "var_99_pct": -3.5,
            "sharpe_ratio": None,
            "max_drawdown_pct": -15.0,
            "volatility_annual_pct": 25.0,
            "beta": None,
            "risk_factors": ["Insufficient data"],
        }


risk_agent = RiskAgent()
