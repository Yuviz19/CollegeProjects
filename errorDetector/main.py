import random
from utils import text_to_bits, bits_to_text, flip_random_bit
from crc import crc_encode, crc_check, get_generator
from hamming import hamming_encode, hamming_decode, calc_parity_count

random.seed()   # different random errors every run

print("=" * 55)
print("  ERROR DETECTION & CORRECTION DEMO")
print("=" * 55)

word = input("Enter a word (press Enter for 'HELLO'): ").strip()
if word == "":
    word = "HELLO"

bits = text_to_bits(word)
print(f"\nText        : {word}")
print(f"Binary      : {bits}")

print("\n" + "=" * 55)
print("PART 1: CRC - error DETECTION")
print("=" * 55)

choice = input("Generator exponent r (3, 4, 8, 16) [Enter = 3]: ").strip()
r = int(choice) if choice != "" else 3
generator = get_generator(r)

print(f"Exponent    : {r}")
print(f"Generator   : {generator}")

codeword = crc_encode(bits, generator)
print(f"Codeword    : {codeword}")

received, flip_pos = flip_random_bit(codeword)
print(f"Bit flipped : position {flip_pos}")
print(f"Received    : {received}")

if crc_check(received, generator):
    print("CRC check   : remainder = 0 -> error NOT detected")
else:
    print("CRC check   : remainder != 0 -> ERROR detected!")

print("\n" + "=" * 55)
print("PART 2: Hamming - error CORRECTION")
print("=" * 55)

r_ham = calc_parity_count(len(bits))
print(f"Data bits   : {len(bits)} -> needs {r_ham} parity bits")

encoded = hamming_encode(bits)
print(f"Encoded     : {encoded}")

received2, flip_pos2 = flip_random_bit(encoded)
print(f"Bit flipped : position {flip_pos2 + 1}")
print(f"Received    : {received2}")

decoded, err_pos = hamming_decode(received2)
if err_pos == 0:
    print("Hamming     : no error found")
else:
    print(f"Hamming     : error at position {err_pos} -> FIXED")

print(f"Decoded     : {decoded}")

recovered = bits_to_text(decoded)
print(f"Recovered   : {recovered}")
print("Correct?    :", "YES" if recovered == word else "NO")

print("\n" + "=" * 55)
print("PART 3: stress test - 1000 random single-bit errors")
print("=" * 55)

crc_detected = 0
ham_fixed = 0
trials = 1000

for _ in range(trials):
    rx, _ = flip_random_bit(codeword)
    if not crc_check(rx, generator):
        crc_detected += 1

    rx2, _ = flip_random_bit(encoded)
    dec, _ = hamming_decode(rx2)
    if dec == bits:
        ham_fixed += 1

print(f"Out of {trials} single-bit errors:")
print(f"  CRC detected       : {crc_detected}/{trials}")
print(f"  Hamming corrected  : {ham_fixed}/{trials}")
