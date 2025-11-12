#!/usr/bin/env python3
"""
Run the Flask-based Parking UI
"""

import os
import sys

# Add project src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.ui.app import create_app

if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
