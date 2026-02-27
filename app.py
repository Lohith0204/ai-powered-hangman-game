import logging
import time
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from database import get_db
import game

# Setup app & logging
app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def api_response(success=True, data=None, error=None, status_code=200):
    return jsonify({
        "success": success,
        "data": data or {},
        "error": error
    }), status_code

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/game')
def game_page():
    return render_template('game.html')

@app.route('/leaderboard')
def leaderboard_page():
    return render_template('leaderboard.html')

@app.route('/api/health')
def health():
    return api_response(True, {'status': 'ok'})

@app.route('/api/start-game', methods=['POST'])
def start_game():
    data = request.json or {}
    player_name = data.get('player_name', 'Anonymous')
    difficulty = data.get('difficulty', 'medium').lower()
    
    # validate difficulty
    if difficulty not in game.DIFFICULTY_WEIGHTS:
        difficulty = 'medium'
        
    true_word = game.get_random_word(difficulty)
    masked = game.get_masked_word(true_word, [])
    
    db = get_db()
    if not db:
        return api_response(False, error="Database unavailable", status_code=500)
    
    try:
        response = db.table('games').insert({
            'player_name': player_name,
            'difficulty': difficulty,
            'word': true_word,
            'attempts_used': 0
        }).execute()
        
        game_data = response.data[0]
        logger.info(f"Game started: {game_data['id']} for {player_name} [{difficulty}]")
        
        return api_response(True, {
            'game_id': game_data['id'],
            'masked_word': masked,
            'max_attempts': game.MAX_ATTEMPTS,
            'attempts_left': game.MAX_ATTEMPTS
        })
    except Exception as e:
        logger.error(f"Error starting game: {e}")
        return api_response(False, error="Internal server error", status_code=500)

@app.route('/api/guess', methods=['POST'])
def make_guess():
    data = request.json or {}
    game_id = data.get('game_id')
    letter = data.get('letter', '').lower()
    
    if not game_id or not letter:
        return api_response(False, error="game_id and letter are required", status_code=400)
        
    if not game.validate_guess(letter):
        return api_response(False, error="Invalid guess. Must be a single alphabet letter.", status_code=400)
        
    db = get_db()
    try:
        # Fetch game
        game_res = db.table('games').select('*').eq('id', game_id).execute()
        if not game_res.data:
            return api_response(False, error="Game not found", status_code=404)
        
        game_data = game_res.data[0]
        
        if game_data.get('finished_at') is not None:
            return api_response(False, error="Game is already finished", status_code=400)
            
        true_word = game_data['word']
        attempts_used = game_data['attempts_used']
        
        # Rate Limiting check: max 20 guesses per minute per game
        one_min_ago = datetime.utcnow().timestamp() - 60
        guesses_res = db.table('guesses').select('letter, created_at').eq('game_id', game_id).execute()
        
        recent_guesses = [g for g in guesses_res.data if time.mktime(datetime.fromisoformat(g['created_at']).timetuple()) > one_min_ago]
        if len(recent_guesses) >= 20:
            logger.warning(f"Rate limit hit for game {game_id}")
            return api_response(False, error="Rate limit exceeded. Max 20 guesses per minute.", status_code=429)

        guessed_letters = [g['letter'] for g in guesses_res.data]
        
        if letter in guessed_letters:
            return api_response(False, error="Letter already guessed", status_code=400)
            
        is_correct = letter in true_word
        guessed_letters.append(letter)
        
        # Insert guess
        db.table('guesses').insert({
            'game_id': game_id,
            'letter': letter,
            'correct': is_correct
        }).execute()
        
        if not is_correct:
            attempts_used += 1
            
        masked = game.get_masked_word(true_word, guessed_letters)
        is_win = game.check_win(true_word, guessed_letters)
        is_loss = attempts_used >= game.MAX_ATTEMPTS and not is_win
        
        updates = {'attempts_used': attempts_used}
        status = 'ongoing'
        
        if is_win or is_loss:
            status = 'win' if is_win else 'loss'
            updates['result'] = status
            updates['score'] = game.calculate_score(game_data['difficulty'], attempts_used) if is_win else 0
            updates['finished_at'] = datetime.utcnow().isoformat()
            logger.info(f"Game over: {game_id} - {status} - Score: {updates['score']}")
            
        # Update game
        db.table('games').update(updates).eq('id', game_id).execute()
        
        return api_response(True, {
            'game_id': game_id,
            'masked_word': masked,
            'attempts_left': game.MAX_ATTEMPTS - attempts_used,
            'status': status,
            'correct': is_correct,
            'true_word': true_word if status in ['win', 'loss'] else None,
            'score': updates.get('score', 0)
        })
        
    except Exception as e:
        logger.error(f"Error processing guess: {e}")
        return api_response(False, error="Internal server error", status_code=500)

@app.route('/api/leaderboard', methods=['GET'])
def leaderboard():
    db = get_db()
    try:
        res = db.table('games')\
            .select('player_name, score, difficulty, started_at')\
            .eq('result', 'win')\
            .order('score', desc=True)\
            .limit(10)\
            .execute()
        return api_response(True, {'leaderboard': res.data})
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {e}")
        return api_response(False, error="Internal server error", status_code=500)

if __name__ == '__main__':
    app.run(debug=True, port=5000)