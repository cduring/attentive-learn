# Eye Movement Monitor

A real-time eye movement monitoring application that uses OpenCV and Supervision to track when a person's eyes go off-screen during webcam monitoring.

## Features

- Real-time eye detection from webcam feed
- Enhanced detection accuracy using Supervision from Roboflow
- Tracks when eyes go off-screen (person looks away or leaves frame)
- Logs off-screen events with timestamps and durations
- Simple UI for starting/stopping monitoring and displaying status
- Local data storage in CSV format

## Requirements

- Python 3.8+
- Webcam
- Good lighting conditions for optimal eye detection

## Installation

1. Clone or download this repository
2. Navigate to the project directory:

   ```bash
   cd cv-practice
   ```

3. Create a virtual environment (recommended):

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the application:

   ```bash
   python eye_monitor.py
   ```

2. The application will open your webcam feed and display the monitoring interface

3. Click "Start Monitoring" to begin tracking eye movements

4. The status will show:

   - "Eyes detected" when eyes are visible
   - "Eyes off-screen" when eyes are not detected
   - Elapsed time since eyes went off-screen

5. Click "Stop Monitoring" to stop tracking

6. All off-screen events are automatically logged to `eye_tracking_data.csv`

## Controls

- **Start Monitoring**: Begin eye movement tracking
- **Stop Monitoring**: Stop tracking and close the application
- **Q key**: Quick exit from the application

## Output Format

The application generates a CSV file (`eye_tracking_data.csv`) with the following columns:

- `timestamp`: When the event occurred
- `event_type`: "eyes_off_screen" or "eyes_on_screen"
- `duration_seconds`: How long the event lasted (for off-screen events)
- `confidence`: Detection confidence score

## Troubleshooting

- **Poor detection**: Ensure good lighting and face the camera directly
- **Webcam not working**: Check if your webcam is accessible by other applications
- **Performance issues**: Close other applications using the webcam

## Dependencies

- OpenCV (cv2) - Computer vision library
- Supervision - Enhanced object detection
- NumPy - Numerical computing
- Pandas - Data manipulation and CSV handling
- MediaPipe - Face and eye detection

## Project Structure

```
cv-practice/
├── eye_monitor.py          # Main application
├── eye_detector.py         # Eye detection logic
├── data_logger.py          # Data logging functionality
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── eye_tracking_data.csv   # Generated tracking data (after first run)
```

## Customization

You can modify the detection parameters in `eye_detector.py`:

- `EYE_DETECTION_CONFIDENCE`: Minimum confidence threshold for eye detection
- `OFF_SCREEN_THRESHOLD`: How many consecutive frames without eyes before considering "off-screen"

## License

This project is open source and available under the MIT License.
