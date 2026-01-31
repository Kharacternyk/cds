from hashlib import scrypt

lowest_character_code = ord(" ")
highest_character_code = ord("~")
codebook_size = highest_character_code - lowest_character_code + 1
mersenne_exponent = 521
modulus = pow(2, mersenne_exponent) - 1
# Mersenne exponents are always prime and therefore never divisible by 8
digest_length = mersenne_exponent // 8 + 1


class Polynomial:
    def __init__(self, points: list[tuple[int, int]]):
        xs = []
        finite_differences = [[]]

        for x, y in points:
            xs.append(x)
            finite_differences[0].append(y)

        for i in range(1, len(points)):
            finite_differences.append([])

            for j in range(len(points) - i):
                finite_differences[i].append(
                    (finite_differences[i - 1][j + 1] - finite_differences[i - 1][j])
                    * pow(xs[j + i] - xs[j], -1, modulus)
                    % modulus
                )

        self.xs = xs
        self.finite_differences = finite_differences

    def get_y_from_x(self, x: int) -> int:
        y = self.finite_differences[0][0]
        x_product = 1

        for i in range(len(self.xs) - 1):
            x_product *= x - self.xs[i]
            x_product %= modulus
            y += self.finite_differences[i + 1][0] * x_product
            y %= modulus

        return y


def key_derivation_function(input: int, salt: bytes) -> int:
    result_bytes = scrypt(
        input.to_bytes(digest_length, byteorder="big"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        dklen=digest_length,
    )
    result = int.from_bytes(result_bytes, byteorder="big")
    result >>= 8 - mersenne_exponent % 8

    if result >= modulus:
        assert result == modulus
        return key_derivation_function(input, salt + b"\0")

    return result


def convert_string_to_integer(input: str) -> int:
    result = 0

    for character in input:
        if not lowest_character_code <= ord(character) <= highest_character_code:
            raise ValueError(
                f"Cannot convert '{input}' to integer, "
                f"character {character} is not supported"
            )

        result *= codebook_size
        result += ord(character) - lowest_character_code

    for power in range(len(input)):
        result += pow(codebook_size, power)

    if result >= modulus:
        raise ValueError(f"Cannot convert '{value}' to integer, too long")

    return result


def convert_integer_to_string(input: int) -> str:
    assert input >= 0

    length = 0
    offset = 0
    step = 1

    while offset + step <= input:
        length += 1
        offset += step
        step *= codebook_size

    input -= offset
    result = ""

    for _ in range(length):
        input, remainder = divmod(input, codebook_size)
        result = chr(remainder + lowest_character_code) + result

    return result
