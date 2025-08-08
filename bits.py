class Bits:
    """
           A class that implements a mutable sequence of bits.
            Can be initialized from:
            - Iterable of Booleans: Bits([True, False, True, True]) -> 1011
            - Integer: Bits(0xc7) -> 11000111, Bits(0x6a, length=8) -> 01101010
            - Bytes string: Bits(b'a') -> 01100001 

        """
    def __init__(self, value, length=None):
        
        self.bits = []  # Our list of booleans
        
        # Handle list or tuple input (iterable of booleans)
        if isinstance(value, (list, tuple)):
            self.bits = [bool(bit) for bit in value]
        
        # Handle integer input
        elif isinstance(value, int):
            if length is None:
                # Convert integer to binary
                if value == 0:
                    self.bits = [False]
                else:
                    binary = bin(value)[2:]  # Remove '0b' prefix
                    self.bits = [bit == '1' for bit in binary]
            else:
                # Use specified length
                binary = bin(value)[2:].zfill(length)  # Pad with zeros if needed
                if len(binary) > length:
                    binary = binary[-length:]  # Take only the last 'length' bits
                self.bits = [bit == '1' for bit in binary]
        
        # Handle bytes string
        elif isinstance(value, bytes):
            for byte in value:
                # Convert each byte to 8 bits
                for i in range(7, -1, -1):  # From MSB to LSB
                    bit = (byte >> i) & 1  # Extract each bit
                    self.bits.append(bool(bit))

    def __str__(self):
        """
        Returns a string of '0' and '1' to be displayed.
        Called by print() or str().
        """
        return ''.join('1' if bit else '0' for bit in self.bits)

    def __repr__(self):
        """
        Returns a string representation of the Bits object.
        Called by repr().
        """
        return f"Bits('{self.__str__()}')"

    def __len__(self):
        """
        Returns the length of the bit sequence.
        Called by len().
        """
        return len(self.bits)

    def __getitem__(self, index):
        """
        Enables indexing into the Bits object.
        Called when using bits[index].
        """
        return self.bits[index]

    def __setitem__(self, index, value):
        """
        Enables setting bit values by index.
        Called when using bits[index] = value.
        """
        self.bits[index] = bool(value)
        return self.bits[index]

    def __xor__(self, other):
        """
        Computes bit-wise XOR between two Bits objects.
        Called when using bits1 ^ bits2.
        """
        if len(self) != len(other):
            raise ValueError("Bits objects must have the same length for XOR operation")
        
        # Perform element-wise XOR
        new_bits = [a ^ b for a, b in zip(self.bits, other.bits)]
        return Bits(new_bits)

    def __and__(self, other):
        """
        Computes bit-wise AND between two Bits objects.
        Called when using bits1 & bits2.
        """
        if len(self) != len(other):
            raise ValueError("Bits objects must have the same length for AND operation")
        
        # Perform element-wise AND
        new_bits = [a & b for a, b in zip(self.bits, other.bits)]
        return Bits(new_bits)

    def __add__(self, other):
        """
        Concatenates two Bits objects.
        Called when using bits1 + bits2.
        """
        # Concatenate bit lists
        new_bits = self.bits + other.bits
        return Bits(new_bits)

    def __mul__(self, scalar):
        """
        Replicates the Bits object by a scalar value.
        Called when using bits * n.
        """
        # Multiply the list of bits by a scalar
        new_bits = self.bits * scalar
        return Bits(new_bits)

    def __eq__(self, other):
        if isinstance(other, Bits):
            return self.bits == other.bits
        return False

    def to_bytes(self):
        """
        Converts the bit sequence into a bytes string.
        """
        # Pad to multiple of 8 bits if needed
        padded_bits = self.bits.copy()
        padding = (8 - len(padded_bits) % 8) % 8
        padded_bits.extend([False] * padding)
        
        # Convert to bytes
        result = bytearray()
        for i in range(0, len(padded_bits), 8):
            byte = 0
            for j in range(8):
                if i + j < len(padded_bits) and padded_bits[i + j]:
                    byte |= (1 << (7 - j))
            result.append(byte)
        return bytes(result)

    def append(self, bit):
        """
        Appends a single bit to the sequence.
        """
        self.bits.append(bool(bit))
        return bool(bit)

    def pop(self, index=-1):
        """
        Pops a single bit from the sequence.
        Default is the last bit.
        """
        return self.bits.pop(index)

    def parity_bit(self):
        """
        Computes parity bit of the bit sequence.
        Returns True if odd number of 1s, False if even.
        """
        return bool(sum(self.bits) % 2)
