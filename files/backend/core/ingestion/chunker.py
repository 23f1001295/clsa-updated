"""
Text chunking with overlap and provenance tracking
"""
from typing import List, Dict, Optional
import hashlib


class Chunker:
    """Chunk documents with configurable size and overlap"""
    
    def __init__(self, chunk_size: int = 2000, overlap: float = 0.2, chunk_overlap: Optional[int] = None):
        """
        Args:
            chunk_size: Target chunk size in tokens (approximate)
            overlap: Overlap ratio (0.0 to 1.0)
            chunk_overlap: Explicit overlap in tokens (overrides overlap ratio if set)
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.chunk_overlap = chunk_overlap or int(chunk_size * overlap)
    
    def chunk(self, pages: List[Dict], ticker: Optional[str] = None, 
              source_id: Optional[str] = None) -> List[Dict]:
        """
        Chunk pages into overlapping chunks with provenance.
        
        Args:
            pages: List of page dicts with 'page', 'text', 'tables'
            ticker: Ticker symbol for metadata
            source_id: Source identifier (e.g., filename)
        
        Returns:
            List of chunk dicts with provenance metadata
        """
        chunks = []
        
        # Combine all text with page markers
        full_text_parts = []
        page_boundaries = []  # Track which page each part belongs to
        
        for page_data in pages:
            page_num = page_data.get("page", 0)
            text = page_data.get("text", "")
            
            if text.strip():
                full_text_parts.append(text)
                page_boundaries.append(page_num)
        
        if not full_text_parts:
            return chunks
        
        full_text = "\n\n".join(full_text_parts)
        
        # Simple token approximation (1 token ≈ 4 characters)
        # In production, use tiktoken or similar
        text_length = len(full_text)
        target_chars = self.chunk_size * 4
        
        # Split into chunks
        start = 0
        chunk_idx = 0
        
        while start < text_length:
            end = min(start + target_chars, text_length)
            
            # Try to break at sentence boundary
            chunk_text = full_text[start:end]
            
            # Find last sentence boundary in chunk
            if end < text_length:
                # Look for sentence endings
                last_period = chunk_text.rfind('. ')
                last_newline = chunk_text.rfind('\n\n')
                break_point = max(last_period, last_newline)
                
                if break_point > target_chars * 0.7:  # Only break if we're not too short
                    chunk_text = chunk_text[:break_point + 1]
                    end = start + len(chunk_text)
            
            # Determine which pages this chunk spans
            chunk_start_page = self._find_page_for_position(start, full_text_parts, page_boundaries)
            chunk_end_page = self._find_page_for_position(end - 1, full_text_parts, page_boundaries)
            
            # Create chunk hash for deduplication
            chunk_hash = hashlib.sha256(chunk_text.encode()).hexdigest()[:16]
            
            chunk = {
                "chunk_id": f"{source_id}_{chunk_idx}" if source_id else f"chunk_{chunk_idx}",
                "chunk_text": chunk_text,
                "chunk_hash": chunk_hash,
                "page_start": chunk_start_page,
                "page_end": chunk_end_page,
                "char_start": start,
                "char_end": end,
                "ticker": ticker,
                "source_id": source_id,
                "metadata": {
                    "chunk_size": len(chunk_text),
                    "estimated_tokens": len(chunk_text) // 4
                }
            }
            
            chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            chunk_idx += 1
        
        return chunks
    
    def _find_page_for_position(self, position: int, text_parts: List[str], 
                                page_boundaries: List[int]) -> int:
        """Find which page a character position belongs to"""
        current_pos = 0
        for i, text_part in enumerate(text_parts):
            part_length = len(text_part) + 2  # +2 for "\n\n"
            if current_pos + part_length > position:
                return page_boundaries[i]
            current_pos += part_length
        return page_boundaries[-1] if page_boundaries else 0

