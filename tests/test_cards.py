import importlib.metadata
from pathlib import Path
from unittest.mock import patch

from errbot.utils import entry_point_plugins, find_roots

from cards.cards import LOPSUM

pytest_plugins = ["errbot.backends.test"]


class TestPackaging:
    def test_entry_point_registered(self):
        eps = importlib.metadata.entry_points(group="errbot.plugins")
        names = [ep.name for ep in eps]
        assert "cards" in names

        ep = next(ep for ep in eps if ep.name == "cards")
        plugin_cls = ep.load()
        assert plugin_cls.__name__ == "CardsMaker"

    def test_entry_point_discovers_plug_file(self):
        paths = entry_point_plugins("errbot.plugins")
        plug_files = [Path(p) / "cards.plug" for p in paths if (Path(p) / "cards.plug").exists()]
        assert plug_files, "Expected cards.plug to be discoverable via errbot.plugins entry point"

    def test_repo_root_discovers_plug_file(self):
        repo_root = Path(__file__).resolve().parent.parent
        roots = find_roots(str(repo_root))
        expected = str(repo_root / "src" / "cards")
        assert expected in roots


class TestCardsCommands:
    def test_plugin_loads_and_shows_in_status(self, testbot):
        testbot.push_message("!status plugins")
        assert "CardsTests" in testbot.pop_message()

    def test_help_lists_cards_command(self, testbot):
        testbot.push_message("!help CardsTests")
        response = testbot.pop_message()
        assert "!cards" in response
        assert "Send test cards demonstrating all card rendering options." in response

    def test_cards_command_renders_all_cards_and_confirmation(self, testbot):
        testbot.push_message("!cards")
        messages = [testbot.pop_message() for _ in range(11)]

        card_messages, confirmation = messages[:-1], messages[-1]
        assert confirmation == "cards sent"

        assert "Body Only" in card_messages[0]
        assert "Title + Body" in card_messages[1]
        assert LOPSUM in card_messages[1]
        assert "Title + Body + Thumbnail" in card_messages[2]
        assert "Title + Body + Link" in card_messages[3]
        assert "Title + Body + Image" in card_messages[4]
        assert "Summary + Title + Body" in card_messages[5]
        assert "Title + Body + Fields" in card_messages[6]
        assert "First Key" in card_messages[6]
        assert "Value1" in card_messages[6]
        assert "Second Key" in card_messages[6]
        assert "Value2" in card_messages[6]
        assert "Title + Body + Color positive" in card_messages[7]
        assert "Title + Body + Color negative" in card_messages[8]
        assert "EVEEERYTHINNNG !!!" in card_messages[9]
        assert "text body to put in the card" in card_messages[9]

    def test_cards_command_send_card_arguments(self, testbot):
        plugin = testbot.bot.plugin_manager.plugins["CardsTests"]

        with patch.object(plugin, "send_card", wraps=plugin.send_card) as mock_send_card:
            testbot.push_message("!cards")
            messages = [testbot.pop_message() for _ in range(11)]

        assert messages[-1] == "cards sent"
        assert mock_send_card.call_count == 10

        calls = [call.kwargs for call in mock_send_card.call_args_list]
        for kwargs in calls:
            assert kwargs["in_reply_to"] is not None

        assert calls[0]["body"] == "Body Only"
        assert calls[1]["title"] == "Title + Body"
        assert calls[1]["body"] == LOPSUM
        assert calls[2]["title"] == "Title + Body + Thumbnail"
        assert calls[2]["thumbnail"].endswith("/err.png")
        assert calls[3]["title"] == "Title + Body + Link"
        assert calls[3]["link"] == "http://www.google.com"
        assert calls[4]["title"] == "Title + Body + Image"
        assert calls[4]["image"].endswith("googlelogo_color_272x92dp.png")
        assert calls[5]["title"] == "Summary + Title + Body"
        assert calls[5]["summary"] == "Important Latin text, read carefully !"
        assert calls[6]["title"] == "Title + Body + Fields"
        assert calls[6]["fields"] == (("First Key", "Value1"), ("Second Key", "Value2"))
        assert calls[7]["title"] == "Title + Body + Color positive"
        assert calls[7]["color"] == "red"
        assert calls[8]["title"] == "Title + Body + Color negative"
        assert calls[8]["color"] == "black"
        assert calls[9]["title"] == "EVEEERYTHINNNG !!!"
        assert calls[9]["body"] == "text body to put in the card"
        assert calls[9]["thumbnail"].endswith("/err.png")
        assert calls[9]["image"].endswith("googlelogo_color_272x92dp.png")
        assert calls[9]["link"] == "http://www.google.com"
        assert calls[9]["fields"] == (("First Key", "Value1"), ("Second Key", "Value2"))
        assert calls[9]["color"] == "red"
