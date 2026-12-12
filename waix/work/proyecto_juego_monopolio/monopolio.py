import os
from random import randint
import random
from random import randint, sample

def mover(pos:int, d1:int, d2:int):
    # Check if pos is an integer and within valid range [0, 40]
    if not isinstance(pos, int) or pos < 0 or pos > 39:
        return (pos, 'Position out of bounds')
    
    new_pos = (old_pos[i] + d1) % 40
    return (new_pos, None)
