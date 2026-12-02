"""Regression checks for simulator experience and supported actions."""
import csv
from pathlib import Path
from types import SimpleNamespace
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "core"))

from salary.content import load_content
from salary.engine import Engine
from salary.model import Event, State
from scripts.simulate import Strategy, parse_args, play, run_simulation
from scripts.simulation_actions import choices_for, observe
from scripts.simulation_data import ExperienceStore, holdout_seeds, rules_fingerprint, seed_split
from scripts.simulation_history import read_history
from scripts.simulation_plots import milestone_cash, milestone_statistics
from scripts.simulation_summary import summary_from_log


class SimulationTests(unittest.TestCase):
    def test_observation_uses_composition_without_hidden_order_or_seed(self):
        game = Engine(82, "normal")
        initial = observe(game)
        game.run.player_draw_pile.reverse()
        game.run.encounter_draw_pile.reverse()
        game.run.stress_draw_pile.reverse()
        game.run.seed += 1
        self.assertEqual(initial, observe(game))

    def test_paid_draw_is_offered_after_free_draws(self):
        game = Engine(82, "normal")
        self.assertTrue(game.dispatch("begin").success)
        self.assertTrue(game.dispatch("select_encounter", game.run.encounter_offer[0]).success)
        self.assertEqual(choices_for(game), [("draw_free_card",)])
        Strategy("deck_thinning", 82).step(game)
        self.assertEqual(game.battle.free_draw_used, 1)
        self.assertIn(("end_encounter",), choices_for(game))
        while game.can_draw_free:
            self.assertTrue(game.dispatch("draw_free_card").success)
        self.assertIn(("draw_paid_card",), choices_for(game))

    def test_cancelled_effect_reopens_after_a_draw(self):
        game = Engine(82, "normal")
        driver = Strategy("learned", 82)
        driver.command(game, "begin")
        encounter = next(cid for cid in game.run.encounter_offer if cid != "phone:1")
        driver.command(game, "select_encounter", encounter)
        driver.command(game, "draw_free_card")
        game._move("phone:1", "active_cards")
        game._move("cook:1", "active_cards")
        action = ("activate_effect", "phone:1")
        self.assertIn(action, driver.choices(game))

        driver.command(game, *action)
        driver.command(game, "cancel_target_selection")
        self.assertTrue(game.can_activate("phone:1"))
        self.assertNotIn(action, driver.choices(game))
        driver.command(game, "draw_paid_card")
        self.assertIn(action, driver.choices(game))

    def test_milestones_distinguish_unreached_cash_from_zero(self):
        survivor = Engine(82, "normal").run
        survivor.current_money = 0
        survivor.total_money_spent = 3000
        survivor.weekly_summaries = [{"week": 1, "money": 1200}]
        survivor.events = [
            Event("MONEY_SPENT", 1, payload={"amount": 1950}),
            Event("CRISIS_SELECTED", 2),
            Event("MONEY_SPENT", 3, payload={"amount": 1050}),
        ]
        survivor.current_state = State.VICTORY
        failed = Engine(83, "normal").run
        failed.current_state = State.GAME_OVER
        self.assertEqual(milestone_cash(survivor, 2), [3000, 1200, None, 1050, 0])

        by_strategy = {"learned": [SimpleNamespace(run=survivor), SimpleNamespace(run=failed)]}
        rows = milestone_statistics(by_strategy, 2)["learned"]
        self.assertEqual((rows[1]["cash_median"], rows[1]["reach_rate"]), (1200, 0.5))
        self.assertEqual((rows[2]["cash_median"], rows[2]["reach_rate"]), (None, 0.0))
        self.assertEqual((rows[-1]["cash_median"], rows[-1]["reach_rate"]), (0, 0.5))

    def test_plots_follow_training_and_share_a_timestamped_result_directory(self):
        steps = []

        def fake_train(*args, **kwargs):
            steps.append("fit")
            return SimpleNamespace(id="test-model", metadata={
                "episodes": 1, "episode_wins": 1, "decisions": 1, "iterations": 1,
                "feature_count": 1, "by_difficulty": {}, "actions": {},
            })

        def fake_chart(path, difficulty, statistics, **kwargs):
            steps.append("plot")
            path.parent.mkdir(parents=True)
            path.write_bytes(b"chart")

        with TemporaryDirectory() as directory:
            _, args = parse_args([
                "--difficulty", "easy", "--runs", "2", "--strategy", "deck_thinning", "--train",
                "--experience-dir", directory,
            ], desktop=True)
            with patch("scripts.simulate.train_model", side_effect=fake_train), patch(
                "scripts.simulate.save_chart", side_effect=fake_chart,
            ), patch("scripts.simulate.save_visuals") as visuals:
                result = run_simulation(args, on_progress=lambda progress: steps.append(progress.stage))

            self.assertEqual(steps, ["prepare", "simulation", "simulation", "simulation",
                                     "training", "fit", "charts", "plot", "report"])
            relative = result.log_path.relative_to(Path(directory).resolve())
            self.assertRegex(relative.as_posix(),
                             r"^runs/\d{4}-\d{2}-\d{2}/\d{2}-\d{2}-\d{2}-\d{6}_simulation\+train/summary\.log$")
            self.assertEqual(result.charts["easy"], result.log_path.parent / "plots" / "easy.png")
            self.assertEqual(visuals.call_args.args[1], result.log_path.parent)
            self.assertIn("+07:00", result.summary)
            self.assertIn("เล่นจบรวม 2 เกม", result.summary)

            record, = read_history(directory)
            self.assertEqual((record.log_path, record.games, record.difficulties),
                             (result.log_path, 2, ("easy",)))
            self.assertEqual(record.charts, result.charts)
            self.assertTrue(result.log_path.with_name("run.csv").is_file())

    def test_history_reads_older_reports_and_unpaired_charts(self):
        with TemporaryDirectory() as temporary:
            directory = Path(temporary).resolve()
            legacy = directory / "reports" / "evaluation-20261202-abcd.log"
            legacy.parent.mkdir()
            legacy.write_text(
                "โหมด evaluation | seed เริ่มต้น 20261202 | กติกา sample\n"
                "เริ่ม 2026-12-01T15:00:00+07:00 | เสร็จ 2026-12-01T15:02:00+07:00\n"
                "เล่นจบรวม 4 เกม\n\n[Normal]\nเล่น 4 เกม | ชนะ 2 | แพ้ 2\n"
                "กลยุทธ์ learned\nเล่น 2 เกม | ชนะ 1 | แพ้ 1\n",
                encoding="utf-8",
            )
            chart = directory / "plots" / legacy.stem / "normal.png"
            chart.parent.mkdir(parents=True)
            chart.touch()
            chart_only = directory / "plots" / "simulation-82-1234" / "easy.png"
            chart_only.parent.mkdir()
            chart_only.touch()

            runs = read_history(directory)
            self.assertEqual(len(runs), 2)
            report = next(run for run in runs if run.log_path)
            self.assertEqual((report.games, report.wins, report.seed, report.difficulties),
                             (4, 2, "20261202", ("normal",)))
            self.assertEqual(report.started.isoformat(), "2026-12-01T15:00:00+07:00")
            self.assertEqual(report.charts, {"normal": chart})
            self.assertEqual(next(run for run in runs if not run.log_path).charts, {"easy": chart_only})

    def test_visual_summary_preserves_legacy_activity_and_aggregate_results(self):
        with TemporaryDirectory() as temporary:
            log = Path(temporary) / "older.log"
            log.write_text(
                "โหมด evaluation | seed เริ่มต้น 42 | กติกา demo\n"
                "[Normal]\nรวมทุกกลยุทธ์\nเล่น 20 เกม | ชนะ 5 | แพ้ 15\n"
                "ถึงวิกฤต 7/20 เกม | ผ่านสัปดาห์ 1 16/20 · ผ่านสัปดาห์ 2 12/20\n"
                "เงินที่ใช้รวม 10,200 บาท | เฉลี่ย 510.00 บาท/เกม\n"
                "คำสั่งที่ใช้จริง — draw_free_card 51 · draw_paid_card 19\n"
                "    select_encounter 8 · end_encounter 20\n"
                "เงินจ่ายแยกตามสาเหตุ — paid_draw 5,700\n"
                "กลยุทธ์ learned\nเล่น 10 เกม | ชนะ 2 | แพ้ 8\nคำสั่งที่ใช้จริง — draw_free_card 900\n"
                "กลยุทธ์ deck_thinning\nเล่น 10 เกม | ชนะ 3 | แพ้ 7\n",
                encoding="utf-8",
            )
            summary = summary_from_log(log)
            normal = summary.levels["normal"]
            self.assertEqual((normal.runs, normal.wins, normal.money["spent"]), (20, 5, 10200))
            self.assertEqual(normal.by_strategy, {"learned": (10, 2), "deck_thinning": (10, 3)})
            self.assertEqual(summary.activity["commands_used"],
                             {"draw_free_card": 51, "draw_paid_card": 19, "select_encounter": 8, "end_encounter": 20})
            self.assertEqual(summary.activity["spent_by_reason"], {"paid_draw": 5700})
            self.assertNotIn("remaining", normal.money)

    def test_history_appends_and_only_compatible_training_seeds_are_read(self):
        content = load_content()
        train_seed = next(seed for seed in range(100) if seed_split(seed) == "train")
        reserved_seed = holdout_seeds(0, 1)[0]
        with TemporaryDirectory() as directory:
            store = ExperienceStore(directory, rules_fingerprint(content))
            game = play(train_seed, "normal", "deck_thinning", content, store=store, batch_id="check")
            prefix = store.decisions_path.read_bytes()
            play(reserved_seed, "normal", "learned", content, store=store, exploration=0.5)
            self.assertTrue(store.decisions_path.read_bytes().startswith(prefix))

            with store.episodes_path.open(newline="", encoding="utf-8") as stream:
                episodes = list(csv.DictReader(stream))
            self.assertEqual([row["split"] for row in episodes], ["train", "holdout"])
            self.assertEqual(len({row["episode_id"] for row in episodes}), 2)
            [(summary, rows)] = list(store.training_episodes())
            self.assertEqual(int(summary["seed"]), train_seed)
            self.assertEqual(int(summary["decisions"]), len(rows))
            self.assertEqual(rows[0]["next_step"], "1")
            self.assertEqual(rows[-1]["next_step"], "")
            self.assertEqual(list(ExperienceStore(directory, "other-rules").training_episodes()), [])

            with store.stats_path.open(newline="", encoding="utf-8") as stream:
                stats = {(row["metric"], row["item"]): int(row["value"])
                         for row in csv.DictReader(stream) if row["batch_id"] == "check"}
            self.assertEqual(stats["commands_used", "begin"], 1)
            self.assertEqual(stats["commands_available", "begin"], 1)
            self.assertEqual(stats["money", "remaining"], game.run.current_money)
            self.assertEqual(stats["money", "spent"], game.run.total_money_spent)
            self.assertEqual(sum(count for (metric, _), count in stats.items() if metric == "spent_by_reason"),
                             game.run.total_money_spent)
            self.assertEqual(sum(count for (metric, _), count in stats.items() if metric == "cards_drawn"),
                             sum(event.event_type == "CARD_DRAWN" for event in game.run.events))
            self.assertGreater(sum(count for (metric, _), count in stats.items() if metric == "encounters_offered"),
                               game.run.total_encounters_resolved)


if __name__ == "__main__":
    unittest.main()
