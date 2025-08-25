import sys
import os

# Add the project root folder to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from retrieval.vector import ensure_collection

if __name__ == "__main__":
    ensure_collection()
    print("Collection ensured!")
