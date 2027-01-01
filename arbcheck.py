"""Offline ARB checks for named placeholders and ICU branches."""
import argparse
import json
from message import signature, check_language
import sys
from pathlib import Path

def unique(pairs):
    obj = {}
    for key, val in pairs:
        if key in obj:
            raise ValueError("duplicate-key")
        obj[key] = val
    return obj

def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique, parse_constant=invalid_constant)
    if not isinstance(data, dict):
        raise ValueError("invalid-root")
    return data.get("@@locale"), {k:v for k,v in data.items() if not k.startswith("@")}

def invalid_constant(_):
    raise ValueError("invalid-json")

def compare(base, other):
    issues = []
    for key in sorted(base.keys() | other.keys()):
        def add(code):
            issues.append(dict(key=key, code=code))
        if key not in other:
            add("missing")
        elif key not in base:
            add("extra")
        else:
            left, right = base[key], other[key]
            if not all(isinstance(s, str) for s in (left,right)):
                add("not-string")
            elif not left.strip() or not right.strip():
                add("blank")
            else:
                try:
                    a,b=signature(left),signature(right)
                except ValueError:
                    add("manual-review")
                else:
                    if a[0]!=b[0]:
                        add("placeholders")
                    if a[1]!=b[1]:
                        add("branches")
    return issues

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("translations", nargs="+")
    parser.add_argument("--json", action="store_true", dest="machine")
    parser.add_argument("--languages",action="store_true")
    args = parser.parse_args(argv)
    if args.languages:
        table=json.loads(Path(__file__).with_name("categories.json").read_text(encoding="utf8"))
    reports = []
    status = 0
    for index, path in enumerate([args.base] + args.translations):
        report = {"file": Path(path).name}
        try:
            locale,data = read(path)
            if index == 0:
                base = data
                continue
            report.update(keys=len(data), issues=compare(base, data))
            if args.languages:
                tag=locale.lower().replace("_","-") if isinstance(locale,str) else ""
                report["locale"]=tag
                tag={"no":"nb","zh-hans":"zh","zh-hant":"zh","sr-latn":"sr","sr-cyrl":"sr","uz-cyrl":"uz","uz-latn":"uz"}.get(tag,tag)
                rules=table.get(tag)
                if tag in ("tt","ba","tg"):
                    report["warning"]="icu76-root-fallback"
                    if any(isinstance(v,str) and ("plural" in v or "selectordinal" in v) and "{" in v for v in data.values()):
                        report["issues"].append(dict(key="@@locale",code="locale-review"))
                if not rules or "-" in tag:
                    report["issues"].append(dict(key="@@locale",code="locale-review"))
                else:
                    for k,v in sorted(data.items()):
                        if isinstance(v,str):
                            report["issues"].extend(dict(key=k,code=c) for c in check_language(v,rules))
            if report["issues"]:
                status = max(status, 1)
        except (OSError, ValueError, RecursionError) as err:
            report["error"] = str(err) if type(err) is ValueError else "unreadable-or-invalid-json"
            status = 2
        reports.append(report)
        if index == 0:
            break
    if args.machine:
        print(json.dumps(reports, ensure_ascii=True))
    else:
        for r in reports:
            print(ascii(r['file']), r.get('error') or
                  f"{r['keys']} keys, {len(r['issues'])} findings")
            for row in r.get('issues', []):
                print(' ', row['code'], ascii(row['key']))
    return status

if __name__ == "__main__":
    sys.exit(main())
