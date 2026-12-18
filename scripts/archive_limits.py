"""Bound staged archive inventory before reading any member."""
MAX_MEMBERS=2500
MAX_MEMBER_BYTES=10_000_000
MAX_TOTAL_BYTES=150_000_000

def check_inventory(entries):
    if not entries or len(entries)>MAX_MEMBERS:raise ValueError("Archive member count exceeds bounds")
    if any(i.file_size<0 or i.file_size>MAX_MEMBER_BYTES or i.flag_bits&1 or i.compress_type!=0 for i in entries):
        raise ValueError("Unsafe staged member; expected unencrypted ZIP_STORED")
    if sum(i.file_size for i in entries)>MAX_TOTAL_BYTES:raise ValueError("Archive expansion exceeds bounds")
