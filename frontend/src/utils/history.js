/**
 * DermSight AI — Session History
 * Stores analysis results in sessionStorage during the browser session.
 */

const HISTORY_KEY = "dermsight-history";

export function saveToHistory(result) {
  try {
    const history = getHistory();
    history.unshift({
      id: Date.now(),
      timestamp: new Date().toISOString(),
      riskLevel: result.riskLevel,
      riskScore: result.riskScore,
      topCondition: result.conditions?.[0]?.name || "Unknown",
      analysisMode: result.analysisMode,
    });
    // Keep only last 10
    sessionStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, 10)));
  } catch (e) {
    console.warn("Failed to save history:", e);
  }
}

export function getHistory() {
  try {
    const raw = sessionStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function clearHistory() {
  sessionStorage.removeItem(HISTORY_KEY);
}
