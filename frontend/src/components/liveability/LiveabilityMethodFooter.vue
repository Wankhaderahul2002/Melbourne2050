<template>
  <footer class="method-footer">
    <div class="method-header">
      <div>
        <p class="method-eyebrow">
          HOW LIVEABILITY IS CALCULATED
        </p>

        <h2>Understanding your results</h2>
      </div>

      <p class="method-intro">
        Liveability scores combine Population, Housing and Climate conditions with the importance you assign to each factor.
      </p>
    </div>

    <div class="method-table-wrapper">
      <table class="method-table">
        <tbody>
          <tr>
            <th>Factor scores</th>

            <td>
              Each SA2 receives Population, Housing and Climate scores on a 0–100 scale.
            </td>
          </tr>

          <tr>
            <th>Your requirements</th>

            <td>
              The sliders control how strongly each factor contributes to your personal liveability result.
            </td>
          </tr>

          <tr>
            <th>Liveability score</th>

            <td>
              The three factor scores are combined using your selected importance levels to produce an overall score out of 100.
            </td>
          </tr>

          <tr>
            <th>No data</th>

            <td>
              If one or more required factor scores are unavailable for an area, no liveability score is calculated and the area is shown in light grey.
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="score-scale">
      <span class="scale-label">
        Score guide
      </span>

      <div class="scale-items">
        <span class="scale-item">
          <i class="scale-dot low"></i>
          0–39 Low
        </span>

        <span class="scale-item">
          <i class="scale-dot medium"></i>
          40–64 Medium
        </span>

        <span class="scale-item">
          <i class="scale-dot high"></i>
          65–84 High
        </span>

        <span class="scale-item">
          <i class="scale-dot recommended"></i>
          85–100 Recommended
        </span>

        <span class="scale-item">
          <i class="scale-dot no-data"></i>
          No data
        </span>
      </div>
    </div>

    <p class="method-note">
      Results are intended to support comparison between areas and should be interpreted alongside the underlying data and your individual priorities.
    </p>
  </footer>
</template>

<style scoped>
.method-footer {
  width: 100%;
  margin: 20px 0 0;
  padding: 24px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);

  background: var(--color-surface);
}

.method-header {
  display: grid;
  grid-template-columns: minmax(220px, 0.8fr) minmax(280px, 1.2fr);
  gap: 36px;

  margin-bottom: 22px;
}

.method-eyebrow {
  margin: 0 0 6px;

  color: var(--color-primary);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.method-header h2 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 22px;
  line-height: 1.2;
}

.method-intro {
  margin: 0;

  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.6;
}

.method-table-wrapper {
  overflow-x: auto;
}

.method-table {
  width: 100%;

  border-collapse: collapse;

  font-size: 11px;
}

.method-table th,
.method-table td {
  padding: 11px 0;

  border-bottom: 1px solid var(--color-border);

  text-align: left;
  vertical-align: top;
}

.method-table th {
  width: 180px;
  padding-right: 24px;

  color: var(--color-text);
  font-weight: 700;
}

.method-table td {
  color: var(--color-text-secondary);
  line-height: 1.55;
}

.score-scale {
  display: flex;
  align-items: flex-start;
  gap: 24px;

  margin-top: 18px;
}

.scale-label {
  flex-shrink: 0;

  color: var(--color-text);
  font-size: 10px;
  font-weight: 700;
}

.scale-items {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 18px;
}

.scale-item {
  display: flex;
  align-items: center;
  gap: 6px;

  color: var(--color-text-secondary);
  font-size: 10px;
}

.scale-dot {
  width: 8px;
  height: 8px;

  border-radius: 2px;
}

.low {
  background: #b84a4a;
}

.medium {
  background: #d99a2b;
}

.high {
  background: #2f8f7b;
}

.recommended {
  background: #8b5cf6;
}

.no-data {
  background: #d9e1e8;
}

.method-note {
  margin: 18px 0 0;

  color: var(--color-muted);
  font-size: 11px;
  line-height: 1.5;
}

@media (max-width: 700px) {
  .method-footer {
    width: 100%;
    padding: 20px;
  }

  .method-header {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .method-table th {
    width: 130px;
  }

  .score-scale {
    flex-direction: column;
    gap: 10px;
  }
}
</style>
