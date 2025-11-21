import math
import cmath
import time

def fft(arr):
    n = len(arr)
    if n <= 1:
        return arr
    even = fft(arr[0::2])
    odd = fft(arr[1::2])
    angle = -2j * math.pi / n
    w_n = [cmath.exp(angle * k) * odd[k] for k in range(n // 2)]
    return [even[k] + w_n[k] for k in range(n // 2)] + [even[k] - w_n[k] for k in range(n // 2)]

def ifft(arr):
    n = len(arr)
    if n <= 1:
        return arr
    even = ifft(arr[0::2])
    odd = ifft(arr[1::2])
    angle = 2j * math.pi / n
    w_n = [cmath.exp(angle * k) * odd[k] for k in range(n // 2)]
    return [(even[k] + w_n[k]) / 2 for k in range(n // 2)] + [(even[k] - w_n[k]) / 2 for k in range(n // 2)]

def fft_convolve(a, b):
    n = 1
    while n < len(a) + len(b):
        n *= 2
    a = a + [0] * (n - len(a))
    b = b + [0] * (n - len(b))
    A = fft(a)
    B = fft(b)
    C = [A[i] * B[i] for i in range(n)]
    c = ifft(C)
    return [x.real for x in c]

def combine_distributions_fft(dist1, dist2):
    min1, max1 = min(dist1), max(dist1)
    min2, max2 = min(dist2), max(dist2)
    arr1 = [0] * (max1 - min1 + 1)
    arr2 = [0] * (max2 - min2 + 1)
    for charge, prob in dist1.items():
        arr1[charge - min1] = prob
    for charge, prob in dist2.items():
        arr2[charge - min2] = prob
    conv = fft_convolve(arr1, arr2)
    result = {}
    start_charge = min1 + min2
    for i, prob in enumerate(conv):
        if prob > 1e-12:  # ignore tiny probabilities
            result[start_charge + i] = prob
    return result

def calculate_site_distribution(copies, charges):
    """Fully recursive: combine multiple copies of one site"""
    if copies == 0:
        return {0: 1.0}
    if copies == 1:
        return charges
    half = copies // 2
    left = calculate_site_distribution(half, charges)
    right = calculate_site_distribution(copies - half, charges)
    return combine_distributions_fft(left, right)

def calculate_total_distribution(ptm_sites):
    """Fully recursive: combine all PTM sites"""
    if not ptm_sites:
        return {0: 1.0}
    if len(ptm_sites) == 1:
        site = ptm_sites[0]
        return calculate_site_distribution(site['copies'], site['charges'])
    mid = len(ptm_sites) // 2
    left_dist = calculate_total_distribution(ptm_sites[:mid])
    right_dist = calculate_total_distribution(ptm_sites[mid:])
    return combine_distributions_fft(left_dist, right_dist)

def get_ptm_inputs():
    num_ptms = int(input("Number of PTM sites: "))
    ptm_data = []
    charges = list(range(-5, 6))  # -5 to +5

    for i in range(num_ptms):
        copies = int(input(f"PTM Site {i+1} copies: "))
        prob_input = input("Enter 11 probabilities for charges -5 to +5 (separated by commas): ")
        probs = [float(x.strip()) for x in prob_input.split(',')]
        
        # Check if probabilities sum to 1.0
        total_prob = sum(probs)
        print(f"Probabilities sum to: {total_prob:.8f}")
        
        charges_dict = dict(zip(charges, probs))
        ptm_data.append({'copies': copies, 'charges': charges_dict, 'site_name': f'Site_{i+1}'})

    return ptm_data

def main():
    print("\nProtein Charge Calculator")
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
        if prob > 1e-6:  # show only relevant probabilities
            print(f" {charge:2}     |    {prob:.8f}")
            total_prob += prob
    
    print(f"\nTotal computation time: {total_time:.6f} seconds")
    print(f"Sum of probabilities: {total_prob:.8f}")

if __name__ == "__main__":
    main()