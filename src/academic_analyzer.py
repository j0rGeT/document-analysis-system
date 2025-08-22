import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import textstat
from loguru import logger

@dataclass
class ResearchSection:
    section_type: str
    content: str
    start_position: int
    end_position: int
    word_count: int

@dataclass
class Citation:
    text: str
    style: str
    position: int
    authors: List[str]
    year: Optional[str]

@dataclass
class AcademicAnalysisResult:
    document_id: str
    document_type: str
    title: str
    abstract: str
    authors: List[str]
    sections: List[ResearchSection]
    citations: List[Citation]
    keywords: List[str]
    summary: str
    readability_score: float
    academic_level: str

class AcademicPaperAnalyzer:
    def __init__(self, summarization_model: str = "facebook/bart-large-cnn"):
        # Load NLP model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Load summarization model
        try:
            self.summarizer = pipeline("summarization", model=summarization_model)
        except Exception as e:
            logger.warning(f"Failed to load summarization model: {e}")
            self.summarizer = None
        
        # Academic section patterns
        self.section_patterns = {
            "abstract": [
                r"^\s*abstract\s*$",
                r"^\s*summary\s*$"
            ],
            "introduction": [
                r"^\s*introduction\s*$",
                r"^\s*1\.\s*introduction",
                r"^\s*background\s*$"
            ],
            "literature_review": [
                r"^\s*literature\s+review\s*$",
                r"^\s*related\s+work\s*$",
                r"^\s*previous\s+work\s*$"
            ],
            "methodology": [
                r"^\s*methodology\s*$",
                r"^\s*methods\s*$",
                r"^\s*approach\s*$",
                r"^\s*experimental\s+setup\s*$"
            ],
            "results": [
                r"^\s*results\s*$",
                r"^\s*findings\s*$",
                r"^\s*experimental\s+results\s*$"
            ],
            "discussion": [
                r"^\s*discussion\s*$",
                r"^\s*analysis\s*$"
            ],
            "conclusion": [
                r"^\s*conclusion\s*$",
                r"^\s*conclusions\s*$",
                r"^\s*summary\s+and\s+conclusion"
            ],
            "references": [
                r"^\s*references\s*$",
                r"^\s*bibliography\s*$",
                r"^\s*works\s+cited\s*$"
            ]
        }
        
        # Citation patterns
        self.citation_patterns = {
            "apa": r'\([^)]*\d{4}[^)]*\)',  # (Author, 2023)
            "mla": r'\([^)]*\d+\)',         # (Author 123)
            "ieee": r'\[\d+\]',             # [1]
            "harvard": r'\([^)]*,\s*\d{4}\)', # (Author, 2023)
        }

    def analyze_document(self, text: str, document_id: str) -> AcademicAnalysisResult:
        """Perform comprehensive academic paper analysis"""
        try:
            # Extract basic information
            title = self._extract_title(text)
            authors = self._extract_authors(text)
            
            # Extract sections
            sections = self._extract_sections(text)
            
            # Extract abstract
            abstract = self._extract_abstract(text, sections)
            
            # Extract citations
            citations = self._extract_citations(text)
            
            # Extract keywords
            keywords = self._extract_keywords(text)
            
            # Generate summary
            summary = self._generate_summary(text, sections)
            
            # Calculate readability
            readability_score = self._calculate_readability(text)
            academic_level = self._determine_academic_level(readability_score, sections)
            
            return AcademicAnalysisResult(
                document_id=document_id,
                document_type="academic",
                title=title,
                abstract=abstract,
                authors=authors,
                sections=sections,
                citations=citations,
                keywords=keywords,
                summary=summary,
                readability_score=readability_score,
                academic_level=academic_level
            )
            
        except Exception as e:
            logger.error(f"Error analyzing academic document: {e}")
            return AcademicAnalysisResult(
                document_id=document_id,
                document_type="academic",
                title="Analysis failed",
                abstract="",
                authors=[],
                sections=[],
                citations=[],
                keywords=[],
                summary="Analysis failed",
                readability_score=0.0,
                academic_level="unknown"
            )

    def _extract_title(self, text: str) -> str:
        """Extract paper title"""
        lines = text.split('\n')
        
        # Look for title in first few lines
        for i, line in enumerate(lines[:10]):
            line = line.strip()
            if (len(line) > 10 and 
                len(line) < 200 and 
                not line.lower().startswith(('abstract', 'author', 'email', 'university'))):
                # Check if it looks like a title (proper case, no periods at end)
                if (line[0].isupper() and 
                    not line.endswith('.') and 
                    line.count(' ') > 1):
                    return line
        
        return "Title not found"

    def _extract_authors(self, text: str) -> List[str]:
        """Extract author names"""
        authors = []
        lines = text.split('\n')
        
        # Look for author patterns in first 20 lines
        for line in lines[:20]:
            line = line.strip()
            
            # Skip empty lines and common headers
            if not line or line.lower() in ['abstract', 'introduction', 'keywords']:
                continue
            
            # Pattern 1: Names followed by affiliations
            if re.search(r'^[A-Z][a-z]+\s+[A-Z][a-z]+', line):
                # Extract names before numbers or affiliations
                names = re.findall(r'([A-Z][a-z]+\s+[A-Z][a-z]+)', line)
                authors.extend(names)
            
            # Pattern 2: Names separated by commas/and
            if ' and ' in line or ',' in line:
                potential_authors = re.split(r'\s+and\s+|,\s*', line)
                for author in potential_authors:
                    author = author.strip()
                    if (len(author.split()) == 2 and 
                        all(part[0].isupper() for part in author.split())):
                        authors.append(author)
        
        return list(set(authors))  # Remove duplicates

    def _extract_sections(self, text: str) -> List[ResearchSection]:
        """Extract and classify document sections"""
        sections = []
        lines = text.split('\n')
        current_section = None
        current_content = []
        current_start = 0
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            # Check if line is a section header
            section_type = self._identify_section_type(line_stripped)
            
            if section_type:
                # Save previous section
                if current_section and current_content:
                    content = '\n'.join(current_content).strip()
                    if content:
                        sections.append(ResearchSection(
                            section_type=current_section,
                            content=content,
                            start_position=current_start,
                            end_position=i,
                            word_count=len(content.split())
                        ))
                
                # Start new section
                current_section = section_type
                current_content = []
                current_start = i
            else:
                # Add line to current section
                if current_section and line_stripped:
                    current_content.append(line_stripped)
        
        # Add final section
        if current_section and current_content:
            content = '\n'.join(current_content).strip()
            if content:
                sections.append(ResearchSection(
                    section_type=current_section,
                    content=content,
                    start_position=current_start,
                    end_position=len(lines),
                    word_count=len(content.split())
                ))
        
        return sections

    def _identify_section_type(self, line: str) -> Optional[str]:
        """Identify if a line is a section header"""
        line_lower = line.lower()
        
        for section_type, patterns in self.section_patterns.items():
            for pattern in patterns:
                if re.match(pattern, line_lower):
                    return section_type
        
        return None

    def _extract_abstract(self, text: str, sections: List[ResearchSection]) -> str:
        """Extract abstract from document"""
        # First try to find abstract in sections
        for section in sections:
            if section.section_type == "abstract":
                return section.content
        
        # If no abstract section found, look for abstract keyword
        lines = text.split('\n')
        abstract_started = False
        abstract_lines = []
        
        for line in lines:
            line = line.strip()
            
            if re.match(r'^\s*abstract\s*:?\s*$', line, re.IGNORECASE):
                abstract_started = True
                continue
            
            if abstract_started:
                if (line and 
                    not re.match(r'^\s*(keywords?|introduction|1\.)', line, re.IGNORECASE)):
                    abstract_lines.append(line)
                else:
                    break
        
        return '\n'.join(abstract_lines) if abstract_lines else ""

    def _extract_citations(self, text: str) -> List[Citation]:
        """Extract citations from the document"""
        citations = []
        
        for style, pattern in self.citation_patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                citation_text = match.group(0)
                authors = self._extract_citation_authors(citation_text)
                year = self._extract_citation_year(citation_text)
                
                citations.append(Citation(
                    text=citation_text,
                    style=style,
                    position=match.start(),
                    authors=authors,
                    year=year
                ))
        
        return citations

    def _extract_citation_authors(self, citation_text: str) -> List[str]:
        """Extract author names from citation"""
        # Remove brackets and parentheses
        clean_text = re.sub(r'[\[\]()]', '', citation_text)
        
        # Look for name patterns
        authors = re.findall(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]*\.?)*)', clean_text)
        return authors

    def _extract_citation_year(self, citation_text: str) -> Optional[str]:
        """Extract year from citation"""
        year_match = re.search(r'\b(19|20)\d{2}\b', citation_text)
        return year_match.group(0) if year_match else None

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from the document"""
        keywords = []
        
        # Look for explicit keywords section
        lines = text.split('\n')
        keywords_started = False
        
        for line in lines:
            line = line.strip()
            
            if re.match(r'^\s*keywords?\s*:?\s*$', line, re.IGNORECASE):
                keywords_started = True
                continue
            
            if keywords_started:
                if line and not re.match(r'^\s*(introduction|1\.)', line, re.IGNORECASE):
                    # Extract keywords from line
                    keyword_candidates = re.split(r'[,;]', line)
                    for keyword in keyword_candidates:
                        keyword = keyword.strip().lower()
                        if keyword and len(keyword) > 2:
                            keywords.append(keyword)
                else:
                    break
        
        # If no explicit keywords found, extract using NLP
        if not keywords and self.nlp:
            doc = self.nlp(text[:2000])  # Use first 2000 chars
            
            # Extract noun phrases as potential keywords
            for chunk in doc.noun_chunks:
                if (len(chunk.text.split()) <= 3 and 
                    len(chunk.text) > 3 and 
                    chunk.text.lower() not in ['the', 'this', 'that']):
                    keywords.append(chunk.text.lower())
        
        return list(set(keywords))[:10]  # Return top 10 unique keywords

    def _generate_summary(self, text: str, sections: List[ResearchSection]) -> str:
        """Generate paper summary"""
        summary_parts = []
        
        # Use abstract if available
        abstract_section = next((s for s in sections if s.section_type == "abstract"), None)
        if abstract_section:
            summary_parts.append(f"Abstract: {abstract_section.content[:200]}...")
        
        # Summarize key sections
        key_sections = ["introduction", "methodology", "results", "conclusion"]
        for section_type in key_sections:
            section = next((s for s in sections if s.section_type == section_type), None)
            if section and self.summarizer:
                try:
                    # Truncate content for summarization
                    content = section.content[:1000]
                    if len(content) > 100:
                        summary = self.summarizer(content, max_length=50, min_length=20)
                        summary_parts.append(f"{section_type.title()}: {summary[0]['summary_text']}")
                except Exception as e:
                    logger.warning(f"Summarization failed for {section_type}: {e}")
        
        return " ".join(summary_parts) if summary_parts else "Summary generation failed"

    def _calculate_readability(self, text: str) -> float:
        """Calculate readability score using multiple metrics"""
        try:
            flesch_score = textstat.flesch_reading_ease(text)
            fog_score = textstat.gunning_fog(text)
            
            # Average the scores and normalize to 0-100
            avg_score = (flesch_score + (20 - fog_score) * 5) / 2
            return max(0, min(100, avg_score))
        except:
            return 50.0  # Default middle score

    def _determine_academic_level(self, readability_score: float, sections: List[ResearchSection]) -> str:
        """Determine academic level based on readability and structure"""
        # Check for typical academic sections
        section_types = set(s.section_type for s in sections)
        academic_sections = {"methodology", "results", "discussion", "references"}
        
        if len(section_types.intersection(academic_sections)) >= 3:
            if readability_score < 30:
                return "graduate"
            elif readability_score < 50:
                return "undergraduate"
            else:
                return "high_school"
        else:
            return "informal"