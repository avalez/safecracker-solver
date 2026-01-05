#!/usr/bin/env python3
# Translation of "Safe Cracker 40" R-solver (from TRinker's R Blog) -> Python
# Updated for 5 Rings (Stator + 4 Rotatable)

from itertools import cycle

def rotate(v, steps):
    """Rotate list v by `steps` to the right (like R's shift)."""
    if not v:
        return v
    if steps == 0 or steps % len(v) == 0:
        return v[:]
    n = steps % len(v)
    return v[-n:] + v[:-n]

def try_solve(a, b0, b1, c0, c1, d0, d1, e0, e1, target=50):
    """
    a: Stator Top (Layer 1)
    b0: Stator Bottom (Background for Layer 2)
    b1: Ring 1 Top (Layer 2)
    c0: Ring 1 Bottom (Background for Layer 3)
    c1: Ring 2 Top (Layer 3)
    d0: Ring 2 Bottom (Background for Layer 4)
    d1: Ring 3 Top (Layer 4)
    e0: Ring 3 Bottom (Background for Layer 5)
    e1: Ring 4 Top (Layer 5)

    target: column sum target
    """
    # Ensure N is consistent
    N = len(b0)
    a = a[:N] # Trim a if it's too long

    # Pre-calculate rotations ?? 
    # No, simple nested loops are fast enough for N=16.

    # Layer 1 is fixed: a

    # Loop Ring 1 Rotation (rot1)
    for rot1 in range(N):
        # Layer 2: Merge(b1 @ rot1, b0 @ 0)
        b1r = rotate(b1, rot1)
        b = [b1r[i] if b1r[i] is not None else b0[i] for i in range(N)]

        # Current Sum after Layer 2
        s2 = [a[i] + b[i] for i in range(N)]

        # Pruning check
        if any(x > target for x in s2): continue

        # Prepare for Layer 3
        # Background from Ring 1 (c0) rotates by rot1
        c0r = rotate(c0, rot1)

        # Loop Ring 2 Rotation (rot2)
        for rot2 in range(N):
            # Layer 3: Merge(c1 @ rot2, c0 @ rot1)
            c1r = rotate(c1, rot2)
            c = [c1r[i] if c1r[i] is not None else c0r[i] for i in range(N)]

            s3 = [s2[i] + c[i] for i in range(N)]
            if any(x > target for x in s3): continue

            # Prepare for Layer 4
            # Background from Ring 2 (d0) rotates by rot2
            d0r = rotate(d0, rot2)

            # Loop Ring 3 Rotation (rot3)
            for rot3 in range(N):
                # Layer 4: Merge(d1 @ rot3, d0 @ rot2)
                d1r = rotate(d1, rot3)
                d = [d1r[i] if d1r[i] is not None else d0r[i] for i in range(N)]

                s4 = [s3[i] + d[i] for i in range(N)]
                if any(x > target for x in s4): continue

                # Prepare for Layer 5
                # Background from Ring 3 (e0) rotates by rot3
                e0r = rotate(e0, rot3)

                # Loop Ring 4 Rotation (rot4)
                for rot4 in range(N):
                    # Layer 5: Merge(e1 @ rot4, e0 @ rot3)
                    e1r = rotate(e1, rot4)
                    e = [e1r[i] if e1r[i] is not None else e0r[i] for i in range(N)]

                    s_total = [s4[i] + e[i] for i in range(N)]

                    if all(x == target for x in s_total):
                        return {
                            'rot_b1': rot1,
                            'rot_c1': rot2,
                            'rot_d1': rot3,
                            'rot_e1': rot4,
                            'b': b,
                            'c': c,
                            'd': d,
                            'e': e,
                            'sum': s_total
                        }
    return None

if __name__ == '__main__':
    # Real Puzzle Data (Length 16)
    a = [7, 0, 16, 8, 4, 15, 7, 10, 1, 10, 4, 5, 3, 15, 16, 4]
    b0 = [27, 13, 11, 13, 10, 18, 10, 10, 10, 10, 15, 7, 19, 18, 2, 9]
    b1 = [10, None, 8, None,  10, None,  6, None, 9, None, 8, None, 8, None, 9, None]
    c0 = [7, 20, 10, 8, 24, 1, 5, 8, 5, 0, 22, 12, 10, 1, 12, 20]
    c1 = [8, None, 8, None, 8, None, 11, None, 0, None, 10, None, 11, None, 10, None]
    d0 = [13, 20, 12, 20, 15, 10, 19, 8, 20, 5, 0, 10, 19, 22, 0, 13]
    d1 = [3, None, 11, None, 12, None, 8, None, 11, None, 14, None, 10, None, 8, None]
    e0 = [10, 14, 1, 5, 4, 14, 4, 20, 4, 17, 8, 18, 6, 5, 10, 17]
    e1 = [8, None, 19, None, 16, None, 8, None, 8, None, 6, None, 6, None, 17, None]

    print("Searching for solution for target 50...")

    target = 50

    for shift_a in range(16):
        sol = try_solve(a, b0, b1, c0, c1, d0, d1, e0, e1, target=target)

        if sol:
            print("==============================================")
            print(f"🎉 SOLUTION FOUND with Target {target}, A-Shift {shift_a}")
            print("==============================================")
            print("Rotate Ring 1 by:", sol['rot_b1'])
            print("Rotate Ring 2 by:", sol['rot_c1'])
            print("Rotate Ring 3 by:", sol['rot_d1'])
            print("Rotate Ring 4 by:", sol['rot_e1'])
            print("-" * 30)

            b = sol['b']
            c = sol['c']
            d = sol['d']
            e = sol['e']
            s = sol['sum']

            print(f"{'Col':<4} | {'Stator':<6} + {'R1':<6} + {'R2':<6} + {'R3':<6} + {'R4':<6} = {'Sum':<4}")
            print("-" * 60)
            for i in range(len(b)):
                print(f"{i:<4} | {a[i]:<6} + {b[i]:<6} + {c[i]:<6} + {d[i]:<6} + {e[i]:<6} = {s[i]:<4}")
            exit(0)

    print("❌ No solution found")
