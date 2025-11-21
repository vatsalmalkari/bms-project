import numpy as np
import pandas as pd
import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

LIMIT_MAX = 1e-8
PRINT_MAX = 1e-6

def dict_to_array(dist_dict):
    if not dist_dict:
        return np.array([1.0]), 0
    
    max_dist = {c: p for c, p in dist_dict.items() if p > LIMIT_MAX}
    if not max_dist:
        return np.array([1.0]), 0

    min_charge = min(max_dist.keys())
    max_charge = max(max_dist.keys())
    
    size = max_charge - min_charge + 1
    array = np.zeros(size, dtype=np.float64) 
    
    for charge, prob in max_dist.items():
        index = charge - min_charge
        array[index] = prob
        
    return array, min_charge

def array_to_dict(array, min_charge):
    result = {}
    for i, prob in enumerate(array):
        if prob > LIMIT_MAX:
            charge = i + min_charge
            result[charge] = prob
    return result

def get_ptm_inputs():
    num_ptms = int(input("Number of PTM sites: "))
    ptm_data = []
    charges = list(range(-5, 6))  # -5 to +5

    for i in range(num_ptms):
        copies = int(input(f"PTM Site {i+1} copies: "))
        prob_input = input("Enter 11 probabilities for charges -5 to +5 (separated by commas): ")
        probs = [float(x.strip()) for x in prob_input.split(',')]
        charges_dict = dict(zip(charges, probs))
        ptm_data.append({'copies': copies, 'charges': charges_dict, 'site_name': f'Site_{i+1}'})

    return ptm_data

def max_array(array, min_charge):
    non_zero_indices = np.where(array > LIMIT_MAX)[0]
    
    if non_zero_indices.size > 0:
        start_idx = non_zero_indices[0]
        end_idx = non_zero_indices[-1] + 1
        
        result = array[start_idx:end_idx], min_charge + start_idx
    else:
        result = np.array([1.0]), 0
    
    return result

def calculate_site_distribution(copies, charges_dict, site_name=""):
    if copies == 0:
        return np.array([1.0]), 0

    single_dist, min_charge = dict_to_array(charges_dict)
    if copies == 1:
        return single_dist, min_charge
    
    result = np.array([1.0])
    result_min = 0
    current = single_dist
    current_min = min_charge
    n = copies
    
    while n > 0:
        if n % 2 == 1:
            result = np.convolve(result, current)
            result_min += current_min
            result, result_min = max_array(result, result_min)
        
        current = np.convolve(current, current)
        current_min *= 2
        current, current_min = max_array(current, current_min)
        n //= 2
    
    return result, result_min

def calculate_site_distribution_worker(site_data):
    """Worker function for multiprocessing"""
    copies = site_data['copies']
    charges_dict = site_data['charges']
    site_name = site_data.get('site_name', 'unknown')
    return calculate_site_distribution(copies, charges_dict, site_name)

def calculate_total_distribution_multiprocessing(ptm_data):
    if not ptm_data:
        return {0: 1.0}
    
    # Use multiprocessing to calculate site distributions in parallel
    num_workers = min(len(ptm_data), mp.cpu_count())
    print(f"Using {num_workers} CPU cores for parallel computation...")
    
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        site_distributions = list(executor.map(calculate_site_distribution_worker, ptm_data))

    # Combine distributions sequentially
    total_array, total_min_charge = site_distributions[0]
    
    for i in range(1, len(site_distributions)):
        next_array, next_min_charge = site_distributions[i]
        
        total_array = np.convolve(total_array, next_array)
        total_min_charge += next_min_charge
        total_array, total_min_charge = max_array(total_array, total_min_charge)
        
    result = array_to_dict(total_array, total_min_charge)
    return result

def save_to_excel(ptm_data, result):
    data = []
    data.append(["Charge", "Probability"])
    
    for charge in sorted(result.keys()):
        prob = result[charge]
        if prob > PRINT_MAX:
            data.append([charge, prob])
    
    df = pd.DataFrame(data)
    filename = "results.xlsx"
    df.to_excel(filename, index=False, header=False)
    return filename

def main():
    ptm_data = get_ptm_inputs()
    
    print("\nStarting multiprocessing computation...")
    start_time = time.time()
    result = calculate_total_distribution_multiprocessing(ptm_data)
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

    filename = save_to_excel(ptm_data, result)
    print(f"\nSaved to: {filename}")

if __name__ == "__main__":
    main()