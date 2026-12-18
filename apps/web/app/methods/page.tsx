import calibration from "../../../../evals/results/calibration.json";
import "../workspace/work.css";
export default function Methods() {
  return (
    <div className="work">
      <header>
        <div>
          <a href="/">◫ Hypothiq</a>
          <a href="/workspace">Workspace →</a>
        </div>
      </header>
      <main>
        <small>METHOD NOTES · {calibration.method}</small>
        <h1>How to read a result</h1>
        <section className="card">
          <h2>Start with validity</h2>
          <p>
            Every eligible assigned user stays in their original arm. Missing
            outcomes, assignment conflicts and unexplained allocation
            differences require investigation. A sample ratio p-value below
            0.001 blocks inference. A passing check cannot establish that
            assignment was randomized.
          </p>
          <h3>Plan before looking</h3>
          <p>
            Binary planning uses a pooled-null normal approximation. Continuous
            planning uses an equal-SD t model. The minimum detectable effect
            sets the sample size. The practical threshold sets the decision
            standard. Wait for both arm targets, minimum enrollment and full
            follow-up. Repeated looks invalidate fixed-horizon error guarantees.
          </p>
          <h3>Read the interval</h3>
          <p>
            Effects are B minus A. A change from 10% to 11% is one percentage
            point or 10% relative lift. Binary tests use pooled z or two-sided
            Fisher when an expected cell is below ten, with a Newcombe interval.
            Test and interval can disagree near a boundary. Continuous outcomes
            use Welch’s t interval. Skew and small samples limit precision.
          </p>
          <h3>Separate safety from benefit</h3>
          <p>
            A lower confidence bound above the practical threshold in the
            beneficial direction is required. The error guardrail also needs a
            one-sided signed lower bound above the negative margin. A
            nonsignificant difference cannot establish safety. Human review is
            always required.
          </p>
        </section>
        <section className="card">
          <h2>Synthetic calibration</h2>
          <p>
            {calibration.replications.toLocaleString()} independent trials per
            scenario · seed {calibration.seed} · nominal 95% intervals
          </p>
          <table>
            <thead>
              <tr>
                <th>Share B</th>
                <th>Truth</th>
                <th>Rejection</th>
                <th>Coverage</th>
              </tr>
            </thead>
            <tbody>
              {calibration.scenarios.map((r, i) => (
                <tr key={i}>
                  <td>{r.share_b * 100}%</td>
                  <td>{(r.delta * 100).toFixed(1)} pp</td>
                  <td>{(r.rejection * 100).toFixed(2)}%</td>
                  <td>{(r.coverage * 100).toFixed(2)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p>
            Rejection measures false positives in zero-effect rows and power in
            the others. Results apply only to the simulated designs.
          </p>
        </section>
      </main>
    </div>
  );
}
