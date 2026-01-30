# AI-4-Creativity-Project (25/26)


# Info
Student Name: Ivan Yan
Student number: 2304240
Project title: GestureController
Link to project video recording: ##############

# Setup instructions:


1. Clone and navigate to the repository on your local machine
2. Grant Permissions
Mac: `setting -> security & privacy -> Accessibility -> Terminal 'check'`
3. Install the required dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4. Run the application
    ```bash
    python main.py
    ```

# Input Configuration

The GestureController supports configurable gesture-to-action mappings through JSON

Create an `input_config.json` file in the project root directory to customize gesture mappings:

```json
{
    "left_gesture_1": {
        "action_param": "mouse_control",
        "action_type": "variable",
        "input_type": "hold"
    },
    "right_gesture_3": {
        "action_param": "ctrl+c",
        "action_type": "key", 
        "input_type": "toggle"
    }
}
```

## Configuration Parameters

- **Action Name**: Format: `{hand}_{number}`
  - `hand`: "left" or "right"
  - `number`: 0-5 (gesture index)

- **action_type**: 
  - `"variable"`: Controls a program variable
  - `"key"`: Sends keyboard input

- **action_param**:
  - For `"variable"`: Variable name (e.g., "mouse_control")
  - For `"key"`: Key combination (e.g., "ctrl+c", "space", "enter")

- **input_type**:
  - `"toggle"`: Activates once when gesture is detected
  - `"hold"`: Active while gesture is held