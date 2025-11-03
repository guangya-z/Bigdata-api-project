#!/usr/bin/env python3
"""
Friends API startup script
"""
from app import app

if __name__ == '__main__':
    print("=" * 50)
    print("Launch the Friends API service")
    print("Visit http://localhost:5000/health to check the service status")
    print("Press Ctrl+C to stop the service.")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
