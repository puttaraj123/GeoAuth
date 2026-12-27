# conftest.py - Ensures project root is in sys.path during pytest runs
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

