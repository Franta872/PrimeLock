import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from typing import TYPE_CHECKING
from primelock.database.session import DBSession

class Explorer(ctk.CTkFrame):
    def __init__(self, master, db_manager: DBSession) -> None:
        super().__init__(master)
        self.db_manager = db_manager

        self.grid_columnconfigure(0, weight=1)

        self.test_label = ctk.CTkLabel(self, text=str(db_manager.get_contents(0)))
        self.test_label.grid(row=0, column=0)
    