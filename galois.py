## Galois Table Creation
val = 1
EXP_TABLE = {}
LOG_TABLE = {}
for i in range(255):
    EXP_TABLE[i] = val
    LOG_TABLE[val] = i
    val = val * 2
    if val > 255:
        val ^= 285

def gf_mul(x, y):
    if x == 0 or y == 0:
        return 0
    log_x = LOG_TABLE[x]
    log_y = LOG_TABLE[y]
    sum_log = (log_x + log_y) % 255
    return EXP_TABLE[sum_log]

def gf_poly_mul(poly1, poly2):
    res = [0] * (len(poly1) + len(poly2) - 1)
    for j in range(len(poly1)):
        for i in range(len(poly2)):
            res[j + i] ^= gf_mul(poly1[j], poly2[i])
    return res

def rs_generator_poly(nsym):
    g = [1]
    for i in range(nsym):
        g = gf_poly_mul(g, [1, EXP_TABLE[i]])
    return g

def rs_encode_msg(msg_in, nsym):
    gen = rs_generator_poly(nsym)
    ecc = [0] * nsym
    for byte in msg_in:
        feedback = byte ^ ecc[0]
        ecc = ecc[1:] + [0]
        for j in range(nsym):
            term = gf_mul(gen[j+1], feedback)
            ecc[j] ^= term
    return ecc