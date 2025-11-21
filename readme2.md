# BMS Optimized - Protein Charge Calculator

## File
bms_optimized.py

## What It Is
Fast Python program that calculates protein charge distributions from multiple modification sites using optimized math.

## What It Does
- Input: Multiple PTM sites with charge probabilities (-5 to +5)
- Proces*: Combines distributions using fast convolution algorithms  
- Output: Complete probability table + Excel file

How to run

pip install numpy 
pip install pandas
python bms_optimized.py


## Example

Number of PTM sites: 2
PTM Site 1 copies: 10
Enter 11 probabilities: 0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.05,0.05,0.05
PTM Site 2 copies: 5  
Enter 11 probabilities: 0.05,0.05,0.1,0.1,0.1,0.2,0.1,0.1,0.1,0.05,0.05


## Output
- Charge probability table
- Computation time
- Probability sum (always ~1.0)
- `results.xlsx` file

## Key Features
- Fast Math: Exponentiation by squaring for O(log n) performance
- Memory: Auto-removes tiny probabilities (< 1e-8)
- Multi-Site: Handles large number of PTM sites
- Check: Probability sum always validates to ~1.0

## Algorithm
# Fast convolution with exponentiation
while n > 0:
    if n % 2 == 1:
        result = np.convolve(result, current)
    current = np.convolve(current, current)
    n //= 2

## Main Functions
- calculate_site_distribution() - Compute single site
- calculate_total_distribution() - Combine all sites  
- save_to_excel() - Export results

## Technical Limits
- Precision Cutoff: 1e-8  - anything less than that is ignored
- Print Threshold: 1e-6

## Validation
Output probabilities always sum to ~1.0.

This is the second fastest algorithm in our project trailing bms_cache.py
