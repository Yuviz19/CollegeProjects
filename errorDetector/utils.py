def text_to_bits(text):
    number = int.from_bytes(text.encode(), "big")
    bits = format(number, "0" + str(8 * len(text)) + "b")
    return bits


def bits_to_text(bits):
    chars = []
    for i in range(0, len(bits), 8):
        byte = bits[i:i + 8]
        chars.append(chr(int(byte, 2)))
    return "".join(chars)


def flip_random_bit(bits):
    import random
    position = random.randint(0, len(bits) - 1)
    flipped = "1" if bits[position] == "0" else "0"
    return bits[:position] + flipped + bits[position + 1:], position
