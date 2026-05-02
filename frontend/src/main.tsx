import React, { useCallback, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { Camera, Circle, Database, Pause, Play, RefreshCw } from "lucide-react";
import "./styles.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL ?? "ws://localhost:8000";

type Roi = {
  id: number;
  frame_id: string;
  timestamp_ms: number;
  x: number;
  y: number;
  width: number;
  height: number;
  confidence: number;
  detector: string;
  created_at: string;
};

type StreamFrame = {
  frame_id: string;
  timestamp_ms: number;
  image: string;
  roi: Roi | null;
};

function App() {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const ingestRef = useRef<WebSocket | null>(null);
  const streamRef = useRef<WebSocket | null>(null);
  const timerRef = useRef<number | null>(null);
  const [running, setRunning] = useState(false);
  const [status, setStatus] = useState("idle");
  const [latestFrame, setLatestFrame] = useState<StreamFrame | null>(null);
  const [rois, setRois] = useState<Roi[]>([]);

  const fetchRois = useCallback(async () => {
    const response = await fetch(`${API_BASE_URL}/api/rois?limit=20`);
    if (response.ok) {
      setRois(await response.json());
    }
  }, []);

  const stop = useCallback(() => {
    setRunning(false);
    if (timerRef.current) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
    ingestRef.current?.close();
    streamRef.current?.close();
    ingestRef.current = null;
    streamRef.current = null;
    videoRef.current?.srcObject &&
      (videoRef.current.srcObject as MediaStream).getTracks().forEach((track) => track.stop());
    setStatus("stopped");
  }, []);

  const start = useCallback(async () => {
    setStatus("starting");
    const media = await navigator.mediaDevices.getUserMedia({
      video: { width: 640, height: 480, facingMode: "user" },
      audio: false,
    });

    if (videoRef.current) {
      videoRef.current.srcObject = media;
      await videoRef.current.play();
    }

    const ingest = new WebSocket(`${WS_BASE_URL}/ws/ingest`);
    const stream = new WebSocket(`${WS_BASE_URL}/ws/stream`);
    ingestRef.current = ingest;
    streamRef.current = stream;

    ingest.onopen = () => {
      setRunning(true);
      setStatus("live");
      timerRef.current = window.setInterval(() => {
        const video = videoRef.current;
        const canvas = canvasRef.current;
        if (!video || !canvas || ingest.readyState !== WebSocket.OPEN) return;

        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        const context = canvas.getContext("2d");
        if (!context) return;

        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        const timestamp = Date.now();
        ingest.send(
          JSON.stringify({
            frame_id: String(timestamp),
            timestamp_ms: timestamp,
            image: canvas.toDataURL("image/jpeg", 0.72),
          }),
        );
      }, 180);
    };

    ingest.onerror = () => setStatus("ingest error");
    stream.onerror = () => setStatus("stream error");
    stream.onmessage = (event) => setLatestFrame(JSON.parse(event.data));
  }, []);

  useEffect(() => {
    fetchRois();
    const id = window.setInterval(fetchRois, 2000);
    return () => window.clearInterval(id);
  }, [fetchRois]);

  useEffect(() => stop, [stop]);

  return (
    <main className="app-shell">
      <section className="topbar">
        <div>
          <h1>Face ROI Stream</h1>
          <p>Live annotated feed and persisted region data</p>
        </div>
        <div className="actions">
          <span className={`status ${running ? "live" : ""}`}>
            <Circle size={12} fill="currentColor" />
            {status}
          </span>
          <button onClick={running ? stop : start} aria-label={running ? "Pause stream" : "Start stream"}>
            {running ? <Pause size={18} /> : <Play size={18} />}
            {running ? "Stop" : "Start"}
          </button>
          <button onClick={fetchRois} aria-label="Refresh ROI data">
            <RefreshCw size={18} />
          </button>
        </div>
      </section>

      <section className="workspace">
        <div className="feed-panel">
          <div className="panel-title">
            <Camera size={18} />
            Annotated Stream
          </div>
          {latestFrame ? (
            <img src={latestFrame.image} alt="Annotated video frame" />
          ) : (
            <div className="empty-state">Start the camera to stream annotated frames.</div>
          )}
        </div>

        <aside className="roi-panel">
          <div className="panel-title">
            <Database size={18} />
            ROI Data
          </div>
          <div className="latest">
            <span>Latest</span>
            {latestFrame?.roi ? (
              <strong>
                x {latestFrame.roi.x}, y {latestFrame.roi.y}, {latestFrame.roi.width} x {latestFrame.roi.height}
              </strong>
            ) : (
              <strong>No face detected</strong>
            )}
          </div>
          <div className="roi-list">
            {rois.map((roi) => (
              <article key={roi.id} className="roi-row">
                <div>
                  <strong>Frame {roi.frame_id.slice(-6)}</strong>
                  <span>{new Date(roi.created_at).toLocaleTimeString()}</span>
                </div>
                <code>
                  ({roi.x}, {roi.y}) {roi.width}x{roi.height}
                </code>
                <span>{Math.round(roi.confidence * 100)}%</span>
              </article>
            ))}
          </div>
        </aside>
      </section>

      <video ref={videoRef} muted playsInline className="hidden-video" />
      <canvas ref={canvasRef} className="hidden-video" />
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);

