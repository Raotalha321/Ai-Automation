"""
Real-time Test Executor
Executes Appium actions step-by-step with live status updates
"""
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time
import re
from typing import Dict, List, Callable


class RealtimeExecutor:
    """
    Executes parsed actions on Android emulator in real-time
    Provides step-by-step updates like Autosana
    """

    def __init__(self, driver, status_callback: Callable = None):
        """
        Args:
            driver: Appium WebDriver instance
            status_callback: Function to call with status updates (step, status, duration)
        """
        self.driver = driver
        self.status_callback = status_callback
        self.step_results = []

    def execute_actions(self, actions: List[Dict]) -> Dict:
        """
        Execute all actions sequentially with timing

        Returns:
            Dictionary with overall results and individual step timings
        """
        start_time = time.time()

        for i, action in enumerate(actions, 1):
            step_start = time.time()

            try:
                # Execute the action
                result = self._execute_single_action(action, i)

                step_duration = time.time() - step_start

                # Update status
                step_info = {
                    'step': i,
                    'description': action['description'],
                    'status': 'success' if result['success'] else 'failed',
                    'duration': f"{step_duration:.1f}s",
                    'message': result.get('message', ''),
                    'screenshot': result.get('screenshot')
                }

                self.step_results.append(step_info)

                # Call status callback (for real-time UI updates)
                if self.status_callback:
                    self.status_callback(step_info)

                # If step failed, decide whether to continue
                if not result['success'] and action['type'] != 'verify':
                    # Critical failure - stop execution
                    break

            except Exception as e:
                step_duration = time.time() - step_start
                error_info = {
                    'step': i,
                    'description': action['description'],
                    'status': 'error',
                    'duration': f"{step_duration:.1f}s",
                    'message': str(e)
                }
                self.step_results.append(error_info)

                if self.status_callback:
                    self.status_callback(error_info)

                # Critical error - stop
                break

        total_duration = time.time() - start_time

        # Calculate results
        total_steps = len(self.step_results)
        passed_steps = sum(1 for r in self.step_results if r['status'] == 'success')
        failed_steps = total_steps - passed_steps

        return {
            'status': 'passed' if failed_steps == 0 else 'failed',
            'total_duration': f"{total_duration:.1f}s",
            'total_steps': total_steps,
            'passed_steps': passed_steps,
            'failed_steps': failed_steps,
            'steps': self.step_results
        }

    def _execute_single_action(self, action: Dict, step_number: int) -> Dict:
        """Execute a single action"""
        action_type = action['type']

        try:
            if action_type == 'launch_app':
                return self._launch_app()

            elif action_type == 'click':
                return self._click_element(action['target'])

            elif action_type == 'input':
                return self._input_text(action['target'], action['value'])

            elif action_type == 'verify':
                return self._verify_element(action['target'])

            elif action_type == 'wait':
                return self._wait(action['value'])

            elif action_type == 'swipe':
                return self._swipe(action['direction'])

            elif action_type == 'back':
                return self._press_back()

            else:
                return {
                    'success': False,
                    'message': f'Unknown action type: {action_type}'
                }

        except Exception as e:
            return {
                'success': False,
                'message': str(e)
            }

    def _launch_app(self) -> Dict:
        """Launch app - usually already launched"""
        time.sleep(2)
        return {
            'success': True,
            'message': 'App launched successfully'
        }

    def _click_element(self, target: str) -> Dict:
        """Click an element by text or description"""
        try:
            # Try multiple locator strategies
            locators = [
                # Button with exact text
                (AppiumBy.XPATH, f"//android.widget.Button[@text='{target}']"),
                # Button containing text
                (AppiumBy.XPATH, f"//android.widget.Button[contains(@text, '{target}')]"),
                # Any clickable with text
                (AppiumBy.XPATH, f"//*[@text='{target}']"),
                # Any clickable containing text
                (AppiumBy.XPATH, f"//*[contains(@text, '{target}')]"),
                # By accessibility id
                (AppiumBy.ACCESSIBILITY_ID, target),
                # By content description
                (AppiumBy.XPATH, f"//*[@content-desc='{target}']"),
            ]

            element = None
            for by, value in locators:
                try:
                    element = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((by, value))
                    )
                    if element:
                        break
                except:
                    continue

            if element:
                element.click()
                time.sleep(1)  # Wait for UI to respond
                return {
                    'success': True,
                    'message': f'Clicked {target}'
                }
            else:
                return {
                    'success': False,
                    'message': f'Could not find element: {target}'
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'Error clicking {target}: {str(e)}'
            }

    def _input_text(self, field: str, value: str) -> Dict:
        """Input text into a field"""
        try:
            # Try to find input field
            locators = [
                # EditText with hint
                (AppiumBy.XPATH, f"//android.widget.EditText[contains(@hint, '{field}')]"),
                # EditText with text
                (AppiumBy.XPATH, f"//android.widget.EditText[contains(@text, '{field}')]"),
                # Input field by resource-id containing field name
                (AppiumBy.XPATH, f"//android.widget.EditText[contains(@resource-id, '{field}')]"),
                # Any EditText if field is generic
                (AppiumBy.CLASS_NAME, "android.widget.EditText"),
            ]

            element = None
            for by, value_locator in locators:
                try:
                    element = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((by, value_locator))
                    )
                    if element:
                        break
                except:
                    continue

            if element:
                element.clear()
                element.send_keys(value)
                time.sleep(0.5)
                return {
                    'success': True,
                    'message': f'Entered "{value}" in {field}'
                }
            else:
                return {
                    'success': False,
                    'message': f'Could not find input field: {field}'
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'Error entering text in {field}: {str(e)}'
            }

    def _verify_element(self, target: str) -> Dict:
        """Verify an element is present"""
        try:
            locators = [
                (AppiumBy.XPATH, f"//*[contains(@text, '{target}')]"),
                (AppiumBy.XPATH, f"//*[@content-desc='{target}']"),
                (AppiumBy.ACCESSIBILITY_ID, target),
            ]

            for by, value in locators:
                try:
                    element = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((by, value))
                    )
                    if element and element.is_displayed():
                        return {
                            'success': True,
                            'message': f'Verified: {target} is displayed'
                        }
                except:
                    continue

            return {
                'success': False,
                'message': f'Verification failed: {target} not found'
            }

        except Exception as e:
            return {
                'success': False,
                'message': f'Error verifying {target}: {str(e)}'
            }

    def _wait(self, seconds: int) -> Dict:
        """Wait for specified seconds"""
        time.sleep(seconds)
        return {
            'success': True,
            'message': f'Waited {seconds} seconds'
        }

    def _swipe(self, direction: str) -> Dict:
        """Swipe in specified direction"""
        try:
            size = self.driver.get_window_size()
            width = size['width']
            height = size['height']

            # Calculate swipe coordinates
            if direction == 'up':
                start_x, start_y = width // 2, height * 0.8
                end_x, end_y = width // 2, height * 0.2
            elif direction == 'down':
                start_x, start_y = width // 2, height * 0.2
                end_x, end_y = width // 2, height * 0.8
            elif direction == 'left':
                start_x, start_y = width * 0.8, height // 2
                end_x, end_y = width * 0.2, height // 2
            elif direction == 'right':
                start_x, start_y = width * 0.2, height // 2
                end_x, end_y = width * 0.8, height // 2
            else:
                return {'success': False, 'message': 'Invalid swipe direction'}

            self.driver.swipe(start_x, start_y, end_x, end_y, 500)
            time.sleep(0.5)

            return {
                'success': True,
                'message': f'Swiped {direction}'
            }

        except Exception as e:
            return {
                'success': False,
                'message': f'Error swiping: {str(e)}'
            }

    def _press_back(self) -> Dict:
        """Press back button"""
        try:
            self.driver.back()
            time.sleep(0.5)
            return {
                'success': True,
                'message': 'Pressed back button'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Error pressing back: {str(e)}'
            }
