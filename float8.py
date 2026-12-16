"""1 işaret, 3 excess-4 üs ve 4 kesir bitinden oluşan Vole sayıları."""


def _fields(raw):
    sign = -1 if raw & 0x80 else 1
    exponent = ((raw >> 4) & 0x7) - 4
    mantissa = raw & 0xF
    return sign, exponent, mantissa


def add(left, right):
    """İki bit desenini tam sayılarla topla ve normalleştirilmiş baytı ver."""
    left_sign, left_exponent, left_mantissa = _fields(left)
    right_sign, right_exponent, right_mantissa = _fields(right)

    # Daha küçük üssü kullanmak her iki mantis için de tüm bitleri korur.
    exponent = min(left_exponent, right_exponent)
    left_aligned = left_mantissa << (left_exponent - exponent)
    right_aligned = right_mantissa << (right_exponent - exponent)
    total = left_sign * left_aligned + right_sign * right_aligned
    if total == 0:
        return 0

    magnitude = abs(total)
    shift = magnitude.bit_length() - 4
    exponent += shift
    if exponent > 3:
        raise OverflowError("FLOAT OVERFLOW")
    if exponent < -4:
        return 0

    mantissa = magnitude >> shift if shift >= 0 else magnitude << -shift
    sign_bit = 0x80 if total < 0 else 0
    return sign_bit | ((exponent + 4) << 4) | mantissa


def output_value(raw):
    """Yalnızca F komutunun kayan noktalı çıktı modu için ondalık değer."""
    sign, exponent, mantissa = _fields(raw)
    return (sign * mantissa) / (1 << (4 - exponent))

