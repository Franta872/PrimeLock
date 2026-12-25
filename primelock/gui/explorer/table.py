import customtkinter as ctk
from tkinter import ttk
from primelock.constants import COLORS, FONTS, SIZES
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.database.session import DBSession

COLUMNS = [
    ("name", "name", .6), 
    #("type", "type", 10), 
    #("size", "size", 10), 
    ("modified", "date modified", .2), 
    ("created", "date created", .2)
    ]

class FileTable(ttk.Treeview):
    def __init__(self, master, db_manager: "DBSession") -> None:
        super().__init__(
            master,
            columns=[x[0] for x in COLUMNS],
            show="headings",
            style="CTk.Treeview"
            )
        self.db_manager = db_manager

        style = ttk.Style()
        style.layout(
            "CTk.Treeview",
            [
                ("Treeview.treearea", {"sticky": "nswe"})
            ]
        )

        self.grid_columnconfigure(0, weight=1)


        self.after_idle(self._resize_columns)

        self.open_folder(0)
        self.apply_table_style()

    def _resize_columns(self) -> None:
        self.update_idletasks()
        width = self.winfo_width()
        self.update_idletasks()
        widget_width = self.winfo_width()
        for column, heading, width in COLUMNS:
            self.heading(column, text=heading)
            self.column(
                column,
                width=round(width * widget_width),
                stretch=True,
                anchor="w" if column == "name" else "e",
            )



    def open_folder(self, folder_id: int) -> None:
        self.contents = self.db_manager.get_contents(folder_id)

        self.delete(*self.get_children())

        for item in self.contents:
            id = item.get("id", None)
            extension = item.get("extension", None)
            name = item.get("name")
            created = item.get("created", "")
            modified = item.get("modified", "")
            tag: str = item.get("type")  # file or folder         # type: ignore 
            
            self.insert("", "end", 
                iid=f"{tag[0].upper()}{id}",
                values=(
                    name if extension is None else f"{name}.{extension}", 
                    modified, 
                    created
                    ),
                tags=tag
                )

    def on_double_click(self, event) -> None:
        if self.identify_region(event.x, event.y) != "cell":
            return

        item_id_str: str | None = self.identify_row(event.y)
        if item_id_str is None:
            return
        item_id = int(item_id_str)

        if self.item(item_id).get("tags")[0] == "folder":
            self.open_folder(item_id)
        else:  # file
            ...

    def apply_table_style(self, mode=None):
            # this function is from https://customtkinter.tomschimansky.com/tutorial/tables/ (edited)
            # take the colors from the current CustomTkinter theme, index 0 is light mode, 1 is dark mode
            theme = ctk.ThemeManager.theme
            i = 0 if ctk.get_appearance_mode() == "Light" else 1
            background = COLORS.background
            heading_background = COLORS.surface
            text_color = COLORS.text
            selected_color = COLORS.primary_hover

            scaling = ctk.ScalingTracker.get_widget_scaling(self)
            row_font = ctk.CTkFont(FONTS.family, -round(SIZES.secondary * scaling))
            heading_font = ctk.CTkFont(FONTS.family, -round(SIZES.secondary * scaling), "bold")

            style = ttk.Style(self)
            style.theme_use("clam")  # a ttk theme that allows changing all colors
            style.configure("CTk.Treeview", background=background, fieldbackground=background,
                            foreground=text_color, rowheight=round(30 * scaling), font=row_font, borderwidth=0)
            style.map("CTk.Treeview", background=[("selected", selected_color)], foreground=[("selected", "white")])
            style.configure("CTk.Treeview.Heading", background=heading_background, foreground=text_color,
                            font=heading_font, relief="flat", borderwidth=0)
            style.map("CTk.Treeview.Heading", background=[("active", heading_background)])
