"""LLM service for generating fraud reports."""

import os
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

# Optional OpenAI integration
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI not available. Install with: pip install openai")


class LLMReportGenerator:
    """Generate human-readable fraud reports using LLM."""
    
    def __init__(self):
        self.client = None
        if OPENAI_AVAILABLE:
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
            else:
                logger.warning("OPENAI_API_KEY not set. LLM reports will use fallback.")
    
    def generate_fraud_report(self, flagged_claims: List[Dict]) -> str:
        """
        Generate comprehensive fraud report.
        
        Args:
            flagged_claims: List of claim dictionaries with fraud details
        
        Returns:
            Human-readable report text
        """
        if not flagged_claims:
            return "No fraudulent claims detected in the current analysis."
        
        # Use LLM if available, otherwise use template
        if self.client:
            return self._generate_llm_report(flagged_claims)
        else:
            return self._generate_template_report(flagged_claims)
    
    def _generate_llm_report(self, flagged_claims: List[Dict]) -> str:
        """Generate report using OpenAI API."""
        try:
            # Prepare data summary
            summary = self._prepare_summary(flagged_claims)
            
            prompt = f"""You are a healthcare fraud analyst. Generate a professional fraud detection report based on the following data:

{summary}

The report should include:
1. Executive Summary
2. Key Findings
3. Fraud Patterns Identified
4. Risk Assessment
5. Recommendations

Use clear, professional language suitable for healthcare administrators."""

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a healthcare fraud detection expert."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"LLM report generation failed: {e}")
            return self._generate_template_report(flagged_claims)
    
    def _generate_template_report(self, flagged_claims: List[Dict]) -> str:
        """Generate report using template (fallback)."""
        total_flagged = len(flagged_claims)
        total_amount = sum(c.get('claim_amount', 0) for c in flagged_claims)
        
        # Count fraud types
        fraud_types = {}
        for claim in flagged_claims:
            fraud_type = claim.get('fraud_type', 'Unknown')
            fraud_types[fraud_type] = fraud_types.get(fraud_type, 0) + 1
        
        # Risk levels
        risk_levels = {'High': 0, 'Medium': 0, 'Low': 0}
        for claim in flagged_claims:
            level = claim.get('risk_level', 'Low')
            risk_levels[level] = risk_levels.get(level, 0) + 1
        
        report = f"""
AYUSHMAN BHARAT FRAUD DETECTION REPORT
Generated: {self._get_timestamp()}

═══════════════════════════════════════════════════════════════

EXECUTIVE SUMMARY

Total Flagged Claims: {total_flagged}
Total Suspicious Amount: ₹{total_amount:,.2f}
High Risk Cases: {risk_levels['High']}
Medium Risk Cases: {risk_levels['Medium']}

═══════════════════════════════════════════════════════════════

KEY FINDINGS

Fraud Pattern Distribution:
"""
        
        for fraud_type, count in sorted(fraud_types.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_flagged) * 100
            report += f"  • {fraud_type}: {count} cases ({percentage:.1f}%)\n"
        
        report += f"""
═══════════════════════════════════════════════════════════════

TOP SUSPICIOUS CLAIMS

"""
        
        # Show top 5 highest risk claims
        sorted_claims = sorted(flagged_claims, key=lambda x: x.get('risk_score', 0), reverse=True)[:5]
        
        for i, claim in enumerate(sorted_claims, 1):
            report += f"""
Claim #{i}
  Claim ID: {claim.get('claim_id', 'N/A')}
  Hospital: {claim.get('hospital_id', 'N/A')}
  Amount: ₹{claim.get('claim_amount', 0):,.2f}
  Risk Score: {claim.get('risk_score', 0):.1f}/100
  Fraud Type: {claim.get('fraud_type', 'N/A')}
  Explanation: {claim.get('fraud_explanation', 'N/A')[:150]}...
"""
        
        report += """
═══════════════════════════════════════════════════════════════

RECOMMENDATIONS

1. IMMEDIATE ACTIONS
   • Review all High-risk claims flagged in this report
   • Suspend payments for claims with risk score > 85
   • Initiate detailed investigation for repeat offenders

2. PREVENTIVE MEASURES
   • Implement real-time claim validation
   • Enhance provider credentialing process
   • Conduct regular audits of high-volume hospitals

3. SYSTEM IMPROVEMENTS
   • Update fraud detection rules based on new patterns
   • Integrate additional data sources for validation
   • Train staff on emerging fraud schemes

═══════════════════════════════════════════════════════════════

This report is generated by AI-powered fraud detection system.
For questions, contact the fraud investigation team.
"""
        
        return report
    
    def _prepare_summary(self, flagged_claims: List[Dict]) -> str:
        """Prepare data summary for LLM."""
        summary = f"Total flagged claims: {len(flagged_claims)}\n\n"
        
        # Sample claims
        for claim in flagged_claims[:10]:
            summary += f"- Claim {claim.get('claim_id')}: "
            summary += f"₹{claim.get('claim_amount', 0):,.2f}, "
            summary += f"Risk: {claim.get('risk_score', 0):.0f}/100, "
            summary += f"Type: {claim.get('fraud_type', 'N/A')}\n"
        
        return summary
    
    def _get_timestamp(self) -> str:
        """Get formatted timestamp."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
