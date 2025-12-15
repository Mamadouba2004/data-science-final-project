"""
CSC 245 Final Project - Complete Execution Script
This script runs the entire analysis pipeline and generates all deliverables
"""

import subprocess
import os
import sys
from pathlib import Path

def print_header(text):
    """Print formatted section headers"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def check_environment():
    """Check if all required packages are installed"""
    print_header("CHECKING ENVIRONMENT")
    
    required_packages = [
        'pandas', 'numpy', 'matplotlib', 'seaborn', 'sklearn'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"✗ {package} MISSING")
    
    if missing:
        print(f"\n⚠️  Install missing packages with:")
        print(f"pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All required packages installed!")
    return True

def create_directories():
    """Create necessary output directories"""
    print_header("CREATING DIRECTORIES")
    
    dirs = ['outputs', 'data']
    for d in dirs:
        Path(d).mkdir(exist_ok=True)
        print(f"✓ Created/verified: {d}/")
    
    print("\n✅ Directory structure ready!")

def run_analysis():
    """Run the main analysis script"""
    print_header("RUNNING ANALYSIS")
    
    script_path = Path('analysis_script.py')
    
    if not script_path.exists():
        print("⚠️  analysis_script.py not found in current directory")
        print("Looking in /mnt/user-data/uploads...")
        
        uploaded_script = Path('/mnt/user-data/uploads/analysis_script.py')
        if uploaded_script.exists():
            import shutil
            shutil.copy(uploaded_script, script_path)
            print("✓ Copied analysis_script.py from uploads")
        else:
            print("✗ Could not find analysis_script.py")
            return False
    
    print("Running analysis_script.py...")
    result = subprocess.run([sys.executable, 'analysis_script.py'], 
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        print(result.stdout)
        print("\n✅ Analysis completed successfully!")
        return True
    else:
        print(f"✗ Analysis failed with error:")
        print(result.stderr)
        return False

def verify_outputs():
    """Verify that all expected outputs were generated"""
    print_header("VERIFYING OUTPUTS")
    
    expected_files = [
        'outputs/cleaned_retail_data.csv',
        'outputs/data_quality_comparison.png',
        'outputs/pareto_chart.png',
        'outputs/payment_analysis.png'
    ]
    
    all_present = True
    for file in expected_files:
        if Path(file).exists():
            print(f"✓ {file}")
        else:
            print(f"✗ {file} MISSING")
            all_present = False
    
    if all_present:
        print("\n✅ All expected outputs generated!")
    else:
        print("\n⚠️  Some outputs are missing")
    
    return all_present

def generate_summary():
    """Generate a summary report of the analysis"""
    print_header("GENERATING SUMMARY")
    
    try:
        import pandas as pd
        
        # Read cleaned data
        df = pd.read_csv('outputs/cleaned_retail_data.csv')
        
        summary = f"""
PROJECT COMPLETION SUMMARY
{'='*70}

📊 DATASET METRICS:
   • Total Records Processed: {len(df):,}
   • Columns: {len(df.columns)}
   • Data Types: {df.dtypes.value_counts().to_dict()}

💾 GENERATED FILES:
"""
        
        # List all files in outputs/
        for file in sorted(Path('outputs').glob('*')):
            size_kb = file.stat().st_size / 1024
            summary += f"   • {file.name} ({size_kb:.1f} KB)\n"
        
        summary += f"""
✅ DELIVERABLES STATUS:
   ✓ Data Cleaning: Complete
   ✓ Analysis: Complete
   ✓ Visualizations: Complete
   ✓ Cleaned Dataset: Exported

📋 NEXT STEPS:
   1. Review all visualizations in outputs/
   2. Create presentation from findings
   3. Write final report (if required)
   4. Package all files for submission

{'='*70}
"""
        
        print(summary)
        
        # Save summary to file
        with open('outputs/SUMMARY.txt', 'w') as f:
            f.write(summary)
        
        print("✅ Summary saved to outputs/SUMMARY.txt")
        return True
        
    except Exception as e:
        print(f"⚠️  Could not generate summary: {e}")
        return False

def main():
    """Main execution function"""
    print("\n" + "⚡"*35)
    print(" "*10 + "CSC 245 FINAL PROJECT")
    print(" "*5 + "Complete Analysis Pipeline Execution")
    print("⚡"*35)
    
    # Step 1: Check environment
    if not check_environment():
        print("\n❌ Environment check failed. Please install missing packages.")
        return
    
    # Step 2: Create directories
    create_directories()
    
    # Step 3: Run analysis
    if not run_analysis():
        print("\n❌ Analysis execution failed. Check errors above.")
        return
    
    # Step 4: Verify outputs
    verify_outputs()
    
    # Step 5: Generate summary
    generate_summary()
    
    print("\n" + "="*70)
    print("  🎉 PROJECT EXECUTION COMPLETE!")
    print("="*70)
    print("\nAll outputs are in the 'outputs/' directory.")
    print("Review the files and proceed with creating your presentation.")
    print("\n")

if __name__ == "__main__":
    main()
