import React, { useMemo } from "react";

/**
 * Circular gauge component displaying the authenticity score.
 * Color-coded: red (<30), orange (30-60), yellow (60-80), green (80-100).
 */
export default function ScoreGauge({ score = 0, label = "", size = 200 }) {
    const radius = 80;
    const circumference = 2 * Math.PI * radius;
    const strokeDashoffset = circumference - (score / 100) * circumference;

    const color = useMemo(() => {
        if (score <= 30) return "var(--color-score-critical)";
        if (score <= 60) return "var(--color-score-warning)";
        if (score <= 80) return "var(--color-score-moderate)";
        return "var(--color-score-excellent)";
    }, [score]);

    const textColor = useMemo(() => {
        if (score <= 30) return "var(--color-score-critical)";
        if (score <= 60) return "var(--color-score-warning)";
        if (score <= 80) return "#b7791f";
        return "var(--color-score-excellent)";
    }, [score]);

    return (
        <div className="score-gauge-container">
            <div className="score-gauge" style={{ width: size, height: size }}>
                <svg viewBox="0 0 200 200">
                    <circle
                        className="track"
                        cx="100"
                        cy="100"
                        r={radius}
                    />
                    <circle
                        className="progress"
                        cx="100"
                        cy="100"
                        r={radius}
                        stroke={color}
                        strokeDasharray={circumference}
                        strokeDashoffset={strokeDashoffset}
                    />
                </svg>
                <div className="score-value">
                    <span className="number" style={{ color: textColor }}>
                        {Math.round(score)}
                    </span>
                    <span className="label">out of 100</span>
                </div>
            </div>
            {label && (
                <div className="score-label" style={{ color: textColor }}>
                    {label}
                </div>
            )}
        </div>
    );
}
