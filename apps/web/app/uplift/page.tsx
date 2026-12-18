import data from "../../../../evals/results/uplift.json";
import "../workspace/work.css";

const fmt = (x: number) => x.toFixed(4);
export default function Lab() {
  return (
    <div className="work">
      <header>
        <div>
          <a href="/">◫ Hypothiq</a>
          <a href="/workspace">Workspace →</a>
        </div>
      </header>
      <main>
        <small>OFFLINE LAB / SYNTHETIC ONLY</small>
        <h1>Who benefits from a promotion?</h1>
        <p>
          Random allocation · {data.train.toLocaleString()} training users ·{" "}
          {data.dev.toLocaleString()} development users ·{" "}
          {data.test.toLocaleString()} held out. Only pre-assignment features
          enter the models.
        </p>
        <section className="card">
          <h2>Policy value on unseen users</h2>
          <p>
            Selected on development data — {data.selected_on_dev}. Each
            conversion is worth one simulated unit, each treatment costs{" "}
            {data.cost}. Treat none {fmt(data.treat_none)} · Treat all{" "}
            {fmt(data.treat_all)}.
          </p>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  {[
                    "Model",
                    "PEHE ↓",
                    "AUUC",
                    "Qini",
                    "Net value",
                    "95% interval",
                  ].map((k) => (
                    <th key={k}>{k}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {Object.entries(data.results).map(([k, r]) => (
                  <tr key={k}>
                    <td>{k}</td>
                    <td>{r.pehe === null ? "—" : fmt(r.pehe)}</td>
                    <td>{fmt(r.auuc)}</td>
                    <td>{fmt(r.qini)}</td>
                    <td>{fmt(r.net_value)}</td>
                    <td>{r.ci95[2].map(fmt).join(" – ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            PEHE measures root mean squared error against synthetic conditional
            effects. The response comparator only predicts purchases. Intervals
            use {data.bootstrap} arm-stratified bootstrap samples with fixed
            fitted models.
          </p>
        </section>
        <section className="card">
          <h2>Incremental conversions by score decile</h2>
          <p>
            Highest ranked group first. Bars show signed inverse-probability
            weighted increments per user. Estimates can be noisy.
          </p>
          {Object.entries(data.results).map(([k, r]) => (
            <details key={k} open={k === data.selected_on_dev}>
              <summary>{k}</summary>
              <table>
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>A / B</th>
                    <th>Increment</th>
                    <th>Magnitude</th>
                  </tr>
                </thead>
                <tbody>
                  {r.deciles.map((d, i) => (
                    <tr key={i}>
                      <td>{i + 1}</td>
                      <td>
                        {d.n_a} / {d.n_b}
                      </td>
                      <td>{fmt(d.increment)}</td>
                      <td>
                        <meter value={Math.abs(d.increment)} max={1} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p>
                AUUC 95% interval {r.ci95[0].map(fmt).join(" to ")} · Qini{" "}
                {r.ci95[1].map(fmt).join(" to ")} · Policy regret{" "}
                {fmt(r.regret)}
              </p>
            </details>
          ))}
        </section>
        <p>
          AUUC integrates cumulative inverse-weighted gain divided by test size
          against population fraction. Qini subtracts the random-ranking area.
          No user targeting or live campaign. Seed {data.seed}.
        </p>
      </main>
    </div>
  );
}
