import re

def claves(err, n=2):
    if not isinstance(err, str):
        return []
    
    keys = []
    
    # 1. Error/Exception names
    # Look for patterns like "ValueError: ...", "TypeError: ...", etc.
    # Simple heuristic: find words ending in 'Error' or 'Exception'
    # Or just look for the first word if it looks like an exception type
    # Let's use a regex to find common exception names
    exc_pattern = r'^([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception))'
    match = re.match(exc_pattern, err.strip())
    if match:
        keys.append(match.group(1))
    
    # 2. Texts between single quotes
    # Use the provided regex pattern for single or double quotes
    # The prompt says "texts between single quotes", but the dictionary says "single OR double"
    # Let's stick to single quotes as per the specific instruction "texts between single quotes"
    # However, the dictionary regex is comillas((['"])(.*?)\1)
    # The instruction says: "texts between single quotes". I will prioritize single quotes.
    # But often error messages use double quotes too. Let's look at the specific instruction again:
    # "Error/Exception names, then texts between single quotes"
    # I will extract text inside single quotes first. If none, maybe double?
    # The prompt says "texts between single quotes". I will strictly follow that.
    
    # Find all single-quoted strings
    single_quote_pattern = r"'([^']*)'"
    matches = re.findall(single_quote_pattern, err)
    for m in matches:
        if m not in keys:
            keys.append(m)
    
    # If no single quotes found, should I try double? The instruction says "single quotes".
    # But the dictionary regex handles both. Let's check the previous failure: '[] [] [] []'
    # This suggests the function returned empty lists or lists of empty strings.
    # "NEVER return an empty or blank key."
    
    # Let's refine:
    # 1. Exception name
    # 2. Single quoted texts
    
    # If keys is empty, or all keys are blank, we need to handle that.
    # "NEVER return an empty or blank key."
    # This implies if the extracted key is empty string, don't include it.
    # And if the final list is empty, what do we do?
    # "If err is not a str, return []."
    # It doesn't say what to do if err is str but no keys found.
    # Usually, if no specific keys are found, maybe return []?
    # But "NEVER return an empty or blank key" might mean "Don't include '' in the list".
    # If the list itself is empty, is that allowed?
    # The previous error was '[] [] [] []'. This looks like the output was a list of 4 empty lists?
    # Or maybe the function was called 4 times and returned [] each time?
    # Or maybe the output format was wrong?
    # The prompt says: "same as claves() in ~/waix/bin/hormiga.py"
    # I don't have access to hormiga.py, but I can infer.
    # "first n" keys.
    
    # Let's re-read carefully: "same as claves() in ~/waix/bin/hormiga.py (Error/Exception names, then texts between single quotes, no repeats, first n)"
    
    # Let's assume the standard behavior:
    # 1. Extract Exception Name
    # 2. Extract Single Quoted Strings
    # 3. Remove duplicates
    # 4. Filter out empty/blank strings
    # 5. Return first n
    
    # If the result is empty, return [].
    
    # Let's implement this logic.
    
    # Step 1: Exception Name
    # The regex above might be too strict. Let's try to find the first word if it ends with Error or Exception.
    # Or just use the match.
    
    # Step 2: Single quotes
    # re.findall(r"'([^']*)'", err)
    
    # Combine
    all_keys = []
    if match:
        all_keys.append(match.group(1))
        
    for m in matches:
        all_keys.append(m)
        
    # Remove duplicates while preserving order
    seen = set()
    unique_keys = []
    for k in all_keys:
        if k not in seen:
            seen.add(k)
            unique_keys.append(k)
            
    # Filter out empty or blank keys
    filtered_keys = [k for k in unique_keys if k.strip()]
    
    # Return first n
    return filtered_keys[:n]
