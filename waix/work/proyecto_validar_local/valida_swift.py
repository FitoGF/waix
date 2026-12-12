import re

def ok_swift(src: str) -> bool:
    if not src or not src.strip():
        return False
    
    lines = src.splitlines()
    
    has_valid_print = False
    has_invalid_func = False
    
    for line in lines:
        # Check for top-level line (no leading spaces)
        if line.startswith(' ') or line.startswith('\t'):
            continue
            
        # Check for func print
        if re.match(r'^\s*func\s+print\b', line):
            has_invalid_func = True
            break
            
        # Check for func declaration with parameter list starting with string literal
        # Pattern: func <name>( "string" ... )
        # We need to detect if a func declaration has parameters starting with a string literal
        match_func = re.match(r'^\s*func\s+\w+\s*\(', line)
        if match_func:
            # Extract the part after the opening parenthesis
            paren_idx = line.index('(')
            params_part = line[paren_idx+1:]
            # Check if the first non-whitespace character is a quote
            stripped_params = params_part.lstrip()
            if stripped_params.startswith('"') or stripped_params.startswith("'"):
                has_invalid_func = True
                break
                
        # Check for valid print call: print("...") with optional trailing // comment
        # Must be exactly a call print("...")
        # Pattern: print("...") or print('...')
        # Optional trailing // comment
        print_match = re.match(r'^print\(\s*(".*?"|\'.*?\')\s*\)(\s*//.*)?$', line)
        if print_match:
            has_valid_print = True
    
    if has_invalid_func:
        return False
        
    return has_valid_print
