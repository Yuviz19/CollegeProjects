POLYNOMIALS = {
    3:  "1011",                 # x^3 + x + 1
    4:  "10011",                # x^4 + x + 1
    8:  "100000111",            # CRC-8 (x^8 + x^2 + x + 1)
    16: "10001000000100001",    # CRC-16 (x^16 + x^15 + x^2 + 1)
}


def get_generator(r):
    if r in POLYNOMIALS:
        return POLYNOMIALS[r]
    return "1" + "0" * (r - 1) + "1"


def xor(a, b):
    result = ""
    for i in range(len(a)):
        if a[i] == b[i]:
            result += "0"
        else:
            result += "1"
    return result


def mod2_divide(dividend, divisor):
    n = len(divisor)
    remainder = dividend[:n]

    for i in range(n, len(dividend) + 1):
        if remainder[0] == "1":
            remainder = xor(remainder, divisor)
        if i < len(dividend):
            remainder = remainder[1:] + dividend[i]

    return remainder[1:]


def crc_encode(data, generator):
    appended = data + "0" * (len(generator) - 1)
    remainder = mod2_divide(appended, generator)
    return data + remainder


def crc_check(received, generator):
    remainder = mod2_divide(received, generator)
    return set(remainder) == {"0"}
