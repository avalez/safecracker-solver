
import random

def generate_burglar_data(target=30, n=16, num_rings=5):
    """
    Generates data for a burglar puzzle with `num_rings` rings.
    
    Structure:
    - Ring 0: Stator (Fixed). Has Top values. Has Bottom values (background for Ring 1).
    - Ring 1..k: Rotatable. Has Top values (overlay on Ring 0). Has Bottom values.
    - Ring Last: Rotatable. Has Top values. Bottom is None (or ignored).
    
    Returns a dict with 'rotations' and 'groups'.
    """
    
    # 1. Generate random rotations for each ring
    # Ring 0 is fixed (rotation 0)
    rots = [0] + [random.randint(0, n-1) for _ in range(num_rings - 1)]
    
    # 2. Initialize Data Structures
    # We need 'top' and 'bottom' arrays for each ring.
    # groups[i]['top'] is the visible layer i
    # groups[i]['bottom'] is the background for layer i+1
    
    groups_data = []
    for i in range(num_rings):
        groups_data.append({
            "top": [0] * n,
            "bottom": [0] * n if i < num_rings - 1 else None, # Last ring has no bottom
            "hole_mask": [random.random() < 0.3 for _ in range(n)] if i > 0 else [False] * n # Stator has no holes usually, rings do
        })

    # 3. Generate values for each column k in the SOLUTION ALIGNMENT
    # For each column, we need numbers that sum to target.
    # We are filling `num_rings` layers.
    # So we need `num_rings` positive integers summing to `target`.
    
    for k in range(n):
        # Generate `num_rings` parts.
        # We can do this by picking `num_rings - 1` cut points in range(1, target).
        
        cuts = sorted([random.randint(1, target-1) for _ in range(num_rings - 1)])
        
        parts = []
        current = 0
        for cut in cuts:
            parts.append(cut - current)
            current = cut
        parts.append(target - current)
        
        # Simple rejection/fallback if any part <= 0
        if any(p <= 0 for p in parts):
            # Fallback: distribute roughly evenly
            base = target // num_rings
            rem = target % num_rings
            parts = [base] * num_rings
            for i in range(rem):
                parts[i] += 1
                
        # Now distribute `parts` into the layers.
        # part[i] goes to Layer i.
        # Layer i is formed by Merge( Group[i].top, Group[i-1].bottom )
        #
        # For Layer 0 (Base Stator Top):
        # It's just Group[0].top.
        #
        # For Layer i > 0:
        # It comes from either Group[i].top (if solid) OR Group[i-1].bottom (if hole in top)
        
        # We iterate through layers 0..num_rings-1
        
        for layer_idx in range(num_rings):
            val = parts[layer_idx]
            
            # Rotation for this layer's group
            r_curr = rots[layer_idx]
            
            # Physical index on the ring
            # logical index `k` aligns with physical index `(k - r_curr) % n`
            
            if layer_idx == 0:
                # Layer 0 is purely Stator Top.
                # Stator rotation is 0, so physical index = k
                groups_data[0]["top"][k] = val
            
            else:
                # Layer i is formed by Group[i] Top (overlay) and Group[i-1] Bottom (background)
                # Check if we put the value in Top or Bottom
                
                # Physical index on Group[i]
                phy_idx_curr = (k - r_curr) % n
                
                # Is Group[i] a hole at this index?
                if groups_data[layer_idx]["hole_mask"][phy_idx_curr]:
                    # Format: HOLE.
                    # Value must come from Group[i-1] Bottom.
                    groups_data[layer_idx]["top"][phy_idx_curr] = None
                    
                    # Previous group rotation
                    r_prev = rots[layer_idx-1]
                    phy_idx_prev = (k - r_prev) % n
                    
                    groups_data[layer_idx-1]["bottom"][phy_idx_prev] = val
                else:
                    # Format: SOLID.
                    # Value comes from Group[i] Top.
                    groups_data[layer_idx]["top"][phy_idx_curr] = val
                    
                    # Group[i-1] Bottom is hidden. Fill with random decoy.
                    r_prev = rots[layer_idx-1]
                    phy_idx_prev = (k - r_prev) % n
                    groups_data[layer_idx-1]["bottom"][phy_idx_prev] = random.randint(1, 9)

    # 4. Construct Final Output
    # Convert internal data to the format expected by the solver
    final_groups = []
    for i, g in enumerate(groups_data):
        name = "Stator (Fixed)" if i == 0 else f"Ring {i}"
        final_groups.append({
            "name": name,
            "top": g["top"],
            "bottom": g["bottom"],
            "rotatable": (i > 0)
        })

    return {
        "rotations": rots,
        "groups": final_groups
    }

if __name__ == "__main__":
    data = generate_burglar_data(target=30, n=16, num_rings=5)
    print("Solution Rotations:", data['rotations'])
    for g in data['groups']:
        print(f"Group: {g['name']}")
        print(f"  Top: {g['top']}")
        print(f"  Bot: {g['bottom']}")

