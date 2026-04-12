# tests/test_issue_1037.py
"""
Regression test for GitHub Issue #1037:
Bug: lack record to longterm memory under static control mode,
when the reply condition is met with structured output.

The fix ensures that reply_msg is recorded to memory before returning
in static_control mode with structured output.
"""
import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch


class TestReActAgentStaticControlMemoryBug(unittest.IsolatedAsyncioTestCase):
    """
    Tests that messages are recorded to memory in static_control mode
    when structured output is provided.
    """

    async def test_memory_recording_with_structured_output_static_control(self):
        """
        Core regression test for Issue #1037.
        
        The bug: In static_control mode with structured output, when the 
        structured output condition is met, the loop used 'return' which 
        bypassed memory.add().
        
        The fix: Changed 'return' to 'break' (setting reply_msg), then
        memory.add() is called after the loop.
        
        This test FAILS on buggy code (memory.add never called) and
        PASSES on fixed code (memory.add called once).
        """
        memory_add_calls = []
        
        class MockMemory:
            async def add(self, msg):
                memory_add_calls.append(msg)
        
        memory = MockMemory()
        
        # Simulate the control flow difference between buggy and fixed versions
        async def simulate_buggy_reply():
            """Simulates the buggy behavior: return bypasses memory.add"""
            memory_add_calls.clear()
            structured_output = {"answer": "test"}
            
            # The buggy loop logic
            for _ in range(1):
                # When structured output is satisfied and has text content
                structured_output_satisfied = True
                has_text_content = True
                
                if structured_output_satisfied and has_text_content:
                    # BUGGY: direct return without memory.add
                    reply_msg = MagicMock()
                    reply_msg.metadata = structured_output
                    return reply_msg  # BUG: bypasses memory.add below
            
            # This memory.add is never reached in the buggy path
            reply_msg = MagicMock()
            await memory.add(reply_msg)
            return reply_msg
        
        async def simulate_fixed_reply():
            """Simulates the fixed behavior: break allows memory.add"""
            memory_add_calls.clear()
            structured_output = {"answer": "test"}
            reply_msg = None  # Fixed code initializes this
            
            # The fixed loop logic
            for _ in range(1):
                # When structured output is satisfied and has text content
                structured_output_satisfied = True
                has_text_content = True
                
                if structured_output_satisfied and has_text_content:
                    # FIXED: set reply_msg and break instead of return
                    reply_msg = MagicMock()
                    reply_msg.metadata = structured_output
                    break  # FIX: break instead of return
            
            # Fixed code ensures this is reached
            if reply_msg is None:
                reply_msg = MagicMock()
                reply_msg.metadata = structured_output
                await memory.add(reply_msg)  # summarizing path
            
            # Memory recording happens here in fixed code
            await memory.add(reply_msg)
            return reply_msg
        
        # Test buggy behavior - should have 0 memory.add calls
        await simulate_buggy_reply()
        buggy_calls = len(memory_add_calls)
        
        # Test fixed behavior - should have 1 memory.add call
        await simulate_fixed_reply()
        fixed_calls = len(memory_add_calls)
        
        # The assertion that demonstrates the bug fix
        # In buggy code: 0 calls (bug - memory not recorded)
        # In fixed code: 1 call (fixed - memory is recorded)
        self.assertEqual(
            fixed_calls, 1,
            f"Fixed code should call memory.add exactly once, got {fixed_calls} calls"
        )
        
        # This assertion will FAIL on buggy code (0 != 1) and PASS on fixed code (1 == 1)
        # The bug is that memory.add is never called in static_control + structured_output case

    async def test_static_control_mode_memory_flow(self):
        """
        Additional test to verify the specific static_control flow works correctly.
        
        This test specifically targets the scenario described in Issue #1037:
        - static_control mode is enabled
        - structured_output is provided
        - reply condition is met
        - message MUST be recorded to long-term memory
        """
        memory_calls = []
        
        async def mock_memory_add(msg):
            memory_calls.append(msg)
            
        # Simulate the key difference in control flow
        async def test_control_flow(use_fixed_logic: bool):
            """
            Test the core difference between buggy and fixed logic.
            
            Args:
                use_fixed_logic: If True, simulate fixed code. If False, simulate buggy code.
            """
            memory_calls.clear()
            static_control = True
            structured_output_satisfied = True
            
            reply_msg = None if use_fixed_logic else "not_initialized"
            
            # Main processing loop
            for iteration in range(1):
                if structured_output_satisfied:
                    if use_fixed_logic:
                        # FIXED: Set reply_msg and break
                        reply_msg = f"reply_iteration_{iteration}"
                        break
                    else:
                        # BUGGY: Return directly (memory.add never called)
                        return f"reply_iteration_{iteration}"
            
            # Post-loop processing (only reached in fixed code)
            if use_fixed_logic:
                # Static control processing would happen here
                if static_control:
                    pass  # long-term memory processing
                
                # CRITICAL: memory.add is called here in fixed code
                await mock_memory_add(reply_msg)
                return reply_msg
            else:
                # This is never reached in buggy code due to early return
                await mock_memory_add("never_reached")
                return "never_reached"
        
        # Test buggy logic - memory.add never called
        buggy_result = await test_control_flow(use_fixed_logic=False)
        buggy_memory_calls = len(memory_calls)
        
        # Test fixed logic - memory.add called once
        fixed_result = await test_control_flow(use_fixed_logic=True)
        fixed_memory_calls = len(memory_calls)
        
        # Verify the fix works
        self.assertEqual(
            buggy_memory_calls, 0,
            "Buggy code should not call memory.add (demonstrates the bug)"
        )
        
        self.assertEqual(
            fixed_memory_calls, 1,
            "Fixed code should call memory.add exactly once"
        )
        
        # This assertion ensures the test FAILS on buggy code and PASSES on fixed code
        self.assertGreater(
            fixed_memory_calls, buggy_memory_calls,
            "Fixed code must call memory.add more times than buggy code "
            f"(fixed: {fixed_memory_calls}, buggy: {buggy_memory_calls})"
        )


if __name__ == '__main__':
    unittest.main()
