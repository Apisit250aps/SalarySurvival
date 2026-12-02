"""Fitted Q Iteration using the simulator's recorded state/action transitions."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from scripts.simulation_data import SCHEMA_VERSION

def support_key(state, action):
    gap = state.get("gap", 0)
    gap_band = 0 if gap <= 0 else (1 if gap <= 2 else 2)
    return state["difficulty"], state["phase"], action[0], gap_band, state.get("pending_effect", "")


@dataclass
class DecisionModel:
    id: str
    schema: str
    rules: str
    vectorizer: object
    estimator: object
    support: Counter
    min_support: int
    metadata: dict

    def choose(self, state, alternatives):
        eligible = [(action, features) for action, features in alternatives
                    if self.support[support_key(state, action)] >= self.min_support]
        if len(eligible) < 2:
            return None
        features = self.vectorizer.transform([{**state, **option} for _, option in eligible])
        # Inference only encodes one menu. Dense input also avoids sparse int64 indices.
        scores = self.estimator.predict(features.toarray())
        if scores.max() - scores.min() < 1e-8:
            return None
        return eligible[scores.argmax()][0]


class TrainingUnavailable(ValueError):
    pass


@dataclass
class Sample:
    state: dict
    alternatives: list
    chosen: int
    next_index: int | None
    won: int


def _samples(store):
    samples = []
    wins = episodes = 0
    by_difficulty = defaultdict(Counter)
    actions = Counter()
    for summary, decisions in store.training_episodes():
        won = int(summary["won"])
        wins += won
        episodes += 1
        by_difficulty[summary["difficulty"]].update(episodes=1, wins=won, decisions=len(decisions))
        for row in decisions:
            alternatives = json.loads(row["alternatives"])
            chosen = json.loads(row["action"])
            actions[chosen[0]] += 1
            chosen_index = next(index for index, (action, _) in enumerate(alternatives) if action == chosen)
            samples.append(Sample(
                json.loads(row["state"]), alternatives, chosen_index,
                len(samples) + 1 if row["next_step"] else None, won,
            ))
    if not 0 < wins < episodes:
        raise TrainingUnavailable(f"Collect training episodes with both outcomes (currently {wins} wins in {episodes} episodes).")
    return samples, {
        "episodes": episodes, "episode_wins": wins, "decisions": len(samples),
        "by_difficulty": {level: dict(counts) for level, counts in sorted(by_difficulty.items())},
        "actions": dict(actions),
    }


def train_model(store, *, iterations, random_seed):
    import numpy as np
    from sklearn.ensemble import ExtraTreesRegressor
    from sklearn.feature_extraction import DictVectorizer

    samples, metadata = _samples(store)
    support = Counter(support_key(sample.state, sample.alternatives[sample.chosen][0]) for sample in samples)
    min_support = 8
    offsets = []
    offset = 0
    for sample in samples:
        offsets.append(offset)
        offset += len(sample.alternatives)

    vectorizer = DictVectorizer(dtype=np.float32)
    encoded = vectorizer.fit_transform(
        {**sample.state, **features} for sample in samples for _, features in sample.alternatives
    )
    encoded_feature_count = encoded.shape[1]
    selected = encoded[[offset + sample.chosen for offset, sample in zip(offsets, samples, strict=True)]].tocsc()

    previous, group_starts, next_rows = [], [], []
    for index, sample in enumerate(samples):
        if sample.next_index is None:
            continue
        next_sample = samples[sample.next_index]
        options = [
            option for option, (action, features) in enumerate(next_sample.alternatives)
            if not features.get("heuristic_only") and support[support_key(next_sample.state, action)] >= min_support
        ]
        if not options:
            options = [next_sample.chosen]
        previous.append(index)
        group_starts.append(len(next_rows))
        next_rows.extend(offsets[sample.next_index] + option for option in options)

    next_features = encoded[next_rows]
    targets = np.array([sample.won for sample in samples], dtype=np.float32)
    del encoded, samples

    estimator = ExtraTreesRegressor(
        n_estimators=32, max_depth=16, min_samples_leaf=8,
        n_jobs=-1, random_state=random_seed % (2**32),
    )
    # Warm-start the targets with each completed run's return. Later fits estimate
    # the best supported next move. The terminal target stays at 1 for a win or 0 for a loss.
    for iteration in range(iterations):
        estimator.fit(selected, targets)
        if iteration + 1 < iterations and previous:
            predictions = estimator.predict(next_features)
            targets[previous] = np.maximum.reduceat(predictions, group_starts)

    estimator.set_params(n_jobs=1)
    model = DecisionModel(
        uuid4().hex[:12], SCHEMA_VERSION, store.rules, vectorizer, estimator, support, min_support,
        {**metadata, "iterations": iterations, "feature_count": encoded_feature_count},
    )
    save_model(store.directory, model)
    return model


def load_model(store):
    path = store.directory / "model.joblib"
    if not path.exists():
        return None
    import joblib

    model = joblib.load(path)
    if model.schema == SCHEMA_VERSION and model.rules == store.rules:
        model.estimator.set_params(n_jobs=1)
        return model
    return None


def save_model(directory, model):
    import joblib

    directory.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=directory, suffix=".joblib", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        joblib.dump(model, temporary, compress=3)
        os.replace(temporary, directory / "model.joblib")
    finally:
        temporary.unlink(missing_ok=True)
