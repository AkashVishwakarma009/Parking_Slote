#!/usr/bin/env python3
"""
Script to run the Parking Agent
"""

import sys
import os

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.agent.parking_agent import main

if __name__ == "__main__":
    main()