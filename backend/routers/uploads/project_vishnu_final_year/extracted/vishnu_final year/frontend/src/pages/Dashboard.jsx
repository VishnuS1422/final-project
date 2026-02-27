import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import UploadForm from "../components/UploadForm";
import { uploadProject, listProjects } from "../api";

/**
 * Dashboard page — upload projects and view history.
 */
export default function Dashboard() {
    const [projects, setProjects] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    useEffect(() => {
        fetchProjects();
    }, []);

    const fetchProjects = async () => {
        try {
            const data = await listProjects();
            setProjects(data);
        } catch (err) {
            // Backend may not be running yet
            console.log("Could not fetch projects:", err.message);
        }
    };

    const handleSubmit = async ({ file, name, claimsText }) => {
        setIsLoading(true);
        setError(null);
        try {
            const result = await uploadProject(file, name, claimsText);
            setIsLoading(false);
            navigate(`/analysis/${result.project.id}`);
        } catch (err) {
            setError(err.message);
            setIsLoading(false);
        }
    };

    const getScoreColor = (score) => {
        if (score <= 30) return "var(--color-score-critical)";
        if (score <= 60) return "var(--color-score-warning)";
        if (score <= 80) return "var(--color-score-moderate)";
        return "var(--color-score-excellent)";
    };

    const formatDate = (dateStr) => {
        if (!dateStr) return "";
        return new Date(dateStr).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
        });
    };

    return (
        <div>
            {/* Loading Overlay */}
            {isLoading && (
                <div className="loading-overlay">
                    <div className="spinner" />
                    <div className="loading-text">Analyzing Project...</div>
                    <div className="loading-subtext">
                        Scanning code, detecting patterns, evaluating depth...
                    </div>
                </div>
            )}

            {/* Upload Section */}
            <section className="upload-section">
                <div className="card">
                    <div className="card-header">
                        <h2>📤 Submit Project for Analysis</h2>
                    </div>
                    {error && (
                        <div
                            style={{
                                background: "rgba(229,62,62,0.08)",
                                color: "var(--color-score-critical)",
                                padding: "var(--space-sm) var(--space-md)",
                                borderRadius: "var(--radius-sm)",
                                marginBottom: "var(--space-md)",
                                fontSize: "var(--text-sm)",
                            }}
                        >
                            ⚠️ {error}
                        </div>
                    )}
                    <UploadForm onSubmit={handleSubmit} isLoading={isLoading} />
                </div>
            </section>

            {/* Recent Projects */}
            <section>
                <div className="card">
                    <div className="card-header">
                        <h2>📋 Recent Submissions</h2>
                        <span
                            style={{
                                fontSize: "var(--text-sm)",
                                color: "var(--color-text-muted)",
                            }}
                        >
                            {projects.length} project{projects.length !== 1 ? "s" : ""}
                        </span>
                    </div>

                    {projects.length === 0 ? (
                        <div className="empty-state">
                            <div className="icon">📂</div>
                            <h3>No projects yet</h3>
                            <p>Upload a project ZIP file above to get started with analysis.</p>
                        </div>
                    ) : (
                        <div className="project-list">
                            {projects.map((project) => (
                                <div
                                    key={project.id}
                                    className="project-item"
                                    onClick={() => navigate(`/analysis/${project.id}`)}
                                >
                                    <div className="project-info">
                                        <div className="project-name">{project.name}</div>
                                        <div className="project-meta">
                                            <span>
                                                <span className={`status-badge ${project.status}`}>
                                                    {project.status}
                                                </span>
                                            </span>
                                            <span>📁 {project.total_files} files</span>
                                            <span>📝 {project.total_lines.toLocaleString()} lines</span>
                                            {project.languages_detected.length > 0 && (
                                                <span>💻 {project.languages_detected.slice(0, 3).join(", ")}</span>
                                            )}
                                            <span>🕐 {formatDate(project.submitted_at)}</span>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </section>
        </div>
    );
}
