def calc_parity_count(m):
    r = 0
    while 2 ** r < m + r + 1:
        r += 1
    return r


def hamming_encode(data):
    m = len(data)
    r = calc_parity_count(m)
    n = m + r
    bits = [None] * (n + 1)

    di = 0
    for pos in range(1, n + 1):
        if pos & (pos - 1) == 0:
            bits[pos] = "?" 
        else:
            bits[pos] = data[di]
            di += 1

    p = 1
    while p <= n:
        parity = 0
        for pos in range(1, n + 1):
            if pos != p and (pos & p) != 0:
                parity ^= int(bits[pos])
        bits[p] = str(parity)
        p *= 2

    return "".join(bits[1:])


def hamming_decode(received):
    n = len(received)
    bits = [None] + list(received)

    error_position = 0
    p = 1
    while p <= n:
        parity = 0
        for pos in range(1, n + 1):
            if pos != p and (pos & p) != 0:
                parity ^= int(bits[pos])
        if parity != int(bits[p]):
            error_position += p
        p *= 2

    if error_position != 0:
        bits[error_position] = "1" if bits[error_position] == "0" else "0"

    data = ""
    for pos in range(1, n + 1):
        if pos & (pos - 1) != 0:
            data += bits[pos]

    return data, error_position
