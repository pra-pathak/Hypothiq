import { catalog } from "../lib/catalog";

export default function Library() {
  return (
    <>
      <header>
        <div className="flex items-center justify-between">
          <strong className="text-xl tracking-tight">
            <span aria-hidden>◫</span> Hypothiq
          </strong>
          <a className="text-indigo-700 font-semibold" href="/workspace">
            Open workspace →
          </a>
        </div>
      </header>
      <main>
        <div className="intro">
          <p className="text-indigo-700 font-semibold">
            Experiment decision workbench
          </p>
          <h1 className="text-4xl sm:text-6xl font-semibold tracking-tight my-5">
            From hypothesis to
            <br /> confident decisions.
          </h1>
          <p>
            Plan an A/B test, check assignment quality and review the evidence
            before deciding what to ship.
          </p>
          <div className="flex flex-wrap items-center gap-5 mt-7">
            <a
              className="rounded-lg bg-indigo-700 text-white font-semibold px-5 py-3"
              href="/workspace"
            >
              Plan an experiment →
            </a>
            <a href="/uplift">Uplift lab</a>
            <a href="/methods">Methods</a>
          </div>
        </div>
        <p className="text-indigo-700 font-semibold">
          DemoCart / Synthetic data
        </p>
        <h2 className="text-3xl font-semibold tracking-tight my-3">
          Checkout fixtures
        </h2>
        <p>
          Fictional users assigned to a seven-day checkout experiment. Expand a
          fixture to inspect its generator settings. All probabilities are
          inputs, not measured results.
        </p>
        <section className="mt-9" aria-label="Synthetic fixtures">
          {catalog.map(({ name, note, data }) => {
            const t = data.evaluation_only;
            return (
              <details key={name}>
                <summary>
                  <b>{name}</b>
                  <span>{note}</span>
                </summary>
                <dl className="grid grid-cols-2 sm:grid-cols-4 gap-5">
                  {Object.entries({
                    "Users A / B":
                      data.row_count - t.assigned_b + " / " + t.assigned_b,
                    "Purchase probability A / B":
                      Math.round(t.p_a * 100) +
                      "% / " +
                      Math.round(t.p_b * 100) +
                      "%",
                    "Missing in B": t.missing_b,
                    Seed: data.seed,
                  }).map(([label, value]) => (
                    <div key={label}>
                      <dt>{label}</dt>
                      <dd>{value}</dd>
                    </div>
                  ))}
                </dl>
                <code className="block break-all text-xs mt-5">
                  {data.dataset_name}.csv · SHA-256 {data.checksum_sha256}
                </code>
              </details>
            );
          })}
        </section>
        <footer className="mt-6 text-sm">
          Read-only fixtures · Use a local workspace for analysis
        </footer>
      </main>
    </>
  );
}
