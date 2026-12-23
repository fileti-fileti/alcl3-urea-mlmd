"""Apply the rule of run_rdf.sh to the rdf_compare.py reports (stdlib only).
Per pair: pass if |dr_peak| <= 0.04 A and z_cn_min <= 2 (rdf-aimd-v1 quantities); g at the peak
is reported, not judged; "no peak" pairs are not judged.
Usage: summarize.py <compare_dir>
"""
import glob
import json
import os
import sys

MAX_DR, MAX_Z = 0.04, 2.0


def verdict(d):
    if d["status"] == "no peak":
        return "not judged (no peak)"
    bad = []
    if abs(d["dr_peak_A"]) > MAX_DR + 1e-9:
        bad.append("r{}".format("+" if d["dr_peak_A"] > 0 else "-"))
    if d["z_cn_min"] > MAX_Z:
        bad.append("cn{}".format("+" if d["dcn_min"] > 0 else "-"))
    return "pass" if not bad else "FAIL " + ",".join(bad)


def main(cdir):
    for path in sorted(glob.glob(os.path.join(cdir, "*.json"))):
        rep = json.load(open(path))
        print("== {}  (test {}; reference {})".format(
            os.path.basename(path)[:-5], os.path.basename(rep["test"]),
            os.path.basename(rep["reference"])))
        print("{:6} {:>6} {:>7} {:>6} {:>7} {:>7} {:>7} {:>6}  {}".format(
            "pair", "r_pk", "dr_pk", "z_gpk", "r_min", "cn_ref", "dcn", "z_cn", "rule"))
        n_pass = n_judged = 0
        for p, d in rep["pairs"].items():
            v = verdict(d)
            if d["status"] == "no peak":
                print("{:6} {:>56}  {}".format(p, "", v))
                continue
            n_judged += 1
            n_pass += v == "pass"
            print("{:6} {:6.2f} {:+7.3f} {:6.2f} {:7.2f} {:7.3f} {:+7.3f} {:6.2f}  {}".format(
                p, d["r_peak_ref_A"], d["dr_peak_A"], d["z_g_peak"], d["r_min_ref_A"],
                d["cn_min_ref"], d["dcn_min"], d["z_cn_min"], v))
        print("pairs passing: {} of {} judged".format(n_pass, n_judged))


if __name__ == "__main__":
    main(sys.argv[1])
