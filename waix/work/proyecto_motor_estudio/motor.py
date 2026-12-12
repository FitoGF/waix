import math
import time


def tokenize(text, vocab):
    words = text.lower().split()
    unk_token = vocab['<unk>']
    return [vocab.get(word, unk_token) for word in words]


def softmax(xs):
    if not xs:
        return []
    max_x = max(xs)
    exps = [math.exp(x - max_x) for x in xs]
    total = sum(exps)
    return [e / total for e in exps]


def sample(probs, temp, r):
    if temp == 0:
        return max(range(len(probs)), key=lambda i: probs[i])
    
    adjusted = [p ** (1 / temp) for p in probs]
    total = sum(adjusted)
    normalized = [a / total for a in adjusted]
    
    cumulative = 0.0
    for i, p in enumerate(normalized):
        cumulative += p
        if r < cumulative:
            return i
    
    return len(probs) - 1


def train(tokens):
    model = {}
    for i in range(len(tokens) - 1):
        current = tokens[i]
        next_word = tokens[i + 1]
        if current not in model:
            model[current] = {}
        if next_word not in model[current]:
            model[current][next_word] = 0
        model[current][next_word] += 1
    return model


def generate(model, start, n):
    result = [start]
    for _ in range(n):
        last_word = result[-1]
        if last_word not in model or not model[last_word]:
            break
        next_words = model[last_word]
        max_count = max(next_words.values())
        candidates = [w for w, c in next_words.items() if c == max_count]
        candidates.sort()
        result.append(candidates[0])
    return result


def tokens_per_s(fn, n):
    start = time.perf_counter()
    for _ in range(n):
        fn()
    elapsed = time.perf_counter() - start
    if elapsed < 1e-9:
        elapsed = 1e-9
    return n / elapsed
