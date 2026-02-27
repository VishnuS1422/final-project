import React, { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import ScoreGauge from "../components/ScoreGauge";
import FlagBadges from "../components/FlagBadges";
import { DimensionRadarChart, DimensionBarChart } from "../components/MetricsChart";
import { getProject, deleteProject } from "../api";

/**
 * Dimension display labels.
 */
const DIMENSION_LABELS = {
    originality: "Code Originality",
    backend_reality: "Backend Reality",
    architecture_depth: "Architecture Depth",
    code_complexity: "Code Complexity",
    claim_consistency: "Claim Consistency",
};

/**
 * Get a color for a given score value.
 */
function getScoreColor(score) {
    if (score <= 30) return "var(--color-score-critical)";
    if (score <= 60) return "var(--color-score-warning)";
    if (score <= 80) return "#b7791f";
    return "var(--color-score-excellent)";
}

/**
 * AnalysisResult page — detailed view of a project analysis.
 */
export default function AnalysisResult() {
    const { projectId } = useParams();
    const navigate = useNavigate();
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchData();
    }, [projectId]);

    const fetchData = async () => {
        try {
            const result = await getProject(projectId);
            setData(result);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async () => {
        if (!window.confirm("Delete this project and its analysis results?")) return;
        try {
            await deleteProject(projectId);
            navigate("/");
        } catch (err) {
            alert(err.message);
        }
    };

    if (loading) {
        return (
            <div className="loading-overlay" style={{ position: "relative", minHeight: 400 }}>
                <div className="spinner" />
                <div className="loading-text">Loading analysis...</div>
            </div>
        );
    }

    if (error || !data) {
        return (
            <div className="card" style={{ textAlign: "center", padding: "var(--space-2xl)" }}>
                <h3>❌ {error || "Project not found"}</h3>
                <button className="btn btn-secondary" style={{ marginTop: "var(--space-md)" }} onClick={() => navigate("/")}>
                    ← Back to Dashboard
                </button>
            </div>
        );
    }

    const { project, analysis } = data;

    if (!analysis) {
        return (
            <div className="card" style={{ textAlign: "center", padding: "var(--space-2xl)" }}>
                <h3>⏳ Analysis not yet available</h3>
                <p style={{ color: "var(--color-text-muted)", marginTop: "var(--space-sm)" }}>
                    Project status: {project.status}
                </p>
                <button className="btn btn-secondary" style={{ marginTop: "var(--space-md)" }} onClick={() => navigate("/")}>
                    ← Back to Dashboard
                </button>
            </div>
        );
    }

    // Gather dimension explanations
    const dimensionDetails = {
        originality: analysis.originality_details,
        backend_reality: analysis.backend_reality_details,
        architecture_depth: analysis.architecture_depth_details,
        code_complexity: analysis.code_complexity_details,
        claim_consistency: analysis.claim_consistency_details,
    };

    const metrics = analysis.code_metrics || {};

    return (
        <div>
            {/* Header */}
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "var(--space-lg)" }}>
                <div>
                    <button className="btn btn-secondary btn-sm" onClick={() => navigate("/")} style={{ marginBottom: "var(--space-sm)" }}>
                        ← Back to Dashboard
                    </button>
                    <h2 style={{ fontSize: "var(--text-2xl)", color: "var(--color-primary)" }}>
                        {project.name}
                    </h2>
                    <div style={{ display: "flex", gap: "var(--space-md)", marginTop: "var(--space-xs)", fontSize: "var(--text-sm)", color: "var(--color-text-muted)" }}>
                        <span>📁 {project.total_files} files</span>
                        <span>📝 {project.total_lines?.toLocaleString()} lines</span>
                        {project.languages_detected?.length > 0 && (
                            <span>💻 {project.languages_detected.join(", ")}</span>
                        )}
                        {project.frameworks_detected?.length > 0 && (
                            <span>🔧 {project.frameworks_detected.join(", ")}</span>
                        )}
                    </div>
                </div>
                <button className="btn btn-danger btn-sm" onClick={handleDelete}>
                    🗑️ Delete
                </button>
            </div>

            {/* Score + Flags */}
            <div style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: "var(--space-lg)", alignItems: "start" }}>
                <div className="card" style={{ textAlign: "center" }}>
                    <ScoreGauge
                        score={analysis.authenticity_score}
                        label={analysis.score_label}
                    />
                </div>

                <div className="card">
                    <div className="card-header">
                        <h3>🚩 Analysis Flags</h3>
                    </div>
                    <FlagBadges flags={analysis.flags} />

                    {/* Quick Metrics */}
                    <div className="metrics-grid" style={{ marginTop: "var(--space-lg)" }}>
                        <div className="metric-box">
                            <div className="metric-value">{metrics.api_route_count || 0}</div>
                            <div className="metric-label">API Routes</div>
                        </div>
                        <div className="metric-box">
                            <div className="metric-value">{metrics.layers_detected?.length || 0}</div>
                            <div className="metric-label">Arch Layers</div>
                        </div>
                        <div className="metric-box">
                            <div className="metric-value">{metrics.total_files || 0}</div>
                            <div className="metric-label">Modules</div>
                        </div>
                        <div className="metric-box">
                            <div className="metric-value">
                                {metrics.auth_present ? "✅" : "❌"}
                            </div>
                            <div className="metric-label">Auth</div>
                        </div>
                        <div className="metric-box">
                            <div className="metric-value">
                                {metrics.testing_present ? "✅" : "❌"}
                            </div>
                            <div className="metric-label">Tests</div>
                        </div>
                        <div className="metric-box">
                            <div className="metric-value">
                                {((metrics.error_handling_coverage || 0) * 100).toFixed(0)}%
                            </div>
                            <div className="metric-label">Error Handling</div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Summary */}
            {analysis.summary && (
                <div className="summary-box">
                    <strong>📝 Analysis Summary:</strong> {analysis.summary}
                </div>
            )}

            {/* Charts */}
            <div className="charts-grid">
                <DimensionRadarChart
                    dimensionScores={{
                        originality: analysis.originality_score,
                        backend_reality: analysis.backend_reality_score,
                        architecture_depth: analysis.architecture_depth_score,
                        code_complexity: analysis.code_complexity_score,
                        claim_consistency: analysis.claim_consistency_score,
                    }}
                />
                <DimensionBarChart
                    dimensionScores={{
                        originality: analysis.originality_score,
                        backend_reality: analysis.backend_reality_score,
                        architecture_depth: analysis.architecture_depth_score,
                        code_complexity: analysis.code_complexity_score,
                        claim_consistency: analysis.claim_consistency_score,
                    }}
                />
            </div>

            {/* Dimension Breakdown */}
            <div className="card" style={{ marginTop: "var(--space-lg)" }}>
                <div className="card-header">
                    <h3>🔍 Detailed Dimension Breakdown</h3>
                </div>
                <div className="dimension-grid">
                    {Object.entries(DIMENSION_LABELS).map(([key, label]) => {
                        const details = dimensionDetails[key] || {};
                        const score = details.score ?? 0;
                        return (
                            <div key={key} className="dimension-card">
                                <div className="dimension-header">
                                    <span className="name">{label}</span>
                                    <span className="score" style={{ color: getScoreColor(score) }}>
                                        {Math.round(score)}
                                    </span>
                                </div>
                                <div className="dimension-bar">
                                    <div
                                        className="dimension-bar-fill"
                                        style={{
                                            width: `${score}%`,
                                            background: getScoreColor(score),
                                        }}
                                    />
                                </div>
                                {details.explanation && (
                                    <div className="dimension-explanation">
                                        {details.explanation}
                                    </div>
                                )}
                                {details.evidence && details.evidence.length > 0 && (
                                    <div className="dimension-evidence">
                                        {details.evidence.map((ev, i) => (
                                            <div key={i} className="evidence-item">{ev}</div>
                                        ))}
                                    </div>
                                )}
                                {details.weight && (
                                    <div style={{ fontSize: "var(--text-xs)", color: "var(--color-text-muted)", marginTop: "var(--space-xs)" }}>
                                        Weight: {details.weight}
                                    </div>
                                )}
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Claim Comparison Table */}
            {analysis.claim_consistency_details?.feature_details?.length > 0 && (
                <div className="card" style={{ marginTop: "var(--space-lg)" }}>
                    <div className="card-header">
                        <h3>📋 Claim vs Code Comparison</h3>
                    </div>
                    <table className="claim-table">
                        <thead>
                            <tr>
                                <th>Claimed Feature</th>
                                <th>Status</th>
                                <th>Confidence</th>
                                <th>Matched Module</th>
                            </tr>
                        </thead>
                        <tbody>
                            {analysis.claim_consistency_details.feature_details.map((item, i) => (
                                <tr key={i}>
                                    <td style={{ fontWeight: 500 }}>{item.claim}</td>
                                    <td>
                                        <span className={`claim-status ${item.status}`}>
                                            {item.status === "verified" ? "✅ Verified" : "❌ Not Found"}
                                        </span>
                                    </td>
                                    <td>{item.confidence}%</td>
                                    <td style={{ color: "var(--color-text-muted)" }}>
                                        {item.matched_feature || "—"}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {/* Project Type Info */}
            {metrics.project_type && (
                <div className="card" style={{ marginTop: "var(--space-lg)" }}>
                    <div className="card-header">
                        <h3>🏗️ Project Architecture Info</h3>
                    </div>
                    <div className="metrics-grid">
                        <div className="metric-box">
                            <div className="metric-value" style={{ fontSize: "var(--text-lg)" }}>
                                {metrics.project_type?.replace(/-/g, " ").replace(/\b\w/g, l => l.toUpperCase())}
                            </div>
                            <div className="metric-label">Project Type</div>
                        </div>
                        {metrics.db_operation_types?.length > 0 && (
                            <div className="metric-box">
                                <div className="metric-value" style={{ fontSize: "var(--text-sm)" }}>
                                    {metrics.db_operation_types.join(", ")}
                                </div>
                                <div className="metric-label">DB Operations</div>
                            </div>
                        )}
                        {metrics.layers_detected?.length > 0 && (
                            <div className="metric-box" style={{ gridColumn: "span 2" }}>
                                <div className="metric-value" style={{ fontSize: "var(--text-sm)" }}>
                                    {metrics.layers_detected.join(" → ")}
                                </div>
                                <div className="metric-label">Architecture Layers</div>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
