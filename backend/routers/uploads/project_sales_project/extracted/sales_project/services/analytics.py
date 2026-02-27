"""
services/analytics.py — Data Analytics & Forecasting Engine
Sales Growth Trend Analysis System

Provides:
  - AnalyticsService.build_dashboard_data()  → full KPI + chart payload
  - AnalyticsService.build_forecast()        → 6-month linear regression forecast
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


class AnalyticsService:
    """
    Stateless analytics service.
    All methods are @staticmethod — instantiate or call directly.
    """

    # ──────────────────────────────────────────────────────────
    # Public entry points
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def build_dashboard_data(rows: list[dict]) -> dict:
        """
        Convert raw DB rows into a structured analytics payload.

        Args:
            rows: list of dicts from SaleModel.get_all_raw()

        Returns:
            dict with keys: kpis, monthly_sales, yearly_sales,
                            growth_rate, moving_avg, top_products,
                            region_performance, category_performance
        """
        if not rows:
            return AnalyticsService._empty_response()

        df = AnalyticsService._prepare_dataframe(rows)

        return {
            "kpis":                 AnalyticsService._compute_kpis(df),
            "monthly_sales":        AnalyticsService._monthly_sales(df),
            "yearly_sales":         AnalyticsService._yearly_sales(df),
            "growth_rate":          AnalyticsService._mom_growth(df),
            "moving_avg":           AnalyticsService._moving_average(df),
            "top_products":         AnalyticsService._top_products(df),
            "region_performance":   AnalyticsService._region_performance(df),
            "category_performance": AnalyticsService._category_performance(df),
        }

    @staticmethod
    def build_forecast(rows: list[dict]) -> dict:
        """
        Train linear regression on monthly sales and predict next 6 months.

        Returns:
            dict with keys: historical, forecast, model_info
        """
        if not rows:
            return {"historical": [], "forecast": [], "model_info": {}}

        df = AnalyticsService._prepare_dataframe(rows)

        monthly = (
            df.groupby("year_month")["sales_amount"]
            .sum()
            .reset_index()
            .sort_values("year_month")
        )

        if len(monthly) < 3:
            return {"historical": [], "forecast": [], "model_info": {}}

        # Encode months as integer index for regression
        monthly["t"] = range(len(monthly))
        X = monthly[["t"]].values
        y = monthly["sales_amount"].values

        model = LinearRegression()
        model.fit(X, y)

        r2_score = float(model.score(X, y))

        # Build historical series
        historical = [
            {
                "period": str(row["year_month"]),
                "actual": round(float(row["sales_amount"]), 2),
                "fitted": round(float(model.predict([[row["t"]]])[0]), 2),
            }
            for _, row in monthly.iterrows()
        ]

        # Forecast next 6 months
        last_t      = int(monthly["t"].max())
        last_period = monthly["year_month"].max()

        forecast = []
        for i in range(1, 7):
            future_t      = last_t + i
            future_period = last_period + i  # pd.Period arithmetic
            predicted     = max(0.0, float(model.predict([[future_t]])[0]))
            forecast.append({
                "period":    str(future_period),
                "predicted": round(predicted, 2),
            })

        return {
            "historical": historical,
            "forecast":   forecast,
            "model_info": {
                "r2_score":   round(r2_score, 4),
                "slope":      round(float(model.coef_[0]), 2),
                "intercept":  round(float(model.intercept_), 2),
                "trend":      "upward" if model.coef_[0] > 0 else "downward",
            },
        }

    # ──────────────────────────────────────────────────────────
    # Private helpers — dataframe prep
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def _prepare_dataframe(rows: list[dict]) -> pd.DataFrame:
        df = pd.DataFrame(rows)

        # Coerce types
        df["order_date"]   = pd.to_datetime(df["order_date"])
        df["sales_amount"] = pd.to_numeric(df["sales_amount"], errors="coerce").fillna(0)
        df["profit"]       = pd.to_numeric(df["profit"],       errors="coerce").fillna(0)
        df["quantity"]     = pd.to_numeric(df["quantity"],     errors="coerce").fillna(0)

        # Derived time columns
        df["year"]       = df["order_date"].dt.year
        df["month"]      = df["order_date"].dt.month
        df["year_month"] = df["order_date"].dt.to_period("M")

        return df

    # ──────────────────────────────────────────────────────────
    # Private helpers — KPIs
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def _compute_kpis(df: pd.DataFrame) -> dict:
        total_sales    = float(df["sales_amount"].sum())
        total_profit   = float(df["profit"].sum())
        total_quantity = int(df["quantity"].sum())
        total_orders   = int(df["id"].nunique())

        # YoY growth — compare last two full years
        yearly = df.groupby("year")["sales_amount"].sum().sort_index()
        yoy_growth = 0.0
        if len(yearly) >= 2:
            prev  = float(yearly.iloc[-2])
            curr  = float(yearly.iloc[-1])
            if prev > 0:
                yoy_growth = round((curr - prev) / prev * 100, 2)

        profit_margin = round(total_profit / total_sales * 100, 2) if total_sales else 0

        return {
            "total_sales":    round(total_sales,    2),
            "total_profit":   round(total_profit,   2),
            "total_orders":   total_orders,
            "total_quantity": total_quantity,
            "yoy_growth":     yoy_growth,
            "profit_margin":  profit_margin,
            "avg_order_value": round(total_sales / total_orders, 2) if total_orders else 0,
        }

    # ──────────────────────────────────────────────────────────
    # Private helpers — aggregations
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def _monthly_sales(df: pd.DataFrame) -> list[dict]:
        monthly = (
            df.groupby("year_month")
            .agg(sales=("sales_amount", "sum"), profit=("profit", "sum"), orders=("id", "count"))
            .reset_index()
            .sort_values("year_month")
        )
        return [
            {
                "period": str(r["year_month"]),
                "sales":  round(float(r["sales"]),  2),
                "profit": round(float(r["profit"]), 2),
                "orders": int(r["orders"]),
            }
            for _, r in monthly.iterrows()
        ]

    @staticmethod
    def _yearly_sales(df: pd.DataFrame) -> list[dict]:
        yearly = (
            df.groupby("year")
            .agg(sales=("sales_amount", "sum"), profit=("profit", "sum"), orders=("id", "count"))
            .reset_index()
        )
        return [
            {
                "year":   int(r["year"]),
                "sales":  round(float(r["sales"]),  2),
                "profit": round(float(r["profit"]), 2),
                "orders": int(r["orders"]),
            }
            for _, r in yearly.iterrows()
        ]

    @staticmethod
    def _mom_growth(df: pd.DataFrame) -> list[dict]:
        """Month-over-Month growth percentage."""
        monthly = (
            df.groupby("year_month")["sales_amount"].sum()
            .reset_index()
            .sort_values("year_month")
        )
        monthly["growth"] = monthly["sales_amount"].pct_change() * 100

        result = []
        for _, r in monthly.iterrows():
            growth = r["growth"]
            result.append({
                "period": str(r["year_month"]),
                "sales":  round(float(r["sales_amount"]), 2),
                "growth": round(float(growth), 2) if pd.notna(growth) else None,
            })
        return result

    @staticmethod
    def _moving_average(df: pd.DataFrame, window: int = 3) -> list[dict]:
        """3-month rolling average of sales."""
        monthly = (
            df.groupby("year_month")["sales_amount"].sum()
            .reset_index()
            .sort_values("year_month")
        )
        monthly["moving_avg"] = monthly["sales_amount"].rolling(window=window).mean()

        return [
            {
                "period":     str(r["year_month"]),
                "sales":      round(float(r["sales_amount"]), 2),
                "moving_avg": round(float(r["moving_avg"]), 2) if pd.notna(r["moving_avg"]) else None,
            }
            for _, r in monthly.iterrows()
        ]

    @staticmethod
    def _top_products(df: pd.DataFrame, n: int = 5) -> list[dict]:
        top = (
            df.groupby("product_name")
            .agg(total_sales=("sales_amount", "sum"), total_profit=("profit", "sum"),
                 total_orders=("id", "count"))
            .sort_values("total_sales", ascending=False)
            .head(n)
            .reset_index()
        )
        return [
            {
                "product":      r["product_name"],
                "total_sales":  round(float(r["total_sales"]),  2),
                "total_profit": round(float(r["total_profit"]), 2),
                "total_orders": int(r["total_orders"]),
            }
            for _, r in top.iterrows()
        ]

    @staticmethod
    def _region_performance(df: pd.DataFrame) -> list[dict]:
        region = (
            df.groupby("region")
            .agg(total_sales=("sales_amount", "sum"), total_profit=("profit", "sum"),
                 total_orders=("id", "count"))
            .reset_index()
            .sort_values("total_sales", ascending=False)
        )
        total = float(region["total_sales"].sum()) or 1
        return [
            {
                "region":       r["region"],
                "total_sales":  round(float(r["total_sales"]),  2),
                "total_profit": round(float(r["total_profit"]), 2),
                "total_orders": int(r["total_orders"]),
                "share_pct":    round(float(r["total_sales"]) / total * 100, 2),
            }
            for _, r in region.iterrows()
        ]

    @staticmethod
    def _category_performance(df: pd.DataFrame) -> list[dict]:
        cat = (
            df.groupby("category")
            .agg(total_sales=("sales_amount", "sum"), total_profit=("profit", "sum"),
                 total_orders=("id", "count"))
            .reset_index()
            .sort_values("total_sales", ascending=False)
        )
        return [
            {
                "category":     r["category"],
                "total_sales":  round(float(r["total_sales"]),  2),
                "total_profit": round(float(r["total_profit"]), 2),
                "total_orders": int(r["total_orders"]),
                "margin_pct":   round(float(r["total_profit"]) / float(r["total_sales"]) * 100, 2)
                                if float(r["total_sales"]) > 0 else 0,
            }
            for _, r in cat.iterrows()
        ]

    @staticmethod
    def _empty_response() -> dict:
        return {
            "kpis":                 {},
            "monthly_sales":        [],
            "yearly_sales":         [],
            "growth_rate":          [],
            "moving_avg":           [],
            "top_products":         [],
            "region_performance":   [],
            "category_performance": [],
        }
