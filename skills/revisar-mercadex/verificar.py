"""Comprueba la documentación del proyecto sin red ni dependencias externas."""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]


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
    matrix = (ROOT / "docs/course-alignment.md").read_text(encoding="utf-8")
    for label, count in (("Lab", 16), ("Proyecto", 2)):
        for number in range(1, count + 1):
            if matrix.count(f"| {label} {number} |") != 1:
                errors.append(f"Revisar fila de {label} {number}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(docs)} documentos, {total} enlaces locales, 16 laboratorios y 2 proyectos.")


if __name__ == "__main__":
    verificar()
