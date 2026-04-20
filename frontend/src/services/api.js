/**
 * DermSight AI — API Service
 * Handles all communication with the FastAPI backend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/**
 * Analyze skin image and/or symptoms.
 * Sends multipart form data to the backend.
 */
export async function analyzeSkin({ image, symptoms }) {
  const formData = new FormData();

  if (image) {
    formData.append("image", image);
  }

  formData.append("symptoms", symptoms || "");

  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Analysis failed (${res.status})`);
  }

  return res.json();
}

/**
 * Check backend health status.
 */
export async function checkHealth() {
  const res = await fetch(`${API_BASE}/api/health`);
  if (!res.ok) throw new Error("Backend unreachable");
  return res.json();
}
