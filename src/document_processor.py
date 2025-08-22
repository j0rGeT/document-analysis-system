import os
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import PyPDF2
import docx
import pandas as pd
from loguru import logger

@dataclass
class DocumentMetadata:
    id: str
    filename: str
    file_type: str
    file_size: int
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    upload_timestamp: str = ""

@dataclass
class DocumentChunk:
    id: str
    document_id: str
    content: str
    chunk_index: int
    metadata: Dict[str, Any]

class DocumentProcessor:
    def __init__(self, upload_dir: str, processed_dir: str):
        self.upload_dir = Path(upload_dir)
        self.processed_dir = Path(processed_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)

    def process_document(self, file_path: str) -> DocumentMetadata:
        """Process uploaded document and extract metadata"""
        file_path = Path(file_path)
        doc_id = str(uuid.uuid4())
        
        metadata = DocumentMetadata(
            id=doc_id,
            filename=file_path.name,
            file_type=file_path.suffix.lower(),
            file_size=file_path.stat().st_size
        )
        
        try:
            if file_path.suffix.lower() == '.pdf':
                metadata = self._process_pdf(file_path, metadata)
            elif file_path.suffix.lower() in ['.doc', '.docx']:
                metadata = self._process_docx(file_path, metadata)
            elif file_path.suffix.lower() in ['.txt']:
                metadata = self._process_txt(file_path, metadata)
            elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                metadata = self._process_excel(file_path, metadata)
            else:
                logger.warning(f"Unsupported file type: {file_path.suffix}")
                
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {e}")
            
        return metadata

    def _process_pdf(self, file_path: Path, metadata: DocumentMetadata) -> DocumentMetadata:
        """Extract text and metadata from PDF"""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            metadata.page_count = len(pdf_reader.pages)
            
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            metadata.word_count = len(text.split())
            
            # Save extracted text
            text_file = self.processed_dir / f"{metadata.id}.txt"
            with open(text_file, 'w', encoding='utf-8') as f:
                f.write(text)
                
        return metadata

    def _process_docx(self, file_path: Path, metadata: DocumentMetadata) -> DocumentMetadata:
        """Extract text from Word document"""
        doc = docx.Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        
        metadata.word_count = len(text.split())
        
        # Save extracted text
        text_file = self.processed_dir / f"{metadata.id}.txt"
        with open(text_file, 'w', encoding='utf-8') as f:
            f.write(text)
            
        return metadata

    def _process_txt(self, file_path: Path, metadata: DocumentMetadata) -> DocumentMetadata:
        """Process plain text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        metadata.word_count = len(text.split())
        
        # Copy to processed directory
        text_file = self.processed_dir / f"{metadata.id}.txt"
        with open(text_file, 'w', encoding='utf-8') as f:
            f.write(text)
            
        return metadata

    def _process_excel(self, file_path: Path, metadata: DocumentMetadata) -> DocumentMetadata:
        """Extract text from Excel file"""
        df = pd.read_excel(file_path, sheet_name=None)
        
        text = ""
        for sheet_name, sheet_df in df.items():
            text += f"Sheet: {sheet_name}\n"
            text += sheet_df.to_string() + "\n\n"
        
        metadata.word_count = len(text.split())
        
        # Save extracted text
        text_file = self.processed_dir / f"{metadata.id}.txt"
        with open(text_file, 'w', encoding='utf-8') as f:
            f.write(text)
            
        return metadata

    def chunk_document(self, doc_id: str, chunk_size: int = 1000, overlap: int = 200) -> List[DocumentChunk]:
        """Split document into overlapping chunks for processing"""
        text_file = self.processed_dir / f"{doc_id}.txt"
        
        if not text_file.exists():
            logger.error(f"Processed text file not found for document {doc_id}")
            return []
        
        with open(text_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        chunks = []
        words = text.split()
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = " ".join(chunk_words)
            
            chunk = DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                content=chunk_text,
                chunk_index=len(chunks),
                metadata={
                    "start_word": i,
                    "end_word": min(i + chunk_size, len(words)),
                    "word_count": len(chunk_words)
                }
            )
            chunks.append(chunk)
            
            if i + chunk_size >= len(words):
                break
                
        return chunks

    def get_document_text(self, doc_id: str) -> str:
        """Get full text of processed document"""
        text_file = self.processed_dir / f"{doc_id}.txt"
        
        if not text_file.exists():
            return ""
        
        with open(text_file, 'r', encoding='utf-8') as f:
            return f.read()