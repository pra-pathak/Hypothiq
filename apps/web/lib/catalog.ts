import aa from "../../../data/manifests/synthetic_checkout_aa_v1.json";
import ab from "../../../data/manifests/synthetic_checkout_ab_v1.json";
import srm from "../../../data/manifests/synthetic_checkout_srm_v1.json";
import missing from "../../../data/manifests/synthetic_checkout_missing_v1.json";

export const catalog = [
  { name: "A/A control", note: "Equal purchase probabilities", data: aa },
  {
    name: "Checkout redesign",
    note: "One percentage point of simulated lift",
    data: ab,
  },
  {
    name: "Allocation mismatch",
    note: "60/40 split against a 50/50 plan",
    data: srm,
  },
  {
    name: "Incomplete follow-up",
    note: "Three days of coverage for some B users",
    data: missing,
  },
];
