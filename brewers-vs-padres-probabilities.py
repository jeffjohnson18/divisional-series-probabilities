import itertools

# ===============================
# SETUP: Initial Records and Games Remaining
# ===============================

teams = {
    "Brewers": {"wins": 95, "losses": 62, "remaining": 5},  # 2 vs Padres, 3 vs other teams
    "Phillies": {"wins": 92, "losses": 64, "remaining": 6},  # vs others
    "Dodgers": {"wins": 88, "losses": 68, "remaining": 3},   # vs Dbacks
    "Cubs": {"wins": 88, "losses": 68, "remaining": 3},      # vs Mets
    "Padres": {"wins": 86, "losses": 71, "remaining": 5},    # 2 vs Brewers, 3 vs others
    "Mets": {"wins": 80, "losses": 76, "remaining": 3},      # vs Cubs
    "Reds": {"wins": 80, "losses": 76, "remaining": 6},      # vs others
    "Dbacks": {"wins": 79, "losses": 77, "remaining": 3}     # vs Dodgers
}

# Division structure: winners of each are seeded 1–3 by record.
divisions = {
    "Central": ["Brewers", "Cubs", "Reds"],
    "East": ["Phillies", "Mets"],
    "West": ["Dodgers", "Padres", "Dbacks"]
}

# Head-to-head series: (team1, team2, number of games)
matchups = [
    ("Dodgers", "Dbacks", 3),
    ("Cubs", "Mets", 3),
    ("Brewers", "Padres", 2),
]

# Tiebreaker priority based on standings as of Sept 23
tiebreak_order = [
    "Brewers", "Phillies", "Dodgers", "Cubs",
    "Padres", "Mets", "Reds", "Dbacks"
]


# ===============================
# HELPER FUNCTIONS
# ===============================

def tiebreak_sort(team_list):
    """Sort tied teams by the given tiebreaker order."""
    return sorted(team_list, key=lambda t: tiebreak_order.index(t))


def simulate_regular_season(outcome_bits):
    """
    Simulate all remaining games given a binary outcome string.
    Each bit represents the result of a future game (1 = first team wins).
    """
    results = {team: info["wins"] for team, info in teams.items()}
    bit_index = 0

    # Handle head-to-head matchups
    for team1, team2, games in matchups:
        for _ in range(games):
            if outcome_bits[bit_index] == 1:
                results[team1] += 1
            else:
                results[team2] += 1
            bit_index += 1

    # Handle games against non-listed teams (each 50/50)
    for team, info in teams.items():
        remaining_games = info["remaining"]
        games_played = sum(g for t1, t2, g in matchups if t1 == team or t2 == team)
        solo_games = remaining_games - games_played
        # Approximate with expected 0.5 per game — average outcome over many random events
        results[team] += solo_games * 0.5

    return results


def determine_playoff_seeds(results):
    """
    Rank teams by record using division rules and tiebreakers.
    Returns ordered list of 6 playoff seeds.
    """
    # Identify division winners
    division_winners = []
    for div_teams in divisions.values():
        best = max(div_teams, key=lambda t: (results[t], -tiebreak_order.index(t)))
        division_winners.append(best)

    # Remaining wild card teams
    remaining = [t for t in results if t not in division_winners]
    combined = division_winners + remaining

    # Sort by wins (and tiebreak order)
    sorted_teams = sorted(
        combined,
        key=lambda t: (-results[t], tiebreak_order.index(t))
    )

    # Top 6 make the playoffs
    return sorted_teams[:6]


def series_win_probability(better_team_prob=0.55, best_of=3):
    """
    Calculates the probability that the better seed wins a best-of-3 series
    given they win each game with probability 'better_team_prob'.
    """
    p = better_team_prob
    # Win 2–0: p^2
    # Win 2–1: 2 * p^2 * (1 - p)
    return p ** 2 + 2 * (p ** 2 * (1 - p))


def simulate_playoffs(seeds):
    """
    Given final seeds, simulate playoff advancement probabilities.
    Returns True if Brewers face Padres in the Division Series.
    """
    # Seed layout
    seed1, seed2, seed3, seed4, seed5, seed6 = seeds

    # Wild Card round
    p_3v6 = series_win_probability()  # higher seed wins
    p_4v5 = series_win_probability()

    # Determine matchups (using tiebreak advantage)
    # Randomly but weighted by p
    # We’ll compute expected probability Brewers face Padres

    # Brewers play winner of 4v5
    # Padres must win 4v5 (as 5 seed) for that to happen
    if seed4 == "Padres" or seed5 == "Padres":
        # If Padres are 4 or 5 seed
        # Find probability Padres advance
        if seed4 == "Padres":
            padres_advance = p_4v5
        else:
            padres_advance = 1 - p_4v5
    else:
        padres_advance = 0

    # Brewers face Padres if Brewers = 1 seed (they always are)
    # and Padres win the 4v5 series
    return padres_advance


# ===============================
# MAIN SIMULATION LOOP
# ===============================

def brewers_face_padres_probability():
    """
    Enumerate all possible outcomes of remaining head-to-head games.
    """
    total_scenarios = 0
    total_probability = 0.0

    # Each matchup game has 2 possible outcomes
    total_games = sum(g for _, _, g in matchups)
    for bits in itertools.product([0, 1], repeat=total_games):
        total_scenarios += 1
        results = simulate_regular_season(bits)
        seeds = determine_playoff_seeds(results)

        # Brewers always 1 seed, but check if Padres are in position to face them
        face_prob = simulate_playoffs(seeds)
        total_probability += face_prob

    # Average across all equally likely game outcomes (each game 50/50)
    return total_probability / total_scenarios


# Run the simulation
if __name__ == "__main__":
    probability_value = brewers_face_padres_probability()
    print(f"Probability Brewers face Padres in Division Series: {probability_value:.4f}")
