"""
Claim vs Code Consistency Checker - Compares reported features to actual code.

Accepts user-provided feature claims (text) and checks whether evidence
of those features actually exists in the codebase, using keyword matching
and code-pattern analysis.
"""

import re
from typing import Dict, List, Tuple


# ─── Feature Keyword → Code Evidence Mapping ───────────────

FEATURE_EVIDENCE_MAP = {
    # AI / ML claims
    "machine learning": {
        "keywords": ["sklearn", "tensorflow", "torch", "model", "train", "predict", "fit", "transform"],
        "patterns": [r"\.fit\s*\(", r"\.predict\s*\(", r"model\.", r"import\s+(sklearn|tensorflow|torch|keras)"],
        "strong_patterns": [r"class\s+\w*Model", r"def\s+train", r"\.compile\s*\("],
    },
    "artificial intelligence": {
        "keywords": ["neural", "network", "layer", "activation", "optimizer", "loss", "epoch"],
        "patterns": [r"import\s+(tensorflow|torch|keras)", r"Sequential\s*\(", r"Dense\s*\("],
        "strong_patterns": [r"model\s*=\s*(Sequential|Model)", r"\.add\s*\(.*Layer"],
    },
    "deep learning": {
        "keywords": ["cnn", "rnn", "lstm", "transformer", "conv2d", "neural"],
        "patterns": [r"Conv\d+[dD]", r"LSTM", r"Transformer", r"nn\.Module"],
        "strong_patterns": [r"class\s+\w+\(nn\.Module\)", r"forward\s*\(self"],
    },
    "natural language processing": {
        "keywords": ["nlp", "tokenize", "embedding", "bert", "gpt", "sentiment", "ner"],
        "patterns": [r"tokeniz", r"nltk", r"spacy", r"transformers"],
        "strong_patterns": [r"from\s+transformers", r"pipeline\s*\("],
    },
    "computer vision": {
        "keywords": ["opencv", "image", "detection", "recognition", "yolo", "cnn"],
        "patterns": [r"cv2\.", r"PIL", r"torchvision", r"ImageNet"],
        "strong_patterns": [r"import\s+cv2", r"from\s+torchvision"],
    },
    # Database claims
    "database": {
        "keywords": ["sql", "query", "table", "insert", "select", "mongo", "redis"],
        "patterns": [r"CREATE\s+TABLE", r"SELECT\s+\*", r"\.query\s*\(", r"mongoose"],
        "strong_patterns": [r"(session|connection)\.(execute|query)", r"\.findOne\s*\("],
    },
    "authentication": {
        "keywords": ["login", "register", "password", "jwt", "token", "auth", "session"],
        "patterns": [r"bcrypt", r"jwt\.\w+", r"@login_required", r"passport"],
        "strong_patterns": [r"hashpw|hash_password", r"verify_token|decode_token"],
    },
    "real-time": {
        "keywords": ["websocket", "socket.io", "realtime", "push", "streaming"],
        "patterns": [r"WebSocket", r"socket\.io", r"io\.on", r"ws\.on"],
        "strong_patterns": [r"new\s+WebSocket", r"io\s*\(\s*['\"]"],
    },
    "payment": {
        "keywords": ["stripe", "paypal", "razorpay", "payment", "checkout", "billing"],
        "patterns": [r"stripe\.", r"paypal", r"razorpay", r"checkout_session"],
        "strong_patterns": [r"stripe\.charges", r"create_payment_intent"],
    },
    "api": {
        "keywords": ["rest", "endpoint", "route", "api", "request", "response"],
        "patterns": [r"@app\.(get|post)", r"router\.(get|post)", r"fetch\s*\(", r"axios"],
        "strong_patterns": [r"@(Get|Post|Put|Delete)Mapping", r"express\.Router"],
    },
    "crud": {
        "keywords": ["create", "read", "update", "delete", "list", "get", "post"],
        "patterns": [r"(create|add|insert)\w*\s*\(", r"(update|edit|modify)\w*\s*\(", r"(delete|remove)\w*\s*\("],
        "strong_patterns": [r"(INSERT|UPDATE|DELETE)\s+", r"\.save\s*\("],
    },
    "responsive design": {
        "keywords": ["media query", "responsive", "mobile", "flexbox", "grid", "bootstrap"],
        "patterns": [r"@media\s*\(", r"flex", r"grid", r"col-\w+-\d+"],
        "strong_patterns": [r"@media\s*\(max-width", r"@media\s*\(min-width"],
    },
    "testing": {
        "keywords": ["test", "unittest", "jest", "mocha", "pytest", "spec"],
        "patterns": [r"def\s+test_", r"describe\s*\(", r"it\s*\(", r"expect\s*\("],
        "strong_patterns": [r"@pytest", r"assert\s+\w+", r"toBe\s*\("],
    },
    "deployment": {
        "keywords": ["docker", "kubernetes", "aws", "azure", "heroku", "nginx", "ci/cd"],
        "patterns": [r"Dockerfile", r"docker-compose", r"kubernetes", r"\.github/workflows"],
        "strong_patterns": [r"FROM\s+\w+:\w+", r"EXPOSE\s+\d+"],
    },
    "security": {
        "keywords": ["encryption", "ssl", "cors", "csrf", "xss", "sanitize", "helmet"],
        "patterns": [r"helmet", r"csrf", r"cors\s*\(", r"sanitize", r"encrypt"],
        "strong_patterns": [r"from\s+cryptography", r"AES\.new", r"helmet\s*\("],
    },
    "file upload": {
        "keywords": ["upload", "multer", "multipart", "file", "image upload"],
        "patterns": [r"multer", r"multipart", r"UploadFile", r"enctype.*multipart"],
        "strong_patterns": [r"multer\s*\(", r"UploadFile"],
    },
    "email": {
        "keywords": ["email", "smtp", "mailer", "notification", "sendgrid"],
        "patterns": [r"smtp", r"nodemailer", r"sendgrid", r"send_mail"],
        "strong_patterns": [r"transport\.sendMail", r"smtplib\.SMTP"],
    },
    "caching": {
        "keywords": ["redis", "cache", "memcached", "memoize"],
        "patterns": [r"redis\.", r"cache\.", r"@cache", r"lru_cache"],
        "strong_patterns": [r"Redis\s*\(", r"@lru_cache"],
    },
}


def analyze_claim_consistency(
    claims_text: str,
    content_cache: Dict[str, str],
    frameworks: List[str],
) -> Dict:
    """
    Compare user-provided feature claims against actual code evidence.
    
    Returns:
    - claim_consistency_score: 0-100
    - claimed_features: parsed feature claims
    - verified_features: features with code evidence
    - overclaimed_features: features claimed but not found
    - underclaimed_features: features found but not claimed
    - feature_details: per-feature analysis
    - explanation: human-readable reasoning
    """
    if not claims_text or not claims_text.strip():
        return {
            "claim_consistency_score": 50.0,
            "claimed_features": [],
            "verified_features": [],
            "overclaimed_features": [],
            "underclaimed_features": [],
            "feature_details": [],
            "explanation": "No feature claims were provided. Score defaults to neutral (50).",
            "evidence": ["No claims text submitted"],
        }

    # Parse claims from text
    claimed_features = _parse_claims(claims_text)

    if not claimed_features:
        return {
            "claim_consistency_score": 50.0,
            "claimed_features": [],
            "verified_features": [],
            "overclaimed_features": [],
            "underclaimed_features": [],
            "feature_details": [],
            "explanation": "Could not parse specific feature claims from the provided text.",
            "evidence": ["Unable to parse claims"],
        }

    # Check each claim against code
    all_content = "\n".join(content_cache.values()).lower()
    verified = []
    overclaimed = []
    feature_details = []

    for claim in claimed_features:
        result = _verify_claim(claim, all_content, content_cache)
        feature_details.append(result)

        if result["verified"]:
            verified.append(claim)
        else:
            overclaimed.append(claim)

    # Find underclaimed features (present in code but not mentioned)
    underclaimed = _find_underclaimed(claimed_features, all_content)

    # Calculate score
    total_claims = len(claimed_features)
    verified_count = len(verified)
    overclaimed_count = len(overclaimed)

    if total_claims > 0:
        consistency_ratio = verified_count / total_claims
        # Penalize overclaiming more heavily
        score = consistency_ratio * 100
        if overclaimed_count > total_claims * 0.5:
            score *= 0.7  # Additional penalty for >50% overclaiming
    else:
        score = 50.0

    score = min(100, max(0, score))

    # Build explanation
    explanations = []
    evidence = []

    explanations.append(
        f"Of {total_claims} claimed features, {verified_count} were verified "
        f"in the code and {overclaimed_count} could not be found."
    )

    if overclaimed:
        explanations.append(
            f"Overclaimed features: {', '.join(overclaimed[:3])}."
        )
        evidence.append(f"Overclaimed: {', '.join(overclaimed[:3])}")

    if underclaimed:
        explanations.append(
            f"Unclaimed features found in code: {', '.join(underclaimed[:3])}."
        )
        evidence.append(f"Found but unclaimed: {', '.join(underclaimed[:3])}")

    return {
        "claim_consistency_score": round(score, 1),
        "claimed_features": claimed_features,
        "verified_features": verified,
        "overclaimed_features": overclaimed,
        "underclaimed_features": underclaimed,
        "feature_details": feature_details,
        "explanation": " ".join(explanations),
        "evidence": evidence,
    }


def _parse_claims(claims_text: str) -> List[str]:
    """Parse feature claims from free-text input."""
    claims = []
    text_lower = claims_text.lower()

    # Try line-by-line parsing (handles bullet points, numbered lists)
    lines = claims_text.strip().split("\n")
    for line in lines:
        # Remove bullet points, numbers, dashes
        clean = re.sub(r"^[\s\-•*\d.)\]]+", "", line).strip()
        if clean and len(clean) > 3:
            claims.append(clean.lower())

    # If no structured claims, extract key feature phrases
    if not claims:
        # Look for feature-related keywords
        for feature_key in FEATURE_EVIDENCE_MAP:
            if feature_key in text_lower:
                claims.append(feature_key)

    return list(set(claims))[:20]  # Limit to 20 claims


def _verify_claim(
    claim: str, 
    all_content: str, 
    content_cache: Dict[str, str]
) -> Dict:
    """Verify a single claim against the codebase."""
    claim_lower = claim.lower()
    best_match = None
    best_confidence = 0

    for feature_key, evidence_info in FEATURE_EVIDENCE_MAP.items():
        # Check if claim relates to this feature
        relevance = 0
        if feature_key in claim_lower:
            relevance = 1.0
        else:
            # Check keyword overlap
            claim_words = set(claim_lower.split())
            feature_words = set(feature_key.split())
            overlap = len(claim_words & feature_words)
            if overlap > 0:
                relevance = overlap / max(len(feature_words), 1)

        if relevance < 0.3:
            continue

        # Check evidence in code
        keyword_score = 0
        for kw in evidence_info["keywords"]:
            if kw.lower() in all_content:
                keyword_score += 1
        keyword_ratio = keyword_score / max(len(evidence_info["keywords"]), 1)

        pattern_score = 0
        for pattern in evidence_info["patterns"]:
            if re.search(pattern, all_content, re.IGNORECASE):
                pattern_score += 1
        pattern_ratio = pattern_score / max(len(evidence_info["patterns"]), 1)

        strong_score = 0
        for pattern in evidence_info.get("strong_patterns", []):
            if re.search(pattern, all_content, re.IGNORECASE):
                strong_score += 1
        strong_ratio = strong_score / max(len(evidence_info.get("strong_patterns", [])), 1)

        confidence = (keyword_ratio * 0.3 + pattern_ratio * 0.3 + strong_ratio * 0.4)
        
        if confidence > best_confidence:
            best_confidence = confidence
            best_match = feature_key

    verified = best_confidence > 0.2

    return {
        "claim": claim,
        "verified": verified,
        "confidence": round(best_confidence * 100, 1),
        "matched_feature": best_match,
        "status": "verified" if verified else "not_found",
    }


def _find_underclaimed(
    claimed_features: List[str], all_content: str
) -> List[str]:
    """Find features present in code but not mentioned in claims."""
    underclaimed = []
    claimed_lower = " ".join(claimed_features)

    for feature_key, evidence_info in FEATURE_EVIDENCE_MAP.items():
        if feature_key in claimed_lower:
            continue

        # Check if evidence exists in code
        evidence_count = 0
        for pattern in evidence_info.get("strong_patterns", []):
            if re.search(pattern, all_content, re.IGNORECASE):
                evidence_count += 1

        if evidence_count >= 1:
            underclaimed.append(feature_key)

    return underclaimed[:5]
