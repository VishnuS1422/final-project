/**
 * API client for the Project Authenticity Evaluation System backend.
 */

const API_BASE = "http://localhost:8000/api";

/**
 * Upload a project ZIP file for analysis.
 * @param {File} file - ZIP file
 * @param {string} name - Project name
 * @param {string} claimsText - Optional feature claims
 * @returns {Promise<Object>} Project with analysis result
 */
export async function uploadProject(file, name, claimsText = "") {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("name", name);
  formData.append("claims_text", claimsText);

  const response = await fetch(`${API_BASE}/projects/upload`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Upload failed (HTTP ${response.status})`);
  }

  return response.json();
}

/**
 * Get all submitted projects.
 * @returns {Promise<Array>} List of projects
 */
export async function listProjects() {
  const response = await fetch(`${API_BASE}/projects/`);
  if (!response.ok) throw new Error("Failed to fetch projects.");
  return response.json();
}

/**
 * Get a project with its analysis result.
 * @param {number} projectId
 * @returns {Promise<Object>} Project with analysis
 */
export async function getProject(projectId) {
  const response = await fetch(`${API_BASE}/projects/${projectId}`);
  if (!response.ok) throw new Error("Project not found.");
  return response.json();
}

/**
 * Delete a project.
 * @param {number} projectId
 */
export async function deleteProject(projectId) {
  const response = await fetch(`${API_BASE}/projects/${projectId}`, {
    method: "DELETE",
  });
  if (!response.ok) throw new Error("Failed to delete project.");
  return response.json();
}
