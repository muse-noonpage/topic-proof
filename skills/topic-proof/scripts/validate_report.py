#!/usr/bin/env python3
"""TopicProof evidence-gate validator (pure standard library).

Usage:
    python3 validate_report.py <report.json> [--json]

Exit code 0 = report passes the evidence gate.
Exit code 1 = violations found (listed on stdout).
Exit code 2 = file/JSON could not be read.

Schema (see SKILL.md):
{
  "meta": {"niche": str, "date": str, "limitations": str},
  "topics": [
    {
      "title": str,
      "evidence": {
        "sources": [{"title": str, "url": str}, ...],   # >=2, independent domains
        "demand": str,                                  # non-empty, paraphrased
        "cluster": str,                                 # unique across topics
        "strength": {
          "independence": 0-3, "demand": 0-3,
          "engagement": 0-2,   "saturation": 0-2,       # 2 = low saturation, room to enter
          "total": independence+demand+engagement+saturation
        }
      },
      "hooks": [str, ...], "script": str, "platform": str, "risk": str
    }
  ],
  "blocked": [{"title": str, "reason": str}, ...]        # reason required
}
"""

import json
import sys
from urllib.parse import urlparse

STRENGTH_RANGES = {
    "independence": (0, 3),
    "demand": (0, 3),
    "engagement": (0, 2),
    "saturation": (0, 2),
}


def registrable_domain(url):
    """Best-effort registrable domain: host minus www, last 2 labels
    (last 3 for common second-level suffixes like co.uk / com.cn)."""
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    labels = [p for p in host.split(".") if p]
    if len(labels) <= 2:
        return host
    second_level = {"co", "com", "org", "net", "gov", "edu", "ac"}
    if labels[-2] in second_level and len(labels[-1]) == 2:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def validate(report):
    errors = []
    if not isinstance(report, dict):
        return ["report root must be a JSON object"]

    meta = report.get("meta")
    if not isinstance(meta, dict) or not str(meta.get("limitations", "")).strip():
        errors.append("meta.limitations is required (state data limits in every report)")

    topics = report.get("topics")
    if not isinstance(topics, list) or not topics:
        errors.append("topics must be a non-empty list")
        topics = topics if isinstance(topics, list) else []

    seen_clusters = {}
    for i, topic in enumerate(topics, 1):
        label = f"topic #{i} ({topic.get('title', '?') if isinstance(topic, dict) else '?'})"
        if not isinstance(topic, dict):
            errors.append(f"{label}: must be an object")
            continue
        if not str(topic.get("title", "")).strip():
            errors.append(f"{label}: title is empty")
        ev = topic.get("evidence")
        if not isinstance(ev, dict):
            errors.append(f"{label}: evidence object missing")
            continue

        sources = ev.get("sources")
        if not isinstance(sources, list) or len(sources) < 2:
            errors.append(f"{label}: needs >=2 sources, got "
                          f"{len(sources) if isinstance(sources, list) else 0}")
            sources = sources if isinstance(sources, list) else []
        domains = []
        for s in sources:
            url = s.get("url", "") if isinstance(s, dict) else ""
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                errors.append(f"{label}: source url invalid: {url!r}")
            else:
                domains.append(registrable_domain(url))
        if len(domains) >= 2 and len(set(domains)) < 2:
            errors.append(f"{label}: sources are not domain-independent "
                          f"(all on {sorted(set(domains))}); one platform echoing "
                          f"itself is not independent evidence")

        if not str(ev.get("demand", "")).strip():
            errors.append(f"{label}: demand signal is empty "
                          f"(need >=1 explicit comment/reply demand, paraphrased)")

        cluster = str(ev.get("cluster", "")).strip()
        if not cluster:
            errors.append(f"{label}: cluster id is empty")
        elif cluster in seen_clusters:
            errors.append(f"{label}: cluster {cluster} already used by "
                          f"{seen_clusters[cluster]} (dedup: one cluster, one topic)")
        else:
            seen_clusters[cluster] = label

        strength = ev.get("strength")
        if not isinstance(strength, dict):
            errors.append(f"{label}: strength object missing")
        else:
            total = 0
            complete = True
            for key, (lo, hi) in STRENGTH_RANGES.items():
                val = strength.get(key)
                if not isinstance(val, (int, float)) or isinstance(val, bool):
                    errors.append(f"{label}: strength.{key} missing or not a number")
                    complete = False
                elif not lo <= val <= hi:
                    errors.append(f"{label}: strength.{key}={val} outside {lo}-{hi}")
                    complete = False
                else:
                    total += val
            claimed = strength.get("total")
            if complete:
                if claimed != total:
                    errors.append(f"{label}: strength.total={claimed} but parts sum to {total}")
                if total > 10:
                    errors.append(f"{label}: strength total {total} exceeds 10")

    blocked = report.get("blocked", [])
    if not isinstance(blocked, list):
        errors.append("blocked must be a list")
        blocked = []
    for i, item in enumerate(blocked, 1):
        if not isinstance(item, dict) or not str(item.get("title", "")).strip():
            errors.append(f"blocked #{i}: title is empty")
        elif not str(item.get("reason", "")).strip():
            errors.append(f"blocked #{i} ({item.get('title')}): reason is required "
                          f"(the blocked list must explain itself)")

    return errors


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    as_json = "--json" in argv
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            report = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read report: {exc}")
        return 2

    errors = validate(report)
    topics = report.get("topics", []) if isinstance(report, dict) else []
    blocked = report.get("blocked", []) if isinstance(report, dict) else []
    if as_json:
        print(json.dumps({
            "passed": [t.get("title") for t in topics if isinstance(t, dict)],
            "blocked": [b.get("title") for b in blocked if isinstance(b, dict)],
            "errors": errors,
            "ok": not errors,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"通过证据门 ({len(topics)}):")
        for t in topics:
            if isinstance(t, dict):
                ev = t.get("evidence", {})
                print(f"  ✓ [{ev.get('cluster', '?')}] {t.get('title', '?')} "
                      f"(strength {ev.get('strength', {}).get('total', '?')}/10)")
        print(f"被拦截 ({len(blocked)}):")
        for b in blocked:
            if isinstance(b, dict):
                print(f"  ✗ {b.get('title', '?')} — {b.get('reason', '(no reason)')}")
        if errors:
            print(f"\n校验失败，{len(errors)} 处违规（不许交付，先修报告）：")
            for e in errors:
                print(f"  ! {e}")
        else:
            print("\n校验通过：证据门完整，可以交付。")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
