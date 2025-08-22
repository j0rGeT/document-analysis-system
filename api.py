from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import tempfile
import os
from pathlib import Path
import uuid
from datetime import datetime

from src.config import get_settings, ensure_directories
from src.document_processor import DocumentProcessor
from src.knowledge_base import KnowledgeBase
from src.legal_analyzer import LegalDocumentAnalyzer
from src.academic_analyzer import AcademicPaperAnalyzer
from src.financial_analyzer import FinancialReportAnalyzer
from src.enhanced_analyzer import EnhancedDocumentAnalyzer

# Initialize FastAPI app
app = FastAPI(
    title="Document Analysis System API",
    description="API for document analysis and knowledge base management",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global components
processor = None
kb = None
legal_analyzer = None
academic_analyzer = None
financial_analyzer = None
enhanced_analyzer = None

@app.on_event("startup")
async def startup_event():
    """Initialize components on startup"""
    global processor, kb, legal_analyzer, academic_analyzer, financial_analyzer, enhanced_analyzer
    
    settings = get_settings()
    ensure_directories()
    
    processor = DocumentProcessor(settings.upload_dir, settings.processed_dir)
    kb = KnowledgeBase(settings.chroma_db_path, settings.embedding_model)
    legal_analyzer = LegalDocumentAnalyzer()
    academic_analyzer = AcademicPaperAnalyzer(settings.summarization_model)
    financial_analyzer = FinancialReportAnalyzer()
    enhanced_analyzer = EnhancedDocumentAnalyzer()

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Document Analysis System API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = "general"
):
    """Upload and process a document"""
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.txt', '.xlsx']
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed: {allowed_extensions}"
            )
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        # Process document
        metadata = processor.process_document(tmp_file_path)
        
        # Create chunks
        chunks = processor.chunk_document(metadata.id)
        
        # Add to knowledge base
        success = kb.add_document(metadata, chunks, document_type)
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        if success:
            return {
                "success": True,
                "document_id": metadata.id,
                "filename": metadata.filename,
                "file_type": metadata.file_type,
                "file_size": metadata.file_size,
                "page_count": metadata.page_count,
                "word_count": metadata.word_count,
                "chunks_created": len(chunks),
                "document_type": document_type
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to add document to knowledge base")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/legal/{document_id}")
async def analyze_legal_document(document_id: str):
    """Analyze a legal document"""
    try:
        # Get document text
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found or text extraction failed")
        
        # Perform analysis
        result = legal_analyzer.analyze_document(text, document_id)
        
        return {
            "success": True,
            "document_id": result.document_id,
            "summary": result.summary,
            "compliance_score": result.compliance_score,
            "key_clauses": [
                {
                    "type": clause.clause_type,
                    "content": clause.content,
                    "confidence": clause.confidence,
                    "importance": clause.importance
                }
                for clause in result.key_clauses
            ],
            "entities": result.entities,
            "risks": result.risks
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/academic/{document_id}")
async def analyze_academic_document(document_id: str):
    """Analyze an academic document"""
    try:
        # Get document text
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found or text extraction failed")
        
        # Perform analysis
        result = academic_analyzer.analyze_document(text, document_id)
        
        return {
            "success": True,
            "document_id": result.document_id,
            "title": result.title,
            "authors": result.authors,
            "abstract": result.abstract,
            "summary": result.summary,
            "academic_level": result.academic_level,
            "readability_score": result.readability_score,
            "keywords": result.keywords,
            "sections": [
                {
                    "type": section.section_type,
                    "word_count": section.word_count,
                    "content_preview": section.content[:200] + "..." if len(section.content) > 200 else section.content
                }
                for section in result.sections
            ],
            "citations": [
                {
                    "text": citation.text,
                    "style": citation.style,
                    "authors": citation.authors,
                    "year": citation.year
                }
                for citation in result.citations
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/financial/{document_id}")
async def analyze_financial_document(document_id: str):
    """Analyze a financial document"""
    try:
        # Get document text
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found or text extraction failed")
        
        # Perform analysis
        result = financial_analyzer.analyze_document(text, document_id)
        
        return {
            "success": True,
            "document_id": result.document_id,
            "company_name": result.company_name,
            "reporting_period": result.reporting_period,
            "summary": result.summary,
            "financial_health_score": result.financial_health_score,
            "key_metrics": [
                {
                    "name": metric.name,
                    "value": metric.value,
                    "currency": metric.currency,
                    "period": metric.period,
                    "category": metric.category
                }
                for metric in result.key_metrics
            ],
            "financial_ratios": [
                {
                    "name": ratio.name,
                    "value": ratio.value,
                    "description": ratio.description,
                    "benchmark": ratio.benchmark,
                    "status": ratio.status
                }
                for ratio in result.financial_ratios
            ],
            "trends": [
                {
                    "metric": trend.metric,
                    "trend_direction": trend.trend_direction,
                    "growth_rate": trend.growth_rate
                }
                for trend in result.trends
            ],
            "risk_factors": result.risk_factors
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search")
async def search_knowledge_base(
    query: str,
    document_type: str = "all",
    num_results: int = 5
):
    """Search the knowledge base"""
    try:
        if num_results > 20:
            num_results = 20
        
        results = kb.search_similar(query, document_type, num_results)
        
        return {
            "success": True,
            "query": query,
            "document_type": document_type,
            "results_count": len(results),
            "results": [
                {
                    "content": result["content"],
                    "metadata": result["metadata"],
                    "similarity": 1 - result["distance"],
                    "collection": result["collection"]
                }
                for result in results
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/{document_id}")
async def get_document_info(document_id: str):
    """Get document information"""
    try:
        # Get document chunks from knowledge base
        chunks = kb.get_document_chunks(document_id)
        
        if not chunks:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get document text
        text = processor.get_document_text(document_id)
        
        return {
            "success": True,
            "document_id": document_id,
            "chunks_count": len(chunks),
            "text_preview": text[:500] + "..." if len(text) > 500 else text,
            "chunks": [
                {
                    "content_preview": chunk["content"][:200] + "..." if len(chunk["content"]) > 200 else chunk["content"],
                    "metadata": chunk["metadata"]
                }
                for chunk in chunks[:10]  # Return first 10 chunks
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document from the knowledge base"""
    try:
        success = kb.delete_document(document_id)
        
        if success:
            return {"success": True, "message": f"Document {document_id} deleted successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to delete document")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_system_stats():
    """Get system statistics"""
    try:
        stats = kb.get_collection_stats()
        
        return {
            "success": True,
            "knowledge_base_stats": stats,
            "total_documents": sum(stats.values()),
            "timestamp": datetime.now()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/export/analysis/{document_id}")
async def export_analysis_results(document_id: str, format: str = "json"):
    """Export analysis results for a document"""
    try:
        # This would typically be stored in a database
        # For now, we'll generate fresh analysis
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Generate all types of analysis
        results = {
            "document_id": document_id,
            "timestamp": datetime.now().isoformat(),
            "legal_analysis": legal_analyzer.analyze_document(text, document_id).__dict__,
            "academic_analysis": academic_analyzer.analyze_document(text, document_id).__dict__,
            "financial_analysis": financial_analyzer.analyze_document(text, document_id).__dict__
        }
        
        if format.lower() == "json":
            return JSONResponse(content=results)
        else:
            raise HTTPException(status_code=400, detail="Only JSON format is currently supported")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/enhanced/{document_id}")
async def analyze_document_enhanced(
    document_id: str,
    analysis_focus: str = "comprehensive"
):
    """Perform enhanced AI analysis using DeepSeek"""
    try:
        # Get document text
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found or text extraction failed")
        
        # Determine document type from knowledge base
        chunks = kb.get_document_chunks(document_id)
        if not chunks:
            raise HTTPException(status_code=404, detail="Document not found in knowledge base")
        
        document_type = chunks[0]["metadata"].get("document_type", "general")
        
        # Perform enhanced analysis
        result = enhanced_analyzer.analyze_document(text, document_id, document_type, analysis_focus)
        
        return {
            "success": True,
            "document_id": document_id,
            "document_type": result.document_type,
            "analysis_quality_score": result.analysis_quality_score,
            "summary": result.summary,
            "deepseek_analysis": result.deepseek_analysis,
            "key_insights": result.key_insights,
            "keywords": result.keywords,
            "questions": result.questions,
            "basic_analysis": {
                "summary": getattr(result.basic_analysis, 'summary', ''),
                "compliance_score": getattr(result.basic_analysis, 'compliance_score', None),
                "financial_health_score": getattr(result.basic_analysis, 'financial_health_score', None),
                "readability_score": getattr(result.basic_analysis, 'readability_score', None)
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/compare/documents")
async def compare_documents(
    document_id1: str,
    document_id2: str
):
    """Compare two documents using DeepSeek AI"""
    try:
        # Get document texts
        text1 = processor.get_document_text(document_id1)
        text2 = processor.get_document_text(document_id2)
        
        if not text1 or not text2:
            raise HTTPException(status_code=404, detail="One or both documents not found")
        
        # Get document types
        chunks1 = kb.get_document_chunks(document_id1)
        chunks2 = kb.get_document_chunks(document_id2)
        
        doc1_type = chunks1[0]["metadata"].get("document_type", "general") if chunks1 else "general"
        doc2_type = chunks2[0]["metadata"].get("document_type", "general") if chunks2 else "general"
        
        # Perform comparison
        comparison = enhanced_analyzer.compare_documents(text1, text2, doc1_type, doc2_type)
        
        return {
            "success": True,
            "document1_id": document_id1,
            "document2_id": document_id2,
            "document1_type": doc1_type,
            "document2_type": doc2_type,
            "comparison_analysis": comparison
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analyze/statistics")
async def get_analysis_statistics():
    """Get analysis system statistics"""
    try:
        stats = enhanced_analyzer.get_analysis_statistics()
        
        return {
            "success": True,
            "statistics": stats,
            "timestamp": datetime.now()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/extract/{document_id}")
async def extract_information(
    document_id: str,
    info_type: str = "keywords"
):
    """Extract specific information from document using DeepSeek"""
    try:
        # Get document text
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found or text extraction failed")
        
        # Validate info_type
        valid_types = ["keywords", "entities", "topics", "questions"]
        if info_type not in valid_types:
            raise HTTPException(status_code=400, detail=f"Invalid info_type. Must be one of: {valid_types}")
        
        if enhanced_analyzer.deepseek_client:
            if info_type == "questions":
                extracted_info = enhanced_analyzer.deepseek_client.generate_questions(text, 10)
            else:
                extracted_info = enhanced_analyzer.deepseek_client.extract_key_information(text, info_type)
        else:
            extracted_info = []
        
        return {
            "success": True,
            "document_id": document_id,
            "info_type": info_type,
            "extracted_info": extracted_info,
            "count": len(extracted_info)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/summarize/{document_id}")
async def summarize_document(
    document_id: str,
    max_length: int = 200
):
    """Generate document summary using DeepSeek"""
    try:
        # Get document text
        text = processor.get_document_text(document_id)
        
        if not text:
            raise HTTPException(status_code=404, detail="Document not found or text extraction failed")
        
        if enhanced_analyzer.deepseek_client:
            summary = enhanced_analyzer.deepseek_client.summarize_text(text, max_length)
        else:
            summary = "DeepSeek summarization not available"
        
        return {
            "success": True,
            "document_id": document_id,
            "summary": summary,
            "max_length": max_length
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host=settings.host, port=settings.port)