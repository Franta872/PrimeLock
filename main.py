import customtkinter as ctk
from primelock.gui.welcome.welcome import WelcomePage
from primelock.key_manager import VaultSession
from primelock.database.session import DBSession
from primelock.gui.explorer.explorer import ExplorerPage
from typing import Literal
from tkinter import messagebox
import os
import sys

class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PrimeLock")
        self.geometry("1200x800")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.key_manager: VaultSession
        self.db_manager: DBSession
        self._vault_status: Literal["saved", "unsaved", "error"] = "saved"

        self.welcome_page = WelcomePage(self)
        self.welcome_page.grid(row=0, column=0, sticky="nsew")

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    @property
    def vault_status(self) -> Literal["saved", "unsaved", "error"]:
        return self._vault_status

    @vault_status.setter
    def vault_status(self, status: Literal["saved", "unsaved", "error"]) -> None:
        self._vault_status = status
        self.explorer_page.vault_bar.change_vault_status(status)

    def ask_if_stay(self) -> bool:
        return self.vault_status != "saved" and not messagebox.askyesno(
            title="Close?",
            message="Are you sure, you want to close this app?\n" + 
            "You won't be able to retrieve the changes you made."
        )

    def on_close(self, lock: bool = False) -> None:
        if self.ask_if_stay():
            return
        try:
            try:
                self.db_manager.db.close()  # if db manager is initialized
            except AttributeError:
                return  # if not, destroy this window
            if self.db_manager.tmp_folder is not None:  # if tmp folder is initialized
                self.db_manager.tmp_folder.cleanup()  # if yes, delete it
        finally:
            self.destroy()
        if lock:
            # AI helped me with this
            os.execv(sys.executable, [sys.executable, *sys.argv])
            # Replaces this current process with a new instance of PrimeLock
            # sys.executable is Python executable

    def open_explorer(self) -> None:
        self.welcome_page.grid_remove()
        self.explorer_page = ExplorerPage(self, self.db_manager)
        self.explorer_page.grid(row=0, column=0, sticky="nsew")
        self.vault_status = self._vault_status


app = App()
app.mainloop()
