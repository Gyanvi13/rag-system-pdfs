import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))

from retrieval.embeddings import encode
from retrieval.vector import search

query = "your question here"
query_vector = encode([query])[0]
results = search(query_vector, top_k=5)
for r in results:
    print(r.payload)