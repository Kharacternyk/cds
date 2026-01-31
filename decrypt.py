from sys import argv

from common import (
    Polynomial,
    convert_integer_to_string,
    convert_string_to_integer,
    key_derivation_function,
)


def decrypt(
    attribute_values: list[str | None],
    salts: list[bytes],
    ys: list[int],
    threshold: int,
) -> list[str]:
    N = len(attribute_values)
    T = threshold
    Q = N - T

    x = 0
    points: list[tuple[int, int]] = []
    xs_for_attributes: list[int] = []

    for value in attribute_values:
        x += 1
        xs_for_attributes.append(x)

        if value is None or len(points) == T + T * Q:
            x += Q
            salts = salts[Q:]
            continue

        integer_value = convert_string_to_integer(value)
        y = integer_value
        points.append((x, y))

        for _ in range(Q):
            x += 1

            salt, salts = salts[0], salts[1:]
            y = key_derivation_function(integer_value, salt)

            points.append((x, y))

    for y in ys:
        x += 1
        points.append((x, y))

    if len(points) < N + N * Q:
        raise ValueError(f"Less than {T} attributes are known")

    assert len(points) == N + N * Q

    polynomial = Polynomial(points)
    result: list[str] = []

    for index, value in enumerate(attribute_values):
        if value is None:
            x = xs_for_attributes[index]
            y = polynomial.get_y_from_x(x)
            value = convert_integer_to_string(y)

        result.append(value)

    return result


def main():
    if len(argv) < 2:
        print("Usage: decrypt.py FILE")
        exit(1)

    file_name = argv[1]
    lines: list[str | None] = []

    try:
        with open(file_name) as file:
            for line in file:
                line = line.rstrip()

                if line == "-":
                    lines.append(None)
                else:
                    lines.append(line)
    except IOError as e:
        print(f"Cannot open {file_name}: {e}")
        exit(1)

    salts: list[bytes] = []
    ys: list[int] = []

    try:
        with open(f"encrypted_{file_name}") as file:
            threshold = int(file.readline())
            file.readline()

            for line in file:
                line = line.rstrip()
                if not line:
                    break
                salts.append(bytes.fromhex(line))

            for line in file:
                ys.append(int(line, 16))
    except (IOError, ValueError) as e:
        print(f"Cannot open encrypted_{file_name}: {e}")
        exit(1)

    try:
        values = decrypt(lines, salts, ys, threshold)
    except ValueError as e:
        print(f"Cannot decrypt {file_name}: {e}")
        exit(1)

    with open(f"decrypted_{file_name}", "w") as file:
        for value in values:
            print(value, file=file)

    print(f"Decrypted encrypted_{file_name} to decrypted_{file_name}")


if __name__ == "__main__":
    main()
