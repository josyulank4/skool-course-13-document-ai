#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from docstack.stack import review

if __name__ == "__main__":
    review()
