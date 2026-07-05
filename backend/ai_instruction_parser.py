"""
AI Instruction Parser - Convert Natural Language to Appium Actions
Translates user's plain English instructions into executable Appium commands
"""
import re
from typing import List, Dict, Optional


class AIInstructionParser:
    """
    Parses natural language test instructions and converts them to Appium actions
    """

    def __init__(self):
        self.actions = []

    def parse_instructions(self, instructions: str) -> List[Dict]:
        """
        Parse natural language instructions into structured actions

        Args:
            instructions: Plain English test steps (one per line)

        Returns:
            List of action dictionaries with type, target, and value
        """
        self.actions = []
        lines = instructions.strip().split('\n')

        for line_num, line in enumerate(lines, 1):
            line = line.strip()

            # Skip empty lines or comments
            if not line or line.startswith('#'):
                continue

            # Remove numbering (1. 2. etc.)
            line = re.sub(r'^\d+[\.\)]\s*', '', line)

            # Parse the instruction
            action = self._parse_single_instruction(line, line_num)
            if action:
                self.actions.append(action)

        return self.actions

    def _parse_single_instruction(self, instruction: str, step_number: int) -> Optional[Dict]:
        """Parse a single instruction line"""
        instruction_lower = instruction.lower()

        # OPEN/LAUNCH APP
        if any(word in instruction_lower for word in ['open', 'launch', 'start']) and 'app' in instruction_lower:
            return {
                'type': 'launch_app',
                'description': f'Step {step_number}: Launch the app',
                'original': instruction
            }

        # CLICK/TAP
        if any(word in instruction_lower for word in ['click', 'tap', 'press', 'touch']):
            target = self._extract_element(instruction)
            return {
                'type': 'click',
                'target': target,
                'description': f'Step {step_number}: Click {target}',
                'original': instruction
            }

        # ENTER/TYPE/INPUT TEXT
        if any(word in instruction_lower for word in ['enter', 'type', 'input', 'fill']):
            field = self._extract_field(instruction)
            value = self._extract_value(instruction)
            return {
                'type': 'input',
                'target': field,
                'value': value,
                'description': f'Step {step_number}: Enter "{value}" in {field}',
                'original': instruction
            }

        # VERIFY/CHECK/ASSERT
        if any(word in instruction_lower for word in ['verify', 'check', 'assert', 'ensure', 'confirm']):
            element = self._extract_element(instruction)
            return {
                'type': 'verify',
                'target': element,
                'description': f'Step {step_number}: Verify {element}',
                'original': instruction
            }

        # WAIT/PAUSE
        if 'wait' in instruction_lower or 'pause' in instruction_lower:
            seconds = self._extract_wait_time(instruction)
            return {
                'type': 'wait',
                'value': seconds,
                'description': f'Step {step_number}: Wait {seconds} seconds',
                'original': instruction
            }

        # SWIPE/SCROLL
        if 'swipe' in instruction_lower or 'scroll' in instruction_lower:
            direction = self._extract_direction(instruction)
            return {
                'type': 'swipe',
                'direction': direction,
                'description': f'Step {step_number}: Swipe {direction}',
                'original': instruction
            }

        # BACK BUTTON
        if 'back' in instruction_lower and any(word in instruction_lower for word in ['button', 'press', 'tap']):
            return {
                'type': 'back',
                'description': f'Step {step_number}: Press back button',
                'original': instruction
            }

        # DEFAULT: Unknown action
        return {
            'type': 'unknown',
            'description': f'Step {step_number}: {instruction}',
            'original': instruction
        }

    def _extract_element(self, instruction: str) -> str:
        """Extract element/button name from instruction"""
        # Common patterns
        patterns = [
            r'(?:click|tap|press|touch)\s+(?:the\s+)?["\']([^"\']+)["\']',  # quoted text
            r'(?:click|tap|press|touch)\s+(?:the\s+)?(\w+(?:\s+\w+)?)\s+button',  # "login button"
            r'(?:verify|check)\s+(?:the\s+)?["\']([^"\']+)["\']',  # verify "text"
            r'(?:verify|check)\s+(.+?)(?:\s+(?:is|appears|displayed))',  # verify X appears
        ]

        for pattern in patterns:
            match = re.search(pattern, instruction, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        # Fallback: try to extract quoted text
        quoted = re.search(r'["\']([^"\']+)["\']', instruction)
        if quoted:
            return quoted.group(1)

        # Last resort: extract button/field names
        words = instruction.split()
        for i, word in enumerate(words):
            if word.lower() in ['button', 'field', 'input', 'box', 'menu', 'icon']:
                if i > 0:
                    return words[i-1]

        return 'element'

    def _extract_field(self, instruction: str) -> str:
        """Extract field name (email, password, username, etc.)"""
        instruction_lower = instruction.lower()

        # Common field names
        field_keywords = {
            'email': 'email',
            'e-mail': 'email',
            'mail': 'email',
            'password': 'password',
            'pass': 'password',
            'username': 'username',
            'user': 'username',
            'name': 'name',
            'phone': 'phone',
            'mobile': 'phone',
            'address': 'address',
            'search': 'search'
        }

        for keyword, field_type in field_keywords.items():
            if keyword in instruction_lower:
                return field_type

        # Try to extract from pattern "enter X:"
        match = re.search(r'(?:enter|type|input)\s+(\w+)', instruction_lower)
        if match:
            return match.group(1)

        return 'field'

    def _extract_value(self, instruction: str) -> str:
        """Extract the value to be entered"""
        # Look for patterns like: "email: test@example.com" or "email test@example.com"
        patterns = [
            r':\s*([^\s,]+)',  # after colon
            r'(?:email|password|username|name)\s+([^\s,]+)',  # after field name
            r'["\']([^"\']+)["\']',  # quoted value
        ]

        for pattern in patterns:
            match = re.search(pattern, instruction, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        # Fallback: last word/phrase
        words = instruction.split()
        if len(words) > 0:
            return words[-1]

        return ''

    def _extract_wait_time(self, instruction: str) -> int:
        """Extract wait time in seconds"""
        # Look for numbers
        match = re.search(r'(\d+)\s*(?:second|sec|s)?', instruction, re.IGNORECASE)
        if match:
            return int(match.group(1))
        return 3  # default 3 seconds

    def _extract_direction(self, instruction: str) -> str:
        """Extract swipe direction"""
        instruction_lower = instruction.lower()

        if 'up' in instruction_lower:
            return 'up'
        elif 'down' in instruction_lower:
            return 'down'
        elif 'left' in instruction_lower:
            return 'left'
        elif 'right' in instruction_lower:
            return 'right'

        return 'up'  # default


def convert_to_appium_code(actions: List[Dict]) -> str:
    """
    Convert parsed actions to actual Appium Python code
    This can be shown to users for transparency
    """
    code_lines = [
        "from appium import webdriver",
        "from appium.webdriver.common.appiumby import AppiumBy",
        "import time",
        "",
        "# Initialize driver",
        "driver = webdriver.Remote('http://localhost:4723/wd/hub', desired_caps)",
        ""
    ]

    for action in actions:
        action_type = action['type']

        if action_type == 'launch_app':
            code_lines.append("# Launch app - happens automatically")
            code_lines.append("time.sleep(3)")

        elif action_type == 'click':
            target = action['target']
            code_lines.append(f"# Click {target}")
            code_lines.append(f"element = driver.find_element(AppiumBy.XPATH, \"//android.widget.Button[contains(@text, '{target}')]\")")
            code_lines.append("element.click()")

        elif action_type == 'input':
            field = action['target']
            value = action['value']
            code_lines.append(f"# Enter {value} in {field}")
            code_lines.append(f"element = driver.find_element(AppiumBy.XPATH, \"//android.widget.EditText[contains(@hint, '{field}')]\")")
            code_lines.append(f"element.send_keys('{value}')")

        elif action_type == 'verify':
            target = action['target']
            code_lines.append(f"# Verify {target}")
            code_lines.append(f"element = driver.find_element(AppiumBy.XPATH, \"//*[contains(@text, '{target}')]\")")
            code_lines.append("assert element.is_displayed()")

        elif action_type == 'wait':
            seconds = action['value']
            code_lines.append(f"# Wait {seconds} seconds")
            code_lines.append(f"time.sleep({seconds})")

        elif action_type == 'swipe':
            direction = action['direction']
            code_lines.append(f"# Swipe {direction}")
            code_lines.append(f"driver.swipe(540, 1500, 540, 500, 500)  # {direction}")

        elif action_type == 'back':
            code_lines.append("# Press back button")
            code_lines.append("driver.back()")

        code_lines.append("")

    code_lines.append("# Test complete")
    code_lines.append("driver.quit()")

    return '\n'.join(code_lines)


# Example usage and test
if __name__ == "__main__":
    test_instructions = """
    1. Open the app
    2. Click login button
    3. Enter email: cakautosana@gmail.com
    4. Enter password: Tester123@@@
    5. Click submit button
    6. Verify welcome screen appears
    7. Wait 5 seconds
    """

    parser = AIInstructionParser()
    actions = parser.parse_instructions(test_instructions)

    print("=== Parsed Actions ===")
    for action in actions:
        print(f"- {action['description']}")

    print("\n=== Generated Code ===")
    code = convert_to_appium_code(actions)
    print(code)
