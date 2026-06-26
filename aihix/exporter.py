"""XLSX export support."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


class ExcelExporter:
    """Export ranked candidates to XLSX."""

    COLUMNS = ["Rank", "Candidate Name", "Final Score", "Semantic Score", "Risk Score", "Explanation"]

    def export(self, ranked_candidates: list[dict[str, Any]], output_path: str | Path) -> Path:
        """Write ranked candidates to an Excel workbook and return the path."""

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "Rank": item.get("rank"),
                "Candidate Name": item.get("name"),
                "Final Score": item.get("final_score"),
                "Semantic Score": item.get("semantic_score"),
                "Risk Score": item.get("risk_score"),
                "Explanation": item.get("explanation"),
            }
            for item in ranked_candidates
        ]
        dataframe = pd.DataFrame(rows, columns=self.COLUMNS)
        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            dataframe.to_excel(writer, index=False, sheet_name="Ranked Candidates")
            worksheet = writer.sheets["Ranked Candidates"]
            for column_cells in worksheet.columns:
                width = min(max(len(str(cell.value or "")) for cell in column_cells) + 2, 80)
                worksheet.column_dimensions[column_cells[0].column_letter].width = width
        return path
