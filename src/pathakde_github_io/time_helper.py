from datetime import timedelta


def to_ms(td: timedelta):
    return td / timedelta(milliseconds=1)
