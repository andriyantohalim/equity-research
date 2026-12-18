"""Shared finite-number and safe arithmetic primitives; unavailable values remain null.

This module is the single source of truth for numeric admission. Do not define a
second `finite`-style predicate elsewhere: analytics modules differ only in the
magnitude cap they apply, which `bounded` expresses explicitly.
"""
import math

MAGNITUDE_LIMIT = 1e100


def finite(value):
    """True only for real int/float values that are finite (bool is not a measurement)."""
    try:return type(value) in (int,float) and math.isfinite(value)
    except OverflowError:return False


def bounded(value, limit=MAGNITUDE_LIMIT):
    """True for finite numbers within the bounded magnitude domain used by screens and charts."""
    return finite(value) and abs(value) <= limit

def checked(fn,*args):
    if not all(finite(x) for x in args):return None
    try:value=fn(*args)
    except (OverflowError,ZeroDivisionError,ValueError):return None
    return value if finite(value) else None

def ratio(n,d):
    return checked(lambda x,y:x/y,n,d) if finite(d) and d>0 else None

def sub(a,b):return checked(lambda x,y:x-y,a,b)

def avg(a,b):return checked(lambda x,y:x/2+y/2,a,b)
