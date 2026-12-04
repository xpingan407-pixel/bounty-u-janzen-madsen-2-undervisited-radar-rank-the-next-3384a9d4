"""Undervisited Radar: rank the eligible Roblox games most likely to pass 100k visits.

Reads every <id>.in in $MAKEFUN_INPUT_DIR (default /input), writes <id>.out there in
$MAKEFUN_OUTPUT_DIR (default /output). Pure Python 3.13, standard library only, no network,
no randomness, so two runs write the same bytes.
"""
import json
import math
import os

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
HERE = os.path.dirname(os.path.abspath(__file__))
ELIGIBLE_VISITS = 25000
MAX_PICKS = 10
VIRAL_DRIFT = 1.06
NORMAL_DRIFT = 0.985


def load_model():
    with open(os.path.join(HERE, "model.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def features(g, drift):
    """Twenty features per game, in the order the model was trained with."""
    d = g["daily_visits"]
    n = len(d)
    visits = g["visits"]
    a3 = mean(d[-3:])
    p3 = mean(d[-6:-3]) if n >= 6 else mean(d[: max(1, n - 3)])
    if p3 <= 0:
        p3 = 0.5
    r3 = min(5.0, a3 / max(p3, 1e-6))
    # weighted log-linear slope and fit over the last 8 days
    m = min(8, n)
    ys = [math.log1p(x) for x in d[-m:]]
    xs = list(range(m))
    xb = mean(xs)
    yb = mean(ys)
    sxx = sum((x - xb) ** 2 for x in xs)
    slope = sum((x - xb) * (yy - yb) for x, yy in zip(xs, ys)) / sxx if sxx > 0 else 0.0
    resid = math.sqrt(mean([(yy - (yb + slope * (x - xb))) ** 2 for x, yy in zip(xs, ys)]))
    syy = sum((yy - yb) ** 2 for yy in ys)
    r2 = 1.0 - (resid ** 2 * m / syy) if syy > 0 else 0.0
    peak = max(d)
    peak_i = d.index(peak)
    spike = min(20.0, peak / max(a3, 1e-6))
    spike_rec_age = peak_i - (n - 1)
    projection = min(60.0 * a3, 1e9)
    fav_rate = g.get("favorites", 0) / max(visits, 1)
    session = g.get("avg_session_min", 0.0) or 0.0
    age = g.get("days_since_release", 14)
    last_day = d[-1] / max(a3, 1e-6)
    zero_share = sum(1 for x in d if x == 0) / n
    prior4 = mean(d[-7:-3]) if n >= 7 else a3
    accel = min(5.0, a3 / max(prior4, 1e-6))
    cum_ratio = sum(d) / max(visits, 1)
    return [
        math.log1p(a3),
        math.log1p(p3),
        math.log(r3),
        slope,
        resid,
        math.log(spike),
        float(spike_rec_age),
        math.log1p(projection),
        fav_rate,
        session,
        math.log1p(min(age, 3650)),
        math.log1p(visits),
        last_day,
        1.0 if age <= 7 else 0.0,
        math.log(drift),
        r2,
        zero_share,
        math.log(accel),
        cum_ratio,
        fav_rate * session,
    ]


def predict(model, x):
    """Sum the shipped trees; a leaf holds the residual, init the log-odds of the base rate."""
    score = model["init"]
    lr = model["lr"]
    for nodes in model["trees"]:
        i = 0
        while nodes[i]["l"] != -1:
            i = nodes[i]["l"] if x[nodes[i]["f"]] <= nodes[i]["t"] else nodes[i]["r"]
        score += lr * nodes[i]["v"]
    return 1.0 / (1.0 + math.exp(-score))


def shortlist_length(drift):
    """Viral weeks break out more than ten games, normal weeks four to eight, quiet weeks two to four.

    Extra wrong picks cost points, so a quiet week gets three picks and a normal week five; a
    week where nothing broke out looks like the quietest kind and cannot be told apart.
    """
    if drift >= VIRAL_DRIFT:
        return MAX_PICKS
    if drift >= NORMAL_DRIFT:
        return 5
    return 3


def answer(games, model):
    eligible = [g for g in games if g["visits"] < ELIGIBLE_VISITS]
    if not eligible:
        return []
    ratios = []
    for g in games:
        d = g["daily_visits"]
        if len(d) >= 6 and sum(d[-6:-3]) > 0:
            ratios.append(sum(d[-3:]) / sum(d[-6:-3]))
    ratios.sort()
    drift = ratios[len(ratios) // 2] if ratios else 1.0
    drift = max(drift, 1e-6)
    scored = [(predict(model, features(g, drift)), g["id"]) for g in eligible]
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    k = min(shortlist_length(drift), len(scored))
    return [gid for _, gid in scored[:k]]


def main():
    model = load_model()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    names = sorted(f for f in os.listdir(INPUT_DIR) if f.endswith(".in"))
    for name in names:
        with open(os.path.join(INPUT_DIR, name), "r", encoding="utf-8") as fh:
            snapshot = json.load(fh)
        ranked = answer(snapshot["games"], model)
        path = os.path.join(OUTPUT_DIR, name[:-3] + ".out")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"ranked": ranked}, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
