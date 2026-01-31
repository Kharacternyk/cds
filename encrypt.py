from secrets import token_bytes
from sys import argv

from common import Polynomial, convert_string_to_integer, key_derivation_function


def encrypt(
    attribute_values: list[str], threshold: int
) -> tuple[list[bytes], list[int]]:
    N = len(attribute_values)
    T = threshold
    Q = N - T
    L = Q * Q + Q

    if not 0 < T < N:
        raise ValueError(
            f"{T} is not a valid threshold, must be positive and less than {N}"
        )

    salts: set[bytes] = set()

    while len(salts) < N * Q:
        salts.add(token_bytes(16))

    result: tuple[list[bytes], list[int]] = [], []
    points: list[tuple[int, int]] = []
    x = 0

    for value in attribute_values:
        x += 1

        integer_value = convert_string_to_integer(value)
        y = integer_value
        points.append((x, y))

        for _ in range(Q):
            x += 1

            salt = salts.pop()
            y = key_derivation_function(integer_value, salt)

            points.append((x, y))
            result[0].append(salt)

    polynomial = Polynomial(points)

    for _ in range(L):
        x += 1
        y = polynomial.get_y_from_x(x)
        result[1].append(y)

    return result


def main():
    if len(argv) < 3:
        print("Usage: encrypt.py FILE THRESHOLD")
        exit(1)

    file_name = argv[1]

    try:
        threshold = int(argv[2])
    except ValueError:
        print(f"Cannot convert threshold {argv[2]} into an integer")
        exit(1)

    lines: list[str] = []

    try:
        with open(file_name) as file:
            for line in file:
                lines.append(line.rstrip())
    except IOError as e:
        print(f"Cannot open {file_name}: {e}")
        exit(1)

    try:
        salts, ys = encrypt(lines, threshold)
    except ValueError as e:
        print(f"Cannot encrypt {file_name}: {e}")
        exit(1)

    with open(f"encrypted_{file_name}", "w") as file:
        print(threshold, file=file)
        print(file=file)

        for salt in salts:
            print(salt.hex(), file=file)

        print(file=file)

        for y in ys:
            print(hex(y)[2:], file=file)

    print(f"Encrypted {file_name} to encrypted_{file_name}")


if __name__ == "__main__":
    main()
