import React, { useState } from "react";
import CameraModalV2 from "./CameraModalV2";
import "./CameraDemo.css";

const CameraDemo = () => {
  const [showCamera, setShowCamera] = useState(false);

  return (
    <div className="camera-demo">
      <div className="demo-header">
        <h1>📹 Camera Demo</h1>
      </div>

      <div className="demo-content">
        <div className="demo-card">
          <h3>🎯 What This Tests</h3>
          <ul>
            <li>✅ Camera permissions and access</li>
            <li>✅ Front camera detection</li>
            <li>✅ Video stream handling</li>
            <li>✅ Error handling for common camera issues</li>
            <li>✅ Responsive design on different screen sizes</li>
          </ul>
        </div>

        <div className="demo-card">
          <h3>🚀 How to Use</h3>
          <ol>
            <li>Click the "Open Camera" button below</li>
            <li>Allow camera permissions when prompted</li>
            <li>Your camera feed should appear in the modal</li>
            <li>Test the start/stop camera controls</li>
            <li>Close the modal to stop the camera</li>
          </ol>
        </div>

        <div className="demo-card">
          <h3>🔧 Troubleshooting</h3>
          <ul>
            <li>
              <strong>Camera not working?</strong> Check browser permissions
            </li>
            <li>
              <strong>Permission denied?</strong> Click the camera icon in your
              browser's address bar
            </li>
            <li>
              <strong>No camera found?</strong> Ensure your device has a camera
            </li>
            <li>
              <strong>Camera in use?</strong> Close other applications using the
              camera
            </li>
          </ul>
        </div>
      </div>

      <div className="demo-actions">
        <button
          className="demo-camera-button"
          onClick={() => setShowCamera(true)}
        >
          📹 Open Camera
        </button>

        <div className="demo-info">
          <p>This will open your camera in a modal window</p>
          <small>
            No data is sent anywhere - everything runs locally in your browser
          </small>
        </div>
      </div>

      <CameraModalV2 isOpen={showCamera} onClose={() => setShowCamera(false)} />
    </div>
  );
};

export default CameraDemo;
