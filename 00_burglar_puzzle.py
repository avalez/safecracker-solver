from itertools import product

# --- Utility Functions ---
def rotate(v, steps):
    """
    Rotate list v by `steps` to the right.
    v[-n:] + v[:-n]
    """
    if not v:
        return v
    steps %= len(v)
    if steps == 0:
        return v[:]
    return v[-steps:] + v[:-steps]

def merge_layers(top_layer, bottom_layer):
    """
    Merge top_layer over bottom_layer.
    If top_layer has None, use bottom_layer value.
    Both must be same length.
    """
    return [
        t if t is not None else b 
        for t, b in zip(top_layer, bottom_layer)
    ]

def solve(groups, target=40):
    """
    groups: list of dicts defining the rings.
    Each group i can have:
      - 'top': list (the outer visible numbers for this layer)
      - 'bottom': list (the inner background numbers for the NEXT layer)
      - 'rotatable': bool
    
    Logic:
      Layer 0 Sum = group[0]['top'] (Fixed Stator Top)
      Layer 1 Sum = Layer 0 Sum + Merge(group[1]['top'] @ r1, group[0]['bottom'] @ r0)
      Layer 2 Sum = Layer 1 Sum + Merge(group[2]['top'] @ r2, group[1]['bottom'] @ r1)
      Layer 3 Sum = Layer 2 Sum + Merge(group[3]['top'] @ r3, group[2]['bottom'] @ r2)
      
      where @ rX means rotated by the rotation of that group.
    """
    
    # Extract lengths and ranges
    N = len(groups[0]['top'])
    ranges = []
    for g in groups:
        if g['rotatable']:
            ranges.append(range(N))
        else:
            ranges.append([0])
            
    # Iterate all combinations
    # ranges[0] is for Group 0 (Fixed, [0])
    # ranges[1] is for Group 1 (Rotatable)
    # ...
    
    for rots in product(*ranges):
        # rots is tuple (r0, r1, r2, r3)
        # r0 should be 0
        
        # Calculate sums layer by layer
        # Layer 1 (Base): Group 0 Top (rotated by r0=0)
        current_sum = rotate(groups[0]['top'], rots[0])
        
        valid = True
        
        # We process interactions between Group i and Group i+1
        # The 'value' added at step i (1-indexed) is:
        #   Merge( Group[i].top @ ri, Group[i-1].bottom @ r_i-1 )
        
        for i in range(1, len(groups)):
            prev_g = groups[i-1]
            curr_g = groups[i]
            
            # Bottom layer comes from previous group, rotates with previous group
            bottom = rotate(prev_g['bottom'], rots[i-1])
            
            # Top layer comes from current group, rotates with current group
            top = rotate(curr_g['top'], rots[i])
            
            layer_val = merge_layers(top, bottom)
            
            # Add to accumulators
            current_sum = [s + v for s, v in zip(current_sum, layer_val)]
            
            # Pruning check (if enabled, though simple product is fast enough for N=16)
            if any(s >= target for s in current_sum) and i < len(groups) - 1:
                # Optimized solver prunes here. 
                # strictly speaking, if s > target it's bad (assuming positive numbers).
                # if s == target early, it might exceed later.
                # simpler just to check at the end or use strict logic.
                pass

        if all(s == target for s in current_sum):
            return rots, current_sum

    return None, None

# -------------------------------
# Execution Block
# -------------------------------

# -------------------------------
# Execution Block
# -------------------------------
if __name__ == "__main__":
    
    # Generate data dynamically for 5 rings
    from generate_puzzle import generate_burglar_data
    target = 30
    num_rings = 5
    data = {"groups": [
        {"top": [7, 0, 16, 8, 4, 15, 7, 10, 1, 10, 4, 5, 3, 15, 16, 4, 7],
        "bottom": [27, 13, 11, 13, 10, 18, 10, 10, 10, 10, 15, 7, 19, 18, 2, 9]},
        {"top": [], "bottom": None},
        {"top": [6, 1, 3, 1, 5, 11, 6, 1, 7, 11, 11, 5, 5, 13, 8, 9], "bottom": None},
        {"top": [6, 8, 4, 7, 8, 7, 1, 6, 14, 1, 3, 5, 9, 1, 6, 2], "bottom": None},
        {"top": [6, 3, 5, 11, 4, 8, 7, 1, 6, 3, 9, 12, 9, 6, 2, 11], "bottom": None}
    ]}
    #data = generate_burglar_data(target=target, n=16, num_rings=num_rings)
    
    print(f"Generated {num_rings}-Ring Puzzle")
    print(f"Target Sum: {target}")
    
    # Print the Solution (for debugging/cheating)
    print(f"Expected Solution Rotations: {data['rotations']}")

    groups = data['groups']

    sol, merged = solve(groups, target)

    if sol:
        print("==============================================")
        print("🎉 SOLUTION FOUND!")
        print("==============================================")
        # sol is tuple of rotations
        print(f"Rotations: {sol}")
        
        print("Final Column Sums:", merged)
        
        print("\n--- Detailed Columns ---")
        
        layers = []
        
        # Reconstruct layers similarly to solve() logic
        # Layer 0
        l0 = rotate(groups[0]['top'], sol[0])
        layers.append(l0)
        print(f"Layer 1 (Stator): {l0}")
        
        current_sum = l0
        
        for i in range(1, len(groups)):
            # Layer i is formed by Merge( Group[i] Top @ ri, Group[i-1] Bottom @ r_i-1 )
            
            prev_g = groups[i-1]
            curr_g = groups[i]
            
            # Bottom layer comes from previous group, rotates with previous group
            bottom = rotate(prev_g['bottom'], sol[i-1])
            
            # Top layer comes from current group, rotates with current group
            top = rotate(curr_g['top'], sol[i])
            
            layer_val = merge_layers(top, bottom)
            layers.append(layer_val)
            
            print(f"Layer {i+1} ({curr_g['name']}): {layer_val}")

        print("-" * 20)
        
        # Verify sums
        recalc_sums = [sum(x) for x in zip(*layers)]
        print(f"Check Sums:     {recalc_sums}")

        print("\n--- Vertical Columns ---")
        # Header
        header = "Col || " + " + ".join([f"L{i+1}" for i in range(len(layers))]) + " = Sum"
        print(header)
        print("-" * len(header))
        
        for i in range(len(layers[0])):
            parts = [f"{layers[j][i]:2}" for j in range(len(layers))]
            eq_str = " + ".join(parts)
            print(f"{i:3} || {eq_str} = {recalc_sums[i]}")

    else:
        print("==============================================")
        print("❌ NO SOLUTION FOUND")
        print("==============================================")