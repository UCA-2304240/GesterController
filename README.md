# AI-4-Creativity-Project (25/26)

## Info

Student Name: Ivan Yan
Student number: 2304240
Project title: GestureController
Link to project video recording: [showcase.mp4](showcase.mp4)

## Setup instructions:

1. Clone and navigate to the repository on your local machine
2. Grant Permission (mouse and key controling)
   Mac: `setting -> security & privacy -> Accessibility -> Terminal 'check'`
   Windows: `Not Tested`
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running

The GestureController supports several command-line arguments:

```bash
python main.py [OPTIONS]
```

### Available Options:

- `-c, --config PATH`: Specify a custom input configuration file path

  - Default: `input_config.json`
  - Example: `python main.py --config my_custom_config.json`
- `-d, --debug`: Show debug frame with hand pose visualization

  - Default: Debug frame is hidden
  - Example: `python main.py --debug`
- `-h, --help`: Show help message and exit

### Usage Examples:

```bash
# Run with default settings (no debug frame, default config)
python main.py

# Run with debug visualization enabled
python main.py --debug

# Run with custom configuration file
python main.py --config custom_gestures.json

# Run with both custom config and debug frame
python main.py --config custom_gestures.json --debug

# Show help
python main.py --help
```

## Input Configuration

The GestureController supports configurable gesture-to-action mappings through JSON

Create an `input_config.json` file in the project root directory to customize gesture mappings:

```json
{
    "right_4": {
        "action_param": "mouse_control",
        "action_type": "variable",
        "input_type": "toggle",
    },
    "right_2": {
        "action_param": "mouseleft",
        "action_type": "key",
        "input_type": "double_click",
    },
    "left_3": {
        "action_param": "end",
        "action_type": "key",
        "input_type": "toggle"
    },
}
```

### Configuration Parameters

- **Action Name**: Format: `{hand}_{number}`

  - `hand`: "left" or "right"
  - `number`: 0-5 (number of fingers pointing out)
- **action_type**:

  - `"variable"`: Controls a program variable
  - `"key"`: Sends keyboard or mouse input
- **action_param**:

  - For `"variable"`: Variable name (e.g., "mouse_control")
  - For `"key"`: Key combination (e.g., "end", "space", "mouseleft")
  - **"end"**: Terminates the program when triggered

- **input_type**:

  - `"toggle"`: Activates once when gesture is detected
  - `"hold"`: Active while gesture is held
  - `"double_click"`: Performs a double-click action (only supports single mouse key)
