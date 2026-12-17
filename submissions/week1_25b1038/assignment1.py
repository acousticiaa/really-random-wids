import math
import random
import re
from pathlib import Path
import matplotlib.pyplot as plt

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
ENGLISH_ORDER = "etaoinsrhdlucmfywgpbvkxqjz"

# Change the paths below as needed when you do this on your local.

BOOKS_DIR = Path("./books") 
CIPHERS_DIR = Path("./ciphers")

# START OF HELPER FUNCTIONS (no need to edit)

    
def clean_text(text):
    # Turns the text into lowercase, strips special characters and spaces
    text = text.lower()
    return re.sub(r"[^a-z]", "", text)

def random_key():
    # Returns a uniformly random permutation of the alphabet as a string
    letters = list(ALPHABET)
    random.shuffle(letters)
    return "".join(letters)

def encrypt(plaintext, key):
    # Encrypts plaintext using the key
    table = str.maketrans(ALPHABET, key)
    return plaintext.translate(table)

def swap_two(key):
    # Returns a copy of the key with two positions randomly swapped.
    i, j = random.sample(range(26), 2)
    k = list(key)
    k[i], k[j] = k[j], k[i]
    return "".join(k)

# END OF HELPER FUNCTIONS 



# 1.1 -- building n-gram tables

def build_ngram_table(books_dir, n):

    # TODO: read the books in books_dir, clean_text on each one, then slide a window across the text of each book and record
    # the counts of n-grams in each one. Return a dictionary mapping n-gram strings to their counts. Since spaces are already
    # being removed in clean_text, you don't have to worry about them separately. But don't cross book boundaries.
    table = {}
    for file in Path(books_dir).iterdir():
        if file.is_file():
            text = clean_text(file.read_text(encoding="utf-8", errors="ignore"))
            for i in range(len(text)-n+1):
                gram = text[i:i+n]
                table[gram] = table.get(gram,0) + 1
    return table
            
    

def show_top(table, k=20):
    # Prints the most common n-grams, you can use this to test build_ngram_table.
    total = sum(table.values())
    # Sorts (n-gram, count) pairs by count, biggest first.
    pairs = sorted(table.items(), key=lambda pair: pair[1], reverse=True)
    for gram, count in pairs[:k]:
        print(f"{gram!r:8} {count:>9}  {count / total:.4%}")



# 1.2 -- scoring

def make_logprobs(table, floor_factor=0.01):

    # TODO: Use the n-gram table to make a new dictionary of log-probability scores. Also return a floor value for n-grams
    # that never appear, e.g. log(floor_factor/total). This function should return (logprobs_dict, floor_value).
    total = sum(table.values())
    logprobs = {}
    for gram, count in table.items():
        logprobs[gram] = math.log(count/total)
    floor = math.log(floor_factor / total)
    return logprobs, floor
    

def score(M, logprobs, floor, n=4):

    # TODO: Implement the score for a string M. If it is higher, then it can be interpreted as "more English-like". Unseen n-grams
    # get "floor". After implementing, check that real English strings score much higher than random strings.

    tot = 0
    for i in range(len(M)-n+1):
        gram = M[i:i+n]
        tot += logprobs.get(gram, floor)
    return tot



# 1.3 -- frequency analysis, decryption and hill climbing

def frequency_key(ciphertext):

    # TODO: Make the starting key by doing frequency analysis of the ciphertext and assigning decryptions according to English
    # language frequencies. Use the global variable ENGLISH_ORDER for this purpose. Remember the key convention: key[i] is the 
    # ciphertext letter that ALPHABET[i] is mapped to. Note that even if some letter does not appear in a ciphertext, it should
    # still get a decryption. Fill in with whatever is left over. If there are ties in the counts, any consistent tie-break 
    # assignment will work.

    freq = {}
    for c in ciphertext:
        freq[c] = freq.get(c,0) + 1
    sorted_letters = sorted(ALPHABET, key=lambda c:(-freq.get(c,0),c))
    key = ['']*26
    for i in range(26):
        key[ord(ENGLISH_ORDER[i])-ord('a')] = sorted_letters[i]
    return "".join(key)

def decrypt(ciphertext, key):

    # TODO: Implement decryption using str.maketrans.

    table = str.maketrans(key, ALPHABET)
    return ciphertext.translate(table)

def hill_climb(ciphertext, logprobs, floor, start_key=None, max_fails=1000, print_every=40):

 
    # TODO: Implement the plain hill-climbing algorithm. 
    # 1. Start from start_key (by default, frequency_key(ciphertext)); compute S(M) for its decryption.
    # 2. Propose k' = swap_two(k). If S(M') > S(M), accept it.
    # 3. Stop after max_fails consecutive failed swaps.
    # 4. Every print_every iterations, print the current best decryption.
    # 5. Record the score at each iteration so you can plot it.
    # Return (best_key, best_score, history) where history is a list of scores.
    if start_key is None:
        start_key = frequency_key(ciphertext)
    key = start_key
    current_text = decrypt(ciphertext, key)
    current_score = score(current_text, logprobs, floor)
    best_key = key
    best_score = current_score
    fails = 0
    iteration = 0
    history = [current_score]
    while fails < max_fails:
        new_key = swap_two(key)
        new_text = decrypt(ciphertext, new_key)
        new_score = score(new_text, logprobs, floor)
        iteration += 1
        if new_score > current_score:
            key = new_key
            current_score = new_score
            fails = 0
            if current_score > best_score:
                best_key = key
                best_score = current_score
        else:
            fails += 1
        history.append(current_score)
        if print_every > 0 and iteration % print_every == 0:
            print(decrypt(ciphertext, best_key))

    return best_key, best_score, history
    

def plot_history(history, title="Hill climbing"):
    # Plot history which is returned from hill_climb.
    plt.plot(history)
    plt.xlabel("Iteration")
    plt.ylabel("Score S(M)")
    plt.title(title)
    plt.show()



# 1.4 -- hill climbing with random restarts

def hill_climb_with_restarts(ciphertext, logprobs, floor, n_restarts=20, **kwargs):

    # TODO: Run hill-climbing n_restarts times and return the best KEY found. Since using frequency_key every time
    # would be deterministic, instead decide some way to make the initial key different every time (some ideas: you can shake up the
    # initial key a little by doing a few random swaps or something similar; or you can even start with a completely random key 
    # every time. You can compare multiple ideas and write about them in your writeup). 
    
    best_key = None
    best_score = -float("inf")
    base_key = frequency_key(ciphertext)
    for _ in range(n_restarts):
        start_key = base_key
        for _ in range(10):
            start_key = swap_two(start_key)
        key, s, history = hill_climb(ciphertext,logprobs,floor,start_key=start_key,**kwargs)
        if s > best_score:
            best_score = s
            best_key = key

    return best_key



# 1.5 -- allowing downhill movement
def random_subset(n, k):
    subset = []
    for i in range(n):
        if k == 0:
            break
        if random.random() < k / (n - i):
            subset.append(i)
            k -= 1
    return subset

def estimate_T0(ciphertext, logprobs, floor, n_samples=300):

    # TODO: Estimate the initial value of the temperature T0 by running the algorithm in notes, i.e. finding the average "value"
    # of a bad move. When doing this, do NOT allow downhill movement (so run the normal hill-climbing algorithm).
    
    key = frequency_key(ciphertext)
    current_score = score(decrypt(ciphertext, key), logprobs, floor)
    swaps = [(i, j) for i in range(26) for j in range(i + 1, 26)]
    indices = random_subset(len(swaps), min(n_samples, len(swaps)))
    total_loss = 0.0
    count = 0

    for idx in indices:
        i, j = swaps[idx]
        k_list = list(key)
        k_list[i], k_list[j] = k_list[j], k_list[i]
        new_key = "".join(k_list)
        new_score = score(decrypt(ciphertext, new_key), logprobs, floor)

        if new_score > current_score:
            key = new_key
            current_score = new_score
        elif new_score < current_score:
            total_loss += current_score - new_score
            count += 1

    if count == 0:
        return 1.0
    avg_loss = total_loss / count
    return -avg_loss / math.log(0.8)

def anneal(ciphertext, logprobs, floor, T0, start_key=None, alpha=0.995, steps_per_T=20, T_min_frac=0.01):

    # TODO: Implement hill-climbing with downhill motion.
    # 1. If S(M') < S(M), accept with probability exp((S(M') - S(M)) / T). Hint: random.random() 
    # returns a uniform number in [0, 1).
    # 2. Every `steps_per_T` steps, set T = alpha * T.
    # 3. Stop when T < T_min_frac * T0.
    # 4. Keep track of the best KEY seen so far, and return that one.

    if start_key is None:
        start_key = frequency_key(ciphertext)
    key = start_key
    current_score = score(decrypt(ciphertext, key), logprobs, floor)
    best_key = key
    best_score = current_score
    T = T0
    iteration = 0
    while T >= T_min_frac * T0:
        new_key = swap_two(key)
        new_score = score(decrypt(ciphertext, new_key), logprobs, floor)
        if new_score > current_score:
            accept = True
        else:
            probability = math.exp((new_score - current_score) / T)
            accept = random.random() < probability

        if accept:
            key = new_key
            current_score = new_score
            if current_score > best_score:
                best_key = key
                best_score = current_score
        iteration += 1
        if iteration % steps_per_T == 0:
            T = alpha * T

    return best_key, best_score

def anneal_with_restarts(ciphertext, logprobs, floor, T0, n_restarts=3, **kwargs):
   
    # TODO: Combine the ideas of annealing/downhill with random restarts. Again, return the best KEY found.

    best_key = None
    best_score = -float("inf")
    base_key = frequency_key(ciphertext)
    for _ in range(n_restarts):
        start_key = base_key
        for _ in range(10):
            start_key = swap_two(start_key)
        key, s = anneal(ciphertext,logprobs,floor,T0,start_key=start_key,**kwargs)
        if s > best_score:
            best_score = s
            best_key = key

    return best_key



# 1.6 -- comparison

def compare_methods(plaintext, logprobs, floor, lengths=(100, 200, 500), n_trials=20):
    
    # TODO: For each ciphertext length, run n_trials random keys through:(a) hill climbing, (b) with restarts, 
    # (c) with downhill moves, (d) downhill moves AND restarts. Report how often each recovers the exact plaintext, 
    # and how long it takes. Then, make the writeup.
    cleaned_all = clean_text(plaintext)
    methods = ["Hill Climbing", "Hill Climbing + Restarts", "Annealing", "Annealing + Restarts"]
    for length in lengths:
        if len(cleaned_all) < length:
            raise ValueError(f"Cleaned plaintext length ({len(cleaned_all)}) is less than {length}.")
        text = cleaned_all[:length]
        results = {method: 0 for method in methods}
        print("\nPlaintext length:", length)

        for _ in range(n_trials):
            key = random_key()
            ciphertext = encrypt(text, key)
            T0 = estimate_T0(ciphertext, logprobs, floor)

            for method in methods:
                if method == "Hill Climbing":
                    best_key, _, _ = hill_climb(ciphertext, logprobs, floor, print_every=0)
                elif method == "Hill Climbing + Restarts":
                    best_key = hill_climb_with_restarts(ciphertext, logprobs, floor, n_restarts=10, print_every=0)
                elif method == "Annealing":
                    best_key, _ = anneal(ciphertext, logprobs, floor, T0)
                else:
                    best_key = anneal_with_restarts(ciphertext, logprobs, floor, T0, n_restarts=5)

                if decrypt(ciphertext, best_key) == text:
                    results[method] += 1

        print(f"{'Method':<30} {'Success Rate'}")
        for method in methods:
            rate = results[method] / n_trials * 100
            print(f"{method:<30} {rate:>6.1f}%")



# 1.7 -- challenge

def crack_all(ciphers_dir, logprobs, floor):

    # TODO: Break every cipher in ciphers_dir and print each recovered message. Use your best algorithm. Even after doing 
    # so, you may need to do some switching, etc. manually.
    # Then DM them to me!!
 
    for file in sorted(Path(ciphers_dir).iterdir()):
        if not file.is_file():
            continue
        ciphertext = clean_text(file.read_text(encoding="utf-8", errors="ignore"))
        print("\n" + "=" * 60)
        print("Cipher:", file.name)
        T0 = estimate_T0(ciphertext, logprobs, floor)
        best_key = anneal_with_restarts(ciphertext,
            logprobs,floor,
            T0,n_restarts=20)
        plaintext = decrypt(ciphertext, best_key)
        print("\nRecovered plaintext:")
        print(plaintext)
        print("\nKey:")
        print(best_key)
        print("=" * 60)







# Use the following as a quick-start sanity check.

if __name__ == "__main__":
    random.seed(0)

    quad = build_ngram_table(BOOKS_DIR, 4)
    show_top(quad, 20)

    logprobs, floor = make_logprobs(quad)

    real = "itisatruthuniversallyacknowledgedthatasinglemaninpossessionofagoodfortune"
    shuffled = "".join(random.sample(real, len(real)))

    print("real:", score(real, logprobs, floor))
    print("shuffled:", score(shuffled, logprobs, floor))

    key = random_key()
    cipher = encrypt(real, key)
    assert decrypt(cipher, key) == real

    best_key, best_score, history = hill_climb(
        cipher, logprobs, floor, print_every=0
    )
    print("\nHill climbing:")
    print(decrypt(cipher, best_key))

    best_key = hill_climb_with_restarts(
        cipher, logprobs, floor,n_restarts=50, print_every=0
    )
    print("\nHill climbing with restarts:")
    print(decrypt(cipher, best_key))

    T0 = estimate_T0(cipher, logprobs, floor)
    print("\nInitial temperature:", T0)

    best_key, best_score = anneal(cipher, logprobs, floor, T0)
    print("\nAnnealing:")
    print(decrypt(cipher, best_key))

    best_key = anneal_with_restarts(cipher, logprobs, floor, T0, n_restarts=20)
    print("\nAnnealing with restarts:")
    print(decrypt(cipher, best_key))

    # 1.6
    print("\n\n========== SECTION 1.6 ==========")

    lengths = (100, 200, 500)
    target_len = max(lengths)
    chunks = []
    total_chars = 0

    for file in sorted(BOOKS_DIR.iterdir()):
        if file.is_file():
            cleaned = clean_text(file.read_text(encoding="utf-8", errors="ignore"))
            if cleaned:
                chunks.append(cleaned)
                total_chars += len(cleaned)
                if total_chars >= target_len:
                    break

    plaintext = "".join(chunks)

    compare_methods(
        plaintext, logprobs, floor,
        lengths=lengths,
        n_trials=5
    )

    # 1.7
    print("\n\n========== SECTION 1.7 ==========")

    crack_all(CIPHERS_DIR, logprobs, floor)