#!/usr/bin/env python3
"""
Batch testing utility for Smart Glasses Assistant
Tests model with various input variations
"""

import random
from model import predict_label

def generate_variations(base_command, label):
    """Generate variations of a base command"""
    prefixes = ["", "Please", "Could you", "Can you", "I need you to", "Hey,", ""]
    suffixes = ["", "for me", "now", "please", "right now", "quickly", ""]
    intensifiers = ["", "very", "really", ""]
    
    variations = []
    
    # Keep the original
    variations.append((base_command, label))
    
    # Generate some variations
    for prefix in random.sample(prefixes, 3):
        for suffix in random.sample(suffixes, 2):
            if prefix and suffix:
                variation = f"{prefix} {base_command} {suffix}".strip()
                variations.append((variation, label))
    
    return variations

def run_stress_test():
    """Run stress test with many variations"""
    print("="*70)
    print("STRESS TEST WITH VARIATIONS")
    print("="*70)
    
    base_tests = [
        ("describe surroundings", 0),
        ("read text", 1),
        ("identify objects", 2),
        ("detect obstacles", 3),
    ]
    
    all_tests = []
    for base, label in base_tests:
        all_tests.extend(generate_variations(base, label))
    
    # Add some edge cases
    edge_cases = [
        ("DESCRIBE IN CAPS", 0),  # All caps
        ("describe   with   multiple   spaces", 0),  # Extra spaces
        ("dEsCrIbE wItH mIxEd CaSe", 0),  # Mixed case
        ("describe... with punctuation!!!", 0),  # Extra punctuation
        ("", None),  # Empty
        ("   ", None),  # Whitespace only
    ]
    
    all_tests.extend(edge_cases)
    
    print(f"\nRunning {len(all_tests)} test variations...\n")
    
    results = []
    for i, (test_input, expected) in enumerate(all_tests, 1):
        if not test_input.strip() and expected is None:
            # Skip empty inputs in stress test
            continue
            
        try:
            predicted = predict_label(test_input)
            
            # For edge cases with None expected, any result is acceptable
            if expected is None:
                if predicted in [0, 1, 2, 3]:
                    status = "✓ (Any label OK)"
                else:
                    status = "✗"
            else:
                status = "✓" if predicted == expected else "✗"
            
            results.append({
                'input': test_input,
                'expected': expected,
                'predicted': predicted,
                'status': status
            })
            
            if "✗" in status:
                print(f"{i:3d}. ✗ '{test_input[:40]:40}' -> Expected: {expected}, Got: {predicted}")
                
        except Exception as e:
            print(f"{i:3d}. ERROR: '{test_input[:40]:40}' -> {str(e)[:30]}")
            results.append({
                'input': test_input,
                'expected': expected,
                'predicted': 'ERROR',
                'status': 'ERROR'
            })
    
    # Calculate accuracy (only for tests with expected labels)
    tested_with_expected = [r for r in results if r['expected'] is not None and r['status'] != 'ERROR']
    correct = sum(1 for r in tested_with_expected if r['status'] == '✓')
    total = len(tested_with_expected)
    
    if total > 0:
        accuracy = (correct / total) * 100
        print(f"\nStress Test Results: {accuracy:.1f}% ({correct}/{total} correct)")
    
    return results

def test_response_times():
    """Test how quickly the model responds"""
    print("\n" + "="*70)
    print("RESPONSE TIME TEST")
    print("="*70)
    
    import time
    
    test_inputs = [
        "describe surroundings",
        "read the text on the sign",
        "identify the object in front of me",
        "detect any obstacles ahead",
        "what is around me",
        "please read this for me",
    ]
    
    times = []
    for test_input in test_inputs:
        start_time = time.perf_counter()
        try:
            prediction = predict_label(test_input)
            end_time = time.perf_counter()
            elapsed = (end_time - start_time) * 1000  # Convert to milliseconds
            times.append(elapsed)
            print(f"'{test_input[:40]:40}' -> {prediction} ({elapsed:.2f} ms)")
        except Exception as e:
            end_time = time.perf_counter()
            elapsed = (end_time - start_time) * 1000
            print(f"'{test_input[:40]:40}' -> ERROR ({elapsed:.2f} ms): {str(e)[:30]}")
    
    if times:
        avg_time = sum(times) / len(times)
        print(f"\nAverage response time: {avg_time:.2f} ms")
        print(f"Fastest: {min(times):.2f} ms")
        print(f"Slowest: {max(times):.2f} ms")
    
    return times

if __name__ == "__main__":
    print("Running comprehensive batch tests...")
    
    # Run stress test
    stress_results = run_stress_test()
    
    # Run response time test
    response_times = test_response_times()
    
    print("\n" + "="*70)
    print("BATCH TESTING COMPLETE")
    print("="*70)