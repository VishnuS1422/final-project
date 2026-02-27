import React from "react";
import {
    RadarChart,
    PolarGrid,
    PolarAngleAxis,
    PolarRadiusAxis,
    Radar,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Cell,
} from "recharts";

/**
 * Dimension label mappings for display.
 */
const DIMENSION_LABELS = {
    originality: "Originality",
    backend_reality: "Backend Reality",
    architecture_depth: "Architecture",
    code_complexity: "Complexity",
    claim_consistency: "Claim Match",
};

/**
 * Color for a score value.
 */
function getScoreColor(score) {
    if (score <= 30) return "#e53e3e";
    if (score <= 60) return "#ed8936";
    if (score <= 80) return "#ecc94b";
    return "#38a169";
}

/**
 * Radar chart showing all 5 dimension scores.
 */
export function DimensionRadarChart({ dimensionScores = {} }) {
    const data = Object.entries(dimensionScores).map(([key, value]) => ({
        dimension: DIMENSION_LABELS[key] || key,
        score: Math.round(value),
        fullMark: 100,
    }));

    if (data.length === 0) return null;

    return (
        <div className="card">
            <div className="card-header">
                <h3>📊 Dimension Radar</h3>
            </div>
            <div className="chart-container">
                <ResponsiveContainer width="100%" height={300}>
                    <RadarChart data={data}>
                        <PolarGrid stroke="#e2e8f0" />
                        <PolarAngleAxis
                            dataKey="dimension"
                            tick={{ fontSize: 12, fill: "#4a5568" }}
                        />
                        <PolarRadiusAxis
                            angle={90}
                            domain={[0, 100]}
                            tick={{ fontSize: 10, fill: "#a0aec0" }}
                        />
                        <Radar
                            name="Score"
                            dataKey="score"
                            stroke="#3182ce"
                            fill="#3182ce"
                            fillOpacity={0.25}
                            strokeWidth={2}
                        />
                    </RadarChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}

/**
 * Bar chart showing dimension scores with color coding.
 */
export function DimensionBarChart({ dimensionScores = {} }) {
    const data = Object.entries(dimensionScores).map(([key, value]) => ({
        name: DIMENSION_LABELS[key] || key,
        score: Math.round(value),
        color: getScoreColor(value),
    }));

    if (data.length === 0) return null;

    return (
        <div className="card">
            <div className="card-header">
                <h3>📈 Score Breakdown</h3>
            </div>
            <div className="chart-container">
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={data} layout="vertical" margin={{ left: 20 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 12 }} />
                        <YAxis
                            type="category"
                            dataKey="name"
                            width={100}
                            tick={{ fontSize: 12 }}
                        />
                        <Tooltip
                            formatter={(value) => [`${value}/100`, "Score"]}
                            contentStyle={{
                                borderRadius: "8px",
                                border: "1px solid #e2e8f0",
                                boxShadow: "0 4px 6px rgba(0,0,0,0.04)",
                            }}
                        />
                        <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                            {data.map((entry, index) => (
                                <Cell key={index} fill={entry.color} />
                            ))}
                        </Bar>
                    </BarChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}
