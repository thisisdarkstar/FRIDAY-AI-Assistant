"""
FRIDAY Vector Memory Engine
Powered by LanceDB & FastEmbed (BAAI/bge-small-en-v1.5).
Provides zero-overhead, serverless local vector embeddings and semantic similarity search.
"""

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
import pyarrow as pa

logger = logging.getLogger(__name__)


class VectorMemoryStore:
    """
    Embedded vector store using LanceDB and FastEmbed for dense semantic recall.
    """

    def __init__(self, db_path: str = "data/lancedb"):
        self.db_path = db_path
        os.makedirs(self.db_path, exist_ok=True)
        self.db = None
        self.table = None
        self.embedder = None
        self._init_store()

    def _init_store(self):
        """Initialize FastEmbed model and LanceDB table."""
        try:
            from fastembed import TextEmbedding
            import lancedb

            self.embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
            self.db = lancedb.connect(self.db_path)

            schema = pa.schema([
                pa.field("id", pa.string()),
                pa.field("text", pa.string()),
                pa.field("category", pa.string()),
                pa.field("vector", pa.list_(pa.float32(), 384)),
            ])

            tables = self.db.list_tables() if hasattr(self.db, "list_tables") else self.db.table_names()
            if "memories" in tables:
                self.table = self.db.open_table("memories")
            else:
                self.table = self.db.create_table("memories", schema=schema)
                
            logger.info("LanceDB vector memory store initialized successfully.")
        except Exception as e:
            logger.warning(f"Vector memory store initialization warning: {e}")
            self.db = None
            self.table = None
            self.embedder = None

    def add_memory(self, memory_id: str, text: str, category: str = "general") -> bool:
        """Embed text and insert vector into LanceDB."""
        if not text.strip() or self.table is None or self.embedder is None:
            return False

        try:
            vectors = list(self.embedder.embed([text]))
            if not vectors:
                return False

            vector = vectors[0].tolist()
            data = [{
                "id": str(memory_id),
                "text": text,
                "category": category,
                "vector": vector
            }]
            self.table.add(data)
            return True
        except Exception as e:
            logger.error(f"Error adding vector memory: {e}")
            return False

    def search_semantic(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search top-K most similar memories by cosine distance."""
        if not query.strip() or self.table is None or self.embedder is None:
            return []

        try:
            query_vectors = list(self.embedder.embed([query]))
            if not query_vectors:
                return []

            query_vec = query_vectors[0].tolist()
            results = self.table.search(query_vec).limit(limit).to_list()
            
            return [
                {
                    "id": row.get("id"),
                    "text": row.get("text"),
                    "category": row.get("category"),
                    "score": float(row.get("_distance", 0.0))
                }
                for row in results
            ]
        except Exception as e:
            logger.error(f"Error in vector search: {e}")
            return []


# Global instance
vector_store = VectorMemoryStore()
