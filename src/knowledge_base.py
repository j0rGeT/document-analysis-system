import os
from typing import List, Dict, Any, Optional, Tuple
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from loguru import logger
from .document_processor import DocumentChunk, DocumentMetadata

class KnowledgeBase:
    def __init__(self, db_path: str, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.db_path = db_path
        self.embedding_model_name = embedding_model
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Create collections for different document types
        self.legal_collection = self._get_or_create_collection("legal_documents")
        self.academic_collection = self._get_or_create_collection("academic_papers")
        self.financial_collection = self._get_or_create_collection("financial_reports")
        self.general_collection = self._get_or_create_collection("general_documents")

    def _get_or_create_collection(self, name: str):
        """Get or create a collection with the given name"""
        try:
            return self.client.get_collection(name)
        except:
            return self.client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"}
            )

    def add_document(self, 
                    document_metadata: DocumentMetadata, 
                    chunks: List[DocumentChunk],
                    document_type: str = "general") -> bool:
        """Add document chunks to the knowledge base"""
        try:
            collection = self._get_collection_by_type(document_type)
            
            # Prepare embeddings
            texts = [chunk.content for chunk in chunks]
            embeddings = self.embedding_model.encode(texts).tolist()
            
            # Prepare metadata
            metadatas = []
            ids = []
            
            for chunk in chunks:
                chunk_metadata = {
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "filename": document_metadata.filename,
                    "file_type": document_metadata.file_type,
                    "document_type": document_type,
                    **chunk.metadata
                }
                metadatas.append(chunk_metadata)
                ids.append(chunk.id)
            
            # Add to collection
            collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(chunks)} chunks for document {document_metadata.filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding document to knowledge base: {e}")
            return False

    def search_similar(self, 
                      query: str, 
                      document_type: str = "all",
                      n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents/chunks"""
        try:
            query_embedding = self.embedding_model.encode([query]).tolist()
            
            collections = self._get_collections_by_type(document_type)
            all_results = []
            
            for collection in collections:
                results = collection.query(
                    query_embeddings=query_embedding,
                    n_results=n_results,
                    include=["documents", "metadatas", "distances"]
                )
                
                # Format results
                for i in range(len(results["documents"][0])):
                    all_results.append({
                        "content": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i],
                        "collection": collection.name
                    })
            
            # Sort by distance and return top results
            all_results.sort(key=lambda x: x["distance"])
            return all_results[:n_results]
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            return []

    def get_document_chunks(self, document_id: str) -> List[Dict[str, Any]]:
        """Get all chunks for a specific document"""
        all_chunks = []
        
        for collection in [self.legal_collection, self.academic_collection, 
                          self.financial_collection, self.general_collection]:
            try:
                results = collection.get(
                    where={"document_id": document_id},
                    include=["documents", "metadatas"]
                )
                
                for i in range(len(results["documents"])):
                    all_chunks.append({
                        "content": results["documents"][i],
                        "metadata": results["metadatas"][i]
                    })
            except:
                continue
        
        # Sort by chunk index
        all_chunks.sort(key=lambda x: x["metadata"].get("chunk_index", 0))
        return all_chunks

    def delete_document(self, document_id: str) -> bool:
        """Delete all chunks for a document"""
        try:
            for collection in [self.legal_collection, self.academic_collection, 
                              self.financial_collection, self.general_collection]:
                try:
                    # Get all chunk IDs for this document
                    results = collection.get(
                        where={"document_id": document_id},
                        include=["metadatas"]
                    )
                    
                    if results["ids"]:
                        collection.delete(ids=results["ids"])
                        logger.info(f"Deleted {len(results['ids'])} chunks from {collection.name}")
                except:
                    continue
            
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document from knowledge base: {e}")
            return False

    def get_collection_stats(self) -> Dict[str, int]:
        """Get statistics about the knowledge base"""
        stats = {}
        
        for name, collection in [
            ("legal", self.legal_collection),
            ("academic", self.academic_collection),
            ("financial", self.financial_collection),
            ("general", self.general_collection)
        ]:
            try:
                count = collection.count()
                stats[name] = count
            except:
                stats[name] = 0
        
        return stats

    def _get_collection_by_type(self, document_type: str):
        """Get the appropriate collection for document type"""
        if document_type == "legal":
            return self.legal_collection
        elif document_type == "academic":
            return self.academic_collection
        elif document_type == "financial":
            return self.financial_collection
        else:
            return self.general_collection

    def _get_collections_by_type(self, document_type: str):
        """Get collections to search based on document type"""
        if document_type == "legal":
            return [self.legal_collection]
        elif document_type == "academic":
            return [self.academic_collection]
        elif document_type == "financial":
            return [self.financial_collection]
        elif document_type == "general":
            return [self.general_collection]
        else:  # "all"
            return [self.legal_collection, self.academic_collection, 
                   self.financial_collection, self.general_collection]

    def semantic_search_with_context(self, 
                                   query: str, 
                                   document_type: str = "all",
                                   context_window: int = 2) -> List[Dict[str, Any]]:
        """Search with surrounding context chunks"""
        results = self.search_similar(query, document_type, n_results=10)
        
        enhanced_results = []
        for result in results:
            document_id = result["metadata"]["document_id"]
            chunk_index = result["metadata"]["chunk_index"]
            
            # Get surrounding chunks
            context_chunks = self.get_document_chunks(document_id)
            
            start_idx = max(0, chunk_index - context_window)
            end_idx = min(len(context_chunks), chunk_index + context_window + 1)
            
            context_text = " ".join([
                chunk["content"] for chunk in context_chunks[start_idx:end_idx]
            ])
            
            enhanced_result = result.copy()
            enhanced_result["context"] = context_text
            enhanced_result["context_chunks"] = context_chunks[start_idx:end_idx]
            enhanced_results.append(enhanced_result)
        
        return enhanced_results[:5]