from flask import Flask, Response, jsonify, request
from flask_cors import CORS
import cv2
import threading
import time
import json
from enhanced_eye_monitor import EnhancedEyeMovementMonitor

app = Flask(__name__)
CORS(app)

# Global variables for eye tracking
eye_monitor = None
is_monitoring = False
current_attention_data = {
    'eyes_detected': False,
    'confidence': 0.0,
    'off_screen_duration': 0.0,
    'attention_score': 100.0
}

def start_eye_tracking():
    global eye_monitor, is_monitoring
    if not is_monitoring:
        try:
            eye_monitor = EnhancedEyeMovementMonitor()
            if eye_monitor.start_webcam():
                eye_monitor.start_monitoring()
                is_monitoring = True
                return True
            else:
                return False
        except Exception as e:
            print(f"Error starting eye tracking: {e}")
            return False
    return True

@app.route('/api/start-tracking', methods=['POST'])
def start_tracking():
    success = start_eye_tracking()
    if success:
        return jsonify({'status': 'started', 'message': 'Eye tracking started successfully'})
    else:
        return jsonify({'status': 'error', 'message': 'Failed to start eye tracking'}), 500

@app.route('/api/stop-tracking', methods=['POST'])
def stop_tracking():
    global eye_monitor, is_monitoring
    if eye_monitor and is_monitoring:
        try:
            eye_monitor.stop_monitoring()
            is_monitoring = False
            return jsonify({'status': 'stopped', 'message': 'Eye tracking stopped successfully'})
        except Exception as e:
            return jsonify({'status': 'error', 'message': f'Error stopping tracking: {str(e)}'}), 500
    return jsonify({'status': 'stopped', 'message': 'No active tracking to stop'})

@app.route('/api/attention-data')
def get_attention_data():
    return jsonify(current_attention_data)

@app.route('/api/status')
def get_status():
    return jsonify({
        'is_monitoring': is_monitoring,
        'webcam_available': eye_monitor is not None and eye_monitor.cap is not None
    })

def video_feed():
    """Generate video frames for streaming"""
    global eye_monitor, current_attention_data
    while is_monitoring:
        if eye_monitor and eye_monitor.cap and eye_monitor.cap.isOpened():
            ret, frame = eye_monitor.cap.read()
            if ret:
                try:
                    # Process frame and update attention data
                    eyes_detected, landmarks, confidence = eye_monitor.eye_detector.detect_eyes(frame)
                    
                    # Calculate attention score based on eye detection
                    attention_score = 100.0
                    if not eyes_detected:
                        # Decrease score when eyes are not detected
                        attention_score = max(0, 100 - (current_attention_data.get('off_screen_duration', 0) * 10))
                    
                    # Update global attention data
                    current_attention_data.update({
                        'eyes_detected': eyes_detected,
                        'confidence': float(confidence) if confidence is not None else 0.0,
                        'attention_score': attention_score
                    })
                    
                    # Draw eye regions if detected
                    if eyes_detected and landmarks:
                        frame = eye_monitor.eye_detector.draw_eye_regions(frame, landmarks)
                    
                    # Encode frame for streaming
                    ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                    if ret:
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                except Exception as e:
                    print(f"Error processing frame: {e}")
                    continue
        
        time.sleep(0.033)  # ~30 FPS

@app.route('/video-feed')
def video_feed_route():
    return Response(video_feed(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/health')
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': time.time()})

if __name__ == '__main__':
    print("Starting Eye Tracking API Server...")
    print("Server will be available at: http://localhost:6000")
    print("API endpoints:")
    print("  - POST /api/start-tracking")
    print("  - POST /api/stop-tracking")
    print("  - GET  /api/attention-data")
    print("  - GET  /api/status")
    print("  - GET  /video-feed")
    print("  - GET  /api/health")
    
    app.run(debug=False, host='0.0.0.0', port=6000)
