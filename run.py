"""
SE ProjectHub - Application Runner
-----------------------------------
This is the main entry point to start the Flask development server.

Usage:
    python run.py
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 60)
    print("  SE ProjectHub - Student Project Management System")
    print("  Status: Step 1 (Application Factory & Blueprints) Ready")
    print("  Running on: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(host='127.0.0.1', port=5000, debug=True)

