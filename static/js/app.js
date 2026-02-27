document.addEventListener("DOMContentLoaded", () => {

    const path = window.location.pathname;

    // --- INDEX (START GAME) ---
    const startForm = document.getElementById("start-form");
    if (startForm) {
        startForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const playerName = document.getElementById("player_name").value;
            const diffRadios = document.getElementsByName("difficulty");
            let difficulty = "medium";
            for (let radio of diffRadios) {
                if (radio.checked) difficulty = radio.value;
            }

            const errorEl = document.getElementById("start-error");
            errorEl.innerText = "";
            const btn = startForm.querySelector("button");
            btn.disabled = true;
            btn.innerText = "Connecting...";

            try {
                const res = await fetch("/api/start-game", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ player_name: playerName, difficulty: difficulty })
                });
                const response = await res.json();

                if (response.success) {
                    // Store locally before navigating
                    sessionStorage.setItem("ai_hangman_game_id", response.data.game_id);
                    sessionStorage.setItem("ai_hangman_masked_word", response.data.masked_word);
                    sessionStorage.setItem("ai_hangman_difficulty", difficulty);
                    window.location.href = `/game?id=${response.data.game_id}`;
                } else {
                    errorEl.innerText = response.error || "Failed to start game.";
                    btn.disabled = false;
                    btn.innerText = "Start Challenge";
                }
            } catch (err) {
                errorEl.innerText = "Network error occurred.";
                btn.disabled = false;
                btn.innerText = "Start Challenge";
            }
        });
    }

    // --- GAME PAGE ---
    const keyboardEl = document.getElementById("keyboard");
    const wordDisplay = document.getElementById("word-display");
    if (keyboardEl && wordDisplay) {
        // Init Game setup
        const urlParams = new URLSearchParams(window.location.search);
        const gameIdUrl = urlParams.get('id');
        const sessGameId = sessionStorage.getItem("ai_hangman_game_id");

        const gameId = gameIdUrl || sessGameId;
        if (!gameId) {
            window.location.href = "/";
            return;
        }

        const initialMasked = sessionStorage.getItem("ai_hangman_masked_word") || "";
        const initDiff = sessionStorage.getItem("ai_hangman_difficulty") || "Medium";
        document.getElementById("diff-display").innerText = initDiff.toUpperCase();

        // Render masked word
        const renderWord = (masked) => {
            wordDisplay.innerHTML = "";
            for (let char of masked) {
                const span = document.createElement("span");
                span.className = `letter-slot ${char !== '_' ? 'filled' : ''}`;
                span.innerText = char !== '_' ? char : '';
                wordDisplay.appendChild(span);
            }
        };

        if (initialMasked) renderWord(initialMasked);

        // Generate Keyboard
        const alphabet = "abcdefghijklmnopqrstuvwxyz".split("");
        alphabet.forEach(letter => {
            const btn = document.createElement("button");
            btn.className = "key";
            btn.innerText = letter;
            btn.id = `key-${letter}`;
            btn.addEventListener("click", () => handleGuess(letter));
            keyboardEl.appendChild(btn);
        });

        // Add physical keyboard listener
        document.addEventListener('keydown', (e) => {
            const key = e.key.toLowerCase();
            if (alphabet.includes(key) && document.getElementById("game-over-panel").classList.contains("hidden")) {
                const btn = document.getElementById(`key-${key}`);
                if (btn && !btn.disabled) {
                    btn.click();
                }
            }
        });

        const hangmanParts = [
            "part-head", "part-body", "part-arm-l", "part-arm-r", "part-leg-l", "part-leg-r"
        ];
        let mistakesMade = 0;

        const updateHangmanVisual = (attemptsLeft) => {
            const maxAttempts = 6;
            const mistakes = maxAttempts - attemptsLeft;
            // Reveal parts up to mistakes count
            for (let i = mistakesMade; i < mistakes && i < hangmanParts.length; i++) {
                document.getElementById(hangmanParts[i]).setAttribute("visibility", "visible");
            }
            mistakesMade = mistakes;
            document.getElementById("attempts-left").innerText = attemptsLeft;
        };

        const handleGuess = async (letter) => {
            const btn = document.getElementById(`key-${letter}`);
            btn.disabled = true;

            try {
                const res = await fetch("/api/guess", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ game_id: gameId, letter: letter })
                });
                const response = await res.json();

                if (response.success) {
                    const d = response.data;
                    renderWord(d.masked_word);

                    if (d.correct) {
                        btn.classList.add("correct");
                    } else {
                        btn.classList.add("incorrect");
                    }

                    updateHangmanVisual(d.attempts_left);

                    if (d.status !== "ongoing") {
                        // Game Over
                        const panel = document.getElementById("game-over-panel");
                        const content = panel.querySelector(".modal-content");
                        panel.classList.remove("hidden");

                        document.getElementById("end-word").innerText = d.true_word;

                        if (d.status === "win") {
                            document.getElementById("end-title").innerText = "Victory!";
                            content.classList.add("win");
                            document.getElementById("end-score").innerText = d.score;
                        } else {
                            document.getElementById("end-title").innerText = "Defeat!";
                            content.classList.add("loss");
                            document.getElementById("end-score").innerText = "0";
                        }

                        // Disable keyboard
                        const keys = document.querySelectorAll(".key");
                        keys.forEach(k => k.disabled = true);
                    }
                } else {
                    btn.disabled = false; // re-enable if server error on valid press
                    console.error(response.error);
                }
            } catch (err) {
                console.error("Network error");
                btn.disabled = false;
            }
        };
    }

    // --- LEADERBOARD ---
    const leaderboardBody = document.getElementById("leaderboard-body");
    if (leaderboardBody) {
        const fetchLeaderboard = async () => {
            leaderboardBody.innerHTML = `<tr><td colspan="5" class="text-center">Loading...</td></tr>`;
            try {
                const res = await fetch("/api/leaderboard");
                const response = await res.json();
                if (response.success) {
                    leaderboardBody.innerHTML = "";
                    const data = response.data.leaderboard || [];
                    if (data.length === 0) {
                        leaderboardBody.innerHTML = `<tr><td colspan="5" class="text-center">No scores yet.</td></tr>`;
                        return;
                    }

                    data.forEach((row, idx) => {
                        const tr = document.createElement("tr");
                        const date = new Date(row.started_at).toLocaleDateString();
                        let rankClass = idx < 3 ? `rank-${idx + 1}` : '';
                        tr.innerHTML = `
                            <td class="${rankClass}">#${idx + 1}</td>
                            <td>${row.player_name}</td>
                            <td>${row.score}</td>
                            <td><span class="badge">${row.difficulty}</span></td>
                            <td>${date}</td>
                        `;
                        leaderboardBody.appendChild(tr);
                    });
                }
            } catch (e) {
                leaderboardBody.innerHTML = `<tr><td colspan="5" class="text-center error-msg">Failed to load top scores.</td></tr>`;
            }
        };
        fetchLeaderboard();
    }
});
