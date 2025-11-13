#!/usr/bin/env python3
"""
Compare output quality between gemma3:1b and gemma3:4b
Run both models on the same input and compare results side-by-side.
"""

import json
import os
import shutil
import subprocess
import sys

def run_model(model_name, workers, test_lines=40):
    """Run processing with specific model and save results."""

    print(f"\n{'='*80}")
    print(f"🧪 Testing {model_name} with {workers} workers")
    print(f"{'='*80}\n")

    # Backup config
    shutil.copy('config.py', 'config.py.backup')

    try:
        # Modify config
        with open('config.py', 'r') as f:
            config = f.read()

        # Update model and workers
        lines = []
        for line in config.split('\n'):
            if line.startswith('OLLAMA_MODEL'):
                lines.append(f'OLLAMA_MODEL = "{model_name}"')
            elif line.startswith('PARALLEL_WORKERS'):
                lines.append(f'PARALLEL_WORKERS = {workers}')
            else:
                lines.append(line)

        with open('config.py', 'w') as f:
            f.write('\n'.join(lines))

        # Backup and limit input
        if test_lines:
            shutil.copy('input.txt', 'input.txt.backup')
            with open('input.txt', 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
            with open('input.txt', 'w', encoding='utf-8') as f:
                f.writelines(all_lines[:test_lines])

        # Clear previous output
        for file in ['output.jsonl', 'errors.log']:
            if os.path.exists(file):
                try:
                    os.remove(file)
                except:
                    pass

        # Run main
        if 'main' in sys.modules:
            del sys.modules['main']
        if 'config' in sys.modules:
            del sys.modules['config']

        import main
        main.main()

        # Save output with model name
        output_file = f'output_{model_name.replace(":", "_")}.jsonl'
        if os.path.exists('output.jsonl'):
            shutil.copy('output.jsonl', output_file)
            print(f"✅ Saved to {output_file}")
            return output_file

        return None

    finally:
        # Restore config
        if os.path.exists('config.py.backup'):
            shutil.move('config.py.backup', 'config.py')

        # Restore input
        if test_lines and os.path.exists('input.txt.backup'):
            shutil.move('input.txt.backup', 'input.txt')

        # Clear module cache
        if 'main' in sys.modules:
            del sys.modules['main']
        if 'config' in sys.modules:
            del sys.modules['config']


def load_results(file_path):
    """Load JSONL results."""
    results = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                try:
                    results.append(json.loads(line))
                except:
                    results.append({})
    return results


def compare_results(file1, file2, input_file='input.txt'):
    """Compare two result files side by side."""

    results1 = load_results(file1)
    results2 = load_results(file2)

    # Load input
    with open(input_file, 'r', encoding='utf-8') as f:
        inputs = [line.strip() for line in f.readlines()]

    model1 = file1.replace('output_', '').replace('.jsonl', '').replace('_', ':')
    model2 = file2.replace('output_', '').replace('.jsonl', '').replace('_', ':')

    print(f"\n{'='*120}")
    print(f"📊 QUALITY COMPARISON: {model1} vs {model2}")
    print(f"{'='*120}\n")

    differences = 0
    identical = 0

    for i, (r1, r2) in enumerate(zip(results1, results2), 1):
        if r1 != r2:
            differences += 1
            print(f"\n{'─'*120}")
            print(f"Line {i}: {inputs[i-1][:80]}...")
            print(f"{'─'*120}")
            print(f"  {model1:15} → {json.dumps(r1, ensure_ascii=False)}")
            print(f"  {model2:15} → {json.dumps(r2, ensure_ascii=False)}")

            # Highlight key differences
            if r1.get('artist') != r2.get('artist'):
                print(f"  📌 Artist differs: '{r1.get('artist', 'N/A')}' vs '{r2.get('artist', 'N/A')}'")
            if r1.get('track_name') != r2.get('track_name'):
                print(f"  📌 Track differs: '{r1.get('track_name', 'N/A')}' vs '{r2.get('track_name', 'N/A')}'")
        else:
            identical += 1

    print(f"\n{'='*120}")
    print(f"📈 SUMMARY")
    print(f"{'='*120}")
    print(f"  Total items: {len(results1)}")
    print(f"  Identical: {identical} ({identical/len(results1)*100:.1f}%)")
    print(f"  Different: {differences} ({differences/len(results1)*100:.1f}%)")
    print(f"{'='*120}\n")

    return differences, identical


def main():
    """Run comparison between models."""

    print("="*80)
    print("🔬 MODEL QUALITY COMPARISON TOOL")
    print("="*80)
    print("\nThis tool will run both models and compare their output quality.")

    # Configuration
    test_lines = int(input("\nHow many lines to test? (default=40): ").strip() or "40")

    print("\n📝 Configuration:")
    print(f"  Model 1: gemma3:1b (3 workers) - Fast")
    print(f"  Model 2: gemma3:4b (15 workers) - Slower but potentially more accurate")
    print(f"  Test lines: {test_lines}")

    input("\nPress Enter to start comparison...")

    # Run both models
    file1 = run_model("gemma3:1b", 3, test_lines)
    file2 = run_model("gemma3:4b", 15, test_lines)

    if file1 and file2:
        # Compare results
        differences, identical = compare_results(file1, file2)

        # Recommendation
        print("\n💡 RECOMMENDATION:")

        if differences < len(load_results(file1)) * 0.1:  # Less than 10% different
            print("  ✅ Models produce very similar results (<10% difference)")
            print("  ✅ RECOMMENDED: Use gemma3:1b for 3x faster processing")
        elif differences < len(load_results(file1)) * 0.3:  # Less than 30% different
            print("  ⚠️  Models have some differences (10-30%)")
            print("  ⚠️  DECISION: Review differences and choose based on your quality needs")
        else:
            print("  🚨 Models produce significantly different results (>30% difference)")
            print("  🚨 RECOMMENDED: Review differences carefully and test quality manually")

        print(f"\n📁 Output files saved:")
        print(f"  - {file1} (fast)")
        print(f"  - {file2} (accurate)")
        print(f"\nYou can review these files to make your final decision.")
    else:
        print("\n❌ Comparison failed. Check for errors.")


if __name__ == "__main__":
    main()
