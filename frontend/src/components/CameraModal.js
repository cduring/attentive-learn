import React, { useState, useEffect, useRef } from "react";
import "./CameraModal.css";

const CameraModal = ({ isOpen, onClose, quizStatus }) => {
  const [attentionData, setAttentionData] = useState({
    eyes_detected: false,
    confidence: 0.0,
    attention_score: 100.0,
  });
  const [isTracking, setIsTracking] = useState(false);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const videoRef = useRef(null);
  const attentionIntervalRef = useRef(null);

  useEffect(() => {
    if (isOpen && quizStatus === "active") {
      startTracking();
    } else if (quizStatus === "finished") {
      stopTracking();
    }

    return () => {
      if (attentionIntervalRef.current) {
        clearInterval(attentionIntervalRef.current);
      }
    };
  }, [isOpen, quizStatus]);

  const startTracking = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:6000/api/start-tracking", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      });

      const data = await response.json();

      if (response.ok) {
        setIsTracking(true);
        startAttentionMonitoring();
        console.log("Eye tracking started successfully");
      } else {
        setError(data.message || "Failed to start tracking");
        console.error("Failed to start tracking:", data.message);
      }
    } catch (error) {
      setError("Network error: Could not connect to eye tracking service");
      console.error("Failed to start tracking:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const stopTracking = async () => {
    try {
      const response = await fetch("http://localhost:6000/api/stop-tracking", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      });

      if (response.ok) {
        setIsTracking(false);
        if (attentionIntervalRef.current) {
          clearInterval(attentionIntervalRef.current);
        }
        console.log("Eye tracking stopped successfully");
      } else {
        const data = await response.json();
        console.error("Failed to stop tracking:", data.message);
      }
    } catch (error) {
      console.error("Failed to stop tracking:", error);
    }
  };

  const startAttentionMonitoring = () => {
    attentionIntervalRef.current = setInterval(async () => {
      try {
        const response = await fetch(
          "http://localhost:6000/api/attention-data"
        );
        if (response.ok) {
          const data = await response.json();
          setAttentionData(data);
        }
      } catch (error) {
        console.error("Failed to fetch attention data:", error);
      }
    }, 100); // Update every 100ms
  };

  const getAttentionColor = (score) => {
    if (score >= 80) return "positive";
    if (score >= 60) return "warning";
    return "negative";
  };

  const getStatusText = () => {
    if (attentionData.eyes_detected) {
      return "Eyes Detected";
    }
    return "Eyes Off Screen";
  };

  if (!isOpen) return null;

  return (
    <div className="camera-modal-overlay">
      <div className="camera-modal">
        <div className="camera-modal-header">
          <h3>📹 Attention Monitor</h3>
          <button className="close-button" onClick={onClose}>
            ×
          </button>
        </div>

        <div className="camera-content">
          <div className="video-container">
            {isTracking ? (
              <img
                ref={videoRef}
                src="http://localhost:6000/video-feed"
                alt="Camera feed"
                className="camera-feed"
                onError={(e) => {
                  console.error("Video feed error:", e);
                  setError("Failed to load camera feed");
                }}
              />
            ) : (
              <div className="camera-placeholder">
                <div className="placeholder-icon">📷</div>
                <p>Camera feed will appear here when tracking starts</p>
              </div>
            )}
          </div>

          <div className="attention-metrics">
            <h4>Real-time Metrics</h4>

            <div className="metric">
              <span className="label">Status:</span>
              <span
                className={`value ${
                  attentionData.eyes_detected ? "positive" : "negative"
                }`}
              >
                {getStatusText()}
              </span>
            </div>

            <div className="metric">
              <span className="label">Confidence:</span>
              <span className="value neutral">
                {attentionData.confidence.toFixed(2)}
              </span>
            </div>

            <div className="metric">
              <span className="label">Attention Score:</span>
              <span
                className={`value ${getAttentionColor(
                  attentionData.attention_score
                )}`}
              >
                {attentionData.attention_score.toFixed(1)}%
              </span>
            </div>

            <div className="metric">
              <span className="label">Tracking:</span>
              <span className={`value ${isTracking ? "positive" : "neutral"}`}>
                {isTracking ? "Active" : "Inactive"}
              </span>
            </div>

            {error && (
              <div className="error-message">
                <span className="error-icon">⚠️</span>
                {error}
              </div>
            )}
          </div>
        </div>

        <div className="camera-modal-footer">
          <button
            className={`tracking-button ${isTracking ? "stop" : "start"}`}
            onClick={isTracking ? stopTracking : startTracking}
            disabled={isLoading}
          >
            {isLoading
              ? "Starting..."
              : isTracking
              ? "Stop Tracking"
              : "Start Tracking"}
          </button>

          <div className="tracking-info">
            <small>
              {isTracking
                ? "Eye tracking is active. Keep your eyes visible to the camera."
                : 'Click "Start Tracking" to begin monitoring your attention.'}
            </small>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CameraModal;
