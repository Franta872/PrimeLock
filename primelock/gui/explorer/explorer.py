import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from typing import TYPE_CHECKING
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

class ExplorerPage(ctk.CTkFrame):
    def __init__(self, master: "App", db_manager: "DBSession", **kw) -> None:
        super().__init__(master, fg_color=COLORS.background, corner_radius=0, **kw)
        self.db_manager = db_manager
        self.master: "App" = master

        self.grid_columnconfigure(0, weight=1)

        self.vault_bar = VaultBar(self)
        self.vault_bar.grid(row=0, column=0, sticky="ew", pady=10, padx=10)

        self.navigation_bar = NavigationBar(self)
        self.navigation_bar.grid(row=1, column=0, sticky="ew", pady=5, padx=10)

        self.command_bar = CommandBar(self)
        self.command_bar.grid(row=2, column=0, sticky="ew", pady=10, padx=10)

        self.table_frame = ctk.CTkFrame(self)
        self.table_frame.grid(row=3, column=0, padx=10, pady=10, sticky="nsew")
        self.table_frame.grid_columnconfigure(0, weight=1)
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table = FileTable(self.table_frame, db_manager)
        self.table.grid(row=0, column=0, sticky="nsew")
        #self.scrollbar = ctk.CTkScrollbar(self.table_frame, command=self.table.yview)
        #self.scrollbar.grid(row=0, column=1, padx=(0, 2), pady=6, sticky="ns")
        #self.table.configure(yscrollcommand=self.scrollbar.set)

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
    