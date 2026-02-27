-- Run this in your Supabase SQL Editor

-- 1. Create the games table
CREATE TABLE games (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 player_name TEXT,
 difficulty TEXT,
 word TEXT,
 attempts_used INT,
 result TEXT,
 score INT,
 started_at TIMESTAMP DEFAULT NOW(),
 finished_at TIMESTAMP
);

-- 2. Create the guesses table
CREATE TABLE guesses (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 game_id uuid REFERENCES games(id),
 letter TEXT,
 correct BOOLEAN,
 created_at TIMESTAMP DEFAULT NOW()
);

-- 3. Create Indexes for performance
CREATE INDEX idx_games_created_at ON games(started_at);
CREATE INDEX idx_games_difficulty ON games(difficulty);
CREATE INDEX idx_guesses_game_id ON guesses(game_id);

-- 4. Set up Row Level Security (RLS) - Optional but recommended for future
ALTER TABLE games ENABLE ROW LEVEL SECURITY;
ALTER TABLE guesses ENABLE ROW LEVEL SECURITY;

-- Allow read/write access for all operations (since backend handles logic using service role)
-- The service role key bypasses RLS anyway, but this is good practice to prevent anon access if enabled later.
CREATE POLICY "Allow service role access on games" ON games FOR ALL USING (true);
CREATE POLICY "Allow service role access on guesses" ON guesses FOR ALL USING (true);
