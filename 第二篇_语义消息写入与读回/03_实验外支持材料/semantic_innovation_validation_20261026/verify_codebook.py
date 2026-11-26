"""Finite coding arithmetic only; no text, models, labels, or experiment data."""
from functools import reduce
import hashlib
from itertools import combinations, product
import json

ALPHABET = "ABCD"
PARITY = (
    (1, 1, 1, 1),
    (1, 2, 3, 1),
    (1, 3, 1, 2),
    (1, 1, 2, 3),
)


def gf4_multiply(left, right):
    result = 0
    while right:
        if right & 1:
            result ^= left
        right >>= 1
        left <<= 1
        if left & 4:
            left ^= 7  # x^2 + x + 1
    return result


def encode(message):
    parity = tuple(
        reduce(int.__xor__,
               (gf4_multiply(message[i], PARITY[i][j]) for i in range(4)), 0)
        for j in range(4)
    )
    return tuple(message) + parity


def unit_levenshtein(left, right):
    previous = list(range(len(right) + 1))
    for i, value in enumerate(left, 1):
        current = [i]
        for j, other in enumerate(right, 1):
            current.append(min(
                current[-1] + 1, previous[j] + 1,
                previous[j - 1] + (value != other),
            ))
        previous = current
    return previous[-1]


def symbols(row):
    return "".join(ALPHABET[value] for value in row)


def main():
    messages = list(product(range(4), repeat=4))
    codes = [encode(message) for message in messages]
    assert len(set(codes)) == 256
    assert all(code[:4] == message for message, code in zip(messages, codes))
    assert all(sorted(gf4_multiply(a, b) for b in range(4)) == list(range(4))
               for a in (1, 2, 3))
    minimum_hamming, minimum_edit = 8, 8
    edit_witness = None
    pair_count = 0
    for i, j in combinations(range(256), 2):
        left, right = codes[i], codes[j]
        pair_count += 1
        minimum_hamming = min(minimum_hamming,
                              sum(a != b for a, b in zip(left, right)))
        distance = unit_levenshtein(left, right)
        if distance < minimum_edit:
            minimum_edit = distance
            edit_witness = (i, j)
    assert pair_count == 32640
    assert (minimum_hamming, minimum_edit) == (3, 2)
    # Independent linear-code distance calculation.
    nonzero_minimum_weight = min(sum(value != 0 for value in code)
                                 for code in codes if any(code))
    assert nonzero_minimum_weight == minimum_hamming
    # Explicit ambiguity after one deletion, stronger than a distance label.
    left_message, right_message = (0, 0, 1, 3), (0, 0, 2, 1)
    left, right = encode(left_message), encode(right_message)
    left_delete, right_delete = 4, 2
    received = left[:left_delete] + left[left_delete + 1:]
    assert received == right[:right_delete] + right[right_delete + 1:]
    codebook_bytes = ("\n".join(symbols(code) for code in codes) + "\n").encode()
    result = {
        "status": "FINITE_CODEBOOK_ARITHMETIC_VERIFIED",
        "empirical_channel_test": False,
        "alphabet": ALPHABET,
        "gf4_modulus_coefficients": [1, 1, 1],
        "parity_matrix": PARITY,
        "message_count": 256,
        "unique_codeword_count": 256,
        "codeword_length": 8,
        "unordered_pairs_checked": pair_count,
        "minimum_hamming_distance": minimum_hamming,
        "minimum_unit_levenshtein_distance": minimum_edit,
        "independent_linear_weight_check": nonzero_minimum_weight,
        "codebook_ascii_newline_sha256": hashlib.sha256(codebook_bytes).hexdigest(),
        "minimum_edit_pair": {
            "messages": [symbols(messages[k]) for k in edit_witness],
            "codewords": [symbols(codes[k]) for k in edit_witness],
        },
        "one_deletion_ambiguity": {
            "messages": [symbols(left_message), symbols(right_message)],
            "codewords": [symbols(left), symbols(right)],
            "deleted_zero_based_indices": [left_delete, right_delete],
            "identical_received_sequence": symbols(received),
        },
        "ideal_aligned_hard_substitution_radius": 1,
        "arbitrary_single_insertion_or_deletion_guarantee": False,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
