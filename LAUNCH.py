#!/usr/bin/env python3
"""
 PREDICTIVE MAINTENANCE PLATFORM - PERFECT LAUNCHER
ENSAM Meknes - MA Bilal, Faten Saif Eddine, Naoufal ElKhamkhoumi
Date: 14-04-2026
"""

import sys
import subprocess
from pathlib import Path

def main():
    print("=" * 70)
    print(" PRÉDICTIVE MAINTENANCE PLATFORM")
    print("=" * 70)
    print()
    
    # Step 1: Verify dependencies
    print(" Checking dependencies...")
    try:
        import streamlit
        import pandas
        import numpy
        import sklearn
        import plotly
        import xgboost
        print("    All core packages available")
    except ImportError as e:
        print(f"    Missing package: {e}")
        print("   Installing missing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--only-binary", ":all:", "-q"], check=False)
    
    print()
    
    # Step 2: Verify project files
    print(" Checking project structure...")
    required_files = ['app.py', 'config.py', 'requirements.txt']
    required_dirs = ['src', 'data', 'models', 'logs']
    
    all_good = True
    for file in required_files:
        if Path(file).exists():
            print(f"    {file}")
        else:
            print(f"    {file} MISSING!")
            all_good = False
    
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"    {dir_name}/")
        else:
            print(f"    {dir_name}/ MISSING!")
            all_good = False
    
    if not all_good:
        print("\n Project structure incomplete!")
        sys.exit(1)
    
    print()
    print("=" * 70)
    print(" LAUNCHING DASHBOARD")
    print("=" * 70)
    print()
    print(" Access points:")
    print("   • Local:    http://localhost:8501")
    print("   • Network:  http://192.168.1.151:8501")
    print()
    print(" Press Ctrl+C to stop the server")
    print()
    
    # Step 3: Start Streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--logger.level=error",
        "--client.showErrorDetails=true"
    ])

if __name__ == "__main__":
    main()
