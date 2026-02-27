/**
 * PhishGuard Pro - Frontend JavaScript
 * Handles form submission, API calls, and result display
 */

// DOM Elements
const form = document.getElementById('analysisForm');
const urlInput = document.getElementById('urlInput');
const loadingIndicator = document.getElementById('loadingIndicator');
const resultsSection = document.getElementById('resultsSection');
const errorMessage = document.getElementById('errorMessage');

// Result elements
const riskScore = document.getElementById('riskScore');
const riskLabel = document.getElementById('riskLabel');
const meterFill = document.getElementById('meterFill');
const analyzedUrl = document.getElementById('analyzedUrl');
const ruleScore = document.getElementById('ruleScore');
const mlProb = document.getElementById('mlProb');
const domainAge = document.getElementById('domainAge');
const httpsStatus = document.getElementById('httpsStatus');
const riskFactors = document.getElementById('riskFactors');
const dbStatus = document.getElementById('dbStatus');

/**
 * Form submission handler
 */
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const url = urlInput.value.trim();
    
    if (!url) {
        showError('Please enter a URL');
        return;
    }
    
    // Reset UI
    hideError();
    hideResults();
    showLoading();
    
    try {
        // Call API
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url: url })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResults(data);
        } else {
            showError(data.error || 'Analysis failed');
        }
        
    } catch (error) {
        showError('Network error: ' + error.message);
    } finally {
        hideLoading();
    }
});

/**
 * Display analysis results
 */
function displayResults(data) {
    // Show results section
    resultsSection.style.display = 'block';
    
    // Animate risk score
    animateRiskScore(data.risk_score);
    
    // Set risk level with color
    riskLabel.textContent = data.risk_level;
    riskLabel.className = 'risk-label ' + data.risk_level.toLowerCase();
    
    // Set meter fill with animation
    setTimeout(() => {
        meterFill.style.width = data.risk_score + '%';
    }, 100);
    
    // Display analyzed URL
    analyzedUrl.textContent = data.url;
    
    // Display scores
    ruleScore.textContent = data.rule_based_score + '/100';
    mlProb.textContent = (data.ml_probability * 100).toFixed(2) + '%';
    
    // Display domain age
    if (data.domain_age_days !== null && data.domain_age_days >= 0) {
        domainAge.textContent = data.domain_age_days + ' days';
        if (data.domain_age_category) {
            domainAge.textContent += ' (' + data.domain_age_category + ')';
        }
    } else {
        domainAge.textContent = 'Unknown';
    }
    
    // Display HTTPS status
    if (data.features && data.features.has_https !== undefined) {
        httpsStatus.innerHTML = data.features.has_https 
            ? '<i class="fas fa-check-circle" style="color: #10b981;"></i> Secure' 
            : '<i class="fas fa-times-circle" style="color: #ef4444;"></i> Not Secure';
    }
    
    // Display risk factors
    displayRiskFactors(data.risk_factors, data.risk_level);
    
    // Show database status if saved
    if (data.saved_to_database) {
        dbStatus.style.display = 'flex';
    } else {
        dbStatus.style.display = 'none';
    }
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Animate risk score counter
 */
function animateRiskScore(targetScore) {
    let currentScore = 0;
    const duration = 1000; // 1 second
    const steps = 50;
    const increment = targetScore / steps;
    const stepDuration = duration / steps;
    
    const timer = setInterval(() => {
        currentScore += increment;
        if (currentScore >= targetScore) {
            currentScore = targetScore;
            clearInterval(timer);
        }
        riskScore.textContent = Math.round(currentScore);
    }, stepDuration);
}

/**
 * Display risk factors as list
 */
function displayRiskFactors(factors, riskLevel) {
    riskFactors.innerHTML = '';
    
    if (!factors || factors.length === 0) {
        riskFactors.innerHTML = '<p style="color: #6b7280;">No risk factors identified</p>';
        return;
    }
    
    // Determine if factors indicate safety
    const isSafe = riskLevel === 'Low';
    
    factors.forEach((factor, index) => {
        const factorDiv = document.createElement('div');
        factorDiv.className = 'risk-factor-item' + (isSafe ? ' safe' : '');
        
        const icon = document.createElement('i');
        icon.className = isSafe ? 'fas fa-check-circle' : 'fas fa-exclamation-triangle';
        
        const text = document.createElement('span');
        text.textContent = factor;
        
        factorDiv.appendChild(icon);
        factorDiv.appendChild(text);
        
        riskFactors.appendChild(factorDiv);
        
        // Animate entrance
        setTimeout(() => {
            factorDiv.style.opacity = '1';
            factorDiv.style.transform = 'translateX(0)';
        }, index * 100);
        
        // Initial state for animation
        factorDiv.style.opacity = '0';
        factorDiv.style.transform = 'translateX(-20px)';
        factorDiv.style.transition = 'all 0.3s ease';
    });
}

/**
 * Show loading indicator with step animation
 */
function showLoading() {
    loadingIndicator.style.display = 'block';
    
    // Animate steps
    const steps = document.querySelectorAll('.loading-steps .step');
    steps.forEach((step, index) => {
        step.classList.remove('active');
        setTimeout(() => {
            step.classList.add('active');
        }, index * 800);
    });
}

/**
 * Hide loading indicator
 */
function hideLoading() {
    loadingIndicator.style.display = 'none';
}

/**
 * Hide results section
 */
function hideResults() {
    resultsSection.style.display = 'none';
}

/**
 * Show error message
 */
function showError(message) {
    errorMessage.style.display = 'flex';
    document.getElementById('errorText').textContent = message;
    
    // Auto-hide after 5 seconds
    setTimeout(hideError, 5000);
}

/**
 * Hide error message
 */
function hideError() {
    errorMessage.style.display = 'none';
}

/**
 * Set example URL
 */
function setExample(url) {
    urlInput.value = url;
    urlInput.focus();
}

/**
 * Initialize app
 */
document.addEventListener('DOMContentLoaded', () => {
    console.log('PhishGuard Pro initialized');
    
    // Focus on input
    urlInput.focus();
});
