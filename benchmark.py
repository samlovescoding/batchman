#!/usr/bin/env python3
"""
Benchmark script to test different worker counts and find optimal performance.
This helps determine the best PARALLEL_WORKERS setting for your system.
"""

import time
import json
import os
import sys
import tempfile
import shutil
import logging
from datetime import timedelta

def run_benchmark_with_workers(worker_count, test_lines=None):
    """
    Run the batch processor with a specified number of workers.

    Args:
        worker_count: Number of parallel workers to use
        test_lines: If specified, only process this many lines (for faster testing)

    Returns:
        Dictionary with benchmark results
    """
    print(f"\n{'='*80}")
    print(f"🧪 Testing with {worker_count} workers...")
    print(f"{'='*80}")

    # Temporarily modify config for this test
    config_backup = 'config.py.bak'
    shutil.copy('config.py', config_backup)

    try:
        # Read current config
        with open('config.py', 'r', encoding='utf-8') as f:
            config_content = f.read()

        # Modify PARALLEL_WORKERS
        modified_config = []
        for line in config_content.split('\n'):
            if line.startswith('PARALLEL_WORKERS'):
                modified_config.append(f'PARALLEL_WORKERS = {worker_count}  # Benchmark test')
            else:
                modified_config.append(line)

        with open('config.py', 'w', encoding='utf-8') as f:
            f.write('\n'.join(modified_config))

        # Handle test_lines if specified
        input_backup = None
        if test_lines:
            input_backup = 'input.txt.bak'
            shutil.copy('input.txt', input_backup)

            with open('input.txt', 'r', encoding='utf-8') as f:
                all_lines = f.readlines()

            with open('input.txt', 'w', encoding='utf-8') as f:
                f.writelines(all_lines[:test_lines])

        # Remove main from cache if it exists (before clearing files)
        if 'main' in sys.modules:
            del sys.modules['main']
        if 'config' in sys.modules:
            del sys.modules['config']

        # Close any existing logging handlers to release file locks
        for handler in logging.root.handlers[:]:
            handler.close()
            logging.root.removeHandler(handler)

        # Clear previous output (ignore errors if files are locked)
        try:
            if os.path.exists('output.jsonl'):
                os.remove('output.jsonl')
        except (PermissionError, OSError):
            pass  # File may be locked, will be overwritten anyway

        try:
            if os.path.exists('errors.log'):
                os.remove('errors.log')
        except (PermissionError, OSError):
            pass  # File may be locked, will be overwritten anyway

        start_time = time.time()

        # Run main
        import main
        main.main()

        elapsed_time = time.time() - start_time

        # Count successful results
        successful_items = 0
        total_items = 0

        if os.path.exists('output.jsonl'):
            with open('output.jsonl', 'r', encoding='utf-8') as f:
                for line in f:
                    total_items += 1
                    if line.strip() and line.strip() != '{}':
                        successful_items += 1

        # Count errors
        error_count = 0
        if os.path.exists('errors.log'):
            try:
                with open('errors.log', 'r', encoding='utf-8', errors='ignore') as f:
                    error_count = len([l for l in f if l.strip()])
            except Exception:
                # If we can't read the error log, just set count to 0
                error_count = 0

        throughput = total_items / elapsed_time if elapsed_time > 0 else 0
        avg_response_time = elapsed_time / total_items if total_items > 0 else 0

        return {
            'workers': worker_count,
            'total_time': elapsed_time,
            'items_processed': total_items,
            'successful_items': successful_items,
            'failed_items': error_count,
            'throughput': throughput,
            'avg_response_time': avg_response_time,
            'success': True
        }

    except Exception as e:
        print(f"❌ Error during benchmark: {e}")
        import traceback
        traceback.print_exc()
        return {
            'workers': worker_count,
            'success': False,
            'error': str(e)
        }

    finally:
        # Close all logging handlers before restoring files
        for handler in logging.root.handlers[:]:
            try:
                handler.close()
                logging.root.removeHandler(handler)
            except:
                pass

        # Restore original config
        if os.path.exists(config_backup):
            try:
                shutil.move(config_backup, 'config.py')
            except (PermissionError, OSError):
                # If move fails, try copy and delete
                shutil.copy(config_backup, 'config.py')
                try:
                    os.remove(config_backup)
                except:
                    pass

        # Restore original input if we modified it
        if input_backup and os.path.exists(input_backup):
            try:
                shutil.move(input_backup, 'input.txt')
            except (PermissionError, OSError):
                # If move fails, try copy and delete
                shutil.copy(input_backup, 'input.txt')
                try:
                    os.remove(input_backup)
                except:
                    pass

        # Clear module cache
        if 'main' in sys.modules:
            del sys.modules['main']
        if 'config' in sys.modules:
            del sys.modules['config']


def main():
    """Run benchmark with different worker counts."""

    print("=" * 80)
    print("🏆 OLLAMA BATCH PROCESSING BENCHMARK")
    print("=" * 80)
    print("\nThis benchmark will test different worker counts to find optimal performance.")
    print("It will help you determine the best PARALLEL_WORKERS setting for your system.")

    # Configuration
    print("\n📝 Benchmark Configuration:")

    # Ask about worker counts to test
    default_workers = "1,3,5,10"
    worker_input = input(f"\nWorker counts to test (comma-separated, default={default_workers}): ").strip()

    if worker_input:
        worker_counts = [int(w.strip()) for w in worker_input.split(',')]
    else:
        worker_counts = [1, 3, 5, 10]

    worker_counts.sort()

    # Ask about test lines
    test_all = input("\nTest with all input lines? (y/n, default=n for faster testing): ").strip().lower()
    test_lines = None

    if test_all != 'y':
        default_test_lines = 20
        lines_input = input(f"How many lines to test with? (default={default_test_lines}): ").strip()
        test_lines = int(lines_input) if lines_input else default_test_lines

    print("\n" + "=" * 80)
    print(f"🚀 Starting benchmark with worker counts: {worker_counts}")
    if test_lines:
        print(f"📊 Testing with first {test_lines} lines from input.txt")
    else:
        print(f"📊 Testing with ALL lines from input.txt")
    print("=" * 80)

    results = []

    for i, workers in enumerate(worker_counts, 1):
        print(f"\n[{i}/{len(worker_counts)}] ", end='')
        result = run_benchmark_with_workers(workers, test_lines)

        if result['success']:
            results.append(result)
            print(f"✅ Completed: {result['throughput']:.2f} items/sec")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")

    if not results:
        print("\n❌ No successful benchmark runs. Please check your configuration.")
        return

    # Print comparison table
    print("\n" + "=" * 80)
    print("📊 BENCHMARK RESULTS")
    print("=" * 80)
    print(f"{'Workers':<10} {'Total Time':<15} {'Throughput':<20} {'Avg Time':<15} {'Success':<10}")
    print("-" * 80)

    best_throughput = max(results, key=lambda x: x['throughput'])

    for result in results:
        time_str = str(timedelta(seconds=int(result['total_time'])))
        throughput_str = f"{result['throughput']:.2f} items/s"
        avg_str = f"{result['avg_response_time']:.2f}s"
        success_str = f"{result['successful_items']}/{result['items_processed']}"

        marker = " ⭐ BEST" if result == best_throughput else ""

        print(f"{result['workers']:<10} {time_str:<15} {throughput_str:<20} {avg_str:<15} {success_str:<10}{marker}")

    print("=" * 80)

    # Performance analysis
    print("\n💡 RECOMMENDATION:")
    print(f"   Set PARALLEL_WORKERS = {best_throughput['workers']} in config.py")
    print(f"   Expected throughput: {best_throughput['throughput']:.2f} items/second")

    # Calculate speedup
    baseline = next((r for r in results if r['workers'] == 1), None)
    if baseline and best_throughput['workers'] != 1:
        speedup = best_throughput['throughput'] / baseline['throughput']
        print(f"   Speedup vs 1 worker: {speedup:.2f}x faster")

    # Efficiency analysis
    efficiency = (best_throughput['throughput'] / best_throughput['workers']) / (results[0]['throughput'] / results[0]['workers']) * 100
    print(f"   Parallel efficiency: {efficiency:.1f}%")

    print("\n" + "=" * 80)

    # Save results
    output_file = 'benchmark_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    print(f"💾 Detailed results saved to: {output_file}")

    # Update config file suggestion
    print("\n📝 To apply the optimal settings, update config.py:")
    print(f"   PARALLEL_WORKERS = {best_throughput['workers']}")
    print("=" * 80)


if __name__ == "__main__":
    main()
