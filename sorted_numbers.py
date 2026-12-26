#!/usr/bin/env python3
"""
Python program to sort input numbers
Supports both command line arguments and interactive input
"""

import sys

def sort_numbers(numbers):
    """
    Sort a list of numbers in ascending order
    """
    return sorted(numbers)

def parse_numbers_from_string(input_string):
    """
    Parse numbers from a string, handling various separators
    """
    # Remove extra whitespace and split by common separators
    cleaned = input_string.strip()
    # Split by comma, space, or newline
    parts = cleaned.replace(',', ' ').replace('\n', ' ').split()
    
    numbers = []
    for part in parts:
        try:
            # Try to convert to float (handles both integers and decimals)
            num = float(part)
            numbers.append(num)
        except ValueError:
            print(f"Warning: '{part}' is not a valid number and will be skipped")
    
    return numbers

def get_numbers_from_user():
    """
    Get numbers interactively from user input
    """
    print("Enter numbers separated by spaces, commas, or newlines.")
    print("Press Enter twice to finish input:")
    
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    
    if not lines:
        print("No input provided.")
        return []
    
    # Combine all lines and parse
    combined_input = " ".join(lines)
    return parse_numbers_from_string(combined_input)

def main():
    """
    Main function to handle different input methods
    """
    numbers = []
    
    # Check if numbers were provided as command line arguments
    if len(sys.argv) > 1:
        # Parse command line arguments
        input_string = " ".join(sys.argv[1:])
        numbers = parse_numbers_from_string(input_string)
        print(f"Input from command line: {input_string}")
    else:
        # Get input interactively
        numbers = get_numbers_from_user()
    
    if not numbers:
        print("No valid numbers to sort.")
        return
    
    # Sort the numbers
    sorted_numbers = sort_numbers(numbers)
    
    # Display results
    print(f"\nOriginal numbers: {numbers}")
    print(f"Sorted numbers: {sorted_numbers}")
    
    # Additional information
    print(f"Count: {len(sorted_numbers)}")
    print(f"Minimum: {min(sorted_numbers)}")
    print(f"Maximum: {max(sorted_numbers)}")
    print(f"Sum: {sum(sorted_numbers)}")
    print(f"Average: {sum(sorted_numbers) / len(sorted_numbers):.2f}")

if __name__ == "__main__":
    main() 