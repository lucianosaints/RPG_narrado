# import chromadb
# from chromadb.utils import embedding_functions
import os
from django.conf import settings

class MemoryService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MemoryService, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance

    def initialize(self):
        print("Memory Service Initialized (DUMMY MODE)")
        self.client = None
        self.collection = None

    def store_memory(self, campaign_id, text, metadata=None):
        print(f"[DUMMY MEMORY] Storing: {text[:50]}...")
        # Dictionary storage could be implemented here for session-based memory if needed

    def retrieve_context(self, campaign_id, query, n_results=3):
        print(f"[DUMMY MEMORY] Retrieving for: {query[:20]}...")
        return []
