#!/usr/bin/env python3
"""
crc_hamming_demo_simple.py
Interactive demo for CRC (error detection) and Hamming Code (single-bit error correction).
"""

# ---------------- CRC (Cyclic Redundancy Check) ----------------
def xor(a, b):
    result = []
    for i in range(1, len(b)):
        result.append('0' if a[i] == b[i] else '1')
    return ''.join(result)

def crc_division(dividend, divisor):
    pick = len(divisor)
    tmp = dividend[0:pick]
    while pick < len(dividend):
        if tmp[0] == '1':
            tmp = xor(divisor, tmp) + dividend[pick]
        else:
            tmp = xor('0'*pick, tmp) + dividend[pick]
        pick += 1
    if tmp[0] == '1':
        tmp = xor(divisor, tmp)
    else:
        tmp = xor('0'*len(tmp), tmp)
    return tmp

def crc_encode(data, divisor):
    k = len(divisor) - 1
    appended = data + '0'*k
    remainder = crc_division(appended, divisor)
    codeword = data + remainder
    return codeword, remainder

def crc_check(codeword, divisor):
    rem = crc_division(codeword, divisor)
    return rem, all(ch == '0' for ch in rem)

# ---------------- Hamming (single-bit error correction) ----------------
def calc_redundant_bits(m):
    r = 0
    while (2**r) < (m + r + 1):
        r += 1
    return r

def hamming_place_redundant_bits(data_bits, r):
    m = len(data_bits)
    n = m + r
    arr = ['x'] * n
    j = 0
    for pos in range(1, n+1):
        if (pos & (pos - 1)) == 0:
            arr[pos-1] = '0'
        else:
            arr[pos-1] = data_bits[j]
            j += 1
    return arr

def hamming_set_parity_bits(arr, r):
    n = len(arr)
    for i in range(r):
        parity_pos = 2**i
        parity = 0
        for pos in range(1, n+1):
            if pos & parity_pos:
                parity ^= int(arr[pos-1])
        arr[parity_pos-1] = str(parity)
    return arr

def hamming_encode(data_bits):
    m = len(data_bits)
    r = calc_redundant_bits(m)
    arr = hamming_place_redundant_bits(list(data_bits), r)
    arr = hamming_set_parity_bits(arr, r)
    return ''.join(arr), r

def hamming_detect_and_correct(received):
    n = len(received)
    r = 0
    while 2**r <= n:
        r += 1
    r -= 1
    syndrome = 0
    for i in range(r+1):
        parity_pos = 2**i
        val = 0
        for pos in range(1, n+1):
            if pos & parity_pos:
                val ^= int(received[pos-1])
        if val == 1:
            syndrome += parity_pos
    error_pos = syndrome
    corrected = list(received)
    if error_pos != 0 and 1 <= error_pos <= n:
        idx = error_pos - 1
        corrected[idx] = '1' if corrected[idx] == '0' else '0'
        corrected = ''.join(corrected)
        return error_pos, corrected
    else:
        return 0, ''.join(corrected)

# ---------------- Utilities ----------------
def flip_bit(s, pos):
    lst = list(s)
    if pos < 0 or pos >= len(lst):
        raise IndexError("Position out of range")
    lst[pos] = '1' if lst[pos] == '0' else '0'
    return ''.join(lst)

def input_binary(prompt):
    while True:
        s = input(prompt).strip()
        if all(ch in '01' for ch in s) and len(s) > 0:
            return s
        print("Please enter a non-empty binary string (only 0 and 1).")

# ---------------- Menu ----------------
def menu():
    print("\nCRC & Hamming Code Practical Demo")
    print("=================================")
    print("1) CRC: Encode & Check")
    print("2) Hamming Code: Encode, Simulate Error, Detect & Correct")
    print("0) Exit")

if __name__ == "__main__":
    while True:
        menu()
        choice = input("Choose option: ").strip()

        if choice == '1':
            data = input_binary("Enter data bits (e.g., 11010011101100): ")
            divisor = input_binary("Enter generator polynomial (e.g., 1011): ")
            codeword, rem = crc_encode(data, divisor)
            print("\nCRC remainder:", rem)
            print("Transmitted codeword:", codeword)
            sim = input("Simulate error? (y/n): ").strip().lower()
            if sim == 'y':
                pos = int(input(f"Enter position to flip (0..{len(codeword)-1}): "))
                recv = flip_bit(codeword, pos)
                print("Received:", recv)
            else:
                recv = codeword
            rem_recv, ok = crc_check(recv, divisor)
            print("Receiver CRC remainder:", rem_recv)
            print("Result:", "No error detected ✅" if ok else "Error detected ❌")

        elif choice == '2':
            data = input_binary("Enter data bits to Hamming-encode (e.g., 1101): ")
            encoded, r = hamming_encode(data)
            print("\nHamming encoded output:", encoded, "(redundant bits =", r, ")")
            sim = input("Simulate single-bit error? (y/n): ").strip().lower()
            if sim == 'y':
                pos = int(input(f"Enter position to flip (0..{len(encoded)-1}): "))
                recv = flip_bit(encoded, pos)
            else:
                recv = encoded
            print("Received Hamming data:", recv)
            err_pos, corrected = hamming_detect_and_correct(recv)
            if err_pos == 0:
                print("No error detected ✅")
            else:
                print(f"Error detected at position (1-based): {err_pos} ❌")
                print("Corrected Hamming code:", corrected)

        elif choice == '0':
            print("Exiting program. Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")
