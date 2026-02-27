import random
import os

MAX_ATTEMPTS = 6

DIFFICULTY_WEIGHTS = {
    'easy': 1,
    'medium': 2,
    'hard': 3
}

def get_word_list():
    words = []
    filepath = os.path.join(os.path.dirname(__file__), 'data', 'words.txt')
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            words = [line.strip().lower() for line in f if line.strip()]
    if not words:
        words = ["fallback", "default", "hangman", "python"]
    return words

def get_random_word(difficulty: str) -> str:
    """Returns a random word based on difficulty length."""
    words = get_word_list()
    # Let's categorize by length length
    if difficulty == 'easy':
        filtered = [w for w in words if len(w) <= 5]
    elif difficulty == 'medium':
        filtered = [w for w in words if 5 < len(w) <= 8]
    else: # hard
        filtered = [w for w in words if len(w) > 8]
        
    if not filtered:
        filtered = words
        
    return random.choice(filtered)

def get_masked_word(word: str, guesses: list) -> str:
    """Returns the word with un-guessed letters masked by underscore."""
    return "".join([letter if letter in guesses else "_" for letter in word])

def calculate_score(difficulty: str, attempts_used: int) -> int:
    """Calculates score based on difficulty and attempts left."""
    weight = DIFFICULTY_WEIGHTS.get(difficulty.lower(), 1)
    attempts_left = MAX_ATTEMPTS - attempts_used
    if attempts_left < 0:
        attempts_left = 0
    return weight * attempts_left

def check_win(word: str, guesses: list) -> bool:
    """Check if all letters in word have been guessed."""
    for char in word:
        if char not in guesses:
            return False
    return True

def validate_guess(guess: str) -> bool:
    """Validates that a guess is a single alphabet character."""
    return len(guess) == 1 and guess.isalpha()
