### Example

1. Encrypt `test.txt` to `encrypted_test.txt`: `python encrypt.py test.txt 3`.
2. Replace up to 4 arbitrary lines in `test.txt` with `-`.
3. Decrypt `encrypted_test.txt` to `decrypted_test.txt`: `python decrypt.py test.txt`.

`decrypted_test.txt` should be the same as the original `test.txt`.

### Benchmarks

Run `python bench.py`.

### Tests

Install `pytest` and `hypothesis` and run `pytest test.py`.
It will take a few minutes to complete due to the deliberate slowness
of the key derivation function and a large amount of random inputs (100).
