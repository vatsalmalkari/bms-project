import numpy as np
import pandas as pd
import time
from functools import lru_cache

LIMIT_MAX = 1e-8
PRINT_MAX = 1e-6

def dict_to_array(dist_dict):
    if not dist_dict:
        return np.array([1.0]), 0
    
    valid_items = [(c, p) for c, p in dist_dict.items() if p > LIMIT_MAX]
    if not valid_items:
        return np.array([1.0]), 0

    charges, probs = zip(*valid_items)
    min_charge = min(charges)
    max_charge = max(charges)
    
    array = np.zeros(max_charge - min_charge + 1, dtype=np.float64)
    for charge, prob in valid_items:
        array[charge - min_charge] = prob
        
    return array, min_charge

def array_to_dict(array, min_charge):
    indices = np.where(array > LIMIT_MAX)[0]
    return {i + min_charge: array[i] for i in indices}

def get_ptm_inputs():
    num_ptms = int(input("Number of PTM sites: "))
    ptm_data = []
    charges = list(range(-5, 6))

    for i in range(num_ptms):
        copies = int(input(f"PTM Site {i+1} copies: "))
        probs = [float(x.strip()) for x in input("Enter 11 probabilities for charges -5 to +5 (separated by commas): ").split(',')]
        charges_dict = dict(zip(charges, probs))
        ptm_data.append({'copies': copies, 'charges': charges_dict})

    return ptm_data

def max_array(array, min_charge):
    non_zero = array > LIMIT_MAX
    if not np.any(non_zero):
        return np.array([1.0]), 0
    
    indices = np.where(non_zero)[0]
    start_idx, end_idx = indices[0], indices[-1] + 1
    return array[start_idx:end_idx], min_charge + start_idx

@lru_cache(maxsize=128)
def calculate_site_distribution(copies, charges_tuple):
    if copies == 0:
        return np.array([1.0]), 0

    charges_dict = dict(charges_tuple)
    single_dist, min_charge = dict_to_array(charges_dict)
    
    if copies == 1:
        return single_dist, min_charge
    
    result = np.array([1.0])
    result_min = 0
    current = single_dist
    current_min = min_charge
    n = copies
    
    if n <= 8:
        for _ in range(n):
            result = np.convolve(result, current)
            result_min += current_min
            result, result_min = max_array(result, result_min)
    else:
        while n > 0:
            if n % 2 == 1:
                result = np.convolve(result, current)
                result_min += current_min
                result, result_min = max_array(result, result_min)
            
            if n > 1:
                current = np.convolve(current, current)
                current_min *= 2
                current, current_min = max_array(current, current_min)
            n //= 2
    
    return result, result_min

def calculate_total_distribution(ptm_data):
    if not ptm_data:
        return {0: 1.0}
    
    site_distributions = []
    for site in ptm_data:
        charges_tuple = tuple(sorted(site['charges'].items()))
        dist = calculate_site_distribution(site['copies'], charges_tuple)
        site_distributions.append(dist)

    total_array, total_min_charge = site_distributions[0]
    
    for i in range(1, len(site_distributions)):
        next_array, next_min_charge = site_distributions[i]
        total_array = np.convolve(total_array, next_array)
        total_min_charge += next_min_charge
        total_array, total_min_charge = max_array(total_array, total_min_charge)
        
    return array_to_dict(total_array, total_min_charge)

def save_to_excel(result):
    data = [["Charge", "Probability"]]
    data.extend([charge, prob] for charge, prob in sorted(result.items()) if prob > PRINT_MAX)
    
    df = pd.DataFrame(data[1:], columns=data[0])
    filename = "results.xlsx"
    df.to_excel(filename, index=False, header=True)
    return filename

def main():
    ptm_data = get_ptm_inputs()
    
    print("\nStarting computation...")
    start_time = time.time()
    result = calculate_total_distribution(ptm_data)
    total_time = time.time() - start_time

    print("\nCharge | Probability")
    print("-------|------------")
    
    total_prob = 0.0
    for charge in sorted(result.keys()):
        prob = result[charge]
        if prob > PRINT_MAX:
            print(f" {charge:2}     |    {prob:.8f}")
            total_prob += prob
    
    print(f"\nTotal computation time: {total_time:.6f} seconds")
    print(f"Sum of probabilities: {total_prob:.8f}")
    print(f"Cache info: {calculate_site_distribution.cache_info()}")

    filename = save_to_excel(result)
    print(f"Saved to: {filename}")

if __name__ == "__main__":
    main()