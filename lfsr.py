from bits import Bits

class LFSR:
    def __init__(self, poly, state=None):
        """
        Initialize LFSR with polynomial and optional initial state
        
        Parameters:
        - poly: set of integers representing degrees of non-zero coefficients
        - state: initial state (bytes, int, or iterable of booleans)
        """
        self.poly = set(poly)
        self.length = max(self.poly) if self.poly else 0
        
        # Initialize state
        if state is None:
            # Default: all bits set to 1
            self.state = Bits([True] * self.length)
        else:
            if isinstance(state, Bits):
                self.state = state
            else:
                self.state = Bits(state)
                
            # Ensure state has proper length
            if len(self.state) < self.length:
                self.state = Bits([True] * (self.length - len(self.state))) + self.state
            elif len(self.state) > self.length:
                self.state = Bits(self.state[-self.length:])
        
        self.output = self.state[0] if self.length > 0 else False
        self.feedback = False
        
    def __iter__(self):
        """Make LFSR iterable"""
        return self
    
    def __str__(self):
        """Return string representation of LFSR"""
        poly_str = ' + '.join([f'x^{deg}' if deg > 0 else '1' for deg in sorted(self.poly, reverse=True)])
        return f"LFSR(polynomial={poly_str}, state={self.state})"
    
    """
    def __next__(self):
        
     #Update LFSR state and return output bit
        if self.length == 0:
            return False
            
        # Calculate feedback bit
        self.feedback = False
        for deg in self.poly:
            # Map degree to state index: index = self.length - deg - 1
            index = self.length - deg - 1
            if 0 <= index < len(self.state):
                self.feedback ^= self.state[index]
            
        # Output the RIGHTMOST bit (not leftmost)
        self.output = self.state[-1]

        # Shift RIGHT: insert feedback to the LEFT, discard rightmost
        new_bits = [self.feedback] + self.state.bits[:-1]
        self.state = Bits(new_bits)
        
        return self.output
   """ 
    def __next__(self):
        feedback = 0
        for tap in self.poly:
            feedback ^= self.state[self.length - tap]

        out = self.state[0]
        self.state.bits = self.state.bits[1:] + [feedback]
        return out

    def run_steps(self, N=1, state=None):
        """
        Run N steps of the LFSR and return output bits
        
        Parameters:
        - N: number of steps to run
        - state: optional initial state
        
        Returns:
        - Bits object containing output bits
        """
        # Save current state
        old_state = None
        if state is not None:
            old_state = Bits(self.state.bits)
            if isinstance(state, Bits):
                self.state = state
            else:
                self.state = Bits(state)
        
        # Run N steps
        result = Bits([])
        for _ in range(N):
            result.append(next(self))
        
        # Restore old state if needed
        if old_state is not None:
            self.state = old_state
            
        return result
    
    def cycle(self, state=None):
        """
        Return a Bits object representing the full LFSR cycle
        
        Parameters:
        - state: optional initial state
        
        Returns:
        - Bits object containing full cycle
        """
        # Save current state
        old_state = None
        if state is not None:
            old_state = Bits(self.state.bits)
            self.state = Bits(state) if not isinstance(state, Bits) else state
        
        # Record initial state to detect cycle
        initial_state = Bits(self.state.bits)

        result = Bits([])
        while True:
            bit = next(self)
            result.append(bit)
            
            # Bit-wise comparison instead of string comparison
            if self.state == initial_state and len(result) > 0:
                break

            
            # Safety for bad poly
            if len(result) > 2**self.length:
                break

        if old_state is not None:
            self.state = old_state
        
        return result

    
def berlekamp_massey(bits):
    """
    Find the shortest LFSR for a given binary sequence

    Parameters:
    - bits: Bits object containing the sequence

    Returns:
    - set of integers representing degrees of non-zero coefficients
    """
    N = len(bits)

    # Initialize variables
    P = Bits([True])  # P(x) = 1
    m = 0
    Q = Bits([True])  # Q(x) = 1
    r = 1

    for tau in range(N):
        # Calculate discrepancy
        d = False
        for j in range(min(m + 1, tau + 1)):
            if j < len(P) and tau - j < N:
                d ^= P[j] and bits[tau - j]
        
        if d:  # Discrepancy found
            if 2 * m <= tau:
                # Save current connection polynomial
                R = Bits(P.bits)
                
                # Update connection polynomial
                # P(x) = P(x) + Q(x) * x^r
                temp = Bits([False] * r + Q.bits)
                
                # Extend P if needed
                if len(P) < len(temp):
                    P = Bits(P.bits + [False] * (len(temp) - len(P)))
                
                # Perform XOR
                for i in range(len(temp)):
                    if i < len(P):
                        P[i] ^= temp[i]
                
                # Update Q, m, and r
                Q = R
                m = tau + 1 - m
                r = 0
            else:
                # Update connection polynomial
                # P(x) = P(x) + Q(x) * x^r
                temp = Bits([False] * r + Q.bits)
                
                # Extend P if needed
                if len(P) < len(temp):
                    P = Bits(P.bits + [False] * (len(temp) - len(P)))
                
                # Perform XOR
                for i in range(len(temp)):
                    if i < len(P):
                        P[i] ^= temp[i]
        
        # Increment r
        r += 1

    # Convert P to set of polynomial degrees
    poly = set()
    for i in range(len(P)):
        if P[i]:
            poly.add(i)

    return poly
