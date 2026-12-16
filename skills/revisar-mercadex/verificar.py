"""Comprueba la documentación del proyecto sin red ni dependencias externas."""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = (
    "docs/change-history.md", "docs/architecture-high-level.svg",
    "docs/architecture-high-level.drawio", "docs/backlog.md", "docs/course-alignment.md",
    "specs/outcome.md", "specs/architecture.md", "specs/business-rules.md",
    "specs/api.md", "specs/acceptance-criteria.md", "specs/data-model.md",
    "specs/ai-development-log.md", "specs/multi-agent-workflow.md",
    "skills/revisar-mercadex/SKILL.md", "inventory/tests.py", "movements/tests.py",
    ".github/workflows/ci.yml",
)


def verificar():
    docs = [ROOT / "README.md", Path(__file__).with_name("SKILL.md")]
    for folder in ("docs", "specs"):
        docs.extend(sorted((ROOT / folder).glob("*.md")))
    errors = []
    total = 0
    for doc in docs:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            total += 1
            dest = (doc.parent / unquote(url.path)).resolve() if url.path else doc
            if not dest.is_relative_to(ROOT) or not dest.is_file():
                errors.append(f"{doc.name} -> {link}")
            elif url.fragment and dest.suffix == ".md":
                titles = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in titles}
                if unquote(url.fragment) not in anchors:
                    errors.append(f"{doc.name} -> {link}")
    index = docs[0].read_text(encoding="utf-8")
    for spec in (ROOT / "specs").glob("*.md"):
        if f"(specs/{spec.name})" not in index:
            errors.append(f"Falta {spec.name} en README")
    for name in REQUIRED:
        path = ROOT / name
        if not path.is_file() or not path.stat().st_size:
            errors.append(f"Archivo ausente o vacío: {name}")
        if f"({name})" not in index:
            errors.append(f"Falta enlace directo en README: {name}")
    repo = "https://github.com/cajaen/proyecto-final-aurora-inventario/"
    for section in ("branches", "issues?", "pulls?", "commits/main/", "actions"):
        if f"]({repo}{section}" not in index:
            errors.append(f"Falta referencia de GitHub: {section}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(docs)} documentos, {total} enlaces locales, "
          f"{len(REQUIRED)} archivos requeridos y 5 referencias de GitHub.")


if __name__ == "__main__":
    verificar()
