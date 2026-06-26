import secrets

BASE62_ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(BASE62_ALPHABET)


def encode(num: int) -> str:
    """Encodes a positive integer into a Base62 string."""
    if num == 0:
        return BASE62_ALPHABET[0]
    
    arr = []
    while num:
        num, rem = divmod(num, BASE)
        arr.append(BASE62_ALPHABET[rem])
    arr.reverse()
    return "".join(arr)


def decode(s: str) -> int:
    """Decodes a Base62 string back into its corresponding integer value."""
    num = 0
    for char in s:
        num = num * BASE + BASE62_ALPHABET.index(char)
    return num


def generate_random_code(length: int = 7) -> str:
    """Generates a cryptographically secure random Base62 string of a given length."""
    return "".join(secrets.choice(BASE62_ALPHABET) for _ in range(length))
