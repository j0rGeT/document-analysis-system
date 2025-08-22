import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import spacy
from transformers import pipeline
from loguru import logger

@dataclass
class LegalClause:
    clause_type: str
    content: str
    confidence: float
    position: tuple
    importance: str

@dataclass
class LegalAnalysisResult:
    document_id: str
    document_type: str
    key_clauses: List[LegalClause]
    entities: List[Dict[str, Any]]
    risks: List[Dict[str, Any]]
    summary: str
    compliance_score: float

class LegalDocumentAnalyzer:
    def __init__(self):
        # Load NLP model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Legal clause patterns
        self.clause_patterns = {
            "termination": [
                r"termination",
                r"terminate",
                r"end.*agreement",
                r"breach.*contract",
                r"default"
            ],
            "liability": [
                r"liability",
                r"liable",
                r"damages",
                r"compensation",
                r"indemnif"
            ],
            "confidentiality": [
                r"confidential",
                r"non-disclosure",
                r"proprietary",
                r"trade secret",
                r"confidential information"
            ],
            "payment": [
                r"payment",
                r"fee",
                r"compensation",
                r"salary",
                r"remuneration"
            ],
            "intellectual_property": [
                r"intellectual property",
                r"copyright",
                r"patent",
                r"trademark",
                r"ip rights"
            ],
            "governing_law": [
                r"governing law",
                r"jurisdiction",
                r"applicable law",
                r"legal jurisdiction"
            ],
            "force_majeure": [
                r"force majeure",
                r"act of god",
                r"unforeseeable circumstances",
                r"beyond.*control"
            ]
        }
        
        # Risk keywords
        self.risk_keywords = {
            "high": [
                "unlimited liability",
                "personal guarantee",
                "criminal liability",
                "automatic termination",
                "no cure period"
            ],
            "medium": [
                "liquidated damages",
                "material breach",
                "immediate termination",
                "exclusive remedy"
            ],
            "low": [
                "reasonable efforts",
                "good faith",
                "mutual consent",
                "written notice"
            ]
        }

    def analyze_document(self, text: str, document_id: str) -> LegalAnalysisResult:
        """Perform comprehensive legal document analysis"""
        try:
            # Extract key clauses
            key_clauses = self._extract_key_clauses(text)
            
            # Extract legal entities
            entities = self._extract_legal_entities(text)
            
            # Assess risks
            risks = self._assess_risks(text)
            
            # Generate summary
            summary = self._generate_summary(text, key_clauses)
            
            # Calculate compliance score
            compliance_score = self._calculate_compliance_score(key_clauses, risks)
            
            return LegalAnalysisResult(
                document_id=document_id,
                document_type="legal",
                key_clauses=key_clauses,
                entities=entities,
                risks=risks,
                summary=summary,
                compliance_score=compliance_score
            )
            
        except Exception as e:
            logger.error(f"Error analyzing legal document: {e}")
            return LegalAnalysisResult(
                document_id=document_id,
                document_type="legal",
                key_clauses=[],
                entities=[],
                risks=[],
                summary="Analysis failed",
                compliance_score=0.0
            )

    def _extract_key_clauses(self, text: str) -> List[LegalClause]:
        """Extract and classify legal clauses"""
        clauses = []
        sentences = text.split('.')
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip().lower()
            if len(sentence) < 20:  # Skip very short sentences
                continue
                
            for clause_type, patterns in self.clause_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, sentence, re.IGNORECASE):
                        confidence = self._calculate_clause_confidence(sentence, pattern)
                        importance = self._assess_clause_importance(sentence, clause_type)
                        
                        clause = LegalClause(
                            clause_type=clause_type,
                            content=sentence,
                            confidence=confidence,
                            position=(i, i+1),
                            importance=importance
                        )
                        clauses.append(clause)
                        break
        
        # Remove duplicates and sort by importance
        unique_clauses = []
        seen_content = set()
        
        for clause in clauses:
            if clause.content not in seen_content:
                unique_clauses.append(clause)
                seen_content.add(clause.content)
        
        return sorted(unique_clauses, key=lambda x: (x.importance == "high", x.confidence), reverse=True)

    def _extract_legal_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract legal entities using NER"""
        entities = []
        
        if self.nlp is None:
            return entities
        
        doc = self.nlp(text)
        
        for ent in doc.ents:
            if ent.label_ in ["PERSON", "ORG", "GPE", "DATE", "MONEY", "LAW"]:
                entities.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "description": spacy.explain(ent.label_),
                    "start": ent.start_char,
                    "end": ent.end_char
                })
        
        # Add custom legal entity detection
        contract_parties = self._extract_contract_parties(text)
        entities.extend(contract_parties)
        
        return entities

    def _extract_contract_parties(self, text: str) -> List[Dict[str, Any]]:
        """Extract contract parties using regex patterns"""
        parties = []
        
        # Pattern for party definitions
        party_patterns = [
            r'(".*?")\s*\(.*?(".*?")\)',  # "Party Name" (hereinafter "Short Name")
            r'(hereby|hereinafter)\s+(?:called|referred to as)\s+["\'](.*?)["\']',
            r'WHEREAS,?\s+([A-Z][^,]*),?\s+(?:a|an)\s+(?:corporation|company|llc)'
        ]
        
        for pattern in party_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                parties.append({
                    "text": match.group(1) if match.group(1) else match.group(0),
                    "label": "CONTRACT_PARTY",
                    "description": "Contract Party",
                    "start": match.start(),
                    "end": match.end()
                })
        
        return parties

    def _assess_risks(self, text: str) -> List[Dict[str, Any]]:
        """Assess legal risks in the document"""
        risks = []
        text_lower = text.lower()
        
        for risk_level, keywords in self.risk_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Find context around the keyword
                    start_pos = text_lower.find(keyword)
                    context_start = max(0, start_pos - 100)
                    context_end = min(len(text), start_pos + len(keyword) + 100)
                    context = text[context_start:context_end]
                    
                    risks.append({
                        "level": risk_level,
                        "keyword": keyword,
                        "context": context,
                        "position": start_pos,
                        "description": self._get_risk_description(keyword, risk_level)
                    })
        
        return sorted(risks, key=lambda x: {"high": 3, "medium": 2, "low": 1}[x["level"]], reverse=True)

    def _generate_summary(self, text: str, clauses: List[LegalClause]) -> str:
        """Generate document summary"""
        # Count different types of clauses
        clause_counts = {}
        for clause in clauses:
            clause_counts[clause.clause_type] = clause_counts.get(clause.clause_type, 0) + 1
        
        summary_parts = []
        
        # Document overview
        word_count = len(text.split())
        summary_parts.append(f"Legal document with {word_count} words.")
        
        # Key clauses summary
        if clause_counts:
            top_clauses = sorted(clause_counts.items(), key=lambda x: x[1], reverse=True)[:3]
            clause_list = ", ".join([f"{count} {clause_type}" for clause_type, count in top_clauses])
            summary_parts.append(f"Key provisions include: {clause_list}.")
        
        # High-importance clauses
        high_importance_clauses = [c for c in clauses if c.importance == "high"]
        if high_importance_clauses:
            summary_parts.append(f"Contains {len(high_importance_clauses)} high-importance clauses requiring attention.")
        
        return " ".join(summary_parts)

    def _calculate_compliance_score(self, clauses: List[LegalClause], risks: List[Dict[str, Any]]) -> float:
        """Calculate a compliance/quality score for the document"""
        score = 100.0
        
        # Deduct points for high-risk items
        high_risks = [r for r in risks if r["level"] == "high"]
        score -= len(high_risks) * 15
        
        medium_risks = [r for r in risks if r["level"] == "medium"]
        score -= len(medium_risks) * 8
        
        # Add points for having important clauses
        important_clause_types = ["termination", "liability", "confidentiality", "governing_law"]
        present_important_clauses = set(c.clause_type for c in clauses if c.clause_type in important_clause_types)
        score += len(present_important_clauses) * 5
        
        # Ensure score is within 0-100 range
        return max(0.0, min(100.0, score))

    def _calculate_clause_confidence(self, sentence: str, pattern: str) -> float:
        """Calculate confidence score for clause detection"""
        # Simple confidence based on pattern strength and context
        base_confidence = 0.7
        
        # Boost confidence if pattern appears multiple times
        pattern_count = len(re.findall(pattern, sentence, re.IGNORECASE))
        confidence = base_confidence + (pattern_count - 1) * 0.1
        
        # Boost confidence for longer, more detailed sentences
        if len(sentence) > 100:
            confidence += 0.1
        
        return min(1.0, confidence)

    def _assess_clause_importance(self, sentence: str, clause_type: str) -> str:
        """Assess the importance level of a clause"""
        high_importance_indicators = [
            "shall", "must", "required", "mandatory", "prohibited",
            "liable", "damages", "breach", "default", "terminate"
        ]
        
        medium_importance_indicators = [
            "should", "may", "recommended", "advised", "preferred"
        ]
        
        sentence_lower = sentence.lower()
        
        high_count = sum(1 for indicator in high_importance_indicators if indicator in sentence_lower)
        medium_count = sum(1 for indicator in medium_importance_indicators if indicator in sentence_lower)
        
        if high_count >= 2 or (high_count >= 1 and clause_type in ["termination", "liability"]):
            return "high"
        elif high_count >= 1 or medium_count >= 2:
            return "medium"
        else:
            return "low"

    def _get_risk_description(self, keyword: str, level: str) -> str:
        """Get description for identified risks"""
        descriptions = {
            "unlimited liability": "Unlimited liability exposure - consider liability caps",
            "personal guarantee": "Personal guarantee required - high personal risk",
            "criminal liability": "Potential criminal liability - requires legal review",
            "automatic termination": "Automatic termination clause - limited cure opportunities",
            "liquidated damages": "Pre-determined damages - review calculation method",
            "material breach": "Material breach provisions - understand scope",
            "reasonable efforts": "Standard reasonable efforts obligation"
        }
        
        return descriptions.get(keyword, f"{level.title()} risk item requiring review")