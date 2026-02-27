import React, { useState, useRef } from "react";

/**
 * Project upload form with drag-and-drop ZIP upload,
 * project name input, and optional claims text.
 */
export default function UploadForm({ onSubmit, isLoading = false }) {
    const [file, setFile] = useState(null);
    const [name, setName] = useState("");
    const [claimsText, setClaimsText] = useState("");
    const [dragOver, setDragOver] = useState(false);
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        setDragOver(true);
    };

    const handleDragLeave = () => {
        setDragOver(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setDragOver(false);
        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile && droppedFile.name.endsWith(".zip")) {
            setFile(droppedFile);
            if (!name) {
                setName(droppedFile.name.replace(".zip", ""));
            }
        }
    };

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            setFile(selectedFile);
            if (!name) {
                setName(selectedFile.name.replace(".zip", ""));
            }
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!file || !name.trim()) return;
        onSubmit({ file, name: name.trim(), claimsText: claimsText.trim() });
    };

    return (
        <form className="upload-form" onSubmit={handleSubmit}>
            <div className="form-group">
                <label>Project Name</label>
                <input
                    type="text"
                    placeholder="e.g., Student E-Commerce System"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                    disabled={isLoading}
                />
            </div>

            <div className="form-group">
                <label>Project ZIP File</label>
                <div
                    className={`file-upload-area ${dragOver ? "drag-over" : ""}`}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                >
                    <div className="upload-icon">📁</div>
                    <div className="upload-text">
                        <strong>Click to browse</strong> or drag and drop your ZIP file
                    </div>
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept=".zip"
                        onChange={handleFileChange}
                        disabled={isLoading}
                    />
                </div>
                {file && (
                    <div className="file-selected">
                        📎 {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                    </div>
                )}
            </div>

            <div className="form-group">
                <label>Feature Claims (Optional)</label>
                <textarea
                    placeholder={
                        "List the features claimed in the project report.\n" +
                        "Example:\n" +
                        "- User authentication with JWT\n" +
                        "- AI-based recommendation engine\n" +
                        "- Real-time chat using WebSocket\n" +
                        "- Payment gateway integration"
                    }
                    value={claimsText}
                    onChange={(e) => setClaimsText(e.target.value)}
                    rows={6}
                    disabled={isLoading}
                />
            </div>

            <button
                className="btn btn-primary"
                type="submit"
                disabled={!file || !name.trim() || isLoading}
            >
                {isLoading ? (
                    <>
                        <span className="spinner" style={{ width: 18, height: 18, borderWidth: 2 }} />
                        Analyzing...
                    </>
                ) : (
                    <>🔍 Analyze Project</>
                )}
            </button>
        </form>
    );
}
