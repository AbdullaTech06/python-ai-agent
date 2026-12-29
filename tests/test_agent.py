import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
import memory
import rag
import simple_ai_assistant as agent


class AgentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        folder = patch.object(memory, "CHAT_FOLDER", temp.name)
        folder.start()
        self.addCleanup(folder.stop)
        self.turn = [{"role": "user", "content": "hello"},
                     {"role": "assistant", "content": "hi"}]

    def test_distinct_paths_and_bad_chats(self):
        with patch("memory.datetime") as clock:
            clock.now.return_value.strftime.return_value = "same_second"
            first = memory.save_chat(None, self.turn)
            second = memory.save_chat(None, self.turn)
        self.assertNotEqual(first, second)
        for bad in ['{', '{}', 'null', '{"messages":[null]}']:
            (self.folder / "bad.json").write_text(bad)
            self.assertEqual(len(memory.list_chats()), 2)
        self.assertIsNone(memory.load_chat(self.folder / "missing.json"))

    def test_recover_and_resume(self):
        with patch("builtins.input", side_effect=[" ", "a", "b", "hello", "exit"]), \
             patch.object(agent, "stream_chat", side_effect=[
                 KeyboardInterrupt(), httpx.ConnectError("offline"), ("hi", [])
             ]) as stream:
            agent.main()
            self.assertEqual(stream.call_count, 3)
        path = memory.list_chats()[0]["path"]
        self.assertEqual(memory.load_chat(path)["messages"], self.turn)
        with patch("builtins.input", side_effect=["Y", "hello", "exit"]), \
             patch.object(agent, "stream_chat", return_value=("hi", [])) as stream:
            agent.main()
            self.assertEqual(stream.call_args.args[0][1:3], self.turn)
        self.assertEqual(memory.load_chat(path)["messages"], self.turn * 2)

    def test_context(self):
        history = [agent.SYSTEM_MESSAGE] + self.turn * 30
        self.assertEqual(agent.model_context(history)[1:], self.turn * 8)
        history.append({"role": "user", "content": "x" * 8500})
        self.assertEqual(agent.model_context(history), [agent.SYSTEM_MESSAGE, history[-1]])

    def test_cache(self):
        cache = self.folder / "cache.json"
        cache.write_text(json.dumps([None, {"text": "one", "vector": [1],
                                            "embedding_model": rag.EMBED_MODEL}]))
        source = self.folder / "test.txt"
        source.write_text("one")
        read = rag.load_documents
        with patch.object(rag, "VECTOR_STORE_FILE", str(cache)), \
             patch.object(rag, "load_documents", side_effect=lambda: read(self.folder)), \
             patch.object(rag, "get_embedding", return_value=[1, 0]) as embed:
            self.assertEqual(rag.search("q")[0]["text"], "one")
            rag.search("q")
            self.assertEqual(embed.call_count, 3)
            source.write_text("two")
            self.assertEqual(rag.search("q")[0]["text"], "two")
            source.unlink()
            self.assertEqual(rag.search("q"), [])
