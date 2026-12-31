import customtkinter as ctk
from tkinter import ttk
import tkinter as tk
from tkinter import messagebox
from primelock.exceptions import FolderNotFoundInDBError
from primelock.constants import COLORS, FONTS, SIZES
from typing import TYPE_CHECKING, Literal
if TYPE_CHECKING:
    from primelock.database.session import DBSession
    from PIL import ImageTk
from primelock.constants import SelectedItem
from primelock.gui.explorer.popup_windows.file_text_edit import TextEditWindow
from primelock.file_icons import get_item_type
import humanize

COLUMNS: list[tuple[str, str, float, Literal["w", "center", "e"]]] = [
    ("#0", "name", .45, "w"), 
    ("type", "type", .15, "w"), 
    ("size", "size", .1, "w"), 
    ("modified", "date modified", .15, "center"), 
    ("created", "date created", .15, "center")
    ]

class FileTable(ttk.Treeview):
    def __init__(self, master, db_manager: "DBSession") -> None:
        super().__init__(
            master,
            columns=[x[0] for x in COLUMNS if x[0] != "#0"],
            show="tree headings",
            style="CTk.Treeview",
            selectmode="browse"
            )
        self.db_manager = db_manager
        self.selected_item: SelectedItem | None = None
        self.path_history: list[int] = []

        self.icons: list[ImageTk.PhotoImage] = []

        style = ttk.Style()
        style.layout(
            "CTk.Treeview",
            [
                ("Treeview.treearea", {"sticky": "nswe"})
            ]
        )

        self.grid_columnconfigure(0, weight=1)


        self.after_idle(self._resize_columns)

        self.current_folder_id: int = 0
        self.open_folder(0)
        self.apply_table_style()

        self.bind("<Double-1>", self.on_double_click)
        self.bind("<<TreeviewSelect>>", lambda _: self.after(10, self.focus_change))


    def _resize_columns(self) -> None:
        self.update_idletasks()
        widget_width = self.winfo_width()

        for column, heading, width, alignment in COLUMNS:
            self.heading(column, text=heading)
            self.column(
                column,
                width=round(width * widget_width),
                stretch=True,
                anchor=alignment
            )
        # AI helped me to do this
        self.separator_image = tk.PhotoImage(width=1, height=16)    
        self.separator_image.put(
            "#465366",
            to=(0, 0, 1, 16)
        )
        for column, *_ in COLUMNS[:-1]:
            self.heading(column, image=self.separator_image)

    def open_folder(self, folder_id: int | None = None) -> None:
        """Open a folder or refresh the current folder if no ID is provided."""
        if folder_id is None:
            folder_id = self.current_folder_id
        try:
            self.contents = self.db_manager.get_contents(folder_id)
        except FolderNotFoundInDBError:
            messagebox.showerror(
                title="Not found!",
                message="This folder was not found in the database!"
            )
            return
        self.current_folder_id = folder_id

        self.delete(*self.get_children())
        self.icons.clear()

        for item in self.contents:
            id = item["id"]
            name = item["name"]
            size = item["size"]

            created = item.get("created", "")
            modified = item.get("modified", "")
            tag: str = item["type"]  # file or folder         # type: ignore 
            if tag == "folder":
                tag = "directory"

            item_type = get_item_type(name, directory=tag == "directory")
            self.icons.append(item_type.get("image"))

            self.insert("", "end", 
                iid=f"{tag[0].upper()}{id}",
                text=f"  {name}",
                values=(
                    item_type["description"],
                    f"{size} item{'' if size == 1 else 's'}" if tag == "directory" else humanize.naturalsize(size),
                    modified, 
                    created
                    ),
                image=self.icons[-1],
                tags=tag
                )

        # disable up button if current folder is root
        self.master.master.navigation_bar.up_button.set_disabled(self.current_folder_id == 0) # type: ignore

        #  set path in path entry
        self.master.master.set_path() # type: ignore

        # record path in path history
        if not self.path_history or self.path_history[-1] != self.current_folder_id:
            self.path_history.append(self.current_folder_id)
        self.master.master.navigation_bar.back_button.set_disabled(  # type: ignore
            len(self.path_history) <= 1
        )
    
    def folder_up(self) -> None:
        if (folder := self.db_manager.get_parent(self.current_folder_id, "directory")) is None:
            return
        self.open_folder(folder)

    def folder_back(self) -> None:
        while len(self.path_history) >= 2:
            try:
                self.db_manager.get_contents(self.path_history[-2])
            except FolderNotFoundInDBError:
                continue
            finally:
                self.path_history.pop()
            self.open_folder(self.path_history[-1])
            break

    def on_double_click(self, event) -> None:
        if self.identify_region(event.x, event.y) not in ("cell", "tree"):
            return

        item_id: str | None = self.identify_row(event.y)
        if item_id is None:
            return

        self.focus_change()
        if self.item(item_id).get("tags")[0] == "directory":
            self.open_folder(int(item_id[1:]))  # remove the id prefix, e.g. D6 -> 6
        elif self.selected_item is not None and self.selected_item.get("type") != "directory":  # file
            self.file_text_edit = TextEditWindow(self, self.selected_item, self.db_manager)

    def apply_table_style(self, mode=None):
        # Adapted from https://customtkinter.tomschimansky.com/tutorial/tables/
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

        style.configure(
            "CTk.Treeview.Separator",
            background=COLORS.border,
            padding=10
        )

    def focus_change(self) -> None:
        focus_id: tuple[str, ...] | str = self.selection()
        if len(focus_id) <= 0:
            self.selected_item = None
        else:
            focus_id = focus_id[0]
            self.selected_item = SelectedItem(
                    iid=focus_id,
                    id=int(focus_id[1:]),
                    type="directory" if focus_id[0] == "D" else "file",
                    name=self.item(focus_id, "text").strip()
                )
        self.master.master.command_bar.delete_button.set_disabled(self.selected_item is None)  # type: ignore
        self.master.master.command_bar.rename_button.set_disabled(self.selected_item is None)  # type: ignore
        self.master.master.command_bar.export_button.set_disabled(self.selected_item is None)  # type: ignore
        self.master.master.command_bar.copy_button.set_disabled(self.selected_item is None)  # type: ignore
        self.master.master.command_bar.cut_button.set_disabled(self.selected_item is None)  # type: ignore
