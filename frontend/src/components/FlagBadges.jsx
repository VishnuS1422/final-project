import React from "react";

/**
 * Flag name → display config
 */
const FLAG_CONFIG = {
    COPIED: { label: "Likely Copied", icon: "📋" },
    UI_ONLY: { label: "UI-Only", icon: "🖼️" },
    MOCK_BACKEND: { label: "Mock Backend", icon: "🎭" },
    SHALLOW: { label: "Shallow", icon: "📉" },
    OVERCLAIMED: { label: "Overclaimed", icon: "⚠️" },
    LOW_COMPLEXITY: { label: "Low Complexity", icon: "📊" },
    AI_GENERATED: { label: "AI-Generated", icon: "🤖" },
};

/**
 * Renders flag badges for an analysis result.
 */
export default function FlagBadges({ flags = [] }) {
    if (!flags || flags.length === 0) {
        return (
            <div className="no-flags">
                ✅ No flags raised — project appears genuine
            </div>
        );
    }

    return (
        <div className="flags-container">
            {flags.map((flag) => {
                const config = FLAG_CONFIG[flag] || { label: flag, icon: "🚩" };
                return (
                    <span key={flag} className={`flag-badge ${flag}`}>
                        {config.icon} {config.label}
                    </span>
                );
            })}
        </div>
    );
}
