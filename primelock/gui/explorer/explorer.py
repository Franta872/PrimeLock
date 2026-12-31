import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES, ClipBoardItem
from typing import TYPE_CHECKING, Literal
if TYPE_CHECKING:
    from primelock.database.session import DBSession
    from main import App
from primelock.gui.explorer.table import FileTable
from primelock.gui.explorer.header.vault_bar import VaultBar
from primelock.gui.explorer.header.navigation_bar import NavigationBar
from primelock.gui.explorer.header.command_bar import CommandBar
from primelock.exceptions import InvalidPathError
from tkinter import messagebox
from primelock.database.saving import save_vault
from primelock.database.importing import import_file
from tkinter import filedialog
from pathlib import Path
from primelock.database.exporting import export_file, export_folder
from primelock.images import get_image

class ExplorerPage(ctk.CTkFrame):
    def __init__(self, master: "App", db_manager: "DBSession", **kw) -> None:
        super().__init__(master, fg_color=COLORS.background, corner_radius=0, **kw)
        self.db_manager = db_manager
        self.master: "App" = master

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        self.vault_bar = VaultBar(self)
        self.vault_bar.grid(row=0, column=0, sticky="ew", pady=10, padx=10)

        self.navigation_bar = NavigationBar(self)
        self.navigation_bar.grid(row=1, column=0, sticky="ew", pady=5, padx=10)

        self.command_bar = CommandBar(self)
        self.command_bar.grid(row=2, column=0, sticky="ew", pady=10, padx=10)

        self.clipboard_item: ClipBoardItem | None = None
        self.clipboard_indicator = ctk.CTkFrame(
            self, 
            corner_radius=10, 
            fg_color=COLORS.sidebar
            )
        self.clipboard_indicator.grid(row=3, column=0, sticky="ew", padx=10, pady=4)
        self.clipboard_indicator.grid_columnconfigure(2, weight=1)
        self.clipboard_mode_label = ctk.CTkLabel(
            self.clipboard_indicator,
            text="Copied",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body + 5
            ),
            text_color=COLORS.primary
        )
        self.clipboard_mode_label.grid(row=0, column=0, sticky="w", pady=7, padx=10)
        self.clipboard_item_label = ctk.CTkLabel(
            self.clipboard_indicator,
            text="file.txt",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body
            ),
            text_color=COLORS.text
        )
        self.clipboard_item_label.grid(row=0, column=1, sticky="w", pady=5, padx=10)
        self.clipboard_cross = ctk.CTkButton(
            self.clipboard_indicator,
            text="",
            bg_color="transparent",
            fg_color="transparent",
            hover=False,
            #hover_color=COLORS.surface,
            height=25,
            width=25,
            corner_radius=13,
            cursor="hand2",
            image=get_image("cross", half_opacity=True, height=25, width=25),
            command=lambda: self.set_clipboard(None)
        )
        self.clipboard_cross.grid(row=0, column=2, sticky="e", pady=5, padx=10)

        self.table_frame = ctk.CTkFrame(self)
        self.table_frame.grid(row=4, column=0, padx=10, pady=(10, 0), sticky="nsew")
        self.table_frame.grid_columnconfigure(0, weight=1)
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table = FileTable(self.table_frame, db_manager)
        self.table.grid(row=0, column=0, sticky="nsew")
        #self.scrollbar = ctk.CTkScrollbar(self.table_frame, command=self.table.yview)
        #self.scrollbar.grid(row=0, column=1, padx=(0, 2), pady=6, sticky="ns")
        #self.table.configure(yscrollcommand=self.scrollbar.set)

        self.set_clipboard(None)

    def create_folder(self, name: str, parent_folder_id: int | None = None) -> None:
        if parent_folder_id is None:
            parent_folder_id = self.table.current_folder_id

        self.db_manager.create_folder(name, parent_folder_id)
        self.table.open_folder()

    def create_file(self, name: str, parent_folder_id: int | None = None) -> None:
        if parent_folder_id is None:
            parent_folder_id = self.table.current_folder_id

        self.db_manager.create_file(name, parent_folder_id)
        self.table.open_folder()

    def rename_item(self, new_name: str) -> None:
        if self.table.selected_item is None:
            return

        self.db_manager.rename_item(
            item_id=self.table.selected_item["id"],
            item_type=self.table.selected_item["type"],
            new_name=new_name
        )
        self.table.open_folder()

    def delete_selected_item(self) -> None:
        if self.table.selected_item is None:
            return

        if not messagebox.askyesno(
            title="Delete?",
            message=f"Are you sure you want to delete this {self.table.selected_item.get("type")}?\n" +
            f"{self.table.selected_item.get("name")}"
        ):
            return

        self.db_manager.delete_item(
            item_id=self.table.selected_item.get("id"),
            item_type=self.table.selected_item.get("type")
        )

        if self.clipboard_item is not None and \
            not self.db_manager.exists(
                self.clipboard_item["id"],
                self.clipboard_item["type"],
                throw_error=False
            ):
            self.set_clipboard(None)

        self.table.open_folder()

    def set_path(self) -> None:
        self.after(10,
            lambda: self.navigation_bar.path_entry.set(
                self.db_manager.get_folder_path(
                    self.table.current_folder_id
                )
            )
        )

    def get_path(self, _) -> None:
        try:
            path = self.db_manager.resolve_folder_path(
                    self.navigation_bar.path_entry.get()
                )
        except InvalidPathError:
            messagebox.showerror(
                title="Invalid path",
                message=f'Path you entered is invalid!'
            )
            self.table.open_folder()
        else:
            self.table.open_folder(path)

    def save_vault(self) -> None:
        try:
            save_vault(self.master.key_manager.manifest, self.db_manager)  # type: ignore
        except Exception:
            self.master.vault_status = "error"
            messagebox.showerror(
                title="Error",
                message="Unexpected error occurred!\nPlease try again later."
            )
        else:
            self.master.vault_status = "saved"

    def import_file(self) -> None:
        file_path = filedialog.askopenfilename(title="Select file you want to import")
        if not file_path or not Path(file_path).exists():
            return
        try:
            import_file(
                file_path, 
                self.table.current_folder_id,
                self.db_manager,
                self.master.key_manager
                )
        except Exception as e:
            messagebox.showerror(
                title="Error!",
                message="Unexpected error occurred!\nMaybe because of invalid file.\n" + str(e)
            )
        else:
            self.table.open_folder()

    def export(self) -> None:
        if len(self.table.selection()) == 0:
            return
        item_type: Literal["D", "F"] = self.table.selection()[0][0]  # type: ignore
        item_id = int(self.table.selection()[0][1:])

        dir_path = filedialog.askdirectory(title="Select directory for you file")
        if not dir_path:
            return
        if not Path(dir_path).is_dir():
            messagebox.showerror(
                title="Path error!",
                message="Invalid destination directory!"
            )
            return

        if item_type == "F":
            export_file(dir_path, item_id, self.db_manager, self.master.key_manager)
        else:  # item_type == "D"
            export_folder(dir_path, item_id, self.db_manager, self.master.key_manager)

    def set_clipboard(
            self, 
            mode: Literal["cut", "copy", None]
            ) -> None:
        if mode is None or len(self.table.selection()) == 0:
            self.clipboard_item = None
            self.clipboard_indicator.grid_remove()
            self.command_bar.paste_button.set_disabled(True)
        else:
            item_id = int(self.table.selection()[0][1:])
            item_type = "directory" if self.table.selection()[0][0] == "D" else "file"
            self.command_bar.paste_button.set_disabled(False)
            self.clipboard_item = ClipBoardItem(
                action=mode,
                id=item_id,
                type=item_type
            )
            self.clipboard_indicator.grid()
            self.clipboard_mode_label.configure(text=mode)
            self.clipboard_item_label.configure(text=self.db_manager.get_name(item_id, item_type))

    def paste(self) -> None:
        if self.clipboard_item is None: return
        current_folder_id = self.table.current_folder_id
        clipboard = self.clipboard_item
        if clipboard["type"] == "directory":
            id_check = current_folder_id
            while id_check is not None:
                if id_check == clipboard["id"]:
                    messagebox.showerror(
                        title="Copy error!",
                        message="You can't paste folder into itself!"
                    )
                    return
                id_check = self.db_manager.get_parent(id_check, "directory")

        if clipboard["type"] == "file":
            self.db_manager.copy_item(clipboard["id"], "file", current_folder_id)
        else:  # item["type"] == "directory"
            new_folder = self.db_manager.copy_item(clipboard["id"], "directory", current_folder_id)
            self.paste_loop(clipboard["id"], new_folder)

        if clipboard["action"] == "cut":
            self.db_manager.delete_item(clipboard["id"], clipboard["type"])
            self.set_clipboard(None)

        self.table.open_folder()

    def paste_loop(self, folder_id: int, destination_dir_id: int) -> None:
        contents = self.db_manager.get_contents(folder_id)
        for item in contents:
            if item["type"] == "file":
                self.db_manager.copy_item(item["id"], "file", destination_dir_id)
            else:  # item["type"] == "folder"
                new_folder = self.db_manager.copy_item(item["id"], "directory", destination_dir_id)
                self.paste_loop(item["id"], new_folder)
