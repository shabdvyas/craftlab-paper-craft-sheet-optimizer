#!/usr/bin/env python3
"""
CraftLab Paper Craft Sheet Optimizer
Fit the most cards/tags on a sheet, in either orientation, with waste %.
Author: Shabd Vyas
"""
from dataclasses import dataclass
import math

PAPER_SIZES_MM = {
    "A4": (210, 297), "A5": (148, 210), "A3": (297, 420),
    "Letter": (216, 279), "12x12in": (305, 305),
}


@dataclass
class Layout:
    sheet_w: float
    sheet_h: float
    item_w: float
    item_h: float
    rotated: bool
    cols: int
    rows: int

    @property
    def count(self):
        return self.cols * self.rows

    @property
    def waste_percent(self):
        used = self.count * self.item_w * self.item_h
        return (1 - used / (self.sheet_w * self.sheet_h)) * 100

    @property
    def offcut_w(self):
        return self.sheet_w - self.cols * (self.item_h if self.rotated else self.item_w)

    @property
    def offcut_h(self):
        return self.sheet_h - self.rows * (self.item_w if self.rotated else self.item_h)


def layout_for(sheet_w, sheet_h, item_w, item_h, margin_mm=5, rotated=False):
    w, h = (item_h, item_w) if rotated else (item_w, item_h)
    usable_w, usable_h = sheet_w - 2 * margin_mm, sheet_h - 2 * margin_mm
    cols, rows = int(usable_w // w), int(usable_h // h)
    return Layout(sheet_w, sheet_h, item_w, item_h, rotated, cols, rows)


def best_layout(sheet_w, sheet_h, item_w, item_h, margin_mm=5):
    options = [layout_for(sheet_w, sheet_h, item_w, item_h, margin_mm, r)
               for r in (False, True)]
    return max(options, key=lambda lay: (lay.count, -lay.waste_percent))


def sheets_needed(quantity, per_sheet):
    if per_sheet <= 0:
        raise ValueError("Item does not fit on the sheet")
    return math.ceil(quantity / per_sheet)


def project_cost(quantity, layout, price_per_sheet_inr):
    sheets = sheets_needed(quantity, layout.count)
    return sheets, sheets * price_per_sheet_inr


def compare_papers(item_w, item_h, quantity, prices):
    results = []
    for name, (w, h) in PAPER_SIZES_MM.items():
        lay = best_layout(w, h, item_w, item_h)
        if lay.count:
            sheets, cost = project_cost(quantity, lay, prices.get(name, 10))
            results.append((name, lay, sheets, cost))
    return sorted(results, key=lambda r: r[3])


def cut_lines(layout, margin_mm=5):
    """X and Y cut positions (mm from top-left) for a guillotine/trimmer."""
    w = layout.item_h if layout.rotated else layout.item_w
    h = layout.item_w if layout.rotated else layout.item_h
    xs = [margin_mm + i * w for i in range(layout.cols + 1)]
    ys = [margin_mm + i * h for i in range(layout.rows + 1)]
    return xs, ys


def demo():
    item_w, item_h, quantity = 90, 55, 120  # business-card sized tags
    print("=== CraftLab Paper Craft Sheet Optimizer ===")
    print(f"Item: {item_w} x {item_h} mm tags, quantity {quantity}")
    prices = {"A4": 6, "A5": 4, "A3": 12, "Letter": 7, "12x12in": 25}
    for name, lay, sheets, cost in compare_papers(item_w, item_h, quantity, prices):
        orient = "rotated" if lay.rotated else "upright"
        print(f"{name:<8} {lay.cols} x {lay.rows} = {lay.count:>2}/sheet ({orient}), "
              f"waste {lay.waste_percent:4.1f}%, sheets {sheets:>2}, Rs {cost:.0f}")
    best = best_layout(*PAPER_SIZES_MM["A4"], item_w, item_h)
    xs, ys = cut_lines(best)
    print(f"\nA4 detail: offcuts {best.offcut_w:.0f} mm wide, {best.offcut_h:.0f} mm tall")
    print("Vertical cuts at mm:", [round(x) for x in xs])
    print("Horizontal cuts at mm:", [round(y) for y in ys])
    print("Tip: keep offcuts wider than 30 mm for bookmarks and test swatches.")


if __name__ == "__main__":
    demo()
