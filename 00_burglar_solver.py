from itertools import product

# ===============================
#   INPUT SECTION
#   (you can edit these freely)
# ===============================

TARGET = 40

#!/usr/bin/env python3
# Translation of “Safe Cracker 40” R-solver (from TRinker's R Blog) → Python
# https://trinkerrstuff.wordpress.com/2015/05/30/1646/

from itertools import cycle

def rotate(v, steps):
    """Rotate list v by `steps` to the right (like R’s shift)."""
    if steps == 0 or steps % len(v) == 0:
        return v[:]
    n = steps % len(v)
    return v[-n:] + v[:-n]

def try_solve(a, b0, b1, c0, c1, d0, d1, target=40):
    """
    a, b0, b1, c0, c1, d0, d1: all lists of same length N
    b1, c1, d1 may contain None to represent “notches” (NA in R).
    target: column sum target
    """
    N = len(a)
    # for each rotation of b1 (inner of 2nd dial)
    for rot1 in range(N):
        b1r = rotate(b1, rot1)
        # b = either b0 (flat) or b1r where not None
        b = [b1r[i] if b1r[i] is not None else b0[i] for i in range(N)]
        s1 = [a[i] + b[i] for i in range(N)]
        if any(x >= target for x in s1):
            continue

        # rotate c0/c1 + combine
        c0r = rotate(c0, rot1)

        for rot2 in range(N):
            c1r = rotate(c1, rot2)
            c = [c1r[i] if c1r[i] is not None else c0r[i] for i in range(N)]
            s2 = [s1[i] + c[i] for i in range(N)]
            if any(x >= target for x in s2):
                continue

            d0r = rotate(d0, rot2)

            for rot3 in range(N):
                d1r = rotate(d1, rot3)
                d = [d1r[i] if d1r[i] is not None else d0r[i] for i in range(N)]
                s_total = [s2[i] + d[i] for i in range(N)]
                if all(x == target for x in s_total):
                    # Found solution: return the wheel settings
                    return {
                        'rot_b1': rot1,
                        'rot_c1': rot2,
                        'rot_d1': rot3,
                        'b': b,
                        'c': c,
                        'd': d,
                        'sum': s_total
                    }
    return None

if __name__ == '__main__':
    # Example data exactly from the blog post
    a =     [2, 15, 23, 19,  3,  2,  3, 27, 20, 11, 27, 10, 19, 10, 13, 10]
    b0 =    [22,  9,  5, 10,  5,  1, 24,  2, 10,  9,  7,  3, 12, 24, 10,  9]
    b1 =    [16, None, 17, None,  2, None,  2, None, 10, None, 15, None,  6, None,  9, None]
    c0 =    [11, 27, 14,  5,  5,  7,  8, 24,  8,  3,  6, 15, 22,  6,  1,  1]
    c1 =    [10, None,  2, None, 22, None,  2, None, 17, None, 15, None, 14, None,  5, None]
    d0 =    [ 1,  6, 10,  6, 10,  2,  6, 10,  4,  1,  5,  5,  4,  8,  6,  3]
    d1 =    [ 6, None, 13, None,  3, None,  3, None,  6, None, 10, None, 10, None, 10, None]

    sol = try_solve(a, b0, b1, c0, c1, d0, d1, target=40)
    if sol:
        print("Solution found:")
        print("Rotate b1 by:", sol['rot_b1'])
        print("Rotate c1 by:", sol['rot_c1'])
        print("Rotate d1 by:", sol['rot_d1'])
        print("Column sums:", sol['sum'])
    else:
        print("No solution found.")
