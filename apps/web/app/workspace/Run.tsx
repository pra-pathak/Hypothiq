"use client";
import { useEffect, useState } from "react";
import { api, Locked } from "./api";

type Estimate = {
  a: number;
  b: number;
  n_a: number;
  n_b: number;
  x_a?: number;
  x_b?: number;
  relative: number | null;
  delta: number;
  lower: number;
  upper: number;
  confidence: number;
  p: number | null;
  method: string;
};
type Summary = {
  confirmation?: string;
  checks: { name: string; status: string; count: number; reason: string }[];
  gate: string;
  arms: Record<string, number>;
  counts: Record<string, number>;
  issues: Record<string, number>;
  evaluation_only?: { scenario: string; true_delta: number };
  checksum_sha256: string;
  source: string;
};
type Result = {
  version: string;
  recommendation: string;
  primary?: Estimate;
  guardrail?: {
    status: string;
    margin: number;
    oriented_lower: number;
    alpha: number;
  };
  segments?: Record<string, Estimate>;
  extensions?: Record<string, unknown>;
};
type Job = { id: string; state: string; result?: Result; summary?: Summary };
type Review = {
  id: string;
  created_at: string;
  decision: { action: string; rationale: string; override: string };
};

function Health({ summary: s }: { summary: Summary }) {
  return (
    <section className="card">
      <small>SYNTHETIC DATA · {s.source}</small>
      <h2>Validity · {s.gate.replaceAll("_", " ")}</h2>
      <p>
        A {s.arms.A || 0} · B {s.arms.B || 0}
      </p>
      <p>
        {Object.entries(s.counts)
          .map(([key, value]) => value + " " + key)
          .join(" · ")}
      </p>
      {s.checks.map((x) => (
        <div className="check" key={x.name}>
          <b>{x.status}</b>
          <div>
            {x.name} · {x.count}
            <p>{x.reason}</p>
          </div>
        </div>
      ))}
      <details>
        <summary>Source checksum and issue counts</summary>
        <pre>
          {s.checksum_sha256}
          {"\n"}
          {JSON.stringify(s.issues)}
        </pre>
      </details>
    </section>
  );
}

function Effect({
  r,
  binary,
  segment = false,
}: {
  r: Estimate;
  binary: boolean;
  segment?: boolean;
}) {
  const fmt = (d: number) =>
    binary ? (d * 100).toFixed(2) + " pp" : d.toFixed(3);
  const range = Math.max(Math.abs(r.lower), Math.abs(r.upper), 0.000001) * 1.12;
  const pos = (x: number) => 50 + (50 * x) / range + "%";
  return (
    <div>
      <h2>
        {fmt(r.delta)} <small>B − A</small>
      </h2>
      <p>
        {(100 * r.confidence).toFixed(1)}% CI [{fmt(r.lower)}, {fmt(r.upper)}] ·{" "}
        {r.method}
      </p>
      <div className="whisker" aria-hidden>
        <i style={{ left: pos(r.lower), right: pos(-r.upper) }} />
        <b style={{ left: pos(r.delta) }} />
      </div>
      <table>
        <thead>
          <tr>
            <th>Arm</th>
            <th>Assigned</th>
            {binary && <th>Purchases</th>}
            <th>{binary ? "Rate" : "Mean"}</th>
          </tr>
        </thead>
        <tbody>
          {(["a", "b"] as const).map((k) => (
            <tr key={k}>
              <td>{k.toUpperCase()}</td>
              <td>{r[k === "a" ? "n_a" : "n_b"]}</td>
              {binary && <td>{r[k === "a" ? "x_a" : "x_b"]}</td>}
              <td>
                {binary ? (r[k] * 100).toFixed(2) + "%" : r[k].toFixed(3)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!segment && (
        <p>
          Relative lift{" "}
          {r.relative === null
            ? "undefined"
            : (r.relative * 100).toFixed(2) + "%"}{" "}
          · Two-sided p {r.p === null ? "unavailable" : r.p.toPrecision(4)}
        </p>
      )}
    </div>
  );
}

export default function Run({ root, plan }: { root: string; plan: Locked }) {
  const [jobs, history] = useState<Job[]>([]),
    [job, set] = useState<Job>(),
    [error, fail] = useState(""),
    [busy, wait] = useState(false),
    [preview, show] = useState<Summary>(),
    [reviews, log] = useState<Review[]>([]);
  const [brief, explain] = useState<{
    evidence_id: string;
    value: unknown;
    explanation: string;
  }>();
  const result = job?.result,
    binary = plan.spec.primary === "converted";
  async function refresh(id?: string) {
    const rows = await api(root + "/plans/" + plan.id + "/runs");
    history(rows);
    const active = id || rows[0]?.id;
    if (active) explain(undefined);
    if (active) set(await api(root + "/jobs/" + active));
  }
  useEffect(() => {
    refresh().catch((e) => fail(String(e)));
  }, []);
  useEffect(() => {
    if (!job) return;
    if (job.state === "done") {
      api(root + "/analyses/" + job.id + "/decisions")
        .then(log)
        .catch((e) => fail(String(e)));
      return;
    }
    if (job.state === "failed") return;
    const timer = setTimeout(
      () => refresh(job.id).catch((e) => fail(String(e))),
      1000,
    );
    return () => clearTimeout(timer);
  }, [job]);
  async function perform(fn: () => Promise<void>) {
    wait(true);
    fail("");
    try {
      await fn();
    } catch (e) {
      fail(String(e));
    } finally {
      wait(false);
    }
  }
  async function download(format: string) {
    const resp = await fetch(
      (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1") +
        root +
        "/analyses/" +
        job?.id +
        "/report?format=" +
        format,
      {
        headers: {
          Authorization: "Bearer " + localStorage.getItem("hypothiq-local"),
        },
      },
    );
    if (!resp.ok) throw new Error("Report unavailable");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(await resp.blob());
    a.download = "synthetic-" + job?.id + "." + format;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  return (
    <>
      <section className="card">
        <h2>Run a synthetic experiment</h2>
        <p>
          Fictional DemoCart users, one assignment per minute. Each scenario has
          a known input effect.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const d = new FormData(e.currentTarget);
            perform(async () => {
              const { id } = await api(root + "/simulations", {
                plan_id: plan.id,
                scenario: d.get("scenario"),
                seed: Number(d.get("seed")),
                n: Number(d.get("n")),
              });
              await refresh(id);
            });
          }}
        >
          <div className="fields">
            <label>
              Scenario
              <select name="scenario">
                {Object.entries({
                  ab: "Benefit",
                  aa: "No effect",
                  harm: "Harm",
                  error: "Guardrail regression",
                  srm: "Allocation mismatch",
                  missing: "Missing outcomes",
                  conflict: "Conflicting assignment",
                  immature: "Incomplete window",
                  short: "Under target",
                  filtered: "Unverified eligibility",
                  small: "Small benefit",
                }).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Assigned users
              <input
                name="n"
                type="number"
                min="100"
                max="100000"
                defaultValue="32000"
              />
            </label>
            <label>
              Random seed
              <input name="seed" type="number" min="0" defaultValue="42" />
            </label>
          </div>
          <button disabled={busy}>Run simulation</button>
        </form>
        <details>
          <summary>Import synthetic CSV</summary>
          <form
            onChange={() => show(undefined)}
            onSubmit={(e) => {
              e.preventDefault();
              const d = new FormData(e.currentTarget);
              d.set("plan_id", plan.id);
              perform(async () => {
                if (preview?.confirmation) {
                  d.set("confirmation", preview.confirmation);
                  const { id } = await api(root + "/datasets", d);
                  show(undefined);
                  await refresh(id);
                } else show(await api(root + "/datasets/preview", d));
              });
            }}
          >
            <label>
              Unit-level CSV
              <input required type="file" accept=".csv" name="file" />
            </label>
            <label>
              Column mapping (canonical to source, JSON)
              <input name="mapping" defaultValue="{}" />
            </label>
            <label>
              <input required type="checkbox" name="synthetic_permission" />{" "}
              Authorized fictional data only, no personal data
            </label>
            <label>
              <input type="checkbox" name="attested" /> Random assignment,
              eligibility before assignment and aligned outcome windows verified
              by provider
            </label>
            {preview && <Health summary={preview} />}
            <button disabled={busy}>
              {preview ? "Confirm snapshot" : "Preview CSV"}
            </button>
          </form>
        </details>
      </section>
      {error && <p role="alert">{error}</p>}
      {job && (
        <label>
          Run history
          <select
            value={job.id}
            onChange={(e) =>
              refresh(e.target.value).catch((e) => fail(String(e)))
            }
          >
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.id} · {j.state}
              </option>
            ))}
          </select>
        </label>
      )}
      {job && !result && (
        <p role="status">
          {job.state === "failed"
            ? "Processing failed after bounded retries. Check the worker."
            : "Processing · " + job.state}
        </p>
      )}
      {job?.summary && result && (
        <>
          <Health summary={job.summary} />
          <section className="card">
            <small>HUMAN REVIEW REQUIRED · {result.version}</small>
            <h2>{result.recommendation.replaceAll("_", " ")}</h2>
            {!result.primary && (
              <p>
                Inference withheld. Check data quality, sample size and
                follow-up above.
              </p>
            )}
            {job.summary.evaluation_only && (
              <p>
                Synthetic {job.summary.evaluation_only.scenario} · True input
                difference {job.summary.evaluation_only.true_delta.toFixed(4)}{" "}
                in raw units
              </p>
            )}
          </section>
          {result.primary && (
            <section className="card">
              <h3>Primary · {plan.spec.primary} per assigned user</h3>
              <Effect binary={binary} r={result.primary} />
              {result.guardrail && (
                <>
                  <h3>Checkout errors · {result.guardrail.status}</h3>
                  <p>
                    Lower is better. Signed one-sided lower bound{" "}
                    {result.guardrail.oriented_lower.toFixed(4)} against −
                    {result.guardrail.margin} at α {result.guardrail.alpha}.
                  </p>
                </>
              )}
              <details>
                <summary>Exploratory segments</summary>
                <p>
                  Devices with fewer than 30 assigned users per arm are
                  suppressed. Comparisons cannot establish heterogeneity.
                </p>
                {Object.entries(result.segments || {}).map(([name, r]) => (
                  <div key={name}>
                    <h3>{name}</h3>
                    <Effect r={r} binary={binary} segment />
                  </div>
                ))}
              </details>
              {result.extensions && (
                <details>
                  <summary>Supplementary methods · exploratory</summary>
                  <p>
                    Bayesian probabilities depend on the stated prior. HC3
                    adjusts for pre-assignment value. Neither changes the
                    decision. Missing adjustments are unavailable.
                  </p>
                  <pre>{JSON.stringify(result.extensions, null, 2)}</pre>
                </details>
              )}
            </section>
          )}
          <section className="card">
            <h2>Evidence guide</h2>
            <p>Read-only answers from this run. No external AI calls.</p>
            {[
              "What checks failed?",
              "What is the effect?",
              "Are guardrails safe?",
              "What is the recommendation?",
            ].map((question) => (
              <button
                className="chosen"
                key={question}
                onClick={() =>
                  perform(async () => {
                    const r = await api(root + "/copilot/query", {
                      run_id: job.id,
                      question,
                    });
                    explain(
                      r.claims[0] || {
                        explanation:
                          "Insufficient verified evidence for this question.",
                        evidence_id: job.id,
                      },
                    );
                  })
                }
              >
                {question}
              </button>
            ))}
            {brief && brief.evidence_id.startsWith(job.id) && (
              <div>
                <h3>{brief.explanation}</h3>
                <pre>{JSON.stringify(brief.value, null, 2)}</pre>
                <p>Source · {brief.evidence_id}</p>
              </div>
            )}
          </section>
          <section className="card">
            <h2>Decision memo</h2>
            <p>Record a human assessment. This action never changes traffic.</p>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const form = e.currentTarget;
                const d = new FormData(form);
                perform(async () => {
                  const url = root + "/analyses/" + job.id + "/decisions";
                  await api(url, Object.fromEntries(d));
                  log(await api(url));
                  form.reset();
                });
              }}
            >
              <label>
                Decision
                <select name="action">
                  {[
                    "defer",
                    "investigate",
                    "iterate",
                    "stop",
                    "inconclusive",
                    "phased",
                    "ship",
                  ].map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
              <label>
                Rationale
                <textarea name="rationale" minLength={4} required />
              </label>
              <label>
                Override explanation if applicable
                <input name="override" />
              </label>
              <button disabled={busy}>Save review</button>
            </form>
            {reviews.map((r) => (
              <p key={r.id}>
                {r.created_at.slice(0, 10)} · {r.decision.action} ·{" "}
                {r.decision.rationale} {r.decision.override}
              </p>
            ))}
            {["md", "csv"].map((fmt) => (
              <button
                key={fmt}
                className="chosen"
                onClick={() => perform(() => download(fmt))}
              >
                Export {fmt.toUpperCase()}
              </button>
            ))}
          </section>
        </>
      )}
    </>
  );
}
