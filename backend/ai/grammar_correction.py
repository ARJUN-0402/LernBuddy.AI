import language_tool_python
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
import torch
from typing import Dict, List, Any, Optional
import re
import os

class GrammarCorrector:
    def __init__(self):
        self.language_tool = None
        self.bert_model = None
        self.tokenizer = None
        self.device = 0 if torch.cuda.is_available() else -1

        # Initialize LanguageTool for German
        try:
            self.language_tool = language_tool_python.LanguageTool('de')
            print("LanguageTool initialized for German")
        except Exception as e:
            print(f"Warning: Could not initialize LanguageTool: {e}")

        # Initialize BERT model for German grammar correction
        try:
            model_name = "dbmdz/bert-base-german-cased"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.bert_model = AutoModelForTokenClassification.from_pretrained(model_name)
            print("BERT model loaded for German grammar correction")
        except Exception as e:
            print(f"Warning: Could not load BERT model: {e}")

    async def correct_text(self, text: str, user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Correct German text using multiple approaches
        """
        if not text.strip():
            return {
                "original_text": text,
                "corrected_text": text,
                "corrections": [],
                "explanation": "Empty text provided",
                "confidence": 1.0,
                "language": "de"
            }

        corrections = []
        corrected_text = text

        # Use LanguageTool if available
        if self.language_tool:
            try:
                matches = self.language_tool.check(text)
                if matches:
                    # Apply corrections
                    corrected_text = language_tool_python.utils.correct(text, matches)
                    corrections.extend([
                        {
                            "type": "grammar",
                            "original": match.context,
                            "suggestion": match.replacements[0] if match.replacements else "",
                            "message": match.message,
                            "rule": match.ruleId,
                            "offset": match.offset,
                            "length": match.errorLength
                        }
                        for match in matches[:5]  # Limit to first 5 corrections
                    ])
            except Exception as e:
                print(f"LanguageTool error: {e}")

        # Use BERT model for additional analysis if available
        if self.bert_model and self.tokenizer:
            try:
                # Simple rule-based corrections for common German mistakes
                bert_corrections = self._bert_analyze_text(text)
                corrections.extend(bert_corrections)
            except Exception as e:
                print(f"BERT analysis error: {e}")

        # Calculate confidence based on corrections made
        confidence = max(0.1, 1.0 - (len(corrections) * 0.1))

        # Generate explanation
        explanation = self._generate_explanation(corrections, text)

        return {
            "original_text": text,
            "corrected_text": corrected_text,
            "corrections": corrections,
            "explanation": explanation,
            "confidence": confidence,
            "language": "de"
        }

    def _bert_analyze_text(self, text: str) -> List[Dict[str, Any]]:
        """Analyze text using BERT model for grammar issues"""
        corrections = []

        # Common German grammar patterns
        patterns = [
            # Article-noun agreement
            (r'\b(das|die|der)\s+(\w+)', 'article_noun_agreement'),
            # Verb conjugation
            (r'\b(bin|ist|sind|haben|sein)\s+(\w+)', 'verb_conjugation'),
            # Word order (simple SVO check)
            (r'\b(\w+)\s+(\w+)\s+(\w+)', 'word_order'),
        ]

        for pattern, rule_type in patterns:
            matches = re.finditer(pattern, text.lower())
            for match in matches:
                if self._check_grammar_issue(match.group(), rule_type):
                    corrections.append({
                        "type": rule_type,
                        "original": match.group(),
                        "suggestion": self._suggest_correction(match.group(), rule_type),
                        "message": f"Possible {rule_type} issue",
                        "rule": rule_type,
                        "offset": match.start(),
                        "length": len(match.group())
                    })

        return corrections[:3]  # Limit corrections

    def _check_grammar_issue(self, text: str, rule_type: str) -> bool:
        """Check if there's a grammar issue"""
        # Simple heuristics - in production, use proper ML model
        if rule_type == "article_noun_agreement":
            # Check for common article mistakes
            return any(word in text for word in ["das Mädchen", "der Auto"])
        return False

    def _suggest_correction(self, text: str, rule_type: str) -> str:
        """Suggest correction for grammar issue"""
        if rule_type == "article_noun_agreement":
            # Simple corrections
            corrections = {
                "das Mädchen": "die Mädchen",
                "der Auto": "das Auto"
            }
            return corrections.get(text, text)
        return text

    def _generate_explanation(self, corrections: List[Dict[str, Any]], original_text: str) -> str:
        """Generate human-readable explanation"""
        if not corrections:
            return "Your German sentence looks good! No grammar corrections needed."

        explanation_parts = []
        for correction in corrections[:3]:  # Limit to 3 corrections
            if correction.get("message"):
                explanation_parts.append(correction["message"])

        if explanation_parts:
            return "Corrections made: " + "; ".join(explanation_parts)
        else:
            return "Your text has been reviewed for German grammar."

    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return ["de", "en"]  # German and English

# Global instance
grammar_corrector = GrammarCorrector()