/**
 * DermSight AI — PDF Report Generator
 * Generates a downloadable PDF summary of analysis results.
 * Uses canvas-based rendering (no external dependencies).
 */

export function generateReport(results) {
  // Create a printable HTML document
  const printWindow = window.open("", "_blank");
  if (!printWindow) {
    alert("Please allow popups to download the report.");
    return;
  }

  const conditionsHTML = results.conditions
    .map(
      (c) => `
      <div style="padding: 12px; border: 1px solid #e2e8f0; border-radius: 8px; margin-bottom: 8px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
          <strong>${c.icon} ${c.name}</strong>
          <span style="color: #64748b;">${c.confidence}% match</span>
        </div>
        <p style="color: #64748b; font-size: 13px; margin: 0;">${c.description}</p>
      </div>
    `
    )
    .join("");

  const careHTML = results.careRecommendations
    .map(
      (rec) => `
      <div style="padding: 8px 12px; border-left: 3px solid ${
        rec.type === "do" ? "#10b981" : rec.type === "avoid" ? "#ef4444" : "#f59e0b"
      }; margin-bottom: 6px; background: #f8fafc; border-radius: 0 6px 6px 0;">
        <span style="font-size: 13px; color: #334155;">${rec.text}</span>
      </div>
    `
    )
    .join("");

  const riskColor =
    results.riskLevel === "High" ? "#ef4444" : results.riskLevel === "Medium" ? "#f59e0b" : "#10b981";

  const html = `
    <!DOCTYPE html>
    <html>
    <head>
      <title>DermSight AI Report</title>
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #0f172a; padding: 40px; max-width: 700px; margin: 0 auto; }
        h1 { font-size: 22px; margin-bottom: 4px; }
        h2 { font-size: 16px; margin: 24px 0 12px; color: #334155; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; }
        .meta { color: #94a3b8; font-size: 12px; margin-bottom: 24px; }
        .risk { display: inline-block; padding: 6px 16px; border-radius: 20px; font-weight: 600; font-size: 14px; margin: 12px 0; }
        .disclaimer { background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 12px; font-size: 12px; color: #92400e; margin-top: 24px; }
        .explanation { background: #f8fafc; border-radius: 8px; padding: 14px; font-size: 13px; color: #475569; line-height: 1.7; }
        .footer { margin-top: 32px; padding-top: 16px; border-top: 1px solid #e2e8f0; font-size: 11px; color: #94a3b8; text-align: center; }
        @media print { body { padding: 20px; } }
      </style>
    </head>
    <body>
      <h1>🔬 DermSight AI Report</h1>
      <p class="meta">Generated on ${new Date().toLocaleString()} · AI-Powered Skin Health Analysis</p>

      <h2>Risk Assessment</h2>
      <div class="risk" style="background: ${riskColor}22; color: ${riskColor};">
        ${results.riskLevel} Risk · ${results.riskScore}%
      </div>
      <p style="font-size: 13px; color: #64748b; margin-top: 8px;">${results.riskSummary}</p>

      <h2>Possible Conditions</h2>
      ${conditionsHTML}

      <h2>AI Explanation</h2>
      <div class="explanation">${results.explanation}</div>

      <h2>Care Recommendations</h2>
      ${careHTML}

      <h2>When to See a Doctor</h2>
      <p style="font-size: 13px; color: #475569; line-height: 1.7;">${results.whenToSeeDoctor}</p>

      <div class="disclaimer">
        ⚠️ <strong>Disclaimer:</strong> ${results.disclaimer}
      </div>

      <div class="footer">
        DermSight AI · Not a medical diagnosis tool · Always consult a healthcare professional
      </div>

      <script>window.onload = function() { window.print(); }</script>
    </body>
    </html>
  `;

  printWindow.document.write(html);
  printWindow.document.close();
}
