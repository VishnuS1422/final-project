/**
 * dashboard.js — SalesIQ Analytics Dashboard
 * Sales Growth Trend Analysis System
 *
 * Responsibilities:
 *  - Fetch /api/dashboard-data and /api/forecast
 *  - Render KPI cards
 *  - Build 7 Chart.js visualisations
 *  - Draw sparkline mini-charts
 *  - Populate forecast table
 */

"use strict";

// ── Global chart registry (for clean destroy on refresh) ────────
const _charts = {};

// ── Chart.js global defaults ────────────────────────────────────
Chart.defaults.color           = "#8b92b8";
Chart.defaults.font.family     = "'DM Mono', monospace";
Chart.defaults.font.size       = 11;
Chart.defaults.plugins.legend.display = false;

// ── Colour palette ───────────────────────────────────────────────
const PALETTE = {
    accent:   "#6366f1",
    green:    "#10b981",
    amber:    "#f59e0b",
    rose:     "#f43f5e",
    cyan:     "#06b6d4",
    pink:     "#ec4899",
    purple:   "#a78bfa",
    orange:   "#fb923c",
};
const COLOR_LIST = Object.values(PALETTE);

// ── Helper: make rgba from hex ───────────────────────────────────
function hex2rgba(hex, alpha) {
    const r = parseInt(hex.slice(1,3), 16);
    const g = parseInt(hex.slice(3,5), 16);
    const b = parseInt(hex.slice(5,7), 16);
    return `rgba(${r},${g},${b},${alpha})`;
}

// ── Helper: format currency ──────────────────────────────────────
function fmt$(n) {
    if (n >= 1e6) return `$${(n/1e6).toFixed(2)}M`;
    if (n >= 1e3) return `$${(n/1e3).toFixed(1)}K`;
    return `$${n.toFixed(2)}`;
}

// ── Helper: destroy existing chart before re-render ─────────────
function mkChart(id, config) {
    if (_charts[id]) _charts[id].destroy();
    const ctx = document.getElementById(id);
    if (!ctx) return null;
    _charts[id] = new Chart(ctx, config);
    return _charts[id];
}

// ── Grid line style ──────────────────────────────────────────────
const GRID = {
    color:     "rgba(255,255,255,.05)",
    drawBorder: false,
};
const TICK = {
    color: "#545b7a",
    font:  { size: 10 },
};

// ──────────────────────────────────────────────────────────────────
// MAIN INIT
// ──────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
});

async function loadDashboard() {
    showLoading(true);
    try {
        const [dashRes, fcRes] = await Promise.all([
            fetch("/api/dashboard-data"),
            fetch("/api/forecast"),
        ]);
        const dashJson = await dashRes.json();
        const fcJson   = await fcRes.json();

        if (!dashJson.success) throw new Error("Dashboard data failed");

        const d  = dashJson.data;
        const fc = fcJson.success ? fcJson.data : null;

        renderKPIs(d.kpis, d.monthly_sales, d.yearly_sales);
        renderSalesTrend(d.monthly_sales);
        renderMovingAvg(d.moving_avg);
        renderRegion(d.region_performance);
        renderCategory(d.category_performance);
        renderTopProducts(d.top_products);
        renderMoMGrowth(d.growth_rate);
        renderYearly(d.yearly_sales);
        if (fc) renderForecast(fc);

        showLoading(false);
    } catch (err) {
        console.error("Dashboard error:", err);
        showLoading(false);
        document.getElementById("chartsSection").innerHTML =
            `<div class="text-center py-5 text-muted"><i class="bi bi-exclamation-triangle fs-2 d-block mb-2"></i>Failed to load dashboard data.</div>`;
        document.getElementById("chartsSection").style.display = "block";
    }
}

function showLoading(on) {
    document.getElementById("loadingState").style.display   = on ? "block" : "none";
    document.getElementById("chartsSection").style.display  = on ? "none"  : "block";
}

// ──────────────────────────────────────────────────────────────────
// KPI CARDS
// ──────────────────────────────────────────────────────────────────
function renderKPIs(kpis, monthly, yearly) {
    if (!kpis) return;

    // Total Sales
    document.getElementById("kpiTotalSales").textContent = fmt$(kpis.total_sales || 0);
    document.getElementById("kpiSalesSub").textContent   = `Margin: ${kpis.profit_margin}%`;

    // Total Profit
    document.getElementById("kpiTotalProfit").textContent = fmt$(kpis.total_profit || 0);
    document.getElementById("kpiProfitSub").textContent   = `Avg order: ${fmt$(kpis.avg_order_value||0)}`;

    // YoY Growth
    const g    = kpis.yoy_growth || 0;
    const gEl  = document.getElementById("kpiGrowth");
    gEl.textContent = (g >= 0 ? "+" : "") + g.toFixed(1) + "%";
    gEl.style.color = g >= 0 ? "#10b981" : "#f43f5e";

    // Total Orders
    document.getElementById("kpiOrders").textContent  = (kpis.total_orders || 0).toLocaleString();
    document.getElementById("kpiOrdersSub").textContent = `${(kpis.total_quantity||0).toLocaleString()} units sold`;

    // Sparklines
    if (monthly && monthly.length) {
        const salesData  = monthly.map(m => m.sales);
        const profitData = monthly.map(m => m.profit);
        mkSparkline("sparkSales",  salesData,  PALETTE.accent);
        mkSparkline("sparkProfit", profitData, PALETTE.green);
    }
}

function mkSparkline(id, data, color) {
    mkChart(id, {
        type: "line",
        data: {
            labels: data.map((_, i) => i),
            datasets: [{
                data,
                borderColor: color,
                borderWidth: 2,
                fill: true,
                backgroundColor: hex2rgba(color, 0.15),
                tension: 0.4,
                pointRadius: 0,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { tooltip: { enabled: false } },
            scales: {
                x: { display: false },
                y: { display: false },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// SALES TREND CHART (Line)
// ──────────────────────────────────────────────────────────────────
function renderSalesTrend(monthly) {
    if (!monthly || !monthly.length) return;
    const labels = monthly.map(m => m.period);
    const sales  = monthly.map(m => m.sales);
    const profit = monthly.map(m => m.profit);

    mkChart("salesTrendChart", {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "Sales",
                    data:  sales,
                    borderColor: PALETTE.accent,
                    backgroundColor: hex2rgba(PALETTE.accent, 0.12),
                    borderWidth: 2.5,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3,
                    pointHoverRadius: 6,
                    pointBackgroundColor: PALETTE.accent,
                },
                {
                    label: "Profit",
                    data:  profit,
                    borderColor: PALETTE.green,
                    backgroundColor: hex2rgba(PALETTE.green, 0.08),
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 2,
                    pointHoverRadius: 5,
                    pointBackgroundColor: PALETTE.green,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: "#8b92b8",
                        boxWidth: 10,
                        usePointStyle: true,
                        pointStyle: "circle",
                    },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    titleColor: "#f0f2ff",
                    bodyColor: "#8b92b8",
                    callbacks: {
                        label: ctx => ` ${ctx.dataset.label}: ${fmt$(ctx.parsed.y)}`,
                    },
                },
            },
            scales: {
                x: { grid: GRID, ticks: { ...TICK, maxTicksLimit: 10, maxRotation: 0 } },
                y: { grid: GRID, ticks: { ...TICK, callback: v => fmt$(v) } },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// MOVING AVERAGE CHART
// ──────────────────────────────────────────────────────────────────
function renderMovingAvg(movAvg) {
    if (!movAvg || !movAvg.length) return;
    const labels = movAvg.map(m => m.period.slice(-5));
    const sales  = movAvg.map(m => m.sales);
    const avg    = movAvg.map(m => m.moving_avg);

    mkChart("movingAvgChart", {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "Sales",
                    data:  sales,
                    borderColor: hex2rgba(PALETTE.cyan, 0.5),
                    borderWidth: 1.5,
                    fill: false,
                    tension: 0.3,
                    pointRadius: 1,
                    pointHoverRadius: 4,
                    borderDash: [4, 4],
                    pointBackgroundColor: PALETTE.cyan,
                },
                {
                    label: "3-Month Avg",
                    data:  avg,
                    borderColor: PALETTE.amber,
                    borderWidth: 2.5,
                    fill: false,
                    tension: 0.4,
                    pointRadius: 3,
                    pointHoverRadius: 6,
                    pointBackgroundColor: PALETTE.amber,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: {
                    display: true,
                    labels: { color: "#8b92b8", boxWidth: 8, usePointStyle: true, pointStyle: "circle" },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    titleColor: "#f0f2ff",
                    bodyColor: "#8b92b8",
                    callbacks: { label: ctx => ` ${ctx.dataset.label}: ${fmt$(ctx.parsed.y)}` },
                },
            },
            scales: {
                x: { grid: GRID, ticks: { ...TICK, maxTicksLimit: 8, maxRotation: 45 } },
                y: { grid: GRID, ticks: { ...TICK, callback: v => fmt$(v) } },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// REGION PERFORMANCE CHART (Doughnut)
// ──────────────────────────────────────────────────────────────────
function renderRegion(regions) {
    if (!regions || !regions.length) return;
    const labels = regions.map(r => r.region);
    const data   = regions.map(r => r.total_sales);
    const colors = [PALETTE.accent, PALETTE.green, PALETTE.amber, PALETTE.pink, PALETTE.cyan];

    mkChart("regionChart", {
        type: "doughnut",
        data: {
            labels,
            datasets: [{
                data,
                backgroundColor: colors.slice(0, labels.length),
                borderWidth: 0,
                hoverOffset: 6,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "68%",
            plugins: {
                legend: {
                    display: true,
                    position: "bottom",
                    labels: { color: "#8b92b8", boxWidth: 10, usePointStyle: true, pointStyle: "circle", padding: 14 },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    callbacks: {
                        label: ctx => ` ${ctx.label}: ${fmt$(ctx.parsed)} (${regions[ctx.dataIndex].share_pct}%)`,
                    },
                },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// CATEGORY PERFORMANCE (Grouped Bar)
// ──────────────────────────────────────────────────────────────────
function renderCategory(cats) {
    if (!cats || !cats.length) return;
    const labels = cats.map(c => c.category);
    const sales  = cats.map(c => c.total_sales);
    const profit = cats.map(c => c.total_profit);

    mkChart("categoryChart", {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "Sales",
                    data:  sales,
                    backgroundColor: hex2rgba(PALETTE.accent, 0.8),
                    borderRadius: 4,
                },
                {
                    label: "Profit",
                    data:  profit,
                    backgroundColor: hex2rgba(PALETTE.green, 0.8),
                    borderRadius: 4,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: { color: "#8b92b8", boxWidth: 8, usePointStyle: true, pointStyle: "circle" },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    callbacks: { label: ctx => ` ${ctx.dataset.label}: ${fmt$(ctx.parsed.y)}` },
                },
            },
            scales: {
                x: { grid: GRID, ticks: { ...TICK, maxRotation: 20 } },
                y: { grid: GRID, ticks: { ...TICK, callback: v => fmt$(v) } },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// TOP 5 PRODUCTS (Horizontal Bar)
// ──────────────────────────────────────────────────────────────────
function renderTopProducts(products) {
    if (!products || !products.length) return;
    const labels  = products.map(p => p.product.length > 22 ? p.product.slice(0,20)+"…" : p.product);
    const sales   = products.map(p => p.total_sales);
    const profits = products.map(p => p.total_profit);

    mkChart("topProductsChart", {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "Sales",
                    data:  sales,
                    backgroundColor: COLOR_LIST.slice(0, sales.length).map(c => hex2rgba(c, 0.8)),
                    borderRadius: 4,
                },
                {
                    label: "Profit",
                    data:  profits,
                    backgroundColor: COLOR_LIST.slice(0, profits.length).map(c => hex2rgba(c, 0.4)),
                    borderRadius: 4,
                },
            ],
        },
        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: { color: "#8b92b8", boxWidth: 8, usePointStyle: true, pointStyle: "circle" },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    callbacks: { label: ctx => ` ${ctx.dataset.label}: ${fmt$(ctx.parsed.x)}` },
                },
            },
            scales: {
                x: { grid: GRID, ticks: { ...TICK, callback: v => fmt$(v) } },
                y: { grid: { ...GRID, drawOnChartArea: false }, ticks: { ...TICK, color: "#f0f2ff" } },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// MONTH-OVER-MONTH GROWTH % (Bar — positive/negative)
// ──────────────────────────────────────────────────────────────────
function renderMoMGrowth(growth) {
    if (!growth || !growth.length) return;

    // Filter rows that have a growth value (first row is null)
    const series = growth.filter(g => g.growth !== null);
    const labels = series.map(g => g.period.slice(-5));
    const data   = series.map(g => g.growth);
    const colors = data.map(v => v >= 0 ? hex2rgba(PALETTE.green, 0.8) : hex2rgba(PALETTE.rose, 0.8));

    mkChart("momGrowthChart", {
        type: "bar",
        data: {
            labels,
            datasets: [{
                label: "MoM Growth %",
                data,
                backgroundColor: colors,
                borderRadius: 3,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    callbacks: {
                        label: ctx => ` ${ctx.parsed.y >= 0 ? "▲" : "▼"} ${Math.abs(ctx.parsed.y).toFixed(1)}%`,
                    },
                },
            },
            scales: {
                x: { grid: GRID, ticks: { ...TICK, maxTicksLimit: 12, maxRotation: 45 } },
                y: {
                    grid: GRID,
                    ticks: { ...TICK, callback: v => v.toFixed(0) + "%" },
                },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// YEARLY SALES COMPARISON (Bar)
// ──────────────────────────────────────────────────────────────────
function renderYearly(yearly) {
    if (!yearly || !yearly.length) return;
    const labels = yearly.map(y => String(y.year));
    const sales  = yearly.map(y => y.sales);
    const profit = yearly.map(y => y.profit);

    mkChart("yearlyChart", {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label:           "Sales",
                    data:            sales,
                    backgroundColor: hex2rgba(PALETTE.accent, 0.8),
                    borderRadius:    6,
                },
                {
                    label:           "Profit",
                    data:            profit,
                    backgroundColor: hex2rgba(PALETTE.green, 0.8),
                    borderRadius:    6,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: { color: "#8b92b8", boxWidth: 8, usePointStyle: true, pointStyle: "circle" },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    callbacks: { label: ctx => ` ${ctx.dataset.label}: ${fmt$(ctx.parsed.y)}` },
                },
            },
            scales: {
                x: { grid: GRID, ticks: TICK },
                y: { grid: GRID, ticks: { ...TICK, callback: v => fmt$(v) } },
            },
        },
    });
}

// ──────────────────────────────────────────────────────────────────
// FORECAST CHART (Line — actual + fitted + predicted)
// ──────────────────────────────────────────────────────────────────
function renderForecast(fc) {
    if (!fc || !fc.historical) return;

    const hist   = fc.historical;
    const pred   = fc.forecast;
    const info   = fc.model_info || {};

    // Labels: all historical periods + forecast periods
    const allLabels = [
        ...hist.map(h => h.period),
        ...pred.map(p => p.period),
    ];

    // Actual data (null for forecast months)
    const actualData = [
        ...hist.map(h => h.actual),
        ...pred.map(() => null),
    ];

    // Fitted line (historical regression fit)
    const fittedData = [
        ...hist.map(h => h.fitted),
        ...pred.map(() => null),
    ];

    // Predicted values (null for historical months)
    const predictedData = [
        ...hist.map(() => null),
        ...pred.map(p => p.predicted),
    ];

    // Bridge: connect last actual to first predicted
    if (hist.length && pred.length) {
        predictedData[hist.length - 1] = hist[hist.length - 1].actual;
    }

    mkChart("forecastChart", {
        type: "line",
        data: {
            labels: allLabels,
            datasets: [
                {
                    label: "Actual Sales",
                    data:  actualData,
                    borderColor: PALETTE.accent,
                    backgroundColor: hex2rgba(PALETTE.accent, 0.1),
                    borderWidth: 2.5,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 2,
                    pointHoverRadius: 6,
                    pointBackgroundColor: PALETTE.accent,
                    spanGaps: false,
                },
                {
                    label: "Regression Fit",
                    data:  fittedData,
                    borderColor: hex2rgba(PALETTE.cyan, 0.6),
                    borderWidth: 1.5,
                    borderDash: [6, 4],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 0,
                    spanGaps: false,
                },
                {
                    label: "Forecast",
                    data:  predictedData,
                    borderColor: PALETTE.amber,
                    backgroundColor: hex2rgba(PALETTE.amber, 0.08),
                    borderWidth: 2.5,
                    borderDash: [8, 4],
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointHoverRadius: 8,
                    pointBackgroundColor: PALETTE.amber,
                    pointBorderColor: "#161929",
                    pointBorderWidth: 2,
                    spanGaps: true,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: {
                    display: true,
                    position: "top",
                    labels: {
                        color: "#8b92b8",
                        boxWidth: 10,
                        usePointStyle: true,
                        pointStyle: "circle",
                        padding: 20,
                    },
                },
                tooltip: {
                    backgroundColor: "#161929",
                    borderColor: "rgba(255,255,255,.1)",
                    borderWidth: 1,
                    titleColor: "#f0f2ff",
                    bodyColor: "#8b92b8",
                    callbacks: {
                        label: ctx => ctx.parsed.y !== null
                            ? ` ${ctx.dataset.label}: ${fmt$(ctx.parsed.y)}`
                            : null,
                    },
                },
            },
            scales: {
                x: {
                    grid: GRID,
                    ticks: { ...TICK, maxTicksLimit: 14, maxRotation: 45 },
                },
                y: {
                    grid: GRID,
                    ticks: { ...TICK, callback: v => fmt$(v) },
                },
            },
        },
    });

    // R² score badge
    if (info.r2_score !== undefined) {
        const r2El = document.getElementById("r2Score");
        if (r2El) {
            r2El.textContent = `R² = ${info.r2_score}  •  Trend: ${info.trend}`;
        }
    }

    // Forecast table
    if (pred.length) {
        const lastActual = hist.length ? hist[hist.length - 1].actual : 0;
        const tbody = document.getElementById("forecastTbody");
        if (tbody) {
            tbody.innerHTML = pred.map(p => {
                const diff    = p.predicted - lastActual;
                const diffPct = lastActual ? ((diff / lastActual) * 100).toFixed(1) : "—";
                const cls     = diff >= 0 ? "forecast-up" : "forecast-down";
                const arrow   = diff >= 0 ? "▲" : "▼";
                return `<tr>
                    <td>${p.period}</td>
                    <td style="font-weight:700;color:#f0f2ff">${fmt$(p.predicted)}</td>
                    <td class="${cls}">${arrow} ${Math.abs(diffPct)}%</td>
                </tr>`;
            }).join("");
        }
    }
}
