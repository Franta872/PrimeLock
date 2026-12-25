import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.database.session import DBSession
from primelock.gui.explorer.table import FileTable
from primelock.gui.explorer.header.vault_bar import VaultBar
from primelock.gui.explorer.header.navigation_bar import NavigationBar
from primelock.gui.explorer.header.command_bar import CommandBar

class ExplorerPage(ctk.CTkFrame):
    def __init__(self, master, db_manager: "DBSession", **kw) -> None:
        super().__init__(master, fg_color=COLORS.background, corner_radius=0, **kw)
        self.db_manager = db_manager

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

