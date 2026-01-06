import csv
from collections import Counter
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import List

import matplotlib.pyplot as plt
import requests
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import messagebox, ttk

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_FILE = DATA_DIR / "wishlist.csv"

RARITY_OPTIONS = ["Default", "Rare", "Epic", "Legendary", "Mythic"]
YES_NO_OPTIONS = ["yes", "no"]

COLUMNS = [
    ("character", "Character"),
    ("cosmetic_name", "Cosmetic / Bundle"),
    ("rarity", "Rarity"),
    ("price", "Price"),
    ("on_sale", "On Sale"),
    ("sale_price", "Sale Price"),
    ("character_image", "Character Image"),
    ("cosmetic_image", "Cosmetic Image"),
]


@dataclass
class WishlistItem:
    character: str
    cosmetic_name: str
    rarity: str
    price: float
    on_sale: str
    sale_price: float
    character_image: str
    cosmetic_image: str

    def effective_price(self) -> float:
        if self.on_sale.lower() == "yes" and self.sale_price > 0:
            return self.sale_price
        return self.price


class WishlistApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Marvel Rivals Wishlist")
        self.root.geometry("1200x720")
        self.items: List[WishlistItem] = []
        self.filtered_items: List[WishlistItem] = []
        self.sort_directions = {}

        self._ensure_data_file()
        self._load_items()

        self._build_ui()
        self._refresh_table()

    def _ensure_data_file(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if not DATA_FILE.exists():
            with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=[col for col, _ in COLUMNS])
                writer.writeheader()

    def _load_items(self) -> None:
        self.items.clear()
        if not DATA_FILE.exists():
            return
        with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                self.items.append(self._row_to_item(row))
        self.filtered_items = list(self.items)

    def _row_to_item(self, row: dict) -> WishlistItem:
        return WishlistItem(
            character=row.get("character", ""),
            cosmetic_name=row.get("cosmetic_name", ""),
            rarity=row.get("rarity", ""),
            price=float(row.get("price", 0) or 0),
            on_sale=row.get("on_sale", "no"),
            sale_price=float(row.get("sale_price", 0) or 0),
            character_image=row.get("character_image", ""),
            cosmetic_image=row.get("cosmetic_image", ""),
        )

    def _item_to_row(self, item: WishlistItem) -> dict:
        return {
            "character": item.character,
            "cosmetic_name": item.cosmetic_name,
            "rarity": item.rarity,
            "price": f"{item.price:.2f}",
            "on_sale": item.on_sale,
            "sale_price": f"{item.sale_price:.2f}",
            "character_image": item.character_image,
            "cosmetic_image": item.cosmetic_image,
        }

    def _save_items(self) -> None:
        with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=[col for col, _ in COLUMNS])
            writer.writeheader()
            for item in self.items:
                writer.writerow(self._item_to_row(item))

    def _build_ui(self) -> None:
        form_frame = ttk.LabelFrame(self.root, text="Add Wishlist Item")
        form_frame.pack(fill="x", padx=12, pady=8)

        self.entry_vars = {
            "character": tk.StringVar(),
            "cosmetic_name": tk.StringVar(),
            "rarity": tk.StringVar(value=RARITY_OPTIONS[0]),
            "price": tk.StringVar(),
            "on_sale": tk.StringVar(value=YES_NO_OPTIONS[1]),
            "sale_price": tk.StringVar(),
            "character_image": tk.StringVar(),
            "cosmetic_image": tk.StringVar(),
        }

        labels = [
            "Character",
            "Cosmetic / Bundle",
            "Rarity",
            "Price",
            "On Sale",
            "Sale Price",
            "Character Image (URL or file path)",
            "Cosmetic Image (URL or file path)",
        ]

        for index, label in enumerate(labels):
            ttk.Label(form_frame, text=label).grid(row=0, column=index, padx=4, pady=4)

        ttk.Entry(form_frame, textvariable=self.entry_vars["character"], width=18).grid(
            row=1, column=0, padx=4, pady=4
        )
        ttk.Entry(
            form_frame, textvariable=self.entry_vars["cosmetic_name"], width=22
        ).grid(row=1, column=1, padx=4, pady=4)
        ttk.Combobox(
            form_frame,
            textvariable=self.entry_vars["rarity"],
            values=RARITY_OPTIONS,
            state="readonly",
            width=10,
        ).grid(row=1, column=2, padx=4, pady=4)
        ttk.Entry(form_frame, textvariable=self.entry_vars["price"], width=10).grid(
            row=1, column=3, padx=4, pady=4
        )
        ttk.Combobox(
            form_frame,
            textvariable=self.entry_vars["on_sale"],
            values=YES_NO_OPTIONS,
            state="readonly",
            width=8,
        ).grid(row=1, column=4, padx=4, pady=4)
        ttk.Entry(form_frame, textvariable=self.entry_vars["sale_price"], width=10).grid(
            row=1, column=5, padx=4, pady=4
        )
        ttk.Entry(
            form_frame, textvariable=self.entry_vars["character_image"], width=28
        ).grid(row=1, column=6, padx=4, pady=4)
        ttk.Entry(
            form_frame, textvariable=self.entry_vars["cosmetic_image"], width=28
        ).grid(row=1, column=7, padx=4, pady=4)

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=2, column=0, columnspan=8, pady=6)
        ttk.Button(button_frame, text="Add Item", command=self._add_item).pack(
            side="left", padx=6
        )
        ttk.Button(button_frame, text="Clear Form", command=self._clear_form).pack(
            side="left", padx=6
        )
        ttk.Button(button_frame, text="Delete Selected", command=self._delete_selected).pack(
            side="left", padx=6
        )
        ttk.Button(button_frame, text="Preview Images", command=self._preview_images).pack(
            side="left", padx=6
        )

        filter_frame = ttk.LabelFrame(self.root, text="Filter")
        filter_frame.pack(fill="x", padx=12, pady=6)

        ttk.Label(filter_frame, text="Column").grid(row=0, column=0, padx=4, pady=4)
        ttk.Label(filter_frame, text="Value contains").grid(row=0, column=1, padx=4, pady=4)

        self.filter_column = tk.StringVar(value=COLUMNS[0][0])
        self.filter_value = tk.StringVar()

        ttk.Combobox(
            filter_frame,
            textvariable=self.filter_column,
            values=[col for col, _ in COLUMNS],
            state="readonly",
            width=20,
        ).grid(row=1, column=0, padx=4, pady=4)
        ttk.Entry(filter_frame, textvariable=self.filter_value, width=30).grid(
            row=1, column=1, padx=4, pady=4
        )
        ttk.Button(filter_frame, text="Apply", command=self._apply_filter).grid(
            row=1, column=2, padx=4, pady=4
        )
        ttk.Button(filter_frame, text="Clear", command=self._clear_filter).grid(
            row=1, column=3, padx=4, pady=4
        )
        ttk.Button(filter_frame, text="Show Pie Chart", command=self._show_pie_chart).grid(
            row=1, column=4, padx=4, pady=4
        )

        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=12, pady=6)

        self.table = ttk.Treeview(
            table_frame, columns=[col for col, _ in COLUMNS], show="headings"
        )
        for key, label in COLUMNS:
            self.table.heading(
                key, text=label, command=lambda k=key: self._sort_by_column(k)
            )
            self.table.column(key, anchor="w", width=120)
        self.table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        scrollbar.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)

        totals_frame = ttk.LabelFrame(self.root, text="Totals")
        totals_frame.pack(fill="x", padx=12, pady=6)

        self.total_all_var = tk.StringVar()
        self.total_filtered_var = tk.StringVar()

        ttk.Label(totals_frame, textvariable=self.total_all_var).pack(
            side="left", padx=8, pady=4
        )
        ttk.Label(totals_frame, textvariable=self.total_filtered_var).pack(
            side="left", padx=8, pady=4
        )

    def _add_item(self) -> None:
        try:
            price = float(self.entry_vars["price"].get() or 0)
        except ValueError:
            messagebox.showerror("Invalid price", "Price must be numeric.")
            return

        try:
            sale_price = float(self.entry_vars["sale_price"].get() or 0)
        except ValueError:
            messagebox.showerror("Invalid sale price", "Sale price must be numeric.")
            return

        on_sale = self.entry_vars["on_sale"].get().lower()
        if on_sale not in YES_NO_OPTIONS:
            messagebox.showerror("Invalid on sale value", "On Sale must be yes or no.")
            return

        item = WishlistItem(
            character=self.entry_vars["character"].get().strip(),
            cosmetic_name=self.entry_vars["cosmetic_name"].get().strip(),
            rarity=self.entry_vars["rarity"].get().strip(),
            price=price,
            on_sale=on_sale,
            sale_price=sale_price,
            character_image=self.entry_vars["character_image"].get().strip(),
            cosmetic_image=self.entry_vars["cosmetic_image"].get().strip(),
        )

        if not item.character or not item.cosmetic_name:
            messagebox.showerror(
                "Missing fields", "Character and Cosmetic/Bundle are required."
            )
            return

        self.items.append(item)
        self.filtered_items = list(self.items)
        self._save_items()
        self._refresh_table()
        self._clear_form()

    def _clear_form(self) -> None:
        for key, var in self.entry_vars.items():
            if key == "rarity":
                var.set(RARITY_OPTIONS[0])
            elif key == "on_sale":
                var.set(YES_NO_OPTIONS[1])
            else:
                var.set("")

    def _delete_selected(self) -> None:
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("No selection", "Select a row to delete.")
            return
        indices = sorted([int(self.table.item(item, "text")) for item in selected], reverse=True)
        for index in indices:
            if 0 <= index < len(self.filtered_items):
                target = self.filtered_items[index]
                if target in self.items:
                    self.items.remove(target)
                self.filtered_items.pop(index)
        self._save_items()
        self._refresh_table()

    def _apply_filter(self) -> None:
        column = self.filter_column.get()
        value = self.filter_value.get().lower().strip()
        if not value:
            self.filtered_items = list(self.items)
        else:
            self.filtered_items = [
                item
                for item in self.items
                if value in str(getattr(item, column, "")).lower()
            ]
        self._refresh_table()

    def _clear_filter(self) -> None:
        self.filter_value.set("")
        self.filtered_items = list(self.items)
        self._refresh_table()

    def _refresh_table(self) -> None:
        for row in self.table.get_children():
            self.table.delete(row)
        for index, item in enumerate(self.filtered_items):
            self.table.insert(
                "",
                "end",
                text=str(index),
                values=(
                    item.character,
                    item.cosmetic_name,
                    item.rarity,
                    f"{item.price:.2f}",
                    item.on_sale,
                    f"{item.sale_price:.2f}",
                    item.character_image,
                    item.cosmetic_image,
                ),
            )
        self._update_totals()

    def _update_totals(self) -> None:
        total_all = sum(item.effective_price() for item in self.items)
        total_filtered = sum(item.effective_price() for item in self.filtered_items)
        self.total_all_var.set(f"Total (All Items): ${total_all:.2f}")
        self.total_filtered_var.set(f"Total (Filtered): ${total_filtered:.2f}")

    def _sort_by_column(self, column: str) -> None:
        reverse = self.sort_directions.get(column, False)
        self.filtered_items.sort(
            key=lambda item: getattr(item, column), reverse=reverse
        )
        self.sort_directions[column] = not reverse
        self._refresh_table()

    def _show_pie_chart(self) -> None:
        if not self.filtered_items:
            messagebox.showinfo("No data", "There are no items to chart.")
            return
        counts = Counter(item.character for item in self.filtered_items)
        labels = list(counts.keys())
        sizes = list(counts.values())

        plt.figure(figsize=(6, 6))
        plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=140)
        plt.title("Wishlist Items by Character")
        plt.tight_layout()
        plt.show()

    def _preview_images(self) -> None:
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("No selection", "Select a row to preview images.")
            return
        index = int(self.table.item(selected[0], "text"))
        item = self.filtered_items[index]

        preview_window = tk.Toplevel(self.root)
        preview_window.title("Image Preview")

        self._render_image(preview_window, item.character_image, "Character Image", 0)
        self._render_image(preview_window, item.cosmetic_image, "Cosmetic Image", 1)

    def _render_image(self, parent: tk.Toplevel, source: str, title: str, column: int) -> None:
        frame = ttk.Frame(parent)
        frame.grid(row=0, column=column, padx=12, pady=12)
        ttk.Label(frame, text=title).pack()

        image_label = ttk.Label(frame)
        image_label.pack()

        if not source:
            image_label.config(text="No image provided")
            return

        try:
            image = self._load_image(source)
        except Exception as exc:  # noqa: BLE001 - show error in UI
            image_label.config(text=f"Failed to load image: {exc}")
            return

        photo = ImageTk.PhotoImage(image)
        image_label.config(image=photo)
        image_label.image = photo

    def _load_image(self, source: str) -> Image.Image:
        if source.startswith("http://") or source.startswith("https://"):
            response = requests.get(source, timeout=10)
            response.raise_for_status()
            image = Image.open(BytesIO(response.content))
        else:
            image = Image.open(source)
        return image.resize((250, 250))


def main() -> None:
    root = tk.Tk()
    app = WishlistApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()