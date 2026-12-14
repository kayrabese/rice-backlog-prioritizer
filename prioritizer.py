import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple


@dataclass
class FeatureItem:
    id: str
    feature: str
    category: str
    reach: float
    impact: float
    confidence: float
    effort_hours: float

    @property
    def rice_score(self) -> float:
        """RICE = (Reach * Impact * Confidence) / Effort"""
        return round((self.reach * self.impact * self.confidence) / self.effort_hours, 2)


def load_features(csv_path: Path) -> List[FeatureItem]:
    """CSV dosyasindaki urun ozelliklerini okur ve dogrular."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV dosyasi bulunamadi: {csv_path}")

    items: List[FeatureItem] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            effort = float(row["effort_hours"])
            if effort <= 0:
                raise ValueError(f"{row['id']} icin efor (effort_hours) 0'dan buyuk olmalidir.")

            items.append(
                FeatureItem(
                    id=row["id"].strip(),
                    feature=row["feature"].strip(),
                    category=row["category"].strip(),
                    reach=float(row["reach"]),
                    impact=float(row["impact"]),
                    confidence=float(row["confidence"]),
                    effort_hours=effort,
                )
            )
    return items


def plan_sprint(
    items: List[FeatureItem],
    capacity_hours: float,
) -> Tuple[List[FeatureItem], List[FeatureItem], float]:
    """RICE skoruna gore siralayip sprint kapasitesine sigan isleri secer."""
    ranked = sorted(items, key=lambda x: x.rice_score, reverse=True)

    selected: List[FeatureItem] = []
    deferred: List[FeatureItem] = []
    used_hours = 0.0

    for item in ranked:
        if used_hours + item.effort_hours <= capacity_hours:
            selected.append(item)
            used_hours += item.effort_hours
        else:
            deferred.append(item)

    return selected, deferred, used_hours


def export_markdown_report(
    selected: List[FeatureItem],
    deferred: List[FeatureItem],
    capacity_hours: float,
    used_hours: float,
    output_path: Path,
) -> None:
    """Sprint planini okunabilir bir Markdown raporuna yazar."""
    utilization = (used_hours / capacity_hours * 100) if capacity_hours > 0 else 0.0
    total_rice = sum(item.rice_score for item in selected)

    lines = [
        "# Sprint Onceliklendirme Raporu (RICE)",
        "",
        "## Ozet Metrikler",
        f"- **Sprint Kapasitesi:** {capacity_hours:.1f} saat",
        f"- **Planlanan Efor:** {used_hours:.1f} saat (%{utilization:.1f} doluluk)",
        f"- **Secilen Ozellik Sayisi:** {len(selected)}",
        f"- **Toplam Kazanilan RICE Degeri:** {total_rice:.2f}",
        "",
        "## Bu Sprinte Alinanlar",
        "| Sira | ID | Ozellik | Kategori | Efor (Saat) | RICE Skoru |",
        "| :--- | :--- | :--- | :--- | :---: | :---: |",
    ]

    for idx, item in enumerate(selected, start=1):
        lines.append(
            f"| {idx} | {item.id} | {item.feature} | {item.category} | "
            f"{item.effort_hours:.0f} | **{item.rice_score:.2f}** |"
        )

    lines.extend(
        [
            "",
            "## Sonraki Sprinte Ertelenenler (Backlog)",
            "| ID | Ozellik | Kategori | Efor (Saat) | RICE Skoru |",
            "| :--- | :--- | :--- | :---: | :---: |",
        ]
    )

    for item in deferred:
        lines.append(
            f"| {item.id} | {item.feature} | {item.category} | "
            f"{item.effort_hours:.0f} | {item.rice_score:.2f} |"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="RICE Backlog & Sprint Prioritizer")
    parser.add_argument("--input", default="data/features.csv", help="Girdi CSV dosyasi")
    parser.add_argument("--capacity", type=float, default=40.0, help="Sprint kapasitesi (saat)")
    parser.add_argument("--output", default="sprint_plan.md", help="Cikti Markdown raporu")
    args = parser.parse_args()

    items = load_features(Path(args.input))
    selected, deferred, used_hours = plan_sprint(items, args.capacity)
    export_markdown_report(selected, deferred, args.capacity, used_hours, Path(args.output))

    print(f"=== SPRINT PLANI ({used_hours:.0f}/{args.capacity:.0f} saat) ===")
    for idx, item in enumerate(selected, start=1):
        print(f"{idx}. [{item.id}] {item.feature} | Efor: {item.effort_hours:.0f}s | RICE: {item.rice_score:.2f}")
    print(f"\nRapor olusturuldu: {args.output}")


if __name__ == "__main__":
    main()
