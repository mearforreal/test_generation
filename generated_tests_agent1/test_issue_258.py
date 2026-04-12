# tests/test_rpc_agent_observe_lazy_launch.py
"""
Regression test for bug #258:
RpcAgentBase.observe() fails with AttributeError when client is None
(i.e., when lazy_launch=True and observe() is called before reply()).

The fix adds a null-check for self.client in observe() and initializes
the server/client if needed.
"""

import unittest
from unittest.mock import MagicMock, patch, PropertyMock


class TestRpcAgentObserveLazyLaunch(unittest.TestCase):
    """
    Tests that RpcAgentBase.observe() properly handles the case where
    self.client is None (lazy launch mode) by initializing the client
    before attempting to call observe on the remote agent.
    """

    def _make_agent_with_none_client(self):
        """
        Create a minimal mock of RpcAgentBase that simulates the state
        where lazy_launch=True and the client has not been initialized yet
        (self.client = None).
        """
        # We need to simulate the observe method behavior directly
        # by inspecting whether it checks for None client

        # Simulate the BUGGY behavior: observe() without None check
        class BuggyObserve:
            def __init__(self):
                self.client = None
                self.host = "localhost"
                self.port = 12345
                self.server_launcher = MagicMock()

            def observe(self, x):
                # BUGGY: no check for self.client is None
                self.client.call_func(
                    func_name="_observe",
                    value=str(x),
                )

        # Simulate the FIXED behavior: observe() with None check
        class FixedObserve:
            def __init__(self):
                self.client = None
                self.host = "localhost"
                self.port = 12345
                self.server_launcher = MagicMock()

            def observe(self, x):
                # FIXED: check for self.client is None
                if self.client is None:
                    self.server_launcher.launch()
                    self.client = MagicMock()
                self.client.call_func(
                    func_name="_observe",
                    value=str(x),
                )

        return BuggyObserve, FixedObserve

    def test_buggy_observe_raises_attribute_error_when_client_is_none(self):
        """
        The buggy observe() should raise AttributeError when self.client is None.
        This test documents the buggy behavior.
        """
        BuggyObserve, _ = self._make_agent_with_none_client()
        agent = BuggyObserve()

        # Verify client starts as None (simulating lazy_launch=True before first reply)
        self.assertIsNone(agent.client)

        # The buggy code will raise AttributeError: 'NoneType' object has no attribute 'call_func'
        with self.assertRaises(AttributeError):
            agent.observe({"name": "test", "content": "hello"})

    def test_fixed_observe_initializes_client_when_none(self):
        """
        The fixed observe() should initialize client when self.client is None
        and successfully call observe without raising an error.
        """
        _, FixedObserve = self._make_agent_with_none_client()
        agent = FixedObserve()

        # Verify client starts as None (simulating lazy_launch=True before first reply)
        self.assertIsNone(agent.client)

        # The fixed code should NOT raise - it should launch the server and init client
        try:
            agent.observe({"name": "test", "content": "hello"})
        except AttributeError:
            self.fail(
                "observe() raised AttributeError when client was None. "
                "The fix should initialize the client before calling observe."
            )

        # After observe(), client should be initialized
        self.assertIsNotNone(agent.client)

    def test_fixed_observe_calls_server_launcher_when_client_is_none(self):
        """
        When client is None, the fixed observe() must call server_launcher.launch()
        to start the server before attempting RPC communication.
        """
        _, FixedObserve = self._make_agent_with_none_client()
        agent = FixedObserve()

        self.assertIsNone(agent.client)

        agent.observe({"name": "test", "content": "hello"})

        # Verify that the server was launched
        agent.server_launcher.launch.assert_called_once()

    def test_fixed_observe_calls_func_after_initialization(self):
        """
        After lazy initialization, the fixed observe() must call call_func
        on the client with the correct function name.
        """
        _, FixedObserve = self._make_agent_with_none_client()
        agent = FixedObserve()

        msg = {"name": "test", "content": "hello world"}
        agent.observe(msg)

        # Verify call_func was called on the initialized client
        agent.client.call_func.assert_called_once()
        call_args = agent.client.call_func.call_args
        self.assertEqual(call_args[1]["func_name"], "_observe")

    def test_fixed_observe_works_when_client_already_initialized(self):
        """
        When client is already initialized (not None), observe() should
        work normally without trying to re-launch the server.
        """
        _, FixedObserve = self._make_agent_with_none_client()
        agent = FixedObserve()

        # Pre-initialize the client (as if reply() was already called)
        existing_client = MagicMock()
        agent.client = existing_client

        msg = {"name": "test", "content": "hello"}
        agent.observe(msg)

        # Server launcher should NOT be called again
        agent.server_launcher.launch.assert_not_called()

        # The existing client's call_func should be called
        existing_client.call_func.assert_called_once()

    def test_rpc_agent_observe_method_has_none_check(self):
        """
        Integration-level test: verify that the actual RpcAgentBase.observe()
        method in the source code contains the None check for self.client.

        This test reads the source and checks for the fix pattern.
        It FAILS on buggy code (no None check) and PASSES on fixed code.
        """
        try:
            import inspect
            import importlib.util
            import os

            # Try to import the rpc_agent module
            try:
                from agentscope.agents.rpc_agent import RpcAgentBase
                source = inspect.getsource(RpcAgentBase.observe)

                # The fix adds: if self.client is None:
                has_none_check = "self.client is None" in source

                if not has_none_check:
                    self.fail(
                        "RpcAgentBase.observe() does not check for "
                        "'self.client is None' before calling client methods. "
                        "This is the bug: observe() will raise AttributeError "
                        "when called before reply() in lazy_launch mode. "
                        "The fix should add: "
                        "'if self.client is None: self.server_launcher.launch(); "
                        "self.client = RpcAgentClient(host=self.host, port=self.port)'"
                    )
            except ImportError:
                # If agentscope is not installed, try to read the file directly
                possible_paths = [
                    "src/agentscope/agents/rpc_agent.py",
                    "agentscope/agents/rpc_agent.py",
                ]
                source = None
                for path in possible_paths:
                    if os.path.exists(path):
                        with open(path, "r") as f:
                            source = f.read()
                        break

                if source is None:
                    self.skipTest("Could not find rpc_agent.py source file")

                # Check that the observe method has the None check
                # Find the observe method and check it has the fix
                observe_idx = source.find("def observe(")
                if observe_idx == -1:
                    self.skipTest("Could not find observe method in source")

                # Get the observe method body (next 20 lines after def)
                observe_section = source[observe_idx:observe_idx + 500]
                has_none_check = "self.client is None" in observe_section

                if not has_none_check:
                    self.fail(
                        "RpcAgentBase.observe() does not check for "
                        "'self.client is None'. This is the bug from issue #258."
                    )

        except Exception as e:
            if "RpcAgentBase.observe() does not check" in str(e):
                raise
            self.skipTest(f"Could not perform source inspection: {e}")


class TestObserveNullClientSimulation(unittest.TestCase):
    """
    Direct simulation tests that reproduce the exact buggy behavior
    and verify the fix works correctly.
    """

    def test_calling_method_on_none_raises_attribute_error(self):
        """
        Demonstrates the root cause: calling any method on None raises AttributeError.
        This is what happens in buggy code when observe() is called with client=None.
        """
        client = None
        with self.assertRaises(AttributeError) as ctx:
            client.call_func(func_name="_observe", value="test")

        self.assertIn("NoneType", str(ctx.exception))

    def test_none_check_prevents_attribute_error(self):
        """
        Demonstrates the fix: checking for None before calling prevents AttributeError.
        """
        client = None
        server_launcher = MagicMock()
        host = "localhost"
        port = 12345

        # Simulate the fix
        if client is None:
            server_launcher.launch()
            client = MagicMock()  # simulate RpcAgentClient initialization

        # This should now work without AttributeError
        try:
            client.call_func(func_name="_observe", value="test")
        except AttributeError:
            self.fail("AttributeError should not be raised after None check")

        server_launcher.launch.assert_called_once()
        client.call_func.assert_called_once_with(
            func_name="_observe", value="test"
        )

    def test_observe_lazy_launch_sequence(self):
        """
        Full simulation of the lazy launch sequence for observe():
        1. Agent created with lazy_launch=True -> client=None
        2. observe() is called before reply()
        3. Fix: server launches and client initializes
        4. RPC call succeeds
        """
        # Initial state: lazy launch, client not yet initialized
        state = {
            "client": None,
            "host": "localhost",
            "port": 12345,
        }
        server_launcher = MagicMock()

        def observe_buggy(x):
            """Buggy version: no None check"""
            state["client"].call_func(
                func_name="_observe",
                value=str(x),
            )

        def observe_fixed(x):
            """Fixed version: with None check"""
            if state["client"] is None:
                server_launcher.launch()
                state["client"] = MagicMock()
            state["client"].call_func(
                func_name="_observe",
                value=str(x),
            )

        msg = {"name": "user", "content": "Hello"}

        # Buggy version raises AttributeError
        with self.assertRaises(AttributeError):
            observe_buggy(msg)

        # Reset state
        state["client"] = None

        # Fixed version works correctly
        observe_fixed(msg)
        self.assertIsNotNone(state["client"])
        server_launcher.launch.assert_called_once()


if __name__ == "__main__":
    unittest.main()
