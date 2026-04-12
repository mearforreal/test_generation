# Suggested file path: tests/test_ollama_model_config.py

"""
Regression test for GitHub Issue #141:
The ollama model configuration should use 'model_name' as the key,
not 'model', when specifying the model name in ollama API configurations.
"""

import json
import os
import unittest


class TestOllamaModelConfigKey(unittest.TestCase):
    """Tests to verify that ollama model configs use 'model_name' not 'model'."""

    def _get_scripts_dir(self):
        """Get the path to the scripts directory."""
        # Try to find the scripts directory relative to this test file
        test_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Try various relative paths
        candidates = [
            os.path.join(test_dir, '..', 'scripts', 'ollama', 'model_config.json'),
            os.path.join(test_dir, 'scripts', 'ollama', 'model_config.json'),
            os.path.join(os.getcwd(), 'scripts', 'ollama', 'model_config.json'),
        ]
        
        for candidate in candidates:
            normalized = os.path.normpath(candidate)
            if os.path.exists(normalized):
                return normalized
        
        return None

    def _get_scripts_readme_path(self):
        """Get the path to the scripts README.md."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        
        candidates = [
            os.path.join(test_dir, '..', 'scripts', 'README.md'),
            os.path.join(test_dir, 'scripts', 'README.md'),
            os.path.join(os.getcwd(), 'scripts', 'README.md'),
        ]
        
        for candidate in candidates:
            normalized = os.path.normpath(candidate)
            if os.path.exists(normalized):
                return normalized
        
        return None

    def test_ollama_chat_config_uses_model_name_key(self):
        """
        Test that the ollama chat configuration uses 'model_name' key,
        not 'model' key, as required by the AgentScope API.
        
        Bug: configs used "model": "{model_name}" 
        Fix: configs should use "model_name": "{model_name}"
        """
        config_path = self._get_scripts_dir()
        
        if config_path is None:
            self.skipTest("Could not find scripts/ollama/model_config.json")
        
        with open(config_path, 'r') as f:
            configs = json.load(f)
        
        # Find the ollama_chat config
        chat_config = None
        for config in configs:
            if config.get('model_type') == 'ollama_chat':
                chat_config = config
                break
        
        self.assertIsNotNone(chat_config, "Should have an ollama_chat configuration")
        
        # The key should be 'model_name', not 'model'
        self.assertIn(
            'model_name', chat_config,
            "ollama_chat config should use 'model_name' key, not 'model'"
        )
        self.assertNotIn(
            'model', chat_config,
            "ollama_chat config should NOT use 'model' key (should be 'model_name')"
        )

    def test_ollama_generate_config_uses_model_name_key(self):
        """
        Test that the ollama generate configuration uses 'model_name' key,
        not 'model' key.
        """
        config_path = self._get_scripts_dir()
        
        if config_path is None:
            self.skipTest("Could not find scripts/ollama/model_config.json")
        
        with open(config_path, 'r') as f:
            configs = json.load(f)
        
        # Find the ollama_generate config
        generate_config = None
        for config in configs:
            if config.get('model_type') == 'ollama_generate':
                generate_config = config
                break
        
        self.assertIsNotNone(generate_config, "Should have an ollama_generate configuration")
        
        # The key should be 'model_name', not 'model'
        self.assertIn(
            'model_name', generate_config,
            "ollama_generate config should use 'model_name' key, not 'model'"
        )
        self.assertNotIn(
            'model', generate_config,
            "ollama_generate config should NOT use 'model' key (should be 'model_name')"
        )

    def test_ollama_embedding_config_uses_model_name_key(self):
        """
        Test that the ollama embedding configuration uses 'model_name' key,
        not 'model' key.
        """
        config_path = self._get_scripts_dir()
        
        if config_path is None:
            self.skipTest("Could not find scripts/ollama/model_config.json")
        
        with open(config_path, 'r') as f:
            configs = json.load(f)
        
        # Find the ollama_embedding config
        embedding_config = None
        for config in configs:
            if config.get('model_type') == 'ollama_embedding':
                embedding_config = config
                break
        
        self.assertIsNotNone(embedding_config, "Should have an ollama_embedding configuration")
        
        # The key should be 'model_name', not 'model'
        self.assertIn(
            'model_name', embedding_config,
            "ollama_embedding config should use 'model_name' key, not 'model'"
        )
        self.assertNotIn(
            'model', embedding_config,
            "ollama_embedding config should NOT use 'model' key (should be 'model_name')"
        )

    def test_all_ollama_configs_use_model_name_key(self):
        """
        Test that ALL ollama configurations use 'model_name' key, not 'model'.
        """
        config_path = self._get_scripts_dir()
        
        if config_path is None:
            self.skipTest("Could not find scripts/ollama/model_config.json")
        
        with open(config_path, 'r') as f:
            configs = json.load(f)
        
        self.assertGreater(len(configs), 0, "Should have at least one configuration")
        
        for config in configs:
            model_type = config.get('model_type', 'unknown')
            
            if model_type.startswith('ollama'):
                self.assertIn(
                    'model_name', config,
                    f"Config with model_type '{model_type}' should use 'model_name' key"
                )
                self.assertNotIn(
                    'model', config,
                    f"Config with model_type '{model_type}' should NOT use 'model' key "
                    f"(should be 'model_name' per Issue #141)"
                )

    def test_scripts_readme_uses_model_name_key_for_ollama_chat(self):
        """
        Test that scripts/README.md documents 'model_name' key (not 'model') 
        for ollama Chat API configuration example.
        """
        readme_path = self._get_scripts_readme_path()
        
        if readme_path is None:
            self.skipTest("Could not find scripts/README.md")
        
        with open(readme_path, 'r') as f:
            content = f.read()
        
        # The README should contain 'model_name' in ollama context
        self.assertIn(
            '"model_name"', content,
            "scripts/README.md should document 'model_name' key for ollama configurations"
        )
        
        # Check that within the ollama section, 'model_name' is used correctly
        # Find the ollama section
        ollama_section_start = content.find('ollama_chat')
        self.assertNotEqual(
            ollama_section_start, -1,
            "scripts/README.md should contain ollama_chat section"
        )
        
        # Extract the ollama chat config block
        ollama_section = content[ollama_section_start:ollama_section_start + 500]
        
        # In this section, 'model_name' should appear as a key
        self.assertIn(
            '"model_name"', ollama_section,
            "The ollama_chat config example in scripts/README.md should use 'model_name' key"
        )

    def test_scripts_readme_does_not_use_wrong_model_key_for_ollama(self):
        """
        Test that scripts/README.md does NOT document 'model' (wrong key) 
        in the ollama configuration examples.
        
        This test verifies the bug from Issue #141 is fixed in documentation.
        """
        readme_path = self._get_scripts_readme_path()
        
        if readme_path is None:
            self.skipTest("Could not find scripts/README.md")
        
        with open(readme_path, 'r') as f:
            content = f.read()
        
        # Find occurrences of the wrong pattern in ollama config blocks
        # The wrong pattern would be: "model": "{model_name}" in ollama contexts
        import re
        
        # Look for the buggy pattern: "model": "{model_name}" (without _name suffix in key)
        # This regex looks for the exact wrong key followed by a value containing model_name
        wrong_pattern = re.compile(
            r'"model"\s*:\s*"\{model_name\}"'
        )
        
        matches = wrong_pattern.findall(content)
        
        self.assertEqual(
            len(matches), 0,
            f"scripts/README.md should not contain wrong key pattern '\"model\": \"{{model_name}}\"' "
            f"in ollama configurations. Found {len(matches)} occurrence(s). "
            f"Should be '\"model_name\": \"{{model_name}}\"' (Issue #141)"
        )


class TestOllamaModelWrapperAcceptsModelName(unittest.TestCase):
    """
    Tests to verify that the OllamaModel wrappers accept 'model_name' 
    as the configuration key (testing the actual code behavior).
    """

    def test_ollama_chat_wrapper_init_with_model_name(self):
        """
        Test that OllamaChatWrapper can be initialized with 'model_name' key.
        """
        try:
            from agentscope.models.ollama_model import OllamaChatWrapper
        except ImportError:
            self.skipTest("agentscope not available")
        
        # This should work with 'model_name' key (fixed behavior)
        try:
            wrapper = OllamaChatWrapper(
                config_name="test_config",
                model_name="llama2"
            )
            # If we get here without error, the 'model_name' parameter is accepted
            self.assertEqual(wrapper.model_name, "llama2")
        except TypeError as e:
            if 'model_name' in str(e):
                self.fail(
                    f"OllamaChatWrapper should accept 'model_name' parameter. "
                    f"Got TypeError: {e}"
                )
            else:
                # Some other error (e.g., connection error), that's acceptable
                pass

    def test_ollama_generate_wrapper_init_with_model_name(self):
        """
        Test that OllamaGenerationWrapper can be initialized with 'model_name' key.
        """
        try:
            from agentscope.models.ollama_model import OllamaGenerationWrapper
        except ImportError:
            self.skipTest("agentscope not available")
        
        try:
            wrapper = OllamaGenerationWrapper(
                config_name="test_config",
                model_name="llama2"
            )
            self.assertEqual(wrapper.model_name, "llama2")
        except TypeError as e:
            if 'model_name' in str(e):
                self.fail(
                    f"OllamaGenerationWrapper should accept 'model_name' parameter. "
                    f"Got TypeError: {e}"
                )

    def test_ollama_embedding_wrapper_init_with_model_name(self):
        """
        Test that OllamaEmbeddingWrapper can be initialized with 'model_name' key.
        """
        try:
            from agentscope.models.ollama_model import OllamaEmbeddingWrapper
        except ImportError:
            self.skipTest("agentscope not available")
        
        try:
            wrapper = OllamaEmbeddingWrapper(
                config_name="test_config",
                model_name="llama2"
            )
            self.assertEqual(wrapper.model_name, "llama2")
        except TypeError as e:
            if 'model_name' in str(e):
                self.fail(
                    f"OllamaEmbeddingWrapper should accept 'model_name' parameter. "
                    f"Got TypeError: {e}"
                )

    def test_agentscope_init_with_ollama_model_name_config(self):
        """
        Test that agentscope.init() accepts ollama config with 'model_name' key.
        This is the core regression test for Issue #141.
        """
        try:
            import agentscope
        except ImportError:
            self.skipTest("agentscope not available")
        
        # Configuration using 'model_name' (correct key after fix)
        correct_config = {
            "config_name": "test_ollama_chat",
            "model_type": "ollama_chat",
            "model_name": "llama2",  # This is the CORRECT key
            "options": {},
            "keep_alive": "5m"
        }
        
        # This should not raise a KeyError or similar error about missing 'model_name'
        try:
            agentscope.init(
                model_configs=[correct_config]
            )
            # Successfully initialized means 'model_name' key is accepted
        except Exception as e:
            error_msg = str(e).lower()
            # Connection errors are acceptable (we're not actually connecting to ollama)
            if 'model_name' in error_msg and ('missing' in error_msg or 'required' in error_msg):
                self.fail(
                    f"agentscope.init() should accept 'model_name' key in ollama config. "
                    f"Error: {e}"
                )

    def test_agentscope_model_name_key_not_model_key(self):
        """
        Test that verifies 'model_name' is the correct key, not 'model',
        by checking the OllamaChatWrapper constructor signature.
        """
        try:
            from agentscope.models.ollama_model import OllamaChatWrapper
            import inspect
        except ImportError:
            self.skipTest("agentscope not available")
        
        # Get the constructor signature
        sig = inspect.signature(OllamaChatWrapper.__init__)
        params = list(sig.parameters.keys())
        
        # 'model_name' should be a parameter
        self.assertIn(
            'model_name', params,
            f"OllamaChatWrapper.__init__ should have 'model_name' parameter. "
            f"Found parameters: {params}"
        )


if __name__ == '__main__':
    unittest.main()
