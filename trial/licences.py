from importlib.metadata import distributions
for d in sorted(distributions(), key=lambda d: d.metadata["Name"].lower()):
    m = d.metadata
    lic = m.get("License-Expression") or "; ".join(c.split("::")[-1].strip() for c in m.get_all("Classifier") or [] if c.startswith("License")) or (m.get("License") or "NONE")[:60].replace(chr(10), " ")
    texts = [str(f) for f in d.files or [] if "dist-info" in str(f) and any(x in str(f).lower() for x in ("licen", "copying", "notice", "copyright"))]
    print(m["Name"], d.version, "|", lic, "|", len(texts), "licence files", "" if texts else "  <-- NO TEXT")
