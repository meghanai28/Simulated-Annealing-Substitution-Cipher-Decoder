import random
import math

def freq_count (ciphertext):
    alphabet_freq = {}
    for let in ciphertext:
        alphabet_freq[let] = alphabet_freq.get(let,0) + 1
    return alphabet_freq

def convert(ciphertext, ans):
    newtext = ""
    for chr in ciphertext:
        newtext += ans[chr]    
    return newtext

def subs_from_single_freq(ciphertext):
    counts = freq_count(ciphertext)
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    english_freq = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'  # pulled from the book

    for char in alphabet:
        if char not in counts:
            counts[char] = 0
    counts_sorted = sorted(alphabet, key=counts.get, reverse=True)

    sub_dict = {}
    for i in range(26):
        sub_dict[counts_sorted[i]] = english_freq[i]
    return sub_dict

# i first tried using common list of biagraphs and trigraphs to improve scoring but it was too limited 
# so i calculated it manually from little women + pride n prejudice
def calc_double_freq(book):
    bigraph_freq = {}
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    book_upper = ""
    for chr in book:
        if chr.upper() in alphabet:
            book_upper += chr.upper()
    
    for a in alphabet:
        for b in alphabet:
            double = a + b
            bigraph_freq[double] = 1
    
    for i in range(len(book_upper) - 1):
        double = book_upper[i:i+2]
        if double in bigraph_freq:
            bigraph_freq[double] += 1
    
    #normalization pulled from https://ai.stackexchange.com/questions/28217/why-do-we-commonly-use-the-log-to-squash-frequencies
    total_bi = sum(bigraph_freq.values())
    for k in bigraph_freq:
        bigraph_freq[k] = math.log(bigraph_freq[k] / total_bi)
    return bigraph_freq

def calc_triple_freq(book):
    trigraph_freq = {}
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    book_upper = ""
    for chr in book:
        if chr.upper() in alphabet:
            book_upper += chr.upper()
    
    for a in alphabet:
        for b in alphabet:
            for c in alphabet:
                triplet = a + b + c
                trigraph_freq[triplet] = 1
    
    for i in range(len(book_upper) - 2):
        triplet = book_upper[i:i+3]
        if triplet in trigraph_freq:
            trigraph_freq[triplet] += 1

    # normalization pulled from https://ai.stackexchange.com/questions/28217/why-do-we-commonly-use-the-log-to-squash-frequencies
    total_tri = sum(trigraph_freq.values())
    for k in trigraph_freq:
        trigraph_freq[k] = math.log(trigraph_freq[k] / total_tri)
    return trigraph_freq
    

def score_text(ciphertext, tri, bi):
    score = 0

    for i in range(len(ciphertext) - 1):
        score += bi[ciphertext[i:i+2]]
    
    for i in range(len(ciphertext) - 2):
        score += tri[ciphertext[i:i+3]]

    # objective func (maximzing approach)
    return score
    

# step size doesnt make sense here imo like the way they did in geeks for geeks so i just did random swap of two letters 
def random_swap(key):
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    a = random.choice(alphabet)
    b = random.choice(alphabet)

    new_key = dict(key)
    new_key[a] = key[b]
    new_key[b] = key[a]
    return new_key

# this code based/adapted form this one: https://www.geeksforgeeks.org/dsa/implement-simulated-annealing-in-python/
def simulated_annealing(ciphertext, n_iterations, temp):
    with open("books.txt") as f:
        book = f.read()

    bi = calc_double_freq(book)
    tri = calc_triple_freq(book)

    # intial soultion (first step in sim anneal algo)
    current_key = subs_from_single_freq(ciphertext)
    current_text = convert(ciphertext, current_key)
    current_score = score_text(current_text, tri, bi)

    # debugging + see initial state
    print('init:', current_text)
    print('init score:', current_score)

    best_key = current_key
    best_score = current_score
    best_text = current_text

    for i in range(n_iterations):

        # decrease temp - pulled from https://copasi.org/Support/User_Manual/Methods/Optimization_Methods/Simulated_Annealing/
        temp = temp * 0.9
        
        candidate_key = random_swap(current_key)
        candidate_text = convert(ciphertext, candidate_key)
        candidate_score = score_text(candidate_text, tri, bi)

        if candidate_score > current_score or random.random() < math.exp((candidate_score - current_score) / temp):
            current_key = candidate_key
            current_text = candidate_text
            current_score = candidate_score

            if current_score > best_score:
                best_key = current_key
                best_text = current_text
                best_score = current_score
        
        if i % 1000 == 0 and i > 0:
            print(i, "best_score:", best_score, "best text so far:", best_text)

    print("best key:", best_key)
    print("best text:", best_text)
    print("best score:", best_score)


def main(): 
    print('Enter da cypher text:')
    ciphertext = input()
    print("Letter frequency analysis:")
    print(freq_count(ciphertext))

    print("Would you like to do simulated annealing based decryption (yay or nay)? + u should have book.txt in the same folder w books in txt format to run this")
    response = input().lower()
    if response == 'yay' or response == 'yes' or response == 'y':
        print("decrypting attempt :D")
        n_iterations = 50000
        temp = 5
        simulated_annealing(ciphertext, n_iterations, temp)
    else:
        print("decryption skipped :(")


if __name__ == "__main__":
    main()