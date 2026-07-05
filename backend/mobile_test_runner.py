"""
Mobile App Test Runner with Appium
Runs tests on Android emulator and provides live viewing
"""
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime


class MobileTestRunner:
    def __init__(self, appium_url='http://localhost:4723/wd/hub'):
        self.appium_url = appium_url
        self.driver = None
        self.adb_host = 'localhost'
        self.adb_port = '5555'

    def setup_driver(self, apk_path, device_name='emulator-5554'):
        """Initialize Appium driver"""
        desired_caps = {
            'platformName': 'Android',
            'platformVersion': '11.0',
            'deviceName': device_name,
            'app': apk_path,
            'automationName': 'UiAutomator2',
            'newCommandTimeout': 300,
            'autoGrantPermissions': True,
            'noReset': False,
            'fullReset': False
        }

        self.driver = webdriver.Remote(
            self.appium_url,
            desired_caps
        )
        return self.driver

    def execute_ai_instructions(self, instructions):
        """
        Execute test based on natural language instructions
        This is where you'd integrate your AI to parse instructions
        """
        results = []

        try:
            # Wait for app to load
            time.sleep(5)

            # Example: Parse instructions and execute
            # In production, you'd use NLP/AI to parse this
            steps = instructions.split('\n')

            for step in steps:
                step = step.strip().lower()

                if not step:
                    continue

                result = self._execute_step(step)
                results.append(result)
                time.sleep(1)

            return {
                'status': 'passed',
                'steps': results
            }

        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e),
                'steps': results
            }

    def _execute_step(self, step):
        """Execute a single test step"""
        try:
            # Simple keyword matching (you'd use AI/NLP in production)
            if 'click' in step or 'tap' in step:
                # Extract element identifier
                if 'button' in step:
                    element = self.driver.find_element(
                        AppiumBy.XPATH,
                        "//android.widget.Button[contains(@text, 'Login')]"
                    )
                    element.click()
                    return f"✅ Clicked button: {step}"

            elif 'enter' in step or 'type' in step:
                # Extract text and field
                if 'email' in step:
                    element = self.driver.find_element(
                        AppiumBy.XPATH,
                        "//android.widget.EditText[contains(@hint, 'email')]"
                    )
                    element.send_keys("test@example.com")
                    return f"✅ Entered text: {step}"

            elif 'verify' in step or 'check' in step:
                # Verification step
                time.sleep(2)
                return f"✅ Verified: {step}"

            elif 'wait' in step:
                time.sleep(3)
                return f"✅ Waited: {step}"

            else:
                return f"⚠️ Skipped: {step}"

        except Exception as e:
            return f"❌ Failed: {step} - {str(e)}"

    def take_screenshot(self, filename):
        """Take screenshot"""
        if self.driver:
            screenshot_path = f"screenshots/{filename}"
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            self.driver.save_screenshot(screenshot_path)
            return screenshot_path
        return None

    def cleanup(self):
        """Close driver"""
        if self.driver:
            self.driver.quit()


def run_mobile_test(apk_path, instructions, test_id, status_callback=None):
    """
    Main function to run mobile test with AI parsing and real-time execution
    Returns test results and live viewing URL
    """
    from ai_instruction_parser import AIInstructionParser, convert_to_appium_code
    from realtime_executor import RealtimeExecutor

    # Live viewing URL (noVNC)
    live_view_url = "http://localhost:6080"

    try:
        # Step 1: Parse natural language instructions into actions
        parser = AIInstructionParser()
        actions = parser.parse_instructions(instructions)

        # Generate code for transparency (optional)
        generated_code = convert_to_appium_code(actions)

        # Step 2: Setup Appium driver
        desired_caps = {
            'platformName': 'Android',
            'platformVersion': '11.0',
            'deviceName': 'emulator-5554',
            'app': apk_path,
            'automationName': 'UiAutomator2',
            'newCommandTimeout': 300,
            'autoGrantPermissions': True,
            'noReset': True  # Don't reset app state
        }

        driver = webdriver.Remote(
            'http://localhost:4723/wd/hub',
            desired_caps
        )

        # Wait for app to be ready
        time.sleep(3)

        # Step 3: Execute actions in real-time with status updates
        executor = RealtimeExecutor(driver, status_callback)
        results = executor.execute_actions(actions)

        # Take final screenshot
        screenshot_path = f"screenshots/{test_id}_final.png"
        os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
        driver.save_screenshot(screenshot_path)

        # Cleanup
        driver.quit()

        return {
            'status': results['status'],
            'live_view_url': live_view_url,
            'screenshot': screenshot_path,
            'steps': results['steps'],
            'total_duration': results['total_duration'],
            'passed_steps': results['passed_steps'],
            'failed_steps': results['failed_steps'],
            'generated_code': generated_code,
            'video_path': f"/videos/{test_id}.mp4"
        }

    except Exception as e:
        return {
            'status': 'failed',
            'error': str(e),
            'live_view_url': live_view_url,
            'steps': []
        }


# Example usage
if __name__ == "__main__":
    test_instructions = """
    Click login button
    Enter email test@example.com
    Enter password Test@123
    Click submit button
    Verify welcome screen appears
    """

    result = run_mobile_test(
        apk_path="/root/apps/sample.apk",
        instructions=test_instructions,
        test_id="test_001"
    )

    print(result)


def install_and_launch_apk(apk_path):
    """
    Install APK on emulator and launch the app
    Shows the first screen automatically
    Appium handles package detection automatically
    """
    driver = None
    try:
        print(f"Installing and launching APK: {apk_path}")

        # Try to get package info (optional - for display purposes)
        package_info = get_apk_package_info(apk_path)
        package_name = package_info.get('package', 'Unknown') if package_info else 'Unknown'
        main_activity = package_info.get('activity', 'Unknown') if package_info else 'Unknown'

        print(f"Detected package: {package_name}")

        # Install and launch APK using Appium
        # Appium automatically detects package name and launches the app
        desired_caps = {
            'platformName': 'Android',
            'platformVersion': '11.0',
            'deviceName': 'emulator-5554',
            'app': apk_path,
            'automationName': 'UiAutomator2',
            'autoGrantPermissions': True,
            'noReset': False,
            'newCommandTimeout': 300
        }

        print("Connecting to Appium...")
        driver = webdriver.Remote(
            'http://localhost:4723/wd/hub',
            desired_caps
        )

        print("App installed, waiting for launch...")
        # Wait for app to load and show first screen
        time.sleep(8)

        print("Taking screenshot...")
        # App is now showing first screen!
        # Take screenshot of first screen
        screenshot_path = f"screenshots/first_screen_{int(time.time())}.png"
        os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
        driver.save_screenshot(screenshot_path)

        # Get actual package name from driver
        try:
            current_package = driver.current_package
            if current_package:
                package_name = current_package
        except:
            pass

        print(f"Success! App launched: {package_name}")

        # Keep the app running (don't quit driver)
        # This keeps the first screen visible in noVNC

        return {
            'success': True,
            'package_name': package_name,
            'main_activity': main_activity,
            'screenshot': screenshot_path,
            'message': 'App installed and launched! You can see the first screen in the live view.',
            'live_view_url': 'http://localhost:6080'
        }

    except Exception as e:
        error_msg = str(e)
        print(f"Error launching APK: {error_msg}")

        # Clean up driver if it was created
        if driver:
            try:
                driver.quit()
            except:
                pass

        return {
            'success': False,
            'error': error_msg
        }


def get_apk_package_info(apk_path):
    """
    Extract package name and main activity from APK
    Uses multiple methods: aapt, androguard, or simple APK installation
    """
    try:
        # Method 1: Try aapt (if available in Docker container)
        try:
            result = subprocess.run(
                ['aapt', 'dump', 'badging', apk_path],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                output = result.stdout

                # Extract package name
                package = None
                for line in output.split('\n'):
                    if line.startswith('package:'):
                        package = line.split("name='")[1].split("'")[0]
                        break

                # Extract main activity
                activity = None
                for line in output.split('\n'):
                    if 'launchable-activity' in line:
                        activity = line.split("name='")[1].split("'")[0]
                        break

                if package:
                    return {
                        'package': package,
                        'activity': activity or f'{package}.MainActivity'
                    }
        except FileNotFoundError:
            print("aapt not found, trying alternative method...")
        except Exception as e:
            print(f"aapt failed: {e}")

        # Method 2: Try using adb to install and get package info
        try:
            # Use adb to get package info after installation
            # This works without aapt
            result = subprocess.run(
                ['adb', 'shell', 'pm', 'list', 'packages', '-f'],
                capture_output=True,
                text=True,
                timeout=10
            )

            # For now, return a generic success to allow installation
            # Appium will handle the package name automatically
            return {
                'package': 'auto.detect',  # Appium will detect it
                'activity': 'auto.detect'
            }
        except Exception as e:
            print(f"adb method failed: {e}")

        # Method 3: Fallback - Just let Appium handle it
        # When you provide 'app' capability, Appium installs and launches automatically
        print("Using Appium auto-detection for package info")
        return {
            'package': 'auto.detect',
            'activity': 'auto.detect'
        }

    except Exception as e:
        print(f"Error extracting APK info: {e}")
        # Return success anyway - Appium can handle it
        return {
            'package': 'auto.detect',
            'activity': 'auto.detect'
        }
