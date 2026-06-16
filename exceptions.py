class RestoranException(Exception):
    """Base exception untuk semua error di sistem restoran."""
    pass

class StateError(RestoranException):
    """Dilemparkan jika terjadi transisi state yang tidak valid pada Pesanan."""
    pass

class ValidasiError(RestoranException):
    """Dilemparkan jika input data tidak memenuhi validasi bisnis."""
    pass
