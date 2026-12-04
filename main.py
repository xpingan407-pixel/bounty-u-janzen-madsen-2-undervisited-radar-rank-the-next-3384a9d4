import json
import math
import os
import statistics
from pathlib import Path


ELIGIBLE_VISITS = 25000
MAX_PICKS = 10
VIRAL_DRIFT = 1.06
NORMAL_DRIFT = 0.985


def load_model():
    with open(Path(__file__).with_name("model.json"), encoding="utf-8") as file:
        return json.load(file)


def snapshot_drift(games):
    ratios = []
    for game in games:
        daily = game["daily_visits"]
        if len(daily) >= 6:
            prior = sum(daily[-6:-3])
            if prior > 0:
                ratios.append(sum(daily[-3:]) / prior)
    return max(1e-6, statistics.median(ratios) if ratios else 1.0)


def game_features(game, drift):
    daily = game["daily_visits"]
    n = len(daily)
    recent = daily[-3:]
    a3 = sum(recent) / len(recent) if recent else 0.0
    prior_values = daily[-6:-3]
    if len(daily) < 6:
        prior_values = daily[:max(1, n - 3)]
    p3 = sum(prior_values) / len(prior_values) if prior_values else 0.0
    if p3 <= 0:
        p3 = 0.5
    tail = daily[-min(8, n):]
    m = len(tail)
    if m:
        ys = [math.log1p(value) for value in tail]
        xm = (m - 1) / 2
        ym = sum(ys) / m
        denominator = sum((index - xm) ** 2 for index in range(m))
        slope = sum((index - xm) * (value - ym) for index, value in enumerate(ys)) / denominator if denominator else 0.0
        intercept = ym - slope * xm
        residual = sum((value - (intercept + slope * index)) ** 2 for index, value in enumerate(ys))
        fitted_mean = sum(intercept + slope * index for index in range(m)) / m
        syy = sum(((intercept + slope * index) - fitted_mean) ** 2 for index in range(m))
        r_squared = 1.0 - residual * m / syy if syy > 0 else 0.0
    else:
        slope = 0.0
        residual = 0.0
        r_squared = 0.0
    visits = game["visits"]
    favorites = game["favorites"]
    session = game.get("avg_session_min", 0.0)
    days = game["days_since_release"]
    max_daily = max(daily) if daily else 0.0
    peak_index = daily.index(max_daily) if daily else 0
    prior4 = sum(daily[-7:-3]) / 4 if n >= 7 else a3
    feature9 = favorites / max(visits, 1)
    return [
        math.log1p(a3),
        math.log1p(p3),
        math.log(min(5.0, a3 / max(p3, 1e-6))),
        slope,
        math.sqrt(residual / m) if m else 0.0,
        math.log(min(20.0, max_daily / max(a3, 1e-6))),
        float(peak_index - (n - 1)),
        math.log1p(min(60.0 * a3, 1e9)),
        feature9,
        session,
        math.log1p(min(days, 3650)),
        math.log1p(visits),
        (daily[-1] if daily else 0.0) / max(a3, 1e-6),
        1.0 if days <= 7 else 0.0,
        math.log(drift),
        r_squared,
        sum(1 for value in daily if value == 0) / n if n else 0.0,
        math.log(min(5.0, a3 / max(prior4, 1e-6))),
        sum(daily) / max(visits, 1),
        feature9 * session,
    ]


def shortlist_length(drift):
    return MAX_PICKS if drift >= VIRAL_DRIFT else 5 if drift >= NORMAL_DRIFT else 3


def score_game(features, model):
    score = model["init"]
    for tree in model["trees"]:
        index = 0
        while tree[index]["l"] != -1:
            node = tree[index]
            index = node["l"] if features[node["f"]] <= node["t"] else node["r"]
        score += model["lr"] * tree[index]["v"]
    if score >= 0:
        return 1.0 / (1.0 + math.exp(-score))
    exp_score = math.exp(score)
    return exp_score / (1.0 + exp_score)


def main():
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    model = load_model()
    for input_path in sorted(input_dir.iterdir()):
        if not input_path.is_file() or not input_path.name.endswith(".in"):
            continue
        with input_path.open(encoding="utf-8") as file:
            snapshot = json.load(file)
        games = snapshot["games"]
        games = [game for game in games if game.get("daily_visits") and "visits" in game]
        drift = snapshot_drift(games)
        eligible = [game for game in games if game["visits"] < ELIGIBLE_VISITS]
        ranked = [(score_game(game_features(game, drift), model), game["id"]) for game in eligible]
        ranked.sort(key=lambda item: (-item[0], item[1]))
        limit = shortlist_length(drift)
        result = {"ranked": [game_id for _, game_id in ranked[:limit]]}
        output_path = output_dir / (input_path.stem + ".out")
        with output_path.open("w", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(result, separators=(",", ":"), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
