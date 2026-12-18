"use client";
import { useState, useEffect } from "react";
import { api, Locked, Target } from "./api";
import "./work.css";
import Run from "./Run";

export default function Workspace() {
  const [root, setRoot] = useState(""),
    [error, fail] = useState(""),
    [plans, list] = useState<Locked[]>([]),
    [selected, select] = useState<Locked>(),
    [draft, edit] = useState(true),
    [target, estimate] = useState<Target>(),
    [continuous, metric] = useState(false);
  const [query, search] = useState(""),
    [revision, revise] = useState<Locked>(),
    [key, reset] = useState(0);
  const [values, prefill] = useState<Record<string, string>>({});
  function start(p?: Locked) {
    const fields: Record<string, string> = {};
    if (p) {
      const aliases: Record<string, string> = {
        metric_type: "type",
        assignment_source: "source",
        mde_absolute: "mde",
        allocation_b: "b",
        error_margin: "margin",
        outcome_window_days: "days",
        minimum_enrollment_days: "minimum",
        daily_eligible_randomized_units: "traffic",
      };
      Object.entries(p.spec).forEach(([k, v]) => {
        if (v !== null) fields[aliases[k] || k] = String(v);
      });
    }
    revise(p);
    prefill(fields);
    reset((n) => n + 1);
    metric(fields.type === "continuous");
    edit(true);
    estimate(undefined);
    fail("");
  }
  async function load() {
    const url = "/workspaces/" + (await api("/workspaces", {})).id;
    setRoot(url);
    const items = await api(url + "/experiments");
    list(items);
    if (items.length) {
      select(items[0]);
      edit(false);
    }
  }
  useEffect(() => {
    load().catch((e) => fail(String(e)));
  }, []);
  async function submit(form: HTMLFormElement) {
    fail("");
    const d = new FormData(form);
    const number = (key: string) => Number(d.get(key));
    const design = {
      baseline: number("baseline"),
      mde_absolute: number("mde"),
      metric_type: continuous ? "continuous" : "binary",
      direction: d.get("direction"),
      sd: continuous ? number("sd") : null,
      allocation_b: number("b"),
      alpha: number("alpha"),
      power: number("power"),
      daily_eligible_randomized_units: number("traffic") || null,
      outcome_window_days: number("days"),
      minimum_enrollment_days: number("minimum"),
    };
    try {
      if (!target) {
        estimate(await api("/power/calculate", design));
        return;
      }
      const locked = await api(root + "/plans", {
        ...design,
        experiment: revision?.experiment,
        previous: revision?.version || 0,
        title: d.get("title"),
        hypothesis: d.get("hypothesis"),
        assignment_source: d.get("source"),
        eligibility: d.get("eligibility"),
        error_margin: number("margin"),
        practical: number("practical"),
        approved: d.has("approved"),
        retrospective: d.has("seen"),
      });
      localStorage.removeItem(root + "/draft");
      list([locked, ...plans]);
      select(locked);
      edit(false);
      estimate(undefined);
    } catch (e) {
      fail(String(e));
    }
  }
  return (
    <div className="work">
      <header>
        <div>
          <a href="/">◫ Hypothiq</a>
          <span>Local workspace</span>
          <a href="/">Synthetic fixtures ↗</a>
        </div>
      </header>
      <div className="desk">
        <aside>
          <button onClick={() => start()}>＋ New experiment</button>
          <p className="mt-5">
            <a href="/uplift">Offline uplift lab ↗</a>
            <br />
            <a href="/methods">Method notes ↗</a>
          </p>
          <h3>Experiments · {plans.length}</h3>
          {plans.length > 0 && (
            <input
              placeholder="Search experiments"
              aria-label="Search experiments"
              value={query}
              onChange={(e) => search(e.target.value)}
            />
          )}
          {plans
            .filter((p) =>
              p.spec.title.toLowerCase().includes(query.toLowerCase()),
            )
            .map((p) => (
              <button
                className={!draft && p.id === selected?.id ? "chosen" : "plain"}
                key={p.id}
                onClick={() => {
                  select(p);
                  edit(false);
                  fail("");
                }}
              >
                {p.spec.title} · v{p.version}
              </button>
            ))}{" "}
          <details>
            <summary>Workspace settings</summary>
            <p>
              This browser stores your local access key. Deleting the workspace
              removes all plans and results.
            </p>
            <button
              className="plain"
              onClick={async () => {
                if (
                  confirm(
                    "Delete all experiments, snapshots and reviews in this workspace?",
                  )
                ) {
                  await api(
                    root + "/workspace?confirm=" + root.split("/").pop(),
                    undefined,
                    "DELETE",
                  );
                  localStorage.removeItem(root + "/draft");
                  localStorage.removeItem("hypothiq-local");
                  location.reload();
                }
              }}
            >
              Delete workspace
            </button>
          </details>
        </aside>
        <article>
          {error && <p role="alert">{error}</p>}
          {draft ? (
            <form
              key={key}
              onSubmit={(e) => {
                e.preventDefault();
                submit(e.currentTarget);
              }}
              onChange={(e) => {
                if (
                  !["approved", "seen"].includes(
                    e.target.getAttribute("name") || "",
                  )
                )
                  estimate(undefined);
              }}
            >
              <small>DESIGN / {target ? "02 REVIEW" : "01 ASSUMPTIONS"}</small>
              <h1>
                {revision ? "Revise plan � exploratory" : "Plan an experiment"}
              </h1>
              <p>Two independent groups · Assigned users · One final look</p>
              <div className="card fields">
                <h2 className="sm:col-span-2">Experiment definition</h2>
                {Object.entries({
                  title: ["Experiment", "Checkout redesign"],
                  hypothesis: [
                    "Hypothesis",
                    "Fewer steps increase purchase conversion",
                  ],
                  eligibility: [
                    "Eligible population",
                    "All eligible DemoCart users",
                  ],
                  source: [
                    "Assignment source",
                    "DemoCart seeded randomization",
                  ],
                }).map(([name, [label, value]]) => (
                  <label key={name}>
                    {label}
                    <input
                      required
                      name={name}
                      defaultValue={values[name] ?? value}
                    />
                  </label>
                ))}
                <label>
                  Primary outcome
                  <select
                    name="type"
                    defaultValue={values.type}
                    onChange={(e) => metric(e.target.value === "continuous")}
                  >
                    <option value="binary">Purchase per user</option>
                    <option value="continuous">Value per user</option>
                  </select>
                </label>
                <label>
                  Desired direction
                  <select name="direction" defaultValue={values.direction}>
                    <option value="higher">Higher</option>
                    <option value="lower">Lower</option>
                  </select>
                </label>
                <h2 className="sm:col-span-2 mt-4">
                  Power and decision thresholds
                </h2>
                {Object.entries({
                  baseline: ["Baseline", 0.1],
                  mde: ["Absolute MDE", 0.01],
                  practical: ["Practical improvement", 0.01],
                  margin: ["Error rate harm margin", 0.01],
                  b: ["Share assigned to B", 0.5],
                  alpha: ["Two-sided alpha", 0.05],
                  power: ["Target power", 0.8],
                  traffic: ["Eligible users / day", 1000],
                  days: ["Outcome window (days)", 7],
                  minimum: ["Minimum enrollment (days)", 14],
                  ...(continuous ? { sd: ["Planning SD", 1] } : {}),
                }).map(([key, [name, value]]) => (
                  <label key={key}>
                    {name}
                    <input
                      name={key}
                      type="number"
                      step="any"
                      required={key !== "traffic"}
                      defaultValue={values[key] ?? value}
                    />
                  </label>
                ))}
              </div>
              <p>
                Use proportions for rates (0.01 = 1 percentage point).
                Continuous values use raw units. Error incidence is measured per
                assigned user.
              </p>
              {target && (
                <div className="card">
                  <h2>
                    {target.n_a.toLocaleString()} A +{" "}
                    {target.n_b.toLocaleString()} B
                  </h2>
                  <p>
                    {(target.achieved_power * 100).toFixed(2)}% approximate
                    power ·{" "}
                    {target.final_days
                      ? target.enrollment_days +
                        " enrollment days, " +
                        target.final_days +
                        " total days"
                      : "Duration unknown"}{" "}
                    · {target.method}
                  </p>
                  {target.warnings.map((w) => (
                    <p key={w}>{w}</p>
                  ))}
                  <details>
                    <summary>Power by total assigned users</summary>
                    {target.curve.map(([n, p], i) => (
                      <div key={i}>
                        {n} <meter value={p} /> {(100 * p).toFixed(1)}%
                      </div>
                    ))}
                  </details>
                  <label>
                    <input type="checkbox" name="seen" /> Outcomes already
                    viewed (exploratory)
                  </label>
                  <label>
                    <input type="checkbox" required name="approved" /> Approve
                    this fixed-horizon plan and lock its assumptions
                  </label>
                </div>
              )}
              <button
                type="button"
                className="chosen"
                onClick={(e) => {
                  const data = new FormData(e.currentTarget.form!);
                  data.delete("approved");
                  data.delete("seen");
                  localStorage.setItem(
                    root + "/draft",
                    JSON.stringify({
                      fields: Object.fromEntries(data),
                      revision,
                    }),
                  );
                  fail("Draft saved in this browser.");
                }}
              >
                Save draft
              </button>
              <button
                type="button"
                className="plain"
                onClick={() => {
                  const v = localStorage.getItem(root + "/draft");
                  if (!v) {
                    fail("No saved draft in this browser.");
                    return;
                  }
                  const saved = JSON.parse(v);
                  start(saved.revision);
                  prefill(saved.fields);
                  metric(saved.fields.type === "continuous");
                }}
              >
                Restore draft
              </button>
              <button disabled={!root}>
                {target ? "Lock plan" : "Calculate sample size"}
              </button>
            </form>
          ) : (
            selected && (
              <div key={selected.id}>
                <small>LOCKED · VERSION {selected.version}</small>
                <h1>{selected.spec.title}</h1>
                <p>{selected.spec.hypothesis}</p>
                <button className="chosen" onClick={() => start(selected)}>
                  Create exploratory revision
                </button>
                <details className="card">
                  <summary>
                    Plan · {selected.spec.primary} ·{" "}
                    {selected.spec.target.n_a + selected.spec.target.n_b}{" "}
                    assigned users
                  </summary>
                  <pre>{JSON.stringify(selected, null, 2)}</pre>
                </details>
                <Run root={root} plan={selected} />
              </div>
            )
          )}
        </article>
      </div>
    </div>
  );
}
