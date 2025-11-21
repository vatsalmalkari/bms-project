import time

def get_ptm_inputs():
    num_ptms = int(input("Enter number of PTM sites: "))
    ptm_data = []
    
    for i in range(num_ptms):
        print(f"\nPTM Site {i+1}")
        copies = int(input("Copies: "))
        
        print("Enter 11 probabilities (for -5,-4,-3,-2,-1,0,+1,+2,+3,+4,+5):")
        prob_input = input("Example: 0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.05,0.05,0.05\n: ")
        
        numbers = [float(x) for x in prob_input.split(',')]
        if len(numbers) != 11:
            print("Error: Please enter exactly 11 probabilities")
            return get_ptm_inputs()
            
        charges = {-5: numbers[0], -4: numbers[1], -3: numbers[2], -2: numbers[3], -1: numbers[4], 
                   0: numbers[5], 1: numbers[6], 2: numbers[7], 3: numbers[8], 4: numbers[9], 5: numbers[10]}
        
        total_prob = sum(numbers)
        print(f"Probabilities sum to: {total_prob:.8f}")
        
        ptm_data.append({'copies': copies, 'charges': charges})
    
    return ptm_data

def calculate_site_distribution_brute_force(copies, charges):
    """Brute force: multiply distributions directly without any optimization"""
    if copies == 0:
        return {0: 1.0}
    
    # Start with single copy
    current_dist = charges.copy()
    
    # Multiply by itself (copies-1) times
    for _ in range(copies - 1):
        new_dist = {}
        for charge1, prob1 in current_dist.items():
            for charge2, prob2 in charges.items():
                total_charge = charge1 + charge2
                total_prob = prob1 * prob2
                new_dist[total_charge] = new_dist.get(total_charge, 0.0) + total_prob
        current_dist = new_dist
    
    return current_dist

def combine_distributions_brute_force(dist1, dist2):
    """Brute force combination of two distributions"""
    result = {}
    for charge1, prob1 in dist1.items():
        for charge2, prob2 in dist2.items():
            total_charge = charge1 + charge2
            total_prob = prob1 * prob2
            result[total_charge] = result.get(total_charge, 0.0) + total_prob
    return result

def calculate_total_distribution_brute_force(ptm_data):
    """Brute force: compute everything directly without optimizations"""
    if not ptm_data:
        return {0: 1.0}
    
    # Calculate distribution for each site
    site_distributions = []
    for site in ptm_data:
        site_dist = calculate_site_distribution_brute_force(site['copies'], site['charges'])
        site_distributions.append(site_dist)
    
    # Combine all site distributions
    total_dist = site_distributions[0]
    for i in range(1, len(site_distributions)):
        total_dist = combine_distributions_brute_force(total_dist, site_distributions[i])
    
    return total_dist

def main():
    print("Protein Charge Calculator (Brute Force)")
    ptm_data = get_ptm_inputs()
    
    print("\nStarting brute force computation...")
    time_start = time.time()
    result = calculate_total_distribution_brute_force(ptm_data)
    time_end = time.time()
    
    print("\nCharge | Probability")
    print("-------|------------")
    total_prob = 0.0
    for charge in sorted(result.keys()):
        prob = result[charge]
        if prob > 1e-6:  # Show only significant probabilities
            print(f" {charge:2}     |    {prob:.8f}")
            total_prob += prob
    
    print(f"\nTotal computation time: {time_end - time_start:.6f} seconds")
    print(f"Sum of probabilities: {total_prob:.8f}")

if __name__ == "__main__":
    main()