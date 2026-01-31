from hypothesis import given, settings
from hypothesis.strategies import characters, data, integers, lists, sets, text

from common import highest_character_code, lowest_character_code
from decrypt import decrypt
from encrypt import encrypt

attribute_values = lists(
    text(
        characters(
            min_codepoint=lowest_character_code,
            max_codepoint=highest_character_code,
        ),
        max_size=79,
    ),
    min_size=2,
    max_size=15,
)


@settings(deadline=20000)
@given(attribute_values, data())
def test_decryption_is_inverse_of_encryption(attribute_values, data):
    N = len(attribute_values)
    T = data.draw(integers(1, N - 1))
    salts, ys = encrypt(attribute_values, T)

    attribute_maybe_values: list[str | None] = []
    missing_attribute_indices = data.draw(sets(integers(0, N - 1), max_size=N - T))

    for index, value in enumerate(attribute_values):
        if index in missing_attribute_indices:
            attribute_maybe_values.append(None)
        else:
            attribute_maybe_values.append(value)

    decrypted_attribute_values = decrypt(attribute_maybe_values, salts, ys, T)

    assert attribute_values == decrypted_attribute_values
