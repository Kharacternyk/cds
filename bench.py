from time import time

from decrypt import decrypt
from encrypt import encrypt

averaging_count = 5

for N in [6, 12, 24, 48]:
    for T in [N // 3, N // 2, N * 2 // 3]:
        attribute_values = ["A" * 40] * N
        start = time()

        for _ in range(averaging_count):
            salts, ys = encrypt(attribute_values, T)

        duration = (time() - start) / averaging_count
        print(f"N={N}, T={T}, encryption time={duration:.2f}")

        attribute_maybe_values = [None] * (N - T) + attribute_values[N - T :]

        start = time()

        for _ in range(averaging_count):
            decrypted_values = decrypt(attribute_maybe_values, salts, ys, T)

        duration = (time() - start) / averaging_count
        print(f"N={N}, T={T}, decryption time={duration:.2f}")

        assert decrypted_values == attribute_values
