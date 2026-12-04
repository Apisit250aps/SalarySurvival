"""Serializable run records and immutable card definitions."""
from dataclasses import dataclass, field
from enum import Enum


class State(str, Enum):
    MAIN_MENU = "MAIN_MENU"
    GAME_SETUP = "GAME_SETUP"
    OPENING_CINEMATIC = "OPENING_CINEMATIC"
    ENCOUNTER_SELECTION = "ENCOUNTER_SELECTION"
    ENCOUNTER_SETUP = "ENCOUNTER_SETUP"
    PLAYER_ACTION = "PLAYER_ACTION"
    EFFECT_TARGET_SELECTION = "EFFECT_TARGET_SELECTION"
    EFFECT_RESOLUTION = "EFFECT_RESOLUTION"
    CARD_SORTING = "CARD_SORTING"
    ENCOUNTER_RESOLUTION = "ENCOUNTER_RESOLUTION"
    CARD_REMOVAL_SELECTION = "CARD_REMOVAL_SELECTION"
    ENCOUNTER_CLEANUP = "ENCOUNTER_CLEANUP"
    WEEK_TRANSITION = "WEEK_TRANSITION"
    CRISIS_SELECTION = "CRISIS_SELECTION"
    CRISIS_SETUP = "CRISIS_SETUP"
    CRISIS_RESOLUTION = "CRISIS_RESOLUTION"
    VICTORY = "VICTORY"
    GAME_OVER = "GAME_OVER"


@dataclass(frozen=True)
class Effect:
    id: str
    amount: int = 1


@dataclass(frozen=True)
class Definition:
    definition_id: str
    name: str
    card_type: str
    base_power: int = 0
    effects: tuple = ()
    quantity: int = 1
    description: str = ""
    flavor_text: str = ""
    artwork_path: str = ""
    rarity: str = "common"
    tags: tuple = ()
    reward_name: str = ""
    difficulties: tuple = ()
    free_draw: int = 0
    money_reward: int = 0


@dataclass
class Card:
    instance_id: str
    definition_id: str
    current_zone: str
    placement_type: str = ""
    effect_used: bool = False
    is_destroyed: bool = False
    is_face_down: bool = False
    temporary_modifiers: dict = field(default_factory=dict)
    # None also covers cards from saves made before skipped encounters were tracked.
    encounter_skipped: bool | None = None


@dataclass
class PendingEffect:
    source_id: str
    effect: Effect
    remaining: int
    committed: bool = False
    selected: str = ""
    sort_cards: list = field(default_factory=list)
    sort_order: list = field(default_factory=list)
    sort_discard: str = ""


@dataclass
class Encounter:
    card_id: str
    week: int
    difficulty_step: int
    base_difficulty: int
    effective_difficulty: int
    free_draw_limit: int
    crisis_rule: Effect | None = None
    stress_snapshot: int = 0
    free_draw_used: int = 0
    paid_draw_count: int = 0
    effect_draw_count: int = 0
    active_cards: list = field(default_factory=list)
    doubled: set = field(default_factory=set)
    used_effects: set = field(default_factory=set)
    pending_effect: PendingEffect | None = None
    pending_targets: list = field(default_factory=list)
    passive_choices: dict = field(default_factory=dict)
    counted_choices: list = field(default_factory=list)
    resolution_input: str = ""
    removal_selection: list = field(default_factory=list)
    removal_budget: int = 0
    deck_exhausted: bool = False
    result: dict | None = None


@dataclass(frozen=True)
class Event:
    event_type: str
    sequence_number: int
    source_id: str = ""
    target_id: str = ""
    payload: dict = field(default_factory=dict)


@dataclass(frozen=True)
class CommandResult:
    success: bool
    error_code: str
    message: str
    state_changes: dict
    game_events: tuple


@dataclass
class Run:
    difficulty_level: str
    seed: int
    current_money: int
    maximum_money: int
    random_state: tuple
    current_state: State = State.GAME_SETUP
    cards: dict = field(default_factory=dict)
    player_draw_pile: list = field(default_factory=list)
    player_discard_pile: list = field(default_factory=list)
    encounter_draw_pile: list = field(default_factory=list)
    encounter_discard_pile: list = field(default_factory=list)
    stress_draw_pile: list = field(default_factory=list)
    available_crises: list = field(default_factory=list)
    defeated_crises: list = field(default_factory=list)
    unselected_crises: list = field(default_factory=list)
    destroyed_cards: list = field(default_factory=list)
    encounter_offer: list = field(default_factory=list)
    current_encounter: Encounter | None = None
    current_week: int = 1
    completed_weeks: int = 0
    encounters_resolved_this_week: int = 0
    total_encounters_resolved: int = 0
    encounters_won: int = 0
    encounters_lost: int = 0
    stress_cards_introduced: int = 0
    stress_cards_destroyed: int = 0
    total_money_earned: int = 0
    total_money_spent: int = 0
    paid_draws: int = 0
    deck_cycles: int = 0
    events: list = field(default_factory=list)
    weekly_summaries: list = field(default_factory=list)
    early_completion: bool = False
    failure_reason: str = ""
    last_result: dict | None = None

    @property
    def crises_defeated(self):
        return len(self.defeated_crises)

    @property
    def is_game_over(self):
        return self.current_state == State.GAME_OVER

    @property
    def is_victory(self):
        return self.current_state == State.VICTORY
