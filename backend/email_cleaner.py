"""
Netflix Cookie System - Email Validation & Cleaning
Validate, clean, and suggest email improvements before harvesting.
"""
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class ValidationResult:
    """Email validation result."""
    email: str
    is_valid: bool
    confidence: float  # 0-1
    suggestions: List[str]
    domain: str
    local_part: str

class EmailCleaner:
    """Clean and validate email addresses."""
    
    # Common email providers
    PROVIDERS = {
        "gmail.com": ["gmail.com", "googlemail.com"],
        "yahoo.com": ["yahoo.com", "ymail.com", "rocketmail.com"],
        "outlook.com": ["outlook.com", "hotmail.com", "live.com"],
        "icloud.com": ["icloud.com", "me.com"],
    }
    
    # Disposable email domains (reject these)
    DISPOSABLE_DOMAINS = {
        "tempmail.com", "10minutemail.com", "guerrillamail.com",
        "temp-mail.org", "throwaway.email", "mailinator.com"
    }
    
    @classmethod
    def clean(cls, email: str) -> Tuple[str, List[str]]:
        """
        Clean email address.
        Returns (cleaned_email, list_of_changes).
        """
        changes = []
        cleaned = email.strip().lower()
        
        # Remove spaces
        if " " in cleaned:
            cleaned = cleaned.replace(" ", "")
            changes.append("Removed spaces")
        
        # Fix common typos
        replacements = {
            "gmial.com": "gmail.com",
            "gmai.com": "gmail.com",
            "gmail.co": "gmail.com",
            "yahoo.co": "yahoo.com",
            "outlook.co": "outlook.com",
        }
        
        for wrong, right in replacements.items():
            if wrong in cleaned:
                cleaned = cleaned.replace(wrong, right)
                changes.append(f"Fixed domain: {wrong} → {right}")
        
        # Add @ if missing
        if "@" not in cleaned:
            cleaned = f"{cleaned}@gmail.com"
            changes.append("Added @gmail.com domain")
        
        # Remove + tags (optional)
        if "+" in cleaned:
            local, domain = cleaned.split("@")
            if "+" in local:
                local = local.split("+")[0]
                cleaned = f"{local}@{domain}"
                changes.append("Removed + tag")
        
        return cleaned, changes
    
    @classmethod
    def validate(cls, email: str) -> ValidationResult:
        """
        Validate email address.
        Returns ValidationResult with confidence score.
        """
        cleaned, changes = cls.clean(email)
        
        # Basic format check
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        is_valid = bool(re.match(pattern, cleaned))
        
        # Confidence scoring
        confidence = 0.5  # base
        local_part, domain = cleaned.split("@") if "@" in cleaned else (cleaned, "")
        
        # Boost for known providers
        if domain in cls.PROVIDERS:
            confidence += 0.3
        
        # Penalty for disposable domains
        if domain in cls.DISPOSABLE_DOMAINS:
            confidence -= 0.4
        
        # Boost for reasonable length
        if 5 <= len(local_part) <= 30:
            confidence += 0.1
        
        # Penalty for random-looking strings
        if local_part.isdigit() and len(local_part) > 8:
            confidence -= 0.2
        
        # Suggestions
        suggestions = []
        if not is_valid:
            suggestions.append("Email format is invalid")
        if domain in cls.DISPOSABLE_DOMAINS:
            suggestions.append(f"Consider using {list(cls.PROVIDERS.keys())[0]} instead")
        if len(local_part) < 5:
            suggestions.append("Local part is too short")
        if changes:
            suggestions.extend(changes)
        
        return ValidationResult(
            email=cleaned,
            is_valid=is_valid,
            confidence=min(max(confidence, 0), 1),
            suggestions=suggestions,
            domain=domain,
            local_part=local_part
        )
    
    @classmethod
    def bulk_validate(cls, emails: List[str]) -> Dict[str, List]:
        """
        Validate list of emails.
        Returns dict with 'valid', 'invalid', 'results'.
        """
        results = [cls.validate(email) for email in emails]
        
        return {
            "valid": [r.email for r in results if r.is_valid and r.confidence >= 0.7],
            "invalid": [r.email for r in results if not r.is_valid or r.confidence < 0.7],
            "results": [
                {
                    "email": r.email,
                    "is_valid": r.is_valid,
                    "confidence": f"{r.confidence:.0%}",
                    "suggestions": r.suggestions
                }
                for r in results
            ]
        }

# Example usage
if __name__ == "__main__":
    print("=== Email Validation Demo ===\n")
    
    test_emails = [
        "user@gmail.com",
        "USER@YAHOO.COM",
        "invalid-email",
        "test@tempmail.com",
        "john.doe+newsletter@gmail.com",
        "random123456789"
    ]
    
    for email in test_emails:
        result = EmailCleaner.validate(email)
        print(f"{email:40} → {result.email:40} ({result.confidence:.0%})")
        if result.suggestions:
            for sug in result.suggestions:
                print(f"  💡 {sug}")
        print()
